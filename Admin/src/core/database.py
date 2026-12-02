from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# Instancias globales (se vinculan a la app de Flask en create_app)
db = SQLAlchemy()
migrate = Migrate()