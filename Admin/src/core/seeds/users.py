from src.core.database import db
from src.core.models import User


DEFAULT_USERS = [
    {
        "first_name": "Admin",
        "last_name": "FCAG",
        "email": "admin@fcag.unlp.edu.ar",
        "password": "Admin1234!",
        "role": User.ROLE_ADMIN,
    },
    {
        "first_name": "Pronosticador",
        "last_name": "FCAG",
        "email": "pronosticador@fcag.unlp.edu.ar",
        "password": "Prono1234!",
        "role": User.ROLE_FORECASTER,
    },
]


def seed_users() -> list[str]:
    """Crea usuarios iniciales de desarrollo si no existen (idempotente).

    Retorna una lista de mensajes describiendo lo que se creó u omitió.
    """
    messages = []

    for data in DEFAULT_USERS:
        existing = User.query.filter_by(email=data["email"]).first()
        if existing:
            messages.append(f"Usuario ya existente (omitido): {data['email']}")
            continue

        user = User(
            first_name=data["first_name"],
            last_name=data["last_name"],
            email=data["email"],
            role=data["role"],
            must_change_password=False,
        )
        user.set_password(data["password"])
        db.session.add(user)
        messages.append(f"Usuario creado ({data['role']}): {data['email']}")

    db.session.commit()
    return messages