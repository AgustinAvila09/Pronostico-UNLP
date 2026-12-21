import os
from flask import Flask, jsonify
from sqlalchemy import text
from src.core import models  # noqa: F401  (registra los modelos para Alembic)
from src.web.config import config
from src.core.database import db, migrate
from src.web.api.auth import auth_bp
from src.web.api.cities import cities_bp
from src.web.api.cities_admin import cities_admin_bp
from src.web.api.forecasts import forecasts_bp
from src.web.api.export import export_bp
from src.web.api.settings import settings_bp
from src.web.api.users import users_bp
from src.web.commands import register_commands
from src.web.news import news_api, news_media, seed_news
from src.web.errors import register_error_handlers



def create_app(env=None):
    """Application Factory: crea y configura la instancia de Flask."""
    app = Flask(__name__)

    # 1. Cargar configuración según el entorno (development por defecto)
    if env is None:
        env = os.getenv("FLASK_ENV", "default")
    app.config.from_object(config[env])

    # 2. Vincular la base de datos SQLAlchemy y Flask-Migrate con esta app
    db.init_app(app)
    migrate.init_app(app, db)

    # 3. Errores con formato uniforme y blueprints de la API
    register_error_handlers(app)
    app.register_blueprint(auth_bp, url_prefix="/api/v1")
    app.register_blueprint(cities_bp, url_prefix="/api/v1")
    app.register_blueprint(cities_admin_bp, url_prefix="/api/v1")
    app.register_blueprint(forecasts_bp, url_prefix="/api/v1")
    app.register_blueprint(users_bp, url_prefix="/api/v1")
    app.register_blueprint(settings_bp, url_prefix="/api/v1")
    app.register_blueprint(news_api)
    app.register_blueprint(news_media)
    app.register_blueprint(export_bp)

    # 4. Comandos CLI propios (flask seed-admin, flask seed-news)
    register_commands(app)
    app.cli.add_command(seed_news)

    # 5. Ruta de prueba (Health Check) para verificar API y conexión a PostgreSQL
    @app.route("/api/health", methods=["GET"])
    def health_check():
        try:
            db.session.execute(text("SELECT 1"))
            db_status = "conectada"
        except Exception as e:
            db_status = f"error: {str(e)}"

        return jsonify({
            "status": "ok",
            "mensaje": "API Pronóstico FCAG funcionando",
            "base_de_datos": db_status
        }), 200

    return app
