import os

import click

from src.core.database import db
from src.core.models import User
from src.core.passwords import validate_password
from src.core.seeds import run_all_seeds


def register_commands(app):
    """Registra los comandos CLI propios de la app (flask <comando>)."""

    @app.cli.command("seed-admin")
    def seed_admin():
        """Crea el administrador inicial a partir de variables de entorno.

        Lee ADMIN_EMAIL, ADMIN_PASSWORD, ADMIN_NOMBRE y ADMIN_APELLIDO.
        Es idempotente: si el email ya existe, no hace nada.
        """
        email = (os.getenv("ADMIN_EMAIL") or "").strip().lower()
        password = os.getenv("ADMIN_PASSWORD") or ""
        first_name = (os.getenv("ADMIN_NOMBRE") or "Administrador").strip()
        last_name = (os.getenv("ADMIN_APELLIDO") or "FCAG").strip()

        if not email or not password:
            raise click.ClickException(
                "Faltan ADMIN_EMAIL y/o ADMIN_PASSWORD en el entorno (.env)."
            )
        error = validate_password(password)
        if error:
            raise click.ClickException(f"ADMIN_PASSWORD: {error}")

        if User.query.filter_by(email=email).first():
            click.echo(f"El usuario {email} ya existe. No se hizo nada.")
            return

        admin = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            role=User.ROLE_ADMIN,
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        click.echo(f"Administrador creado: {email} (id {admin.id})")

    @app.cli.command("seed")
    def seed():
        """Carga los datos iniciales de prueba (usuarios, ciudades, etc.)."""
        messages = run_all_seeds()
        for msg in messages:
            click.echo(msg)