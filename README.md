# U-VOTOUCSM: Sistema de Votación UCSM con Cifrado CIVE

**U-VOTOUCSM** es un sistema de votación electrónica desarrollado en **Python** con **Flask**.
El sistema aplica un algoritmo propio llamado **CIVE**, que significa **Cifrado Integrado para Votación Electrónica**.

CIVE permite cifrar los votos antes de almacenarlos en la base de datos, evitando que se guarden directamente en texto plano.

---

## 1. Requisitos previos

Para ejecutar el sistema, se necesita tener instalado:

* Python 3.8 o superior
* Flask
* DB Browser for SQLite

---

## 2. Instalación de Flask

Abra la consola o terminal y ejecute:

```bash
pip install flask
```

---

## 3. Ejecución del sistema

### Paso 1: Ingresar a la carpeta del proyecto

```bash
cd Sistema-Votacion-CIVE
```

### Paso 2: Ejecutar el servidor

```bash
python app.py
```

Al ejecutar este comando, el sistema iniciará el servidor local y generará automáticamente la base de datos:

```text
database.db
```

## 4. Acceso a la plataforma

Con el servidor encendido, abrir el navegador e ingresar a:

```text
http://localhost:5000
```

---

## 5. Credenciales de prueba

### Estudiante

Para ingresar como estudiante, revisar la tabla `estudiantes` dentro de la base de datos `database.db`.

Ahí se encuentran los correos y contraseñas disponibles para realizar pruebas.

### Administrador

```text
Usuario: ucsm
Contraseña: ucsm
```

---

## 6. Visualización de la base de datos

Para revisar la base de datos, descargar **DB Browser for SQLite** desde:

```text
https://sqlitebrowser.org/dl/
```

Tablas principales:

* `estudiantes`: contiene los usuarios
* `votos`: contiene los votos procesados mediante el algoritmo CIVE.

---

## 7. Nota técnica sobre CIVE

El sistema no almacena los votos en texto plano.

El algoritmo **CIVE** aplica procesos de transformación sobre el voto, usando:

* S-Box afín dinámica.
* Operación lógica XOR.
* Código del estudiante.
* Desplazamiento de entropía matemática.

Gracias a este procedimiento, el voto se transforma en una cadena cifrada antes de guardarse en la base de datos.

El funcionamiento puede verificarse revisando el archivo:

```text
app.py
```

Y comparando los datos almacenados en la tabla:

```text
votos
```

---

## 8. Flujo general del sistema

1. El estudiante inicia sesión.
2. El sistema valida sus credenciales.
3. El estudiante selecciona un candidato.
4. El voto es cifrado mediante CIVE.
5. El voto cifrado se almacena en la base de datos.
6. El administrador ingresa al panel de resultados.
7. El sistema muestra los resultados de la votación.

---

Sistema de votación electrónica con aplicación del algoritmo de cifrado **CIVE**.

