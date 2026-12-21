"""Gestión de pronosticadores (RF 3.1, 3.2 y 3.3). Sólo administradores."""
import re
from datetime import datetime, timedelta, timezone

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import func

from src.core.database import db
from src.core.mail import send_mail
from src.core.models import User
from src.core.passwords import generate_temp_password
from src.web.auth import permiso_requerido
from src.web.errors import error_response

users_bp = Blueprint("users", __name__)

# Hora de Buenos Aires (UTC-3, sin horario de verano), como pide el contrato.
BUENOS_AIRES = timezone(timedelta(hours=-3))

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _user_dict(user):
    data = user.to_dict()
    created = user.created_at
    if created is not None and created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    data["created_at"] = created.astimezone(BUENOS_AIRES).isoformat() if created else None
    return data


def _forecasters():
    return User.query.filter(
        User.role == User.ROLE_FORECASTER, User.deleted_at.is_(None)
    )


@users_bp.get("/users")
@permiso_requerido("users_index")
def list_users():
    """RF 3.1: pronosticadores activos, paginados."""
    try:
        page = max(int(request.args.get("page", 1)), 1)
        per_page = min(max(int(request.args.get("per_page", 15)), 1), 100)
    except ValueError:
        return error_response("validation_error", "Parámetros de paginación inválidos.", 422)

    query = _forecasters().order_by(User.last_name, User.first_name, User.id)
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return jsonify(
        items=[_user_dict(u) for u in items], total=total, page=page, per_page=per_page
    )


@users_bp.post("/users")
@permiso_requerido("users_create")
def create_user():
    """RF 3.2: alta de pronosticador con contraseña temporal enviada por mail."""
    payload = request.get_json(silent=True) or {}
    first_name = str(payload.get("first_name") or "").strip()
    last_name = str(payload.get("last_name") or "").strip()
    email = str(payload.get("email") or "").strip().lower()

    fields = {}
    for key, value, label in (("first_name", first_name, "El nombre"), ("last_name", last_name, "El apellido")):
        if not value:
            fields[key] = f"{label} es obligatorio."
        elif len(value) > 50:
            fields[key] = f"{label} admite hasta 50 caracteres."
    if not email:
        fields["email"] = "El correo electrónico es obligatorio."
    elif len(email) > 255 or not EMAIL_RE.match(email):
        fields["email"] = "El correo electrónico no es válido."
    elif db.session.query(User.id).filter(func.lower(User.email) == email).first():
        # Único incluso entre usuarios dados de baja.
        fields["email"] = "Ya existe un usuario con ese correo electrónico."
    if fields:
        return error_response("validation_error", "Revisá los datos ingresados.", 422, fields)

    temp_password = generate_temp_password()
    user = User(
        first_name=first_name,
        last_name=last_name,
        email=email,
        role=User.ROLE_FORECASTER,
        must_change_password=True,
    )
    user.set_password(temp_password)
    db.session.add(user)
    db.session.flush()

    try:
        send_mail(
            email,
            "Tu cuenta en el Sistema de Pronóstico FCAG",
            f"Hola {first_name}:\n\n"
            f"Se creó tu usuario de pronosticador.\n"
            f"Correo: {email}\nContraseña temporal: {temp_password}\n\n"
            "Al iniciar sesión vas a tener que definir una contraseña nueva.\n",
        )
    except Exception:
        db.session.rollback()
        current_app.logger.exception("No se pudo enviar el mail de alta")
        return error_response(
            "mail_error",
            "No se pudo enviar el correo con la contraseña temporal. El usuario no fue creado.",
            502,
        )

    db.session.commit()
    return jsonify(_user_dict(user)), 201


@users_bp.delete("/users/<int:user_id>")
@permiso_requerido("users_destroy")
def delete_user(user_id):
    """RF 3.3: baja lógica. Sus sesiones dejan de valer en la próxima request."""
    user = _forecasters().filter(User.id == user_id).first()
    if user is None:
        return error_response("not_found", "El pronosticador no existe.", 404)
    user.deleted_at = datetime.now(timezone.utc)
    db.session.commit()
    return "", 204
