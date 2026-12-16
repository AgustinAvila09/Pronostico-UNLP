"""Autenticación por sesión, CSRF y permisos para los endpoints de la API."""
import secrets
from functools import wraps

from flask import current_app, g, request, session

from src.core.database import db
from src.core.models import User
from src.core.permissions import has_permission
from src.web.errors import error_response

# Métodos que no modifican datos: no necesitan token CSRF.
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}

# Endpoints permitidos mientras el usuario tiene una contraseña temporal
# (RF 1.6 y RF 3.2: debe cambiarla antes de seguir navegando).
TEMP_PASSWORD_ENDPOINTS = {"auth.me", "auth.logout", "auth.change_password"}


# ---------------------------------------------------------------- sesión

def login_user(user):
    """Abre la sesión del usuario y genera su token CSRF."""
    session.clear()  # evita session fixation: nunca reusar una sesión previa
    session.permanent = True  # aplica PERMANENT_SESSION_LIFETIME (2 h)
    session["usuario_id"] = user.id  # clave acordada con el contrato de Elian
    session["csrf_token"] = secrets.token_urlsafe(32)


def logout_user():
    session.clear()


def _open_demo_session():
    """TEMPORAL: abre sesión como el primer pronosticador activo (DEMO_WITHOUT_LOGIN)."""
    user = User.query.filter_by(
        role=User.ROLE_FORECASTER, deleted_at=None
    ).order_by(User.id).first()
    if user is not None:
        login_user(user)
    return user


def get_current_user():
    """Devuelve el usuario logueado y activo, o None."""
    user_id = session.get("usuario_id")
    if user_id is None:
        return _open_demo_session() if current_app.config["DEMO_WITHOUT_LOGIN"] else None
    user = db.session.get(User, user_id)
    if user is None or not user.is_active:
        # Usuario borrado o dado de baja: su sesión deja de valer (RF 3.3).
        session.clear()
        return None
    return user


# ------------------------------------------------------------------ CSRF

def _is_csrf_valid():
    expected = session.get("csrf_token")
    received = request.headers.get("X-CSRF-Token")
    return bool(expected and received and secrets.compare_digest(expected, received))


# ----------------------------------------------------------- decoradores

def login_required(view):
    """Exige sesión válida, CSRF en métodos que modifican y clave no temporal."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if user is None:
            return error_response("unauthorized", "Debés iniciar sesión.", 401)

        if request.method not in SAFE_METHODS and not _is_csrf_valid():
            return error_response(
                "csrf_failed", "Token CSRF ausente o inválido.", 403
            )

        if user.must_change_password and request.endpoint not in TEMP_PASSWORD_ENDPOINTS:
            return error_response(
                "password_change_required",
                "Tenés que cambiar la contraseña temporal antes de continuar.",
                403,
            )

        g.user = user
        return view(*args, **kwargs)

    return wrapper


def permiso_requerido(permission):
    """Exige sesión y que el rol del usuario tenga el permiso modulo_accion.

    El nombre queda en español porque los endpoints de Elian ya lo usan.
    """

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if not has_permission(g.user.role, permission):
                return error_response(
                    "forbidden", "No tenés permiso para realizar esta acción.", 403
                )
            return view(*args, **kwargs)

        return wrapper

    return decorator