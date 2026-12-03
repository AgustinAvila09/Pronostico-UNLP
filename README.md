# Sistema Meteorológico · FCAG (UNLP)

Plataforma web para la gestión integral de pronósticos meteorológicos del Grupo de Pronóstico de la Facultad de Ciencias Astronómicas y Geofísicas (UNLP): carga de pronósticos, generación y publicación automática de placas, administración de usuarios y ciudades, y una sección de noticias.

Reemplaza el circuito artesanal en Google Sheets por una API y una base de datos relacionales.

---

## 📚 Documentación

La documentación del equipo es la **fuente de verdad** del proyecto. Antes de implementar algo, consultala:

| Documento | Contenido |
|---|---|
| [Docs/ESPECIFICACIONES.md](Docs/ESPECIFICACIONES.md) | SRS: qué hace cada RF, campos, validaciones y reglas de negocio; RNF |
| [Docs/PLAN-EQUIPO.html](Docs/PLAN-EQUIPO.html) | Plan de 3 semanas: alcance, stack, contrato de API, carriles, hitos, reglas y checklist |
| [Docs/MOCKUPS.html](Docs/MOCKUPS.html) | 15 pantallas navegables del portal público, el panel y la administración |

Están indexados por la skill [.github/skills/team-docs](.github/skills/team-docs/SKILL.md), que incluye un buscador para no leer los HTML completos:

```bash
python .github/skills/team-docs/scripts/docs_index.py search "publicacion automatica"
python .github/skills/team-docs/scripts/docs_index.py show Docs/ESPECIFICACIONES.md#rf-2-1-cargar-pronostico
```

---

## 📁 Estructura del repositorio

```text
.
├── README.md                    # este archivo
├── .github/
│   └── skills/team-docs/        # skill para consultar Docs/
├── Docs/                        # especificaciones y mockups
│   ├── ESPECIFICACIONES.md
│   ├── MOCKUPS.html
│   └── PLAN-EQUIPO.html
├── Admin/                       # backend Flask
│   ├── main.py                  # punto de entrada
│   ├── pyproject.toml           # Poetry · Python 3.11
│   ├── poetry.lock
│   ├── Dockerfile
│   ├── docker-compose.yml       # servicios: db · web
│   ├── .env.example
│   ├── src/
│   │   ├── core/
│   │   │   └── database.py      # instancia global de SQLAlchemy
│   │   └── web/
│   │       ├── __init__.py      # create_app() + GET /api/health
│   │       └── config.py        # configuración por entorno
│   └── tests/
└── Portal/                      # frontend Vue 3 + Vite + Pinia + Vue Router
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── views/               # panel/ (privado) y public/ (portal)
        ├── components/          # placa/, news/, ui/
        ├── stores/              # Pinia
        └── router/
```

> `Docs/` (mayúscula) son las especificaciones que ya existen. Los documentos vivos del proyecto (`docs/api.md`, `docs/decisiones.md`, `docs/runbook.md`) todavía hay que crearlos.

---

## 🛠️ Stack

* **Lenguaje:** Python 3.11
* **Framework web:** Flask 3 · API REST
* **Base de datos:** PostgreSQL 16 (`postgres:16-alpine`)
* **ORM:** Flask-SQLAlchemy con `psycopg` v3
* **Contenedores:** Docker · Docker Compose
* **Dependencias:** Poetry

**Pendiente de incorporar:** Flask-Migrate (Alembic) para migraciones versionadas y Marshmallow para serialización.

El frontend Vue 3 está en `Portal/`. Para ejecutarlo en desarrollo, desde esa carpeta:

```bash
npm ci
npm run dev
```

Vite lo sirve en `http://localhost:5173`.

---

## 🚀 Puesta en marcha

### 1. Requisitos

* Git
* Docker Desktop (Windows/macOS) o Docker Engine (Linux) en ejecución

### 2. Clonar

```bash
git clone git@github.com:AgustinAvila09/Pronostico-UNLP.git
cd Pronostico-UNLP
```

### 3. Variables de entorno

```bash
cd Admin
cp .env.example .env
```

| Variable | Descripción |
|---|---|
| `FLASK_ENV` | `development` o `production` |
| `SECRET_KEY` | Clave secreta de Flask |
| `DATABASE_URL` | Cadena de conexión a PostgreSQL |
| `PORT` | Puerto de la API (por defecto `5001`) |

> El `docker-compose.yml` ya define `DATABASE_URL` apuntando al servicio `db`, así que para levantar con Docker no hace falta editar el `.env`.

### 4. Levantar los contenedores

Desde `Admin/`:

```bash
docker compose up --build
```

Docker descarga Python 3.11, instala las dependencias con Poetry, levanta PostgreSQL 16 con la base `pronostico` y arranca la API.

### 5. Verificar

```text
http://localhost:5001/api/health
```

```json
{
  "status": "ok",
  "mensaje": "API Pronóstico FCAG funcionando",
  "base_de_datos": "conectada"
}
```

| Servicio | URL / puerto |
|---|---|
| API | `localhost:5001` |
| PostgreSQL | `localhost:5433` (dentro del contenedor, `5432`) |
| Health check | `GET /api/health` |
| Portal (Vue + Vite) | `localhost:5173` |

### Comandos útiles

```bash
docker compose up -d          # levantar en segundo plano
docker compose logs -f web    # ver logs en tiempo real
docker compose down           # detener todo
docker compose down -v        # detener y borrar el volumen de datos
```

---

## 🌿 Flujo de trabajo con Git

* **`main`:** sólo entregas estables. No se commitea ni se mergea directo.
* **`development`:** rama de integración del equipo (rama por defecto).

Para una funcionalidad nueva:

```bash
git checkout development
git pull origin development
git checkout -b feat/<area>-<tema>
```

Se trabaja en esa rama y se abre un PR hacia `development` con al menos **una aprobación** de otro integrante.

### Antes de abrir un PR

- Funciona con `docker compose up` desde cero.
- Respeta el contrato de API de [Docs/PLAN-EQUIPO.html](Docs/PLAN-EQUIPO.html) (§4).
- Tiene estados de carga, vacío y error (cuando aplica a UI).
- El RF asociado se puede tildar en la trazabilidad del plan (§8).
- Si la decisión afecta a otro carril, quedó anotada en `docs/decisiones.md`.

---

## 👥 Equipo y carriles

| Persona | Carril |
|---|---|
| Agustin | Infra & Datos — compose, Postgres, Alembic, CI, seeds, deploy |
| Gian | Auth & Administración — usuarios, roles, sesión, ciudades, contacto |
| Elian | Pronósticos · backend — modelo, validaciones RF 2.1, publicación, endpoints públicos |
| Jero | Panel privado · frontend — login, layout, formulario de carga, pantallas admin |
| Matita | Portal público + Noticias — CRUD, destacadas, carrusel, home responsive |

Detalle completo en [Docs/PLAN-EQUIPO.html §5](Docs/PLAN-EQUIPO.html#carriles).