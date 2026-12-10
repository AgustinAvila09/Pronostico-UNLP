"""Permisos por rol con la convención modulo_accion (SRS §2.3).

Las lecturas públicas (ver pronósticos, ver noticias, GET de ciudades y
contacto) no llevan permiso porque no requieren autenticación.
"""

# Permisos que tienen tanto el administrador como el pronosticador.
_SHARED = {
    # Épica 2 · Pronósticos
    "forecasts_index",
    "forecasts_show",
    "forecasts_create",
    "forecasts_update",
    "forecasts_destroy",
    # Épica 4 · Noticias
    "news_create",
    "news_update",
    "news_destroy",
    "news_featured",   # marcar/desmarcar destacada (RF 4.8 y 4.9)
}

# Permisos exclusivos del administrador.
_ADMIN_ONLY = {
    # Épica 3 · Gestión administrativa
    "users_index",      # RF 3.1
    "users_create",     # RF 3.2
    "users_destroy",    # RF 3.3
    "cities_create",    # RF 3.4
    "cities_destroy",   # RF 3.5
    "settings_update",  # RF 3.6
    # Épica 4 · Noticia fija
    "news_pinned",      # RF 4.10 y 4.11
}

PERMISSIONS = {
    "ADMIN": _SHARED | _ADMIN_ONLY,
    "PRONOSTICADOR": set(_SHARED),
}


def has_permission(role, permission):
    """True si el rol tiene el permiso. Un rol desconocido no tiene ninguno."""
    return permission in PERMISSIONS.get(role, set())