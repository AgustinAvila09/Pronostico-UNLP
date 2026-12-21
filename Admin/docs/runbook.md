# Runbook Operativo · Sistema Meteorológico FCAG (UNLP)

Guía rápida de operación, acceso a servicios y manejo de migraciones de base de datos para el equipo de desarrollo.

---

## 1. Levantar y detener el entorno (Docker)

Asegurate de tener **Docker Desktop** abierto y corriendo en tu computadora. Ubicado en la carpeta `admin/`:

* **Levantar todos los servicios viendo los logs en vivo:**
  ```bash
  docker compose up
  ```
  *(Para detenerlo, apretá `Ctrl + C` en la terminal). A veces hay que apretar dos veces*

* **Levantar en segundo plano (sin bloquear la terminal):**
  ```bash
  docker compose up -d
  ```

* **Reconstruir la imagen (solo cuando se agrega una librería nueva en `pyproject.toml`):**
  ```bash
  docker compose up -d --build web
  ```

* **Apagar y remover los contenedores (mantiene los datos de PostgreSQL):**
  ```bash
  docker compose down
  ```

---

## 2. Accesos y credenciales locales

Una vez levantados los contenedores, los 4 servicios quedan disponibles en:

| Servicio      | URL / Puerto                       | Credenciales / Datos de conexión |
| :---          | :---                               | :--- |   
| **API Flask** | `http://localhost:5001/api/health` | Endpoint de verificación de estado y conexión a BD |
| **pgAdmin 4** | `http://localhost:5050`            | **Email:** `admin@fcag.unlp.edu.ar` / **Clave:** `admin` |
| **MailHog (Web)** | `http://localhost:8025`        | Bandeja de entrada local para ver los correos enviados por la API |
| **PostgreSQL 16** | Puerto externo `5433` (interno `5432`) | **User:** `postgres` / **Pass:** `postgres_password` / **DB:** `pronostico` |

### Conectar PostgreSQL dentro de pgAdmin (primera vez)
1. Ingresar a `http://localhost:5050`.
2. Hacer clic derecho en **Servers → Register → Server...**
3. En la pestaña **General**, poner un nombre (ej. `Pronostico Docker`).
4. En la pestaña **Connection**, completar:
   * **Host name/address:** `db`
   * **Port:** `5432`
   * **Maintenance database:** `pronostico`
   * **Username:** `postgres`
   * **Password:** `postgres_password` (tildar *Save password*).
5. Hacer clic en **Save**.

---

## 3. Migraciones de Base de Datos (Flask-Migrate / Alembic)

Cada vez que se crea o modifica un modelo en `src/core/`, se debe generar y aplicar una migración para versionar el cambio en Git:

1. **Importar el nuevo modelo** en `src/core/models/__init__.py` (o donde corresponda) para que Alembic lo detecte.
2. **Generar el archivo de migración:**
   ```bash
   docker compose exec web flask --app src.web:create_app db migrate -m "descripcion del cambio"
   ```
   *(Revisar siempre el archivo generado dentro de `migrations/versions/` antes de aplicarlo).*
3. **Aplicar la migración en PostgreSQL:**
   ```bash
   docker compose exec web flask --app src.web:create_app db upgrade
   ```
4. **Cuando bajás cambios de otro compañero (`git pull`) que incluyen migraciones nuevas:**
   Ejecutar únicamente:
   ```bash
   docker compose exec web flask --app src.web:create_app db upgrade
   ```

---

## 4. Comandos útiles de diagnóstico

* **Ver logs solo del backend en tiempo real:**
  ```bash
  docker compose logs -f web
  ```
* **Abrir una consola interactiva dentro del contenedor de Flask:**
  ```bash
  docker compose exec web bash
  ```




---

## 5. Backup y restauración de PostgreSQL

Los respaldos se guardan localmente en la carpeta `backups/` (ignorada por Git).

* **Generar un backup (dump SQL):**
  ```powershell
  docker compose exec -T db pg_dump -U postgres -d pronostico > backups/pronostico_backup.sql
  ```

* **Restaurar un backup sobre la base `pronostico`:**
  ```powershell
  Get-Content backups/pronostico_backup.sql | docker compose exec -T db psql -U postgres -d pronostico
  ```
  *(Si querés restaurar desde cero sin conflictos con tablas existentes, primero podés recrear la base o usar `--clean --if-exists` al generar el dump).*

## 6. Instalación en la máquina del cliente: administrador y correo

1. En `Admin/.env` definir una clave real para el administrador (mínimo 8 caracteres) y crearlo:
   ```bash
   ADMIN_EMAIL=...
   ADMIN_PASSWORD=...
   docker compose exec web flask --app src.web:create_app seed-admin
   ```
   No usar `flask seed` en producción: crea usuarios con claves conocidas.
2. Correo (altas de pronosticadores y recupero de contraseña): en desarrollo va a MailHog (`http://localhost:8025`). En producción, configurar el SMTP de la Facultad en el entorno del servicio `web`: `MAIL_SERVER`, `MAIL_PORT`, `MAIL_FROM` y, si el servidor lo pide, `MAIL_USE_TLS=true`, `MAIL_USERNAME` y `MAIL_PASSWORD`.
3. Generar una `SECRET_KEY` propia (firma las cookies de sesión). `FLASK_ENV=production` marca la cookie como `Secure`: usarlo sólo si el sistema se sirve por HTTPS; si se accede por `http://`, el login no funcionaría.
