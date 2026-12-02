# Sistema Meteorológico - FCAG (UNLP) | Backend

API REST desarrollada en Python con Flask y PostgreSQL para la gestión integral de pronósticos meteorológicos, generación de placas gráficas y publicación de noticias de la Facultad de Ciencias Astronómicas y Geofísicas (UNLP).

---

## 🛠️ Stack Tecnológico

* **Lenguaje:** Python 3.11
* **Framework Web:** Flask (API REST)
* **Base de Datos:** PostgreSQL 16
* **ORM:** Flask-SQLAlchemy (`psycopg` v3)
* **Contenedores y Orquestación:** Docker & Docker Compose
* **Gestor de Dependencias:** Poetry

---

## 📁 Estructura del Proyecto

```text
├── main.py                 # Punto de entrada de la aplicación
├── pyproject.toml          # Configuración de Poetry y dependencias
├── poetry.lock             # Versiones exactas de las dependencias
├── Dockerfile              # Imagen de la aplicación Flask
├── docker-compose.yml      # Orquestación de contenedores (web + db)
├── .dockerignore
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

## 🚀 Guía de Instalación y Puesta en Marcha (con Docker)

### 1. Requisitos previos
* **Git**
* **Docker Desktop** (Windows/Mac) o **Docker Engine** (Linux) corriendo en tu máquina.

### 2. Clonar el repositorio
```bash
git clone https://github.com/AgustinAvila09/Pronostico-UNLP
cd pronostico
```
*(La rama por defecto del repositorio es `development`. Verificalo ejecutando `git branch`).*

### 3. Levantar los contenedores
Ejecutá en la raíz del proyecto:
```bash
docker compose up --build
```
Docker se encargará automáticamente de descargar Python 3.11, instalar las dependencias de Poetry, levantar PostgreSQL 16 con la base `pronostico` creada y arrancar la API en el puerto `5001`.

### 4. Verificar que funciona
Abrí en tu navegador o cliente HTTP:
```text
http://localhost:5001/api/health
```
Deberías recibir:
```json
{
  "base_de_datos": "conectada",
  "mensaje": "API Pronóstico FCAG funcionando",
  "status": "ok"
}
```

### Comandos útiles de Docker
* **Detener los contenedores:** `Ctrl + C` en la terminal y luego `docker compose down`
* **Levantar en segundo plano (sin bloquear la terminal):** `docker compose up -d`
* **Ver logs en tiempo real:** `docker compose logs -f web`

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
4. Cuando la funcionalidad esté terminada y probada, subí tu rama y abrí un **Merge Request hacia `development`** (o integrala a `development` según acuerde el equipo).