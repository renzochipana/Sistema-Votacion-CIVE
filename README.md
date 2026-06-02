# 🗳️ U-VOTO: Sistema de Votación UCSM (Cifrado CIVE)

**Estimado profesor / evaluador:**
Este archivo contiene las instrucciones exactas paso a paso para que pueda descargar, instalar y ejecutar este sistema de votación en su propia computadora sin ningún inconveniente.

## 💻 1. Requisitos Previos (Lo que debe tener instalado)
El código de este sistema está desarrollado en **Python**, por lo que es obligatorio tener instalado lo siguiente en su máquina:

1. **Python (Versión 3.8 o superior):** Puede descargarlo desde la [página oficial de Python](https://www.python.org/downloads/). Al instalarlo, asegúrese de marcar la casilla *"Add Python to PATH"*.
2. **Git:** Para poder clonar el proyecto fácilmente.

## ⚙️ 2. Instalación de la Dependencia (Flask)
Este proyecto ha sido diseñado para ser extremadamente ligero y no depende de frameworks pesados. La única librería externa que debe instalar es **Flask** (el framework web de Python).

Abra su consola (Terminal o Símbolo del sistema) y ejecute este comando:
```bash
pip install flask
```

## 🚀 3. Instrucciones de Ejecución
Una vez instalado Python y Flask, siga estos pasos exactos en su consola para encender el servidor:

**Paso A:** Clone (descargue) el repositorio a su computadora:
```bash
git clone https://github.com/renzochipana/Sistema-Votacion-CIVE.git
```

**Paso B:** Ingrese a la carpeta del proyecto recién descargado:
```bash
cd Sistema-Votacion-CIVE
```

**Paso C:** Ejecute el servidor de Python. 
*(Nota: Al ejecutar este comando, el sistema creará automáticamente la base de datos `database.db` y registrará a los candidatos y estudiantes de prueba. No necesita configurar ninguna base de datos manual).*
```bash
python app.py
```

## 🌐 4. Acceso a la Plataforma
Si el paso anterior fue exitoso, su consola dirá que el servidor está corriendo. Abra su navegador web (Google Chrome, Edge, etc.) e ingrese al siguiente enlace:

👉 **http://localhost:5000**

### 🔑 Credenciales para probar el sistema:
* **Para votar (Estudiante):**
  * Correo: `renzo.chavez@estudiante.ucsm.edu.pe`
  * Contraseña: `renzo2025`
* **Para ver resultados (Administrador):**
  * Usuario: `ucsm`
  * Contraseña: `ucsm`

---

## 🔒 Nota Técnica sobre la Seguridad (Algoritmo CIVE)
Si revisa el código fuente en `app.py`, notará que el sistema no guarda los votos en texto plano. Implementa un algoritmo criptográfico propio llamado **CIVE-UCSM** que protege los votos mediante una S-Box afín dinámica, enmascaramiento lógico XOR con el código del estudiante y desplazamiento de entropía matemática. Esto garantiza total confidencialidad.
