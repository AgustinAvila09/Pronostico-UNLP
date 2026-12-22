import os
import sqlite3
from datetime import datetime, timezone

from sqlalchemy import event
from sqlalchemy.engine import Engine

# Las pruebas exigen login aunque el .env local tenga activado el modo demo.
os.environ["DEMO_WITHOUT_LOGIN"] = "0"


@event.listens_for(Engine, "connect")
def register_sqlite_now(connection, _record):
    # La migración de contacto usa now() de PostgreSQL al insertar los datos iniciales.
    if isinstance(connection, sqlite3.Connection):
        connection.create_function("now", 0, lambda: datetime.now(timezone.utc).isoformat())
