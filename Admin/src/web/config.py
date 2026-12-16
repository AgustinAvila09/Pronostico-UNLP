import os
from dotenv import load_dotenv
from datetime import timedelta

# Carga las variables definidas en el archivo .env al entorno del sistema
load_dotenv()


class Config:
    """Configuración base de la aplicación."""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    NEWS_MEDIA_ROOT = os.getenv("NEWS_MEDIA_ROOT")
    DEMO_WITHOUT_LOGIN = False
    SESSION_COOKIE_NAME = "pronostico_session"
    SESSION_COOKIE_HTTPONLY = True  # (JS no puede leer la cookie)
    SESSION_COOKIE_SAMESITE = "Lax" # (no se manda en POST desde otros sitios)
    SESSION_COOKIE_SECURE = False # (en desarrollo no hay HTTPS)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)


class DevelopmentConfig(Config):
    """Configuración para entorno de desarrollo local."""
    DEBUG = True
    # TEMPORAL: entra al panel sin login mientras no exista la pantalla.
    # Sólo se lee en desarrollo; en producción queda siempre apagado.
    DEMO_WITHOUT_LOGIN = os.getenv("DEMO_WITHOUT_LOGIN") == "1"


class ProductionConfig(Config):
    """Configuración para entorno de producción."""
    DEBUG = False
    SESSION_COOKIE_SECURE = True

# Diccionario para seleccionar la configuración según el entorno
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
