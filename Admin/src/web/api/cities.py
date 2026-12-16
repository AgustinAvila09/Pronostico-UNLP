"""Lectura pública de ciudades. El alta y la baja son de Auth/Admin (RF 3.4 y 3.5)."""
from flask import Blueprint, jsonify
from sqlalchemy import select

from src.core.database import db
from src.core.models import City

cities_bp = Blueprint("cities", __name__)


@cities_bp.get("/cities")
def list_cities():
    cities = db.session.scalars(
        select(City).where(City.enabled.is_(True)).order_by(City.name, City.id)
    )
    return jsonify(items=[
        {
            "id": city.id,
            "name": city.name,
            "province": city.province,
            "latitude": city.latitude,
            "longitude": city.longitude,
            "splits_urban_suburban": city.splits_urban_suburban,
        }
        for city in cities
    ])
