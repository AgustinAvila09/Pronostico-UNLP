"""Reglas de contraseña del sistema (acordado por el equipo: mínimo 8 caracteres)."""
import secrets

MIN_PASSWORD_LENGTH = 8


def validate_password(password):
    """Devuelve un mensaje de error si la contraseña no cumple la regla, o None."""
    if not password or len(password) < MIN_PASSWORD_LENGTH:
        return f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres."
    return None


def generate_temp_password():
    """Contraseña temporal aleatoria (~12 caracteres) para RF 1.6 y RF 3.2."""
    return secrets.token_urlsafe(9)
