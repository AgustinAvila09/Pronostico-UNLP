from src.core.database import db
from src.core.models import City

PROVINCE = "Buenos Aires"

# Las cinco ciudades del alcance (SRS §1.2). Sólo La Plata divide zonas (mockup 08).
DEFAULT_CITIES = [
    {"name": "Bahía Blanca", "latitude": -38.71830, "longitude": -62.26630},
    {"name": "Junín", "latitude": -34.59394, "longitude": -60.94643},
    {"name": "La Plata", "latitude": -34.92135, "longitude": -57.95450,
     "splits_urban_suburban": True},
    {"name": "Mar del Plata", "latitude": -38.00550, "longitude": -57.54260},
    {"name": "Tandil", "latitude": -37.32870, "longitude": -59.13690},
]


def seed_cities() -> list[str]:
    """Crea las ciudades iniciales si no existen (idempotente)."""
    messages = []
    for data in DEFAULT_CITIES:
        if City.query.filter_by(name=data["name"], province=PROVINCE).first():
            messages.append(f"Ciudad ya existente (omitida): {data['name']}")
            continue
        db.session.add(City(province=PROVINCE, **data))
        messages.append(f"Ciudad creada: {data['name']}")
    db.session.commit()
    return messages
