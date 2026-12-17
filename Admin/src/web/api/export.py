from datetime import date, datetime

from flask import Blueprint, request, send_file
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from src.core.database import db
from src.core.forecast_export import build_forecasts_workbook
from src.core.models import DayBlock, Forecast
from src.web.errors import error_response
from src.web.news import BUENOS_AIRES

export_bp = Blueprint("export", __name__)


def local_now():
    return datetime.now(BUENOS_AIRES)


@export_bp.route("/api/forecasts/export", methods=["GET"])
def export_forecasts():
    """Exporta pronósticos publicados a Excel (.xlsx), filtrando por ciudad y fechas."""
    query = (
        select(Forecast)
        .options(
            joinedload(Forecast.city),
            joinedload(Forecast.forecaster),
            selectinload(Forecast.days).selectinload(DayBlock.slots),
        )
        .where(
            Forecast.deleted_at.is_(None),
            Forecast.published_filter(local_now()),
        )
        .order_by(Forecast.publication_date.desc(), Forecast.publication_time.desc())
    )

    city_id = request.args.get("city_id", type=int)
    if city_id:
        query = query.where(Forecast.city_id == city_id)

    date_from_str = request.args.get("from")
    if date_from_str:
        try:
            date_from = date.fromisoformat(date_from_str)
            query = query.where(Forecast.publication_date >= date_from)
        except ValueError:
            return error_response(400, "El parámetro 'from' debe tener formato YYYY-MM-DD.")

    date_to_str = request.args.get("to")
    if date_to_str:
        try:
            date_to = date.fromisoformat(date_to_str)
            query = query.where(Forecast.publication_date <= date_to)
        except ValueError:
            return error_response(400, "El parámetro 'to' debe tener formato YYYY-MM-DD.")

    forecasts = db.session.scalars(query).unique().all()
    buffer = build_forecasts_workbook(forecasts)

    filename = f"pronosticos_{local_now().strftime('%Y%m%d_%H%M')}.xlsx"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )