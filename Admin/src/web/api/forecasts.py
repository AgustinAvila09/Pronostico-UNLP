"""Endpoints de pronósticos (RF 2.1 a 2.6 y 2.8). Contrato en Docs/api.md."""
import re
from datetime import date, datetime, timedelta, timezone

from flask import Blueprint, g, jsonify, request, url_for
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from src.core.database import db
from src.core.forecast_validation import (
    PERIODS_BY_DAY,
    REQUIRED,
    ForecastValidationError,
    forecast_warnings,
    validate_forecast_input,
)
from src.core.models import City, DayBlock, Forecast, TimeSlot
from src.web.auth import permiso_requerido
from src.web.errors import error_response
from src.web.news import BUENOS_AIRES, format_date

forecasts_bp = Blueprint("forecasts", __name__)

MAX_ID = 2_147_483_647
# Nombre en el contrato -> columna de DayBlock.
TEMPERATURE_COLUMNS = {
    "min": "min_temperature",
    "max": "max_temperature",
    "min_urban": "min_temperature_urban",
    "max_urban": "max_temperature_urban",
    "min_suburban": "min_temperature_suburban",
    "max_suburban": "max_temperature_suburban",
}


def local_now():
    return datetime.now(BUENOS_AIRES)


# ---------------------------------------------------------- serialización

def serialize_user(user):
    return {"id": user.id, "name": f"{user.first_name} {user.last_name}".strip()} if user else None


def serialize_header(forecast):
    return {
        "id": forecast.id,
        "city": {
            "id": forecast.city.id,
            "name": forecast.city.name,
            "province": forecast.city.province,
            "splits_urban_suburban": forecast.city.splits_urban_suburban,
        },
        "publication_date": forecast.publication_date.isoformat(),
        "publication_time": forecast.publication_time.strftime("%H:%M"),
        "created_at": format_date(forecast.created_at),
        "updated_at": format_date(forecast.updated_at),
    }


def serialize_card(forecast, now):
    """Datos del listado del panel (RF 2.6)."""
    return {
        **serialize_header(forecast),
        "created_by": serialize_user(forecast.forecaster),
        "updated_by": serialize_user(forecast.last_editor),
        "status": "published" if forecast.is_published(now) else "unpublished",
    }


def read_days(forecast):
    """Reconstruye la forma de `ForecastInput.days` desde la base."""
    days = {}
    for block in forecast.days:
        order = PERIODS_BY_DAY[block.day_number].index
        days[block.day_number] = {
            "temperatures": {
                name: value for name, column in TEMPERATURE_COLUMNS.items()
                if (value := getattr(block, column)) is not None
            },
            "slots": [
                {
                    "period": slot.period,
                    "condition": slot.condition,
                    "precipitation_probability": slot.precipitation_probability,
                    "temperature": slot.temperature,
                    "wind_intensity": slot.wind_intensity,
                    "wind_direction": slot.wind_direction,
                    "gusts_kmh": slot.gusts_kmh,
                }
                for slot in sorted(block.slots, key=lambda slot: order(slot.period))
            ],
        }
    return days


def serialize_content(forecast, days):
    return {
        "description": forecast.extended_description,
        "daily_temperatures": [
            {"day": day, **content["temperatures"]} for day, content in days.items()
        ],
        "days": [
            {
                "day": day,
                "date": (forecast.publication_date + timedelta(days=day - 1)).isoformat(),
                "slots": [
                    {
                        "period": slot["period"],
                        "condition": slot["condition"],
                        "precipitation_probability": slot["precipitation_probability"],
                        "temperature": slot["temperature"],
                        "wind": {
                            "intensity": slot["wind_intensity"],
                            "direction": slot["wind_direction"],
                            "gusts_kmh": slot["gusts_kmh"],
                        },
                    }
                    for slot in content["slots"]
                ],
            }
            for day, content in days.items()
        ],
    }


def serialize_detail(forecast):
    days = read_days(forecast)
    return {
        **serialize_card(forecast, local_now()),
        "city_id": forecast.city_id,
        **serialize_content(forecast, days),
        "warnings": forecast_warnings(days),
    }


def serialize_public(forecast):
    """Vista del portal: no incluye datos de los usuarios del panel."""
    return {**serialize_header(forecast), **serialize_content(forecast, read_days(forecast))}


# ---------------------------------------------------------------- helpers

def find_forecast(forecast_id, *, lock=False):
    if forecast_id > MAX_ID:
        return None
    query = select(Forecast).where(Forecast.id == forecast_id, Forecast.deleted_at.is_(None))
    return db.session.scalar(query.with_for_update() if lock else query)


def not_found():
    return error_response("not_found", "El pronóstico no está disponible.", 404)


def invalid(fields, message="Revisá los datos del pronóstico."):
    return error_response("validation_error", message, 422, fields)


