"""Endpoints de autenticación (RF 1.1 y RF 1.2). Contrato en Docs/api.md."""
from flask import Blueprint, g, jsonify, request, session
from werkzeug.security import generate_password_hash

from src.core.models import User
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
