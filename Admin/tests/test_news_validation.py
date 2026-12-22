import unittest
from io import BytesIO

from PIL import Image

from src.core.news_validation import NewsValidationError, summarize_news, validate_news_input


def png():
    stream = BytesIO()
    with Image.new("RGBA", (1200, 800), (0, 0, 0, 0)) as image:
        image.save(stream, "PNG")
    stream.seek(0)
    return stream


class NewsInputTest(unittest.TestCase):
    def test_creation_cleans_body_and_normalizes_real_image(self):
        data = {
            "title": "  Lluvias en la región  ",
            "body_html": '<p onclick="alert(1)"><strong>Lluvia</strong> prevista</p>'
                         "<script>alert(1)</script><p>Para la tarde.</p>",
            "gallery": [{"file": "photo", "alt": " Pluviómetro "}],
        }
        result = validate_news_input(data, {"cover": png(), "photo": png()})
        self.assertEqual(result.title, "Lluvias en la región")
        self.assertEqual(result.body_html, "<p><strong>Lluvia</strong> prevista</p><p>Para la tarde.</p>")
        self.assertEqual(result.body, "Lluvia prevista\n\nPara la tarde.")
        self.assertEqual(result.gallery[0].alt, "Pluviómetro")
        for image in (result.cover_jpeg, result.gallery[0].jpeg):
            with Image.open(BytesIO(image)) as normalized:
                self.assertEqual((normalized.format, normalized.size), ("JPEG", (800, 800)))
                self.assertEqual(normalized.getpixel((0, 0)), (255, 255, 255))

    def test_missing_title_empty_body_and_invalid_cover_are_reported_together(self):
        with self.assertRaises(NewsValidationError) as context:
            validate_news_input(
                {"title": " ", "body_html": "<p>&nbsp;</p><script>ignore()</script>", "gallery": []},
                {"cover": BytesIO(b"not an image")},
            )
        self.assertEqual(set(context.exception.fields), {"title", "body_html", "cover"})

    def test_edit_can_keep_existing_cover_and_gallery_item(self):
        data = {
            "title": "Actualización",
            "body_html": "<p>Nuevo contenido.</p>",
            "gallery": [{"existing_index": 1, "alt": ""}],
        }
        result = validate_news_input(data, {}, has_existing_cover=True, existing_gallery_size=2)
        self.assertIsNone(result.cover_jpeg)
        self.assertEqual(result.gallery[0].existing_index, 1)
        with self.assertRaises(NewsValidationError) as context:
            validate_news_input(data, {}, has_existing_cover=True, existing_gallery_size=1)
        self.assertIn("gallery.0.existing_index", context.exception.fields)

    def test_gallery_limit_and_required_cover_are_enforced(self):
        with self.assertRaises(NewsValidationError) as context:
            validate_news_input({"title": "Noticia", "body_html": "Texto", "gallery": [{}] * 6}, {})
        self.assertEqual(set(context.exception.fields), {"cover", "gallery"})

    def test_summary_normalizes_whitespace_and_includes_ellipsis_in_limit(self):
        self.assertEqual(summarize_news("Lluvia\n\n intensa"), "Lluvia intensa")
        self.assertEqual(summarize_news("a" * 151), "a" * 149 + "…")

    def test_summary_keeps_combined_characters_intact(self):
        for symbol in ("🌧️", "🇦🇷", "👩🏽‍🔬", "a\u0301"):
            with self.subTest(symbol=symbol):
                exact = "a" * 149 + symbol
                self.assertEqual(summarize_news(exact), exact)
                self.assertEqual(summarize_news(exact + "b"), "a" * 149 + "…")
                prefix = "a" * 148 + symbol
                self.assertEqual(summarize_news(prefix + "bc"), prefix + "…")
