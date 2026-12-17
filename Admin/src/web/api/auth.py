"""Endpoints de autenticación y perfil (RF 1.1 a 1.6). Contrato en Docs/api.md."""
from flask import Blueprint, current_app, g, jsonify, request, session
from werkzeug.security import generate_password_hash

from src.core.database import db
from src.core.models import User
from src.core.mail import send_mail
from src.core.passwords import generate_temp_password, validate_password
from src.web.auth import login_required, login_user, logout_user
from src.web.errors import error_response

auth_bp = Blueprint("auth", __name__)

# Hash descartable: si el email no existe igual se verifica una clave, para que
# el tiempo de respuesta no delate qué emails están registrados.
_DUMMY_HASH = generate_password_hash("clave-que-no-existe")


def _user_with_csrf(user):
    """Datos públicos del usuario + el token CSRF que el front debe reenviar."""
    data = user.to_dict()
    data["csrf_token"] = session.get("csrf_token")
    return data


@auth_bp.post("/auth/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email") or "").strip().lower()
    password = str(payload.get("password") or "")

    fields = {}
    if not email:
        fields["email"] = "El correo electrónico es obligatorio."
    if not password:
        fields["password"] = "La contraseña es obligatoria."
    if fields:
        return error_response(
            "validation_error", "Completá los campos obligatorios.", 422, fields
        )

    user = User.query.filter_by(email=email).first()
    if user is None:
        User(password_hash=_DUMMY_HASH).check_password(password)
        is_valid = False
    else:
        is_valid = user.is_active and user.check_password(password)

    if not is_valid:
        # Mensaje genérico: no decimos si falló el email o la clave.
        return error_response(
            "invalid_credentials",
            "El correo electrónico o la contraseña no son válidos.",
            401,
        )

    login_user(user)
    return jsonify(_user_with_csrf(user)), 200


@auth_bp.post("/auth/logout")
@login_required
def logout():
    logout_user()
    return "", 204


@auth_bp.get("/auth/me")
@login_required
def me():
    return jsonify(_user_with_csrf(g.user)), 200


@auth_bp.patch("/auth/me")
@login_required
def update_me():
    """RF 1.4: el usuario edita su nombre y apellido (el email no se edita)."""
    payload = request.get_json(silent=True) or {}
    first_name = str(payload.get("first_name") or "").strip()
    last_name = str(payload.get("last_name") or "").strip()

    fields = {}
    for key, value, label in (("first_name", first_name, "El nombre"), ("last_name", last_name, "El apellido")):
        if not value:
            fields[key] = f"{label} es obligatorio."
        elif len(value) > 50:
            fields[key] = f"{label} admite hasta 50 caracteres."
    if fields:
        return error_response("validation_error", "Revisá los datos ingresados.", 422, fields)

    g.user.first_name = first_name
    g.user.last_name = last_name
    db.session.commit()
    return jsonify(_user_with_csrf(g.user)), 200


@auth_bp.patch("/auth/password")
@login_required
def change_password():
    """RF 1.5: cambia la contraseña validando la actual. Apaga la clave temporal."""
    payload = request.get_json(silent=True) or {}
    current = str(payload.get("current_password") or "")
    new = str(payload.get("new_password") or "")
    confirmation = str(payload.get("new_password_confirmation") or "")

    fields = {}
    if not current:
        fields["current_password"] = "La contraseña actual es obligatoria."
    elif not g.user.check_password(current):
        fields["current_password"] = "La contraseña actual no es correcta."
    error = validate_password(new)
    if error:
        fields["new_password"] = error
    elif new == current:
        fields["new_password"] = "La contraseña nueva debe ser distinta de la actual."
    if new != confirmation:
        fields["new_password_confirmation"] = "Las contraseñas no coinciden."
    if fields:
        return error_response("validation_error", "Revisá los datos ingresados.", 422, fields)

    g.user.set_password(new)
    g.user.must_change_password = False
    db.session.commit()
    return jsonify(_user_with_csrf(g.user)), 200


RECOVER_MESSAGE = "Si el correo corresponde a una cuenta, se envió una contraseña temporal."


@auth_bp.post("/auth/password/recover")
def recover_password():
    """RF 1.6: envía una contraseña temporal que reemplaza a la actual.

    La respuesta es siempre la misma para no revelar qué emails existen.
    """
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email") or "").strip().lower()
    if not email:
        return error_response(
            "validation_error", "Completá los campos obligatorios.", 422,
            {"email": "El correo electrónico es obligatorio."},
        )

    user = User.query.filter_by(email=email).first()
    if user is not None and user.is_active:
        temp_password = generate_temp_password()
        user.set_password(temp_password)
        user.must_change_password = True
        try:
            send_mail(
                email,
                "Recuperación de contraseña · Sistema de Pronóstico FCAG",
                f"Hola {user.first_name}:\n\n"
                f"Tu contraseña temporal es: {temp_password}\n\n"
                "Al iniciar sesión vas a tener que definir una contraseña nueva.\n",
            )
            db.session.commit()
        except Exception:
            db.session.rollback()
            current_app.logger.exception("No se pudo enviar el mail de recuperación")

    return jsonify(message=RECOVER_MESSAGE), 200
