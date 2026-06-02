# U-VOTOUCSM: Sistema de Votación UCSM (Cifrado CIVE)

## 1. Requisitos Previos
El código de este sistema está desarrollado en **Python**, por lo que es obligatorio tener instalado lo siguiente en su máquina:

1. **Python (Versión 3.8 o superior):**

##  2.Instalación de la Dependencia (Flask)

Abra su consola y ejecute este comando:
pip install flask

## 3. Instrucciones de Ejecución
Una vez instalado Python y Flask, siga estos pasos exactos en su consola para encender el servidor:

**Paso B:** Ingrese a la carpeta del proyecto recién descargado:
cd Sistema-Votacion-CIVE

**Paso C:** Ejecute el servidor de Python. 
*(Nota: Al ejecutar este comando, el sistema creará automáticamente la base de datos `database.db` y registrará a los candidatos y estudiantes. No necesita configurar ninguna base de datos manual).*
```bash
python app.py
```

## 4. Acceso a la Plataforma

**http://localhost:5000**

### Credenciales para probar el sistema:
* **Para votar (Estudiante):**
  debe verificar en la base de datos las credenciales el correo y la contraseña 
* **Para ver resultados (Administrador):**
  * Usuario: `ucsm`
  * Contraseña: `ucsm`

---

## 🔒 Nota Técnica sobre la Seguridad (Algoritmo CIVE)
Si revisa el código fuente en `app.py`, notará que el sistema no guarda los votos en texto plano. Implementa un algoritmo criptográfico propio llamado **CIVE-UCSM** que protege los votos mediante una S-Box afín dinámica, enmascaramiento lógico XOR con el código del estudiante y desplazamiento de entropía matemática. Esto garantiza total confidencialidad.
