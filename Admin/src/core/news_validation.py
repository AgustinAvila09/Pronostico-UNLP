"""Validate and normalize the input shared by news creation and editing."""

from dataclasses import dataclass
from html.parser import HTMLParser
from io import BytesIO
from typing import BinaryIO, Mapping

import nh3
import regex
from PIL import Image, ImageOps, UnidentifiedImageError

IMAGE_SIZE = (800, 800)
IMAGE_FORMATS = ("JPEG", "PNG", "WEBP")
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
MAX_BODY_LENGTH = 50_000
MAX_GALLERY = 5
BODY_TAGS = {
    "p", "div", "br", "b", "strong", "i", "em", "u", "h2",
    "ul", "ol", "li", "blockquote",
}
BLOCK_TAGS = {"p", "div", "br", "h2", "ul", "ol", "li", "blockquote"}


class NewsValidationError(ValueError):
    def __init__(self, fields: dict[str, str]):
        super().__init__("Revisá los datos de la noticia.")
        self.fields = fields


@dataclass(frozen=True)
class GalleryImage:
    alt: str
    jpeg: bytes | None = None
    existing_index: int | None = None


@dataclass(frozen=True)
class NewsInput:
    title: str
    body_html: str
    body: str
    cover_jpeg: bytes | None
    gallery: tuple[GalleryImage, ...]


class BodyText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def text(self):
        return "\n\n".join(
            line for part in "".join(self.parts).splitlines()
            if (line := " ".join(part.split()))
        )


def summarize_news(body: str, limit: int = 150) -> str:
    text = " ".join(body.split())
    if len(text) <= limit:
        return text
    # Contamos grafemas completos, igual que en el carrusel del portal.
    cut = 0
    for count, match in enumerate(regex.finditer(r"\X", text), start=1):
        if count == limit:
            cut = match.start()
        if count > limit:
            return text[:cut].rstrip() + "…"
    return text


def normalize_news_image(stream: BinaryIO) -> bytes:
    payload = stream.read(MAX_IMAGE_BYTES + 1)
    if len(payload) > MAX_IMAGE_BYTES:
        raise ValueError("La imagen supera los 10 MiB.")

    try:
        with Image.open(BytesIO(payload), formats=IMAGE_FORMATS) as source:
            if source.width * source.height > MAX_IMAGE_PIXELS:
                raise ValueError("La imagen supera los 25 megapíxeles.")
            if getattr(source, "is_animated", False):
                raise ValueError("Elegí una imagen estática.")
            with ImageOps.exif_transpose(source) as oriented:
                with oriented.convert("RGBA") as rgba:
                    with ImageOps.fit(rgba, IMAGE_SIZE, Image.Resampling.LANCZOS) as cropped:
                        output = BytesIO()
                        with Image.new("RGB", IMAGE_SIZE, "white") as flattened:
                            flattened.paste(cropped, mask=cropped.getchannel("A"))
                            flattened.save(output, format="JPEG", quality=90)
                        return output.getvalue()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError("El archivo debe ser una imagen JPG, PNG o WebP válida.") from error


def _image_part(files, name, field, errors):
    stream = files.get(name)
    if stream is None:
        errors[field] = "Falta el archivo de la imagen."
        return None
    try:
        return normalize_news_image(stream)
    except ValueError as error:
        errors[field] = str(error)
        return None


def validate_news_input(
    data: object,
    files: Mapping[str, BinaryIO],
    *,
    has_existing_cover: bool = False,
    existing_gallery_size: int = 0,
) -> NewsInput:
    if not isinstance(data, dict):
        raise NewsValidationError({"data": "Enviá un objeto JSON."})

    errors = {}
    raw_title = data.get("title")
    title = raw_title.strip() if isinstance(raw_title, str) else ""
    if not title or len(title) > 200:
        errors["title"] = "Ingresá un título de 1 a 200 caracteres."

    raw_body = data.get("body_html")
    body_html = body = ""
    if not isinstance(raw_body, str) or len(raw_body) > MAX_BODY_LENGTH:
        errors["body_html"] = "Ingresá un cuerpo de hasta 50.000 caracteres de HTML."
    else:
        body_html = nh3.clean(
            raw_body,
            tags=BODY_TAGS,
            attributes={},
            clean_content_tags={"script", "style", "iframe", "object", "svg", "template"},
        )
        parser = BodyText()
        parser.feed(body_html)
        parser.close()
        body = parser.text()
        if not body:
            errors["body_html"] = "Ingresá el contenido de la noticia."

    cover = None
    if "cover" in files or not has_existing_cover:
        cover = _image_part(files, "cover", "cover", errors)

    raw_gallery = data.get("gallery")
    gallery = []
    used_files = {"cover"}
    if not isinstance(raw_gallery, list) or len(raw_gallery) > MAX_GALLERY:
        errors["gallery"] = "Enviá una lista de hasta cinco imágenes."
    else:
        for position, image in enumerate(raw_gallery):
            field = f"gallery.{position}"
            if not isinstance(image, dict) or ("file" in image) == ("existing_index" in image):
                errors[field] = "Indicá un archivo nuevo o una imagen existente."
                continue
            alt = image.get("alt")
            if not isinstance(alt, str):
                errors[f"{field}.alt"] = "Enviá un texto alternativo."
                continue

            if "file" in image:
                name = image["file"]
                if not isinstance(name, str) or not name or name in used_files:
                    errors[f"{field}.file"] = "Indicá una parte de archivo distinta para cada imagen."
                    continue
                used_files.add(name)
                jpeg = _image_part(files, name, f"{field}.file", errors)
                if jpeg is not None:
                    gallery.append(GalleryImage(alt=alt.strip(), jpeg=jpeg))
            else:
                index = image["existing_index"]
                if type(index) is not int or not 0 <= index < existing_gallery_size:
                    errors[f"{field}.existing_index"] = "La imagen no pertenece a esta noticia."
                    continue
                gallery.append(GalleryImage(alt=alt.strip(), existing_index=index))

    if errors:
        raise NewsValidationError(errors)
    return NewsInput(title, body_html, body, cover, tuple(gallery))
