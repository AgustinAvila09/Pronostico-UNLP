from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import click
from flask import Blueprint, jsonify, request
from flask.cli import with_appcontext
from sqlalchemy import select

from src.core.database import db
from src.core.news import News
from src.core.news_validation import summarize_news

news_api = Blueprint("news", __name__, url_prefix="/api/v1/news")

try:
    BUENOS_AIRES = ZoneInfo("America/Argentina/Buenos_Aires")
except ZoneInfoNotFoundError:
    BUENOS_AIRES = timezone(timedelta(hours=-3))


def error_response(code, error, message, fields=None):
    return jsonify(error=error, message=message, fields=fields or {}), code


def format_date(value):
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(BUENOS_AIRES).isoformat()


def serialize_card(news):
    return {
        "id": news.id,
        "title": news.title,
        "summary": summarize_news(news.body),
        "cover_url": news.cover_url,
        "author": news.author,
        "created_at": format_date(news.created_at),
        "featured": news.featured,
        "pinned": news.pinned,
    }


@news_api.get("")
def list_news():
    page = request.args.get("page", default="1", type=str)
    per_page = request.args.get("per_page", default="15", type=str)
    fields = {}
    try:
        page = int(page)
        if not 1 <= page <= 2_147_483_647:
            raise ValueError
    except ValueError:
        fields["page"] = "Ingresá un número de página válido."
    try:
        per_page = int(per_page)
        if not 1 <= per_page <= 15:
            raise ValueError
    except ValueError:
        fields["per_page"] = "Ingresá un entero entre 1 y 15."

    query = select(News)
    for field in ("featured", "pinned"):
        value = request.args.get(field)
        if value == "true":
            query = query.where(getattr(News, field).is_(True))
        elif value is not None:
            fields[field] = "Usá true u omití el filtro."

    if fields:
        return error_response(422, "validation_error", "Revisá los parámetros.", fields)

    results = db.paginate(
        query.order_by(News.created_at.desc(), News.id.desc()),
        page=page,
        per_page=per_page,
        error_out=False,
    )
    return jsonify(
        items=[serialize_card(item) for item in results.items],
        total=results.total,
        page=page,
        per_page=per_page,
    )


@news_api.get("/<int:news_id>")
def get_news(news_id):
    item = db.session.get(News, news_id) if news_id <= 2_147_483_647 else None
    if item is None:
        return error_response(404, "not_found", "La noticia no está disponible.")
    return jsonify(
        **serialize_card(item),
        body=item.body,
        gallery=item.gallery,
        updated_by=item.updated_by,
        updated_at=format_date(item.updated_at),
    )


@click.command("seed-news")
@with_appcontext
def seed_news():
    """Create sample news for local development."""
    prefix = "public-news-demo"
    keys = {f"{prefix}-{index}" for index in range(1, 17)}
    featured_key = f"{prefix}-1"
    fixed_key = f"{prefix}-2"
    station_cover = "/demo/estacion-meteorologica.jpg"
    fixed_cover = "/demo/nubes-de-lluvia.jpg"
    gallery = [
        {"url": "/demo/pluviometro.jpg", "alt": "Pluviómetro en una estación meteorológica"},
        {"url": "/demo/estacion-meteorologica.jpg", "alt": "Estación meteorológica en un campo"},
        {"url": "/demo/nubes-de-lluvia.jpg", "alt": "Nubes de lluvia sobre una llanura"},
        {"url": "/demo/registro-de-lluvia.jpg", "alt": "Cuaderno de observación junto a una ventana con lluvia"},
    ]
    existing = {item.seed_key: item for item in db.session.scalars(
        select(News).where(News.seed_key.in_(keys))
    )}
    galleries = {featured_key: [gallery[0], *gallery[2:]], fixed_key: gallery}
    for key, images in galleries.items():
        if key in existing and not existing[key].gallery:
            existing[key].gallery = images
    fixed_sample = existing.get(fixed_key)
    if fixed_sample is not None and fixed_sample.cover_url == station_cover:
        fixed_sample.cover_url = fixed_cover
    has_pinned = db.session.scalar(select(News.id).where(News.pinned.is_(True)).limit(1)) is not None
    for index in range(1, 17):
        key = f"{prefix}-{index}"
        if key in existing:
            continue
        db.session.add(News(
            seed_key=key,
            title=f"Boletín meteorológico de muestra {index}",
            body="Publicación de prueba del Grupo de Pronóstico.\n\n"
                 "Esta noticia permite probar el listado, el detalle y el carrusel.",
            cover_url=fixed_cover if key == fixed_key else station_cover,
            gallery=galleries.get(key, []),
            author="Grupo de Pronóstico",
            created_at=datetime(2026, 12, 8, 12, tzinfo=timezone.utc) - timedelta(days=index - 1),
            featured=index in (1, 3),
            pinned=key == fixed_key and not has_pinned,
        ))
    db.session.commit()
    click.echo(f"Noticias de muestra agregadas: {len(keys - existing.keys())}")
