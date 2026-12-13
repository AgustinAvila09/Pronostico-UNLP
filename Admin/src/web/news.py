import json
import re
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import click
from flask import Blueprint, current_app, g, jsonify, request, send_from_directory, url_for
from flask.cli import with_appcontext
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import UnsupportedMediaType

from src.core.database import db
from src.core.news import News
from src.core.news_validation import (
    MAX_GALLERY,
    MAX_IMAGE_BYTES,
    NewsInput,
    NewsValidationError,
    summarize_news,
    validate_news_input,
)
from src.web.auth import permiso_requerido
from src.web.errors import error_response

news_api = Blueprint("news", __name__, url_prefix="/api/v1/news")
news_media = Blueprint("news_media", __name__, url_prefix="/media/news")

try:
    BUENOS_AIRES = ZoneInfo("America/Argentina/Buenos_Aires")
except ZoneInfoNotFoundError:
    BUENOS_AIRES = timezone(timedelta(hours=-3))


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


def serialize_detail(item):
    return {
        **serialize_card(item),
        "body": item.body,
        "body_html": item.body_html,
        "gallery": item.gallery,
        "updated_by": item.updated_by,
        "updated_at": format_date(item.updated_at),
    }


def media_root():
    configured_root = current_app.config["NEWS_MEDIA_ROOT"]
    return Path(configured_root) if configured_root else Path(current_app.instance_path) / "media" / "news"


@news_media.get("/<uuid:directory>/<filename>")
def get_image(directory, filename):
    return send_from_directory(
        media_root().resolve() / str(directory), filename, mimetype="image/jpeg",
    )


def read_news_form(item: News | None = None) -> NewsInput:
    upload_limit = (MAX_GALLERY + 1) * MAX_IMAGE_BYTES + 1024 * 1024
    configured_limit = request.max_content_length
    request.max_content_length = upload_limit if configured_limit is None else min(configured_limit, upload_limit)
    if request.mimetype != "multipart/form-data":
        raise UnsupportedMediaType("Enviá un formulario multipart.")

    data_parts = request.form.getlist("data")
    if len(data_parts) != 1:
        raise NewsValidationError({"data": "Enviá una sola parte JSON llamada data."})
    try:
        data = json.loads(data_parts[0])
    except ValueError as error:
        raise NewsValidationError({"data": "El JSON de la noticia no es válido."}) from error
    if any(len(files) != 1 for _, files in request.files.lists()):
        raise NewsValidationError({"files": "Enviá un solo archivo por parte."})
    return validate_news_input(
        data, request.files,
        has_existing_cover=bool(item and item.cover_url),
        existing_gallery_size=len(item.gallery) if item else 0,
    )


def remove_unused_media(urls):
    directories = set()
    for url in urls:
        match = re.fullmatch(r"/media/news/([a-f0-9-]{36})/(cover\.jpg|gallery-[0-4]\.jpg)", url)
        if match:
            path = media_root() / match[1] / match[2]
            try:
                path.unlink(missing_ok=True)
                directories.add(path.parent)
            except OSError:
                current_app.logger.exception("No se pudo retirar una imagen reemplazada.")
    for directory in directories:
        try:
            if not any(directory.iterdir()):
                directory.rmdir()
        except FileNotFoundError:
            pass
        except OSError:
            current_app.logger.exception("No se pudo retirar un directorio de imágenes vacío.")


def save_news(item: News, news_input: NewsInput, *, creating: bool):
    old_urls = {image["url"] for image in item.gallery}
    if not creating:
        old_urls.add(item.cover_url)
    directory = uuid4()
    destination = media_root() / str(directory)
    images = {}
    cover_url = item.cover_url
    if news_input.cover_jpeg is not None:
        images["cover.jpg"] = news_input.cover_jpeg
        cover_url = url_for("news_media.get_image", directory=directory, filename="cover.jpg")
    gallery = []
    for index, image in enumerate(news_input.gallery):
        if image.existing_index is not None:
            image_url = item.gallery[image.existing_index]["url"]
        else:
            filename = f"gallery-{index}.jpg"
            images[filename] = image.jpeg
            image_url = url_for("news_media.get_image", directory=directory, filename=filename)
        gallery.append({"url": image_url, "alt": image.alt})

    now = datetime.now(timezone.utc)
    actor = f"{g.user.first_name} {g.user.last_name}".strip()
    item.title = news_input.title
    item.body = news_input.body
    item.body_html = news_input.body_html
    item.cover_url = cover_url
    item.gallery = gallery
    if creating:
        item.author = actor
        item.created_at = now
    else:
        item.updated_by = actor
        item.updated_at = now

    try:
        with ExitStack() as cleanup:
            if images:
                destination.mkdir(parents=True)
                cleanup.callback(destination.rmdir)
                # Si falla el guardado, se retiran solo los archivos de esta solicitud.
                for filename, content in images.items():
                    path = destination / filename
                    cleanup.callback(path.unlink, missing_ok=True)
                    path.write_bytes(content)
            db.session.add(item)
            db.session.flush()
            response = jsonify(serialize_detail(item))
            if creating:
                response.headers["Location"] = url_for("news.get_news", news_id=item.id)
            db.session.commit()
            cleanup.pop_all()
    except (OSError, SQLAlchemyError):
        db.session.rollback()
        current_app.logger.exception("No se pudo guardar la noticia.")
        return error_response("internal_server_error", "No se pudo guardar la noticia.", 500)
    # Las imágenes anteriores siguen siendo accesibles hasta confirmar la edición.
    remove_unused_media(old_urls - {cover_url, *(image["url"] for image in gallery)})
    return response, 201 if creating else 200


