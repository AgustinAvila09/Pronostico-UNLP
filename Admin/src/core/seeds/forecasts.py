from datetime import datetime, time, timedelta, timezone

from src.core.database import db
from src.core.forecast_validation import PERIODS_BY_DAY
from src.core.models import City, DayBlock, Forecast, TimeSlot, User

ARGENTINA = timezone(timedelta(hours=-3))
USUAL_TIME = time(7, 45)

# Por ciudad, los cuatro días: temperaturas (mín, máx) y tramos en orden.
# Cada tramo: cielo, temperatura, intensidad, dirección, probabilidad, ráfagas.
# En ciudades divididas, las temperaturas son (mín, máx, mín suburbana, máx suburbana).
SAMPLE_FORECASTS = {
    "La Plata": [
        ((18, 28, 17, 26), [
            ("algo nublado", 24, "leves", "noreste", None, None),
            ("algo nublado", 28, "leves", "sur", None, None),
            ("ligeramente nublado", 22, "leves", "noroeste", None, None),
        ]),
        ((19, 30, 18, 28), [
            ("despejado", 19, "leves", "sudeste", None, None),
            ("despejado", 24, "leves", "noreste", None, None),
            ("despejado", 30, "leves", "oeste", None, None),
            ("despejado", 22, "moderados", "oeste", None, 35),
        ]),
        ((20, 28, 19, 27), [
            ("despejado", None, "leves", "noreste", None, None),
            ("ligeramente nublado", None, "leves", "oeste", None, 35),
        ]),
        ((21, 27, 17, 25), [
            ("lluvias y tormentas", None, "leves", "noroeste", "40-70", None),
            ("lluvias", None, "leves", "sudeste", "10-40", None),
        ]),
    ],
    "Tandil": [
        ((11, 22), [
            ("cubierto", 14, "leves", "sur", None, None),
            ("lluvias aisladas", 22, "moderados", "sudeste", "10-40", None),
            ("cubierto", 16, "leves", "este", None, None),
        ]),
        ((12, 25), [
            ("despejado", 12, "leves", "este", None, None),
            ("algo nublado", 17, "leves", "noreste", None, None),
            ("despejado", 25, "leves", "norte", None, None),
            ("despejado", 18, "leves", "norte", None, None),
        ]),
        ((13, 26), [
            ("despejado", None, "leves", "norte", None, None),
            ("algo nublado", None, "leves", "noreste", None, None),
        ]),
        ((15, 23), [
            ("cubierto", None, "leves", "sudeste", None, None),
            ("lloviznas", None, "moderados", "este", "40-70", None),
        ]),
    ],
    "Junín": [
        ((17, 32), [
            ("despejado", 22, "leves", "norte", None, None),
            ("despejado", 32, "moderados", "norte", None, None),
            ("parcialmente nublado", 25, "leves", "noreste", None, None),
        ]),
        ((19, 33), [
            ("parcialmente nublado", 20, "leves", "noreste", None, None),
            ("algo nublado", 25, "moderados", "norte", None, None),
            ("tormentas aisladas", 33, "regulares", "noroeste", "40-70", 60),
            ("lluvias y tormentas", 21, "fuertes", "sudoeste", "70-100", 75),
        ]),
        ((15, 24), [
            ("cubierto", None, "moderados", "sur", None, None),
            ("algo nublado", None, "leves", "sur", None, None),
        ]),
        ((13, 26), [
            ("despejado", None, "leves", "sudeste", None, None),
            ("despejado", None, "leves", "este", None, None),
        ]),
    ],
    "Mar del Plata": [
        ((14, 21), [
            ("nieblas", 15, "leves", "este", None, None),
            ("parcialmente nublado", 21, "moderados", "sudeste", None, None),
            ("cubierto", 17, "moderados", "sur", None, 50),
        ]),
        ((13, 20), [
            ("neblinas", 13, "leves", "sur", None, None),
            ("cubierto", 16, "moderados", "sur", None, None),
            ("algo nublado", 20, "moderados", "sudeste", None, None),
            ("ligeramente nublado", 15, "leves", "este", None, None),
        ]),
        ((14, 23), [
            ("despejado", None, "leves", "noreste", None, None),
            ("despejado", None, "moderados", "noreste", None, None),
        ]),
        ((16, 24), [
            ("algo nublado", None, "moderados", "norte", None, None),
            ("lluvias aisladas", None, "regulares", "noroeste", "10-40", 55),
        ]),
    ],
    "Bahía Blanca": [
        ((15, 31), [
            ("despejado", 21, "moderados", "noroeste", None, None),
            ("ligeramente nublado", 31, "fuertes", "noroeste", None, 70),
            ("algo nublado", 23, "regulares", "oeste", None, 50),
        ]),
        ((12, 24), [
            ("cubierto", 14, "regulares", "sudoeste", None, 60),
            ("parcialmente nublado", 17, "moderados", "sur", None, None),
            ("despejado", 24, "moderados", "sur", None, None),
            ("despejado", 16, "leves", "sudeste", None, None),
        ]),
        ((11, 27), [
            ("despejado", None, "leves", "este", None, None),
            ("despejado", None, "moderados", "noreste", None, None),
        ]),
        ((16, 33), [
            ("despejado", None, "moderados", "norte", None, None),
            ("lluvias y tormentas aisladas", None, "fuertes", "noroeste", "10-40", 80),
        ]),
    ],
}
# Estas ciudades también reciben uno para mañana, que queda sin publicar.
CITIES_WITH_UNPUBLISHED = ("La Plata", "Tandil")


