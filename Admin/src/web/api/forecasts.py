from flask import Blueprint, jsonify

forecasts_bp = Blueprint("forecasts", __name__)

# Respuesta de ejemplo con las claves del contrato (Docs/api.md).
# Todos los valores se envían como string para poder chequear el JSON.
SAMPLE_FORECAST = {
    "id": "1",
    "city_id": "1",
    "publication_date": "2026-12-09",
    "publication_time": "14:30",
    "created_by": "1",
    "created_at": "2026-12-08T14:00:00-03:00",
    "description": "Jornada templada con nubosidad variable hacia la tarde.",
    "status": "draft",
    "daily_temperatures": [
        {"day": "1", "min": "12", "max": "24"},
        {"day": "2", "min": "10", "max": "22"},
        {"day": "3", "min": "9", "max": "23"},
        {"day": "4", "min": "11", "max": "25"},
    ],
    "days": [
        {
            "day": "1",
            "slots": [
                {
                    "period": "manana",
                    "condition": "algo nublado",
                    "temperature": "18",
                    "wind": {"intensity": "moderados", "direction": "noreste"},
                },
                {
                    "period": "tarde",
                    "condition": "lluvias",
                    "precipitation_probability": "10-40",
                    "temperature": "22",
                    "wind": {
                        "intensity": "regulares",
                        "direction": "sudeste",
                        "gusts_kmh": "70",
                    },
                },
                {
                    "period": "noche",
                    "condition": "cubierto",
                    "temperature": "16",
                    "wind": {"intensity": "leves", "direction": "sur"},
                },
            ],
        },
        {
            "day": "2",
            "slots": [
                {
                    "period": "madrugada",
                    "condition": "despejado",
                    "temperature": "12",
                    "wind": {"intensity": "leves", "direction": "este"},
                },
                {
                    "period": "manana",
                    "condition": "algo nublado",
                    "temperature": "16",
                    "wind": {"intensity": "moderados", "direction": "noreste"},
                },
                {
                    "period": "tarde",
                    "condition": "cubierto",
                    "temperature": "21",
                    "wind": {"intensity": "regulares", "direction": "sur"},
                },
                {
                    "period": "noche",
                    "condition": "despejado",
                    "temperature": "15",
                    "wind": {"intensity": "leves", "direction": "oeste"},
                },
            ],
        },
        {
            "day": "3",
            "slots": [
                {
                    "period": "madrugada_manana",
                    "condition": "neblinas",
                    "wind": {"intensity": "leves", "direction": "norte"},
                },
                {
                    "period": "tarde_noche",
                    "condition": "parcialmente nublado",
                    "wind": {"intensity": "moderados", "direction": "noroeste"},
                },
            ],
        },
        {
            "day": "4",
            "slots": [
                {
                    "period": "madrugada_manana",
                    "condition": "lluvias y tormentas",
                    "precipitation_probability": "40-70",
                    "wind": {"intensity": "fuertes", "direction": "sudeste"},
                },
                {
                    "period": "tarde_noche",
                    "condition": "lluvias",
                    "precipitation_probability": "10-40",
                    "wind": {"intensity": "regulares", "direction": "sur"},
                },
            ],
        },
    ],
    "warnings": [],
}

NOT_FOUND_RESPONSE = {
    "error": "not_found",
    "message": "No se encontró el pronóstico solicitado.",
    "fields": {},
}


# @permiso_requerido("forecasts_index")
@forecasts_bp.get("/forecasts")
def list_forecasts():
    return jsonify(
        {
            "items": [SAMPLE_FORECAST],
            "total": "1",
            "page": "1",
            "per_page": "15",
        }
    )


# @permiso_requerido("forecasts_create")
@forecasts_bp.post("/forecasts")
def create_forecast():
    return jsonify(SAMPLE_FORECAST), 201


# @permiso_requerido("forecasts_show")
@forecasts_bp.get("/forecasts/<int:forecast_id>")
def get_forecast(forecast_id: int):
    if forecast_id != 1:
        return jsonify(NOT_FOUND_RESPONSE), 404
    return jsonify(SAMPLE_FORECAST)


# @permiso_requerido("forecasts_update")
@forecasts_bp.put("/forecasts/<int:forecast_id>")
def update_forecast(forecast_id: int):
    if forecast_id != 1:
        return jsonify(NOT_FOUND_RESPONSE), 404
    return jsonify(SAMPLE_FORECAST)