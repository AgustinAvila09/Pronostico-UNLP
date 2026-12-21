"""Datos de contacto y redes del portal (RF 3.6).

GET es público (lo usa el portal). PUT es sólo para administradores.
"""
import re
from urllib.parse import urlparse

from flask import Blueprint, g, jsonify, request

from src.core.database import db
from src.core.models import ContactSettings
from src.web.auth import permiso_requerido
from src.web.errors import error_response

settings_bp = Blueprint("settings", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _get_contact():
    contact = db.session.get(ContactSettings, 1)
    if contact is None:
        contact = ContactSettings(id=1, email="", instagram_url="", youtube_url="")
        db.session.add(contact)
    return contact


def _valid_url(value, domain):
    """URL http(s) del dominio indicado (o vacía: la red no se muestra)."""
    if not value:
        return True
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    return parsed.scheme in ("http", "https") and (host == domain or host.endswith("." + domain))


@settings_bp.get("/settings/contact")
def get_contact():
    contact = db.session.get(ContactSettings, 1)
    if contact is None:
        return jsonify(email="", instagram_url="", youtube_url="")
    return jsonify(contact.to_dict())


@settings_bp.put("/settings/contact")
@permiso_requerido("settings_update")
def update_contact():
    payload = request.get_json(silent=True) or {}
    email = str(payload.get("email") or "").strip().lower()
    instagram = str(payload.get("instagram_url") or "").strip()
    youtube = str(payload.get("youtube_url") or "").strip()

    fields = {}
    if not email:
        fields["email"] = "El correo electrónico es obligatorio."
    elif len(email) > 255 or not EMAIL_RE.match(email):
        fields["email"] = "El correo electrónico no es válido."
    if len(instagram) > 255 or not _valid_url(instagram, "instagram.com"):
        fields["instagram_url"] = "Debe ser un enlace de instagram.com."
    if len(youtube) > 255 or not (_valid_url(youtube, "youtube.com") or _valid_url(youtube, "youtu.be")):
        fields["youtube_url"] = "Debe ser un enlace de youtube.com."
    if fields:
        return error_response("validation_error", "Revisá los datos ingresados.", 422, fields)

    contact = _get_contact()
    contact.email = email
    contact.instagram_url = instagram
    contact.youtube_url = youtube
    contact.updated_by_id = g.user.id
    db.session.commit()
    return jsonify(contact.to_dict()), 200
