"""Alta y baja de ciudades (RF 3.4 y 3.5). Sólo administradores.

La lectura pública (GET /cities) está en cities.py (carril Pronósticos).
"""
from flask import Blueprint, jsonify, request
from sqlalchemy import func

from src.core.database import db
from src.core.models import City
from src.web.auth import permiso_requerido
from src.web.errors import error_response

cities_admin_bp = Blueprint("cities_admin", __name__)


def _city_dict(city):
    return {
        "id": city.id,
        "name": city.name,
        "province": city.province,
        "latitude": city.latitude,
        "longitude": city.longitude,
        "splits_urban_suburban": city.splits_urban_suburban,
    }


def _number(value, low, high):
    """Devuelve el número si está en [low, high], o None si no es válido."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if low <= number <= high else None


@cities_admin_bp.post("/cities")
@permiso_requerido("cities_create")
def create_city():
    """RF 3.4: nombre + provincia únicos, latitud, longitud y división urbana/suburbana."""
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name") or "").strip()
    province = str(payload.get("province") or "").strip()
    latitude = _number(payload.get("latitude"), -90, 90)
    longitude = _number(payload.get("longitude"), -180, 180)
    splits = payload.get("splits_urban_suburban", False)

    fields = {}
    for key, value, label, required in (
        ("name", name, "El nombre de la ciudad", "es obligatorio"),
        ("province", province, "La provincia", "es obligatoria"),
    ):
        if not value:
            fields[key] = f"{label} {required}."
        elif len(value) > 120:
            fields[key] = f"{label} admite hasta 120 caracteres."
    if latitude is None:
        fields["latitude"] = "La latitud debe ser un número entre -90 y 90."
    if longitude is None:
        fields["longitude"] = "La longitud debe ser un número entre -180 y 180."
    if not isinstance(splits, bool):
        fields["splits_urban_suburban"] = "Debe ser verdadero o falso."
    if fields:
        return error_response("validation_error", "Revisá los datos ingresados.", 422, fields)

    existing = City.query.filter(
        func.lower(City.name) == name.lower(),
        func.lower(City.province) == province.lower(),
    ).first()
    if existing is not None and existing.enabled:
        return error_response(
            "validation_error", "Revisá los datos ingresados.", 422,
            {"name": "Ya existe esa ciudad en esa provincia."},
        )

    if existing is not None:
        # Estaba dada de baja: se vuelve a habilitar con los datos nuevos.
        city = existing
        city.enabled = True
    else:
        city = City(name=name, province=province)
        db.session.add(city)
    city.latitude = latitude
    city.longitude = longitude
    city.splits_urban_suburban = splits
    db.session.commit()
    return jsonify(_city_dict(city)), 201


@cities_admin_bp.delete("/cities/<int:city_id>")
@permiso_requerido("cities_destroy")
def delete_city(city_id):
    """RF 3.5: baja lógica (inhabilitación). Los pronósticos existentes se conservan."""
    city = db.session.get(City, city_id)
    if city is None or not city.enabled:
        return error_response("not_found", "La ciudad no existe.", 404)
    city.enabled = False
    db.session.commit()
    return "", 204