def build_day(day, temperatures, slots):
    if len(temperatures) == 4:
        names = (
            "min_temperature_urban", "max_temperature_urban",
            "min_temperature_suburban", "max_temperature_suburban",
        )
    else:
        names = ("min_temperature", "max_temperature")
    return DayBlock(
        day_number=day,
        **dict(zip(names, temperatures, strict=True)),
        slots=[
            TimeSlot(
                period=period, condition=condition, temperature=temperature,
                wind_intensity=intensity, wind_direction=direction,
                precipitation_probability=probability, gusts_kmh=gusts,
            )
            for period, (condition, temperature, intensity, direction, probability, gusts)
            in zip(PERIODS_BY_DAY[day], slots, strict=True)
        ],
    )


def seed_forecasts(now: datetime | None = None) -> list[str]:
    """Crea pronósticos de muestra con fecha de hoy y de mañana.

    Se puede repetir cualquier día: omite las fechas que la ciudad ya tiene.
    """
    now = now or datetime.now(ARGENTINA)
    today = now.date()
    forecaster = User.query.filter_by(role=User.ROLE_FORECASTER, deleted_at=None).order_by(User.id).first()
    if forecaster is None:
        return ["Pronósticos omitidos: no hay ningún pronosticador."]

    messages = []
    for name, sample in SAMPLE_FORECASTS.items():
        city = City.query.filter_by(name=name, enabled=True).first()
        if city is None:
            messages.append(f"Pronóstico omitido, ciudad no disponible: {name}")
            continue
        # Si todavía no son las 07:45, el de hoy se publica ahora mismo.
        dates = [(today, min(USUAL_TIME, now.time().replace(second=0, microsecond=0)))]
        if name in CITIES_WITH_UNPUBLISHED:
            dates.append((today + timedelta(days=1), USUAL_TIME))
        for publication_date, publication_time in dates:
            label = f"{name} {publication_date:%d/%m/%Y} {publication_time:%H:%M}"
            exists = Forecast.query.filter_by(
                city_id=city.id, publication_date=publication_date, deleted_at=None
            ).first()
            if exists:
                messages.append(f"Pronóstico ya existente (omitido): {name} {publication_date:%d/%m/%Y}")
                continue
            db.session.add(Forecast(
                city=city,
                forecaster_id=forecaster.id,
                publication_date=publication_date,
                publication_time=publication_time,
                days=[build_day(day, *content) for day, content in enumerate(sample, start=1)],
            ))
            messages.append(f"Pronóstico creado: {label}")
    db.session.commit()
    return messages
