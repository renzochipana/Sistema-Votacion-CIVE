from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime
import sqlite3
import os

app = Flask(__name__, static_folder='static', template_folder='templates')

DB_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

# Credenciales del administrador
ADMIN_USER = 'ucsm'
ADMIN_PASS = 'ucsm'


# ALGORITMO CIVE-UCSM 

def obtener_constante_tiempo():
    """Calcula la constante dinámica a partir del año actual.
    Ejemplo: 2026 -> 2+0+2+6 = 10"""
    anio_actual = datetime.now().year
    return sum(int(d) for d in str(anio_actual))


def cifrar_CIVE_UCSM(voto_texto, codigo_estudiante):
    """Cifra el voto usando las 6 fases del algoritmo CIVE-UCSM.
    Fase 1: Conversión ASCII
    Fase 2: Sustitución afín dinámica (S-Box)
    Fase 3: Máscara XOR con código del alumno
    Fase 4: Desplazamiento posicional de alta entropía
    Fase 5: Transposición por inversión (Difusión)
    Fase 6: Codificación hexadecimal de transporte
    """
    constante_tiempo = obtener_constante_tiempo()
    suma_digitos_codigo = sum(int(d) for d in codigo_estudiante)
    numeros = []
    for i, letra in enumerate(voto_texto):
        # Fase 1: Conversión a byte ASCII
        ascii_val = ord(letra)

        # Fase 2: Sustitución afín dinámica
        # Fórmula: (valor * 3 + constante_tiempo) mod 256
        # 3 es coprimo con 256, garantiza biyección
        sustituido = (ascii_val * 3 + constante_tiempo) % 256

        # Fase 3: Máscara XOR con la identidad del alumno
        codigo_ascii = ord(codigo_estudiante[i % len(codigo_estudiante)])
        valor_xor = sustituido ^ codigo_ascii

        # Fase 4: Desplazamiento posicional de alta entropía
        # Fórmula: (valor + posición + suma_dígitos_codigo) mod 256
        desplazado = (valor_xor + i + suma_digitos_codigo) % 256

        numeros.append(desplazado)
    # Fase 5: Transposición por inversión de bloque (Difusión de Shannon)
    numeros.reverse()
    # Fase 6: Codificación hexadecimal de transporte
    voto_cifrado = ''.join(f'{n:02X}' for n in numeros)
    return voto_cifrado


def descifrar_CIVE_UCSM(voto_hex, codigo_estudiante):
    """Descifra el voto aplicando las 6 fases en orden inverso."""
    constante_tiempo = obtener_constante_tiempo()
    suma_digitos_codigo = sum(int(d) for d in codigo_estudiante)

    # Fase 6 Inversa: Hexadecimal a lista de enteros
    numeros = [int(voto_hex[i:i+2], 16) for i in range(0, len(voto_hex), 2)]

    # Fase 5 Inversa: Revertir la transposición
    numeros.reverse()

    voto_original = ""

    for i, num in enumerate(numeros):
        # Fase 4 Inversa: Restar el desplazamiento
        valor_xor = (num - i - suma_digitos_codigo) % 256

        # Fase 3 Inversa: Revertir la máscara XOR
        codigo_ascii = ord(codigo_estudiante[i % len(codigo_estudiante)])
        sustituido = valor_xor ^ codigo_ascii

        # Fase 2 Inversa: Revertir la S-Box
        # 171 es el inverso multiplicativo de 3 en módulo 256
        # Demostración: 3 * 171 = 513, y 513 mod 256 = 1
        ascii_original = ((sustituido - constante_tiempo) * 171) % 256

        # Fase 1 Inversa: Byte a carácter
        voto_original += chr(ascii_original)

    return voto_original



# BASE DE DATOS SQLite

