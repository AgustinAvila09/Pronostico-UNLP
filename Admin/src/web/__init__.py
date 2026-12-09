import os
from flask import Flask, jsonify
from sqlalchemy import text

from src.core import models as _models
from src.core.database import db, migrate
from src.web.api.forecasts import forecasts_bp
from src.web.config import config


def create_app(env=None, test_config=None):
    """Application Factory: crea y configura la instancia de Flask."""
    app = Flask(__name__)

    # 1. Cargar configuración según el entorno (development por defecto)
    if env is None:
        env = os.getenv("FLASK_ENV", "default")
    app.config.from_object(config[env])
    if test_config is not None:
        app.config.update(test_config)

    # 2. Vincular la base de datos SQLAlchemy y Flask-Migrate con esta app
    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(forecasts_bp, url_prefix="/api/v1")

    # 3. Ruta de prueba (Health Check) para verificar API y conexión a PostgreSQL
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