@news_api.post("")
@permiso_requerido("news_create")
def create_news():
    try:
        news_input = read_news_form()
    except NewsValidationError as error:
        return error_response("validation_error", str(error), 422, error.fields)
    return save_news(News(gallery=[]), news_input, creating=True)


@news_api.put("/<int:news_id>")
@permiso_requerido("news_update")
def update_news(news_id):
    item = db.session.get(News, news_id, with_for_update=True) if news_id <= 2_147_483_647 else None
    if item is None:
        return error_response("not_found", "La noticia no está disponible.", 404)
    try:
        news_input = read_news_form(item)
    except NewsValidationError as error:
        return error_response("validation_error", str(error), 422, error.fields)
    return save_news(item, news_input, creating=False)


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
        return error_response("validation_error", "Revisá los parámetros.", 422, fields)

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
        return error_response("not_found", "La noticia no está disponible.", 404)
    return jsonify(serialize_detail(item))


def read_flag(field):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or type(payload.get(field)) is not bool:
        raise NewsValidationError({field: "Enviá true o false."})
    return payload


def lock_news(news_id):
    return db.session.get(News, news_id, with_for_update=True) if news_id <= 2_147_483_647 else None


@news_api.patch("/<int:news_id>/featured")
@permiso_requerido("news_featured")
def update_featured(news_id):
    try:
        payload = read_flag("featured")
    except NewsValidationError as error:
        return error_response("validation_error", str(error), 422, error.fields)
    item = lock_news(news_id)
    if item is None:
        return error_response("not_found", "La noticia no está disponible.", 404)
    item.featured = payload["featured"]
    response = jsonify(serialize_detail(item))
    db.session.commit()
    return response


def pinned_conflict(current):
    return error_response(
        "pinned_conflict", "Confirmá el cambio de la noticia fija.", 409,
        {"pinned_id": current.id if current else None, "pinned_title": current.title if current else None},
    )


@news_api.patch("/<int:news_id>/pinned")
@permiso_requerido("news_pinned")
def update_pinned(news_id):
    try:
        payload = read_flag("pinned")
        replace_id = payload.get("replace_pinned_id")
        if "replace_pinned_id" in payload and (
            not payload["pinned"] or type(replace_id) is not int or not 1 <= replace_id <= 2_147_483_647
        ):
            raise NewsValidationError({"replace_pinned_id": "Enviá el ID válido de la fija a reemplazar."})
    except NewsValidationError as error:
        return error_response("validation_error", str(error), 422, error.fields)

    if db.session.get_bind().dialect.name == "postgresql":
        # Serializa los cambios de la noticia fija, incluso si todavía no hay ninguna.
        db.session.execute(text("SELECT pg_advisory_xact_lock(252013, 1)"))
    item = lock_news(news_id)
    if item is None:
        return error_response("not_found", "La noticia no está disponible.", 404)
    try:
        if payload["pinned"] and not item.pinned:
            current = db.session.scalar(select(News).where(News.pinned.is_(True)).with_for_update())
            if (current.id if current else None) != replace_id:
                return pinned_conflict(current)
            if current:
                current.pinned = False
                # Libera el índice único antes de marcar la nueva fija.
                db.session.flush()
        item.pinned = payload["pinned"]
        response = jsonify(serialize_detail(item))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return pinned_conflict(db.session.scalar(select(News).where(News.pinned.is_(True))))
    return response


@news_api.delete("/<int:news_id>")
@permiso_requerido("news_destroy")
def delete_news(news_id):
    item = lock_news(news_id)
    if item is None:
        return error_response("not_found", "La noticia no está disponible.", 404)
    urls = {item.cover_url, *(image["url"] for image in item.gallery)}
    db.session.delete(item)
    db.session.commit()
    remove_unused_media(urls)
    return "", 204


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