def get_db():
    """Crea una conexión a la base de datos SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_base_de_datos():
    """Crea las tablas e inserta datos de prueba si no existen."""
    conn = get_db()
    c = conn.cursor()

    # Crear tablas
    c.execute('''CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        carrera TEXT NOT NULL,
        correo TEXT NOT NULL UNIQUE,
        contrasena TEXT NOT NULL,
        codigo TEXT NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS partidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        logo_url TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS candidatos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        partido_id INTEGER NOT NULL,
        area TEXT NOT NULL,
        imagen_url TEXT,
        FOREIGN KEY (partido_id) REFERENCES partidos(id)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS votos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        estudiante_id INTEGER NOT NULL,
        area TEXT NOT NULL,
        partido_id INTEGER NOT NULL,
        candidato_id INTEGER NOT NULL,
        voto_cifrado TEXT NOT NULL,
        fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(estudiante_id, area),
        FOREIGN KEY (estudiante_id) REFERENCES estudiantes(id),
        FOREIGN KEY (partido_id) REFERENCES partidos(id),
        FOREIGN KEY (candidato_id) REFERENCES candidatos(id)
    )''')

    conn.commit()

    # Verificar si ya hay datos
    count = c.execute('SELECT COUNT(*) FROM estudiantes').fetchone()[0]
    if count == 0:
        print('[CIVE-UCSM] Creando cuentas institucionales...')
        estudiantes = [
            ('Renzo Chavez Medina', 'Ingenieria de Sistemas', 'renzo.chavez@estudiante.ucsm.edu.pe', 'renzo2025', '2022242931'),
            ('Maria Fernandez Garcia', 'Ingenieria de Sistemas', 'maria.fernandez@estudiante.ucsm.edu.pe', 'maria2025', '2022183456'),
            ('Diego Quispe Ramos', 'Ingenieria de Sistemas', 'diego.quispe@estudiante.ucsm.edu.pe', 'diego2025', '2021175823'),
            ('Carlos Mamani Torres', 'Medicina Humana', 'carlos.mamani@estudiante.ucsm.edu.pe', 'carlos2025', '2023198764'),
            ('Valentina Rodriguez Apaza', 'Medicina Humana', 'valentina.rodriguez@estudiante.ucsm.edu.pe', 'valentina2025', '2022156789'),
            ('Andrea Salazar Cornejo', 'Medicina Humana', 'andrea.salazar@estudiante.ucsm.edu.pe', 'andrea2025', '2021134567'),
            ('Ana Huaman Delgado', 'Derecho', 'ana.huaman@estudiante.ucsm.edu.pe', 'ana2025', '2023112345'),
            ('Jose Condori Paredes', 'Derecho', 'jose.condori@estudiante.ucsm.edu.pe', 'jose2025', '2022167890'),
            ('Luis Vargas Caceres', 'Ingenieria Industrial', 'luis.vargas@estudiante.ucsm.edu.pe', 'luis2025', '2021145678'),
            ('Sofia Paredes Lopez', 'Ingenieria Industrial', 'sofia.paredes@estudiante.ucsm.edu.pe', 'sofia2025', '2023189012'),
            ('Camila Torres Medina', 'Arquitectura', 'camila.torres@estudiante.ucsm.edu.pe', 'camila2025', '2022123456'),
            ('Sebastian Zuniga Alvarez', 'Arquitectura', 'sebastian.zuniga@estudiante.ucsm.edu.pe', 'sebastian2025', '2021198765'),
            ('Fernanda Bejar Romero', 'Contabilidad', 'fernanda.bejar@estudiante.ucsm.edu.pe', 'fernanda2025', '2023176543'),
            ('Ricardo Paz Velasquez', 'Contabilidad', 'ricardo.paz@estudiante.ucsm.edu.pe', 'ricardo2025', '2022154321'),
            ('Gabriela Mendoza Rios', 'Psicologia', 'gabriela.mendoza@estudiante.ucsm.edu.pe', 'gabriela2025', '2021132109'),
            ('Mateo Herrera Cuadros', 'Ingenieria Civil', 'mateo.herrera@estudiante.ucsm.edu.pe', 'mateo2025', '2023165432'),
            ('Isabella Cardenas Salas', 'Ciencias de la Comunicacion', 'isabella.cardenas@estudiante.ucsm.edu.pe', 'isabella2025', '2022143210'),
            ('Alejandro Tapia Monroy', 'Administracion de Empresas', 'alejandro.tapia@estudiante.ucsm.edu.pe', 'alejandro2025', '2021187654'),
            ('Daniela Flores Choque', 'Farmacia y Bioquimica', 'daniela.flores@estudiante.ucsm.edu.pe', 'daniela2025', '2023121098'),
            ('Patricia Luna Gonzales', 'Enfermeria', 'patricia.luna@estudiante.ucsm.edu.pe', 'patricia2025', '2022109876'),
        ]

        for est in estudiantes:
            c.execute('INSERT INTO estudiantes (nombre, carrera, correo, contrasena, codigo) VALUES (?, ?, ?, ?, ?)', est)
            print(f'  [OK] {est[0]} (Codigo: {est[4]})')

        print(f'[LISTO] {len(estudiantes)} estudiantes creados.')

    count = c.execute('SELECT COUNT(*) FROM partidos').fetchone()[0]
    if count == 0:
        partidos = [
            ('Fuerza Católica', '/static/img/partidos/fuerza_catolica.png'),
            ('Juntos Católica', '/static/img/partidos/juntos_catolica.png'),
            ('BIBA Católica', '/static/img/partidos/biba_catolica.png'),
            ('Nueva FACE', '/static/img/partidos/nueva_face.png'),
        ]

        for p in partidos:
            c.execute('INSERT INTO partidos (nombre, logo_url) VALUES (?, ?)', p)

        fotos = [
            '/static/img/candidatos/cand1.png',
            '/static/img/candidatos/cand2.png',
            '/static/img/candidatos/cand3.png',
            '/static/img/candidatos/cand4.png',
            '/static/img/candidatos/cand5.png',
            '/static/img/candidatos/cand6.png',
            '/static/img/candidatos/cand7.png',
            '/static/img/candidatos/cand8.png',
            '/static/img/candidatos/cand9.png',
            '/static/img/candidatos/cand10.png',
            '/static/img/candidatos/cand11.png',
            '/static/img/candidatos/cand12.png'
        ]

        candidatos_por_partido = [
            ['Carlos Mendoza Tejada', 'Rosa Vilca Paredes', 'Fernando Lipa Huanca'],
            ['Ana Lucia Paredes', 'Jorge Benavides Rios', 'Mariana Caceres Daza'],
            ['Miguel Angel Rosas', 'Diana Cornejo Paz', 'Raul Esquivel Torres'],
            ['Sofia Beltran Cruz', 'Andres Polar Medina', 'Valeria Montes Arias']
        ]

        areas = ['asamblea', 'consejo_uni', 'consejo_fac']
        foto_index = 0

        for p_index in range(4):
            partido_id = p_index + 1
            for a_index, area in enumerate(areas):
                c.execute(
                    'INSERT INTO candidatos (nombre, partido_id, area, imagen_url) VALUES (?, ?, ?, ?)',
                    (candidatos_por_partido[p_index][a_index], partido_id, area, fotos[foto_index % len(fotos)])
                )
                foto_index += 1

        print('[LISTO] 4 partidos y 12 candidatos insertados.')

    conn.commit()
    conn.close()


# RUTAS DE ARCHIVOS ESTÁTICOS (HTML/CSS)

@app.route('/')
def index():
    return send_from_directory('templates', 'login.html')

@app.route('/<path:filename>')
def serve_template(filename):
    """Sirve archivos HTML desde templates/ y CSS/JS desde static/."""
    if filename.endswith('.css') or filename.endswith('.js'):
        return send_from_directory('static', filename)
    return send_from_directory('templates', filename)


# RUTAS API — AUTENTICACIÓN

@app.route('/login-estudiante', methods=['POST'])
def login_estudiante():
    """Autenticación del estudiante con correo institucional."""
    data = request.get_json()
    correo = data.get('correo', '')
    contrasena = data.get('contrasena', '')

    if not correo or not contrasena:
        return jsonify({'error': 'Correo y contraseña son requeridos'}), 400

    if not correo.endswith('@estudiante.ucsm.edu.pe'):
        return jsonify({'error': 'Debe usar su correo institucional (@estudiante.ucsm.edu.pe)'}), 400

    conn = get_db()
    est = conn.execute(
        'SELECT id, nombre, carrera, correo, codigo FROM estudiantes WHERE correo = ? AND contrasena = ?',
        (correo, contrasena)
    ).fetchone()

    if not est:
        conn.close()
        return jsonify({'error': 'Correo o contraseña incorrectos'}), 401

    # Verificar áreas ya votadas
    votos = conn.execute('SELECT area FROM votos WHERE estudiante_id = ?', (est['id'],)).fetchall()
    areas_votadas = [v['area'] for v in votos]
    conn.close()

    return jsonify({
        'message': 'Login exitoso',
        'estudiante': {
            'id': est['id'],
            'nombre': est['nombre'],
            'carrera': est['carrera'],
            'correo': est['correo'],
            'codigo': est['codigo'],
            'areas_votadas': areas_votadas,
            'voto_completo': len(areas_votadas) >= 3
        }
    })


@app.route('/login-admin', methods=['POST'])
def login_admin():
    """Autenticación del administrador."""
    data = request.get_json()
    user = data.get('usuario', '')
    password = data.get('contrasena', '')

    if user == ADMIN_USER and password == ADMIN_PASS:
        return jsonify({'message': 'Acceso concedido', 'admin': True})
    else:
        return jsonify({'error': 'Credenciales de administrador incorrectas'}), 401


# RUTAS API — DATOS

@app.route('/partidos')
def get_partidos():
    conn = get_db()
    partidos = conn.execute('SELECT * FROM partidos').fetchall()
    conn.close()
    return jsonify([dict(p) for p in partidos])


@app.route('/candidatos-por-area/<area>')
def get_candidatos_por_area(area):
    conn = get_db()
    candidatos = conn.execute('''
        SELECT c.id, c.nombre, c.area, c.imagen_url,
               p.id as partido_id, p.nombre as partido_nombre, p.logo_url as partido_logo
        FROM candidatos c
        JOIN partidos p ON c.partido_id = p.id
        WHERE c.area = ?
        ORDER BY p.id
    ''', (area,)).fetchall()
    conn.close()
    return jsonify([dict(c) for c in candidatos])


@app.route('/candidatos')
def get_candidatos():
    conn = get_db()
    candidatos = conn.execute('''
        SELECT c.id, c.nombre, c.area, c.imagen_url,
               p.id as partido_id, p.nombre as partido_nombre, p.logo_url as partido_logo
        FROM candidatos c
        JOIN partidos p ON c.partido_id = p.id
        ORDER BY c.area, p.id
    ''').fetchall()
    conn.close()
    return jsonify([dict(c) for c in candidatos])


@app.route('/estudiantes')
def get_estudiantes():
    conn = get_db()
    estudiantes = conn.execute('SELECT id, nombre, carrera, correo FROM estudiantes').fetchall()
    conn.close()
    return jsonify([dict(e) for e in estudiantes])


# RUTA API - VOTAR (CIFRADO)

@app.route('/votar', methods=['POST'])
def votar():
    """Recibe los votos del estudiante, los cifra con CIVE-UCSM y los guarda."""
    data = request.get_json()
    estudiante_id = data.get('estudiante_id')
    votos = data.get('votos', [])

    if not estudiante_id or not votos or not isinstance(votos, list):
        return jsonify({'error': 'Datos de votación incompletos'}), 400

    conn = get_db()

    # Obtener el código del estudiante para el cifrado
    est = conn.execute('SELECT codigo FROM estudiantes WHERE id = ?', (estudiante_id,)).fetchone()
    if not est:
        conn.close()
        return jsonify({'error': 'Estudiante no encontrado'}), 404

    codigo_estudiante = est['codigo']

    # Verificar que no haya votado ya en estas áreas
    existentes = conn.execute('SELECT area FROM votos WHERE estudiante_id = ?', (estudiante_id,)).fetchall()
    areas_ya_votadas = [v['area'] for v in existentes]
    nuevas_areas = [v['area'] for v in votos]
    duplicadas = [a for a in nuevas_areas if a in areas_ya_votadas]

    if duplicadas:
        conn.close()
        return jsonify({'error': f'Ya votaste en las siguientes áreas: {", ".join(duplicadas)}'}), 400

    try:
        for voto in votos:
            # Construir el texto del voto
            texto_voto = f"{voto['partido_id']}_{voto['candidato_id']}_{voto['area']}"

            # CIFRADO del agoritmo
            voto_cifrado = cifrar_CIVE_UCSM(texto_voto, codigo_estudiante)

            print(f'  [CIVE-UCSM] Voto original: "{texto_voto}"')
            print(f'  [CIVE-UCSM] Voto cifrado:  "{voto_cifrado}"')

            conn.execute(
                'INSERT INTO votos (estudiante_id, area, partido_id, candidato_id, voto_cifrado) VALUES (?, ?, ?, ?, ?)',
                (estudiante_id, voto['area'], voto['partido_id'], voto['candidato_id'], voto_cifrado)
            )

        conn.commit()
        conn.close()
        return jsonify({'message': 'Tus votos han sido registrados y cifrados con CIVE-UCSM exitosamente.'})

    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Ya has emitido tu voto en una o más áreas.'}), 400
    except Exception as e:
        conn.close()
        return jsonify({'error': f'Error al cifrar los votos: {str(e)}'}), 500


# RUTA API - VERIFICAR VOTO

@app.route('/verificar-voto/<int:estudiante_id>')
def verificar_voto(estudiante_id):
    conn = get_db()
    votos = conn.execute('SELECT area FROM votos WHERE estudiante_id = ?', (estudiante_id,)).fetchall()
    conn.close()
    areas = [v['area'] for v in votos]
    return jsonify({'areas_votadas': areas, 'voto_completo': len(areas) >= 3})


# RUTA API: RESULTADOS (DESCIFRADO)

@app.route('/resultados')
def resultados():
    """Descifra los votos almacenados para mostrar los resultados."""
    conn = get_db()
    votos = conn.execute('''
        SELECT v.id as voto_id, v.estudiante_id, v.area, v.partido_id,
               v.candidato_id, v.voto_cifrado, v.fecha,
               e.nombre as estudiante_nombre, e.carrera, e.codigo,
               c.nombre as candidato_nombre,
               p.nombre as partido_nombre
        FROM votos v
        JOIN estudiantes e ON v.estudiante_id = e.id
        JOIN candidatos c ON v.candidato_id = c.id
        JOIN partidos p ON v.partido_id = p.id
    ''').fetchall()
    conn.close()

    if not votos:
        return jsonify({'total_votos': 0, 'por_area': {}, 'votos_detallados': []})

    resultados_lista = []
    for voto in votos:
        try:
            # DESCIFRADO CIVE
            voto_descifrado = descifrar_CIVE_UCSM(voto['voto_cifrado'], voto['codigo'])
            resultados_lista.append({
                'voto_id': voto['voto_id'],
                'estudiante_id': voto['estudiante_id'],
                'estudiante_nombre': voto['estudiante_nombre'],
                'carrera': voto['carrera'],
                'area': voto['area'],
                'candidato_nombre': voto['candidato_nombre'],
                'partido_nombre': voto['partido_nombre'],
                'voto_cifrado': voto['voto_cifrado'],
                'voto_descifrado': voto_descifrado,
                'fecha': voto['fecha']
            })
            
        except Exception:
            resultados_lista.append({
                'voto_id': voto['voto_id'],
                'estudiante_id': voto['estudiante_id'],
                'error': 'Error al descifrar'
            })

    # Agrupar por área
    area_nombres = {
        'asamblea': 'Asamblea Universitaria',
        'consejo_uni': 'Consejo Universitario',
        'consejo_fac': 'Consejo de Facultad'
    }

    por_area = {}
    for area_key, area_nombre in area_nombres.items():
        votos_area = [v for v in resultados_lista if v.get('area') == area_key and 'error' not in v]
        conteo = {}
        for v in votos_area:
            conteo[v['partido_nombre']] = conteo.get(v['partido_nombre'], 0) + 1
        por_area[area_nombre] = {'total': len(votos_area), 'conteo': conteo}

    return jsonify({
        'total_votos': len(votos),
        'por_area': por_area,
        'votos_detallados': resultados_lista
    })


# RUTA API: ESTADÍSTICAS

@app.route('/estadisticas')
def estadisticas():
    conn = get_db()
    stats = {
        'total_estudiantes': conn.execute('SELECT COUNT(*) FROM estudiantes').fetchone()[0],
        'total_partidos': conn.execute('SELECT COUNT(*) FROM partidos').fetchone()[0],
        'estudiantes_que_votaron': conn.execute('SELECT COUNT(DISTINCT estudiante_id) FROM votos').fetchone()[0],
        'total_votos': conn.execute('SELECT COUNT(*) FROM votos').fetchone()[0],
    }
    conn.close()
    stats['participacion'] = round((stats['estudiantes_que_votaron'] / stats['total_estudiantes']) * 100) if stats['total_estudiantes'] > 0 else 0
    return jsonify(stats)


# ARRANQUE DEL SERVIDOR

if __name__ == '__main__':
    # Borrar base de datos anterior para esquema limpio
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
            print('[CIVE-UCSM] Base de datos anterior eliminada.')
        except PermissionError:
            print('[CIVE-UCSM] No se pudo eliminar la BD (en uso por Windows), reutilizando existente.')

    inicializar_base_de_datos()

    print('\n' + '=' * 50)
    print('  U-VOTO — Servidor Flask con CIVE-UCSM')
    print(f'  Constante de tiempo dinámica: {obtener_constante_tiempo()} (Año {datetime.now().year})')
    print('  Servidor corriendo en http://localhost:5000')
    print('=' * 50 + '\n')

    app.run(host='0.0.0.0', port=5000, debug=True)