def read_forecast():
    """Valida la solicitud y devuelve la ciudad y los datos normalizados."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise ForecastValidationError({"body": "Enviá un objeto JSON."})

    city_id = payload.get("city_id")
    if city_id is None or city_id == "":
        raise ForecastValidationError({"city_id": REQUIRED})
    city = None
    if type(city_id) is int and 1 <= city_id <= MAX_ID:
        city = db.session.scalar(select(City).where(City.id == city_id, City.enabled.is_(True)))
    # Sin ciudad no se sabe qué temperaturas corresponden: se corta acá.
    if city is None:
        raise ForecastValidationError({"city_id": "Elegí una ciudad habilitada."})
    return city, validate_forecast_input(payload, city.splits_urban_suburban)


def apply_input(forecast, city, forecast_input):
    if forecast.days:
        # Se borran antes de insertar para no chocar con las claves únicas.
        forecast.days.clear()
        db.session.flush()
    forecast.city = city
    forecast.publication_date = forecast_input.publication_date
    forecast.publication_time = forecast_input.publication_time
    forecast.extended_description = forecast_input.description
    forecast.days = [
        DayBlock(
            day_number=day,
            **{TEMPERATURE_COLUMNS[name]: value for name, value in content["temperatures"].items()},
            slots=[TimeSlot(**slot) for slot in content["slots"]],
        )
        for day, content in forecast_input.days.items()
    ]


def read_positive(name, default, maximum, fields):
    value = request.args.get(name, default)
    if not re.fullmatch(r"[0-9]{1,10}", value) or not 1 <= int(value) <= maximum:
        fields[name] = f"Ingresá un entero entre 1 y {maximum}."
        return None
    return int(value)


def newest_first(query):
    return query.order_by(
        Forecast.publication_date.desc(), Forecast.publication_time.desc(), Forecast.id.desc()
    )


# --------------------------------------------------------------- endpoints

@forecasts_bp.get("/forecasts")
@permiso_requerido("forecasts_index")
def list_forecasts():
    fields = {}
    page = read_positive("page", "1", MAX_ID, fields)
    per_page = read_positive("per_page", "15", 15, fields)
    if fields:
        return invalid(fields, "Revisá los parámetros.")

    query = select(Forecast).where(Forecast.deleted_at.is_(None)).options(
        joinedload(Forecast.city), joinedload(Forecast.forecaster), joinedload(Forecast.last_editor)
    )
    results = db.paginate(newest_first(query), page=page, per_page=per_page, error_out=False)
    now = local_now()
    return jsonify(
        items=[serialize_card(forecast, now) for forecast in results.items],
        total=results.total, page=page, per_page=per_page,
    )


@forecasts_bp.post("/forecasts")
@permiso_requerido("forecasts_create")
def create_forecast():
    try:
        city, forecast_input = read_forecast()
    except ForecastValidationError as error:
        return invalid(error.fields)
    forecast = Forecast(forecaster_id=g.user.id)
    db.session.add(forecast)
    with db.session.no_autoflush:
        apply_input(forecast, city, forecast_input)
    db.session.commit()
    response = jsonify(serialize_detail(forecast))
    response.headers["Location"] = url_for("forecasts.get_forecast", forecast_id=forecast.id)
    return response, 201


@forecasts_bp.get("/forecasts/<int:forecast_id>")
@permiso_requerido("forecasts_show")
def get_forecast(forecast_id: int):
    forecast = find_forecast(forecast_id)
    return jsonify(serialize_detail(forecast)) if forecast else not_found()


@forecasts_bp.put("/forecasts/<int:forecast_id>")
@permiso_requerido("forecasts_update")
def update_forecast(forecast_id: int):
    forecast = find_forecast(forecast_id, lock=True)
    if forecast is None:
        return not_found()
    if forecast.is_published(local_now()):
        return error_response(
            "already_published", "El pronóstico ya fue publicado y no se puede editar.", 409
        )
    try:
        city, forecast_input = read_forecast()
    except ForecastValidationError as error:
        return invalid(error.fields)
    apply_input(forecast, city, forecast_input)
    forecast.last_editor_id = g.user.id
    forecast.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify(serialize_detail(forecast))


@forecasts_bp.delete("/forecasts/<int:forecast_id>")
@permiso_requerido("forecasts_destroy")
def delete_forecast(forecast_id: int):
    forecast = find_forecast(forecast_id, lock=True)
    if forecast is None:
        return not_found()
    forecast.deleted_at = datetime.now(timezone.utc)
    db.session.commit()
    return "", 204


@forecasts_bp.get("/forecasts/public")
def list_public_forecasts():
    """Último pronóstico publicado de cada ciudad (RF 2.3 y 2.8).

    La publicación es automática: en cada consulta se compara la fecha y hora
    de publicación con la actual, sin tareas programadas.
    """
    fields = {}
    city_id = read_positive("city", "", MAX_ID, fields) if "city" in request.args else None
    publication_date = None
    if "date" in request.args:
        value = request.args["date"]
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                raise ValueError
            publication_date = date.fromisoformat(value)
        except ValueError:
            fields["date"] = "Ingresá una fecha válida (AAAA-MM-DD)."
    if fields:
        return invalid(fields, "Revisá los parámetros.")

    now = local_now()
    cities = select(City.id).where(City.enabled.is_(True)).order_by(City.name, City.id)
    if city_id is not None:
        cities = cities.where(City.id == city_id)
    query = newest_first(select(Forecast)).where(
        Forecast.deleted_at.is_(None), Forecast.published_filter(now)
    ).options(
        joinedload(Forecast.city), selectinload(Forecast.days).selectinload(DayBlock.slots)
    ).limit(1)
    if publication_date is not None:
        query = query.where(Forecast.publication_date == publication_date)
    else:
        # Un pronóstico cubre cuatro días: después de eso deja de mostrarse.
        query = query.where(Forecast.publication_date >= now.date() - timedelta(days=3))

    items = []
    for enabled_id in db.session.scalars(cities).all():
        forecast = db.session.scalar(query.where(Forecast.city_id == enabled_id))
        if forecast is not None:
            items.append(serialize_public(forecast))
    return jsonify(items=items)
