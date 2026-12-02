# Sistema Meteorológico - FCAG (UNLP) | Backend

API REST desarrollada en Python con Flask y PostgreSQL para la gestión integral de pronósticos meteorológicos, generación de placas gráficas y publicación de noticias de la Facultad de Ciencias Astronómicas y Geofísicas (UNLP).

---

## 🛠️ Stack Tecnológico

* **Lenguaje:** Python 3.11
* **Framework Web:** Flask (API REST)
* **Base de Datos:** PostgreSQL
* **ORM:** Flask-SQLAlchemy (`psycopg` v3)
* **Gestor de Dependencias y Entornos:** Poetry

---

## 📁 Estructura del Proyecto

```text
├── main.py                 # Punto de entrada de la aplicación
├── pyproject.toml          # Configuración de Poetry y dependencias
├── poetry.lock             # Versiones exactas de las dependencias
├── README.md               # Documentación e instrucciones de instalación
├── .env                    # Variables de entorno locales (ignorado en Git)
├── .env.example            # Plantilla de variables de entorno
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── core/               # Modelos de BD, lógica de negocio y servicios
│   │   ├── __init__.py
│   │   └── database.py     # Instancia global de SQLAlchemy
│   └── web/                # Capa HTTP / API REST (Blueprints, esquemas, config)
│       ├── __init__.py     # Application Factory (create_app)
│       └── config.py       # Configuración por entornos
└── tests/
    └── __init__.py
```

---

## 🚀 Guía de Instalación y Puesta en Marcha

### 1. Requisitos previos
Asegurate de tener instalados y funcionando en tu máquina:
* **Git**
* **Python 3.11**
* **Poetry** (`pip install poetry` o instalador oficial)
* **PostgreSQL**

### 2. Clonar el repositorio
```bash
git clone <https://github.com/AgustinAvila09/Pronostico-UNLP>
cd <pronostico>
```
*(La rama por defecto del repositorio es `development`. Verificalo ejecutando `git branch`).*

### 3. Instalar dependencias con Poetry
Poetry creará automáticamente el entorno virtual e instalará todas las dependencias exactas del proyecto:
```bash
poetry install
```

### 4. Crear la base de datos en PostgreSQL
Abrí la consola de PostgreSQL (`psql -U postgres`) o pgAdmin 4 y creá la base de datos vacía:
```sql
CREATE DATABASE pronostico;
```
*(Para salir de `psql`, ejecutá `\q`).*

### 5. Configurar las variables de entorno
Creá un archivo `.env` en la raíz del proyecto tomando como base `.env.example` y completalo con tus credenciales locales de PostgreSQL:

```env
FLASK_ENV=development
SECRET_KEY=clave-local-desarrollo-unlp-2026
DATABASE_URL=postgresql://postgres:TU_CONTRASEÑA_LOCAL@localhost:5432/pronostico
PORT=5001
```
*(Nota: Si tenés ocupado el puerto `5001`, podés cambiarlo en la variable `PORT`).*
Cambiamos el puerto al 5001, porque el que viene por defecto 5000, lo tenemos ocupado con PS

### 6. Levantar el servidor y verificar la conexión
Ejecutá el servidor de desarrollo:
```bash
poetry run python main.py
```
Abrí en tu navegador o cliente HTTP:
```text
http://localhost:5001/api/health
```
Si todo está bien configurado, deberías recibir:
```json
{
  "base_de_datos": "conectada",
  "mensaje": "API Pronóstico FCAG funcionando",
  "status": "ok"
}
```

---

## 🌿 Flujo de Trabajo con Git (Gitflow)

* **`main`:** Rama reservada únicamente para entregas estables / producción. **No hacer commits ni merges directos.**
* **`development`:** Rama principal de integración del equipo.

### Regla para desarrollar una nueva funcionalidad:
1. Asegurate de estar en `development` y traer los últimos cambios del equipo:
   ```bash
   git checkout development
   git pull origin development
   ```
2. Creá una rama nueva con un nombre descriptivo para tu tarea:
   ```bash
   git checkout -b feature/nombre-de-la-funcionalidad
   ```
3. Trabajá y hacé tus commits en esa rama.
4. Cuando la funcionalidad esté terminada y probada, subí tu rama y abrí un **Pull Request hacia `development`** (o integrala a `development` según acuerde el equipo).