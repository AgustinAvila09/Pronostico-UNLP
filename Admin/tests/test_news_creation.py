import json
import unittest
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PIL import Image
from sqlalchemy.exc import SQLAlchemyError

from src.core.database import db
from src.core.models import User
from src.web import create_app
from src.web.config import DevelopmentConfig


def make_image():
    stream = BytesIO()
    with Image.new("RGB", (1000, 800)) as image:
        image.save(stream, "PNG")
    stream.seek(0)
    return stream, "sample.png"


class NewsCreationTest(unittest.TestCase):
    def setUp(self):
        self.media = Path(self.enterContext(TemporaryDirectory()))
        with patch.object(DevelopmentConfig, "SQLALCHEMY_DATABASE_URI", "sqlite://"):
            self.app = create_app("development")
        self.app.config.update(TESTING=True, NEWS_MEDIA_ROOT=str(self.media))
        result = self.app.test_cli_runner().invoke(args=["db", "upgrade"])
        self.assertEqual(result.exit_code, 0, result.output or str(result.exception))
        with self.app.app_context():
            self.addCleanup(db.engine.dispose)
            now = datetime.now(timezone.utc)
            user = User(
                first_name="María", last_name="González", email="maria@example.test",
                created_at=now, updated_at=now,
            )
            user.set_password("local-test-password")
            editor = User(
                first_name="Juan", last_name="Pérez", email="juan@example.test",
                role=User.ROLE_ADMIN, created_at=now, updated_at=now,
            )
            editor.set_password("local-test-password")
            db.session.add_all([user, editor])
            db.session.commit()
        self.client = self.app.test_client()

    def login(self, email="maria@example.test"):
        response = self.client.post("/api/v1/auth/login", json={
            "email": email, "password": "local-test-password",
        })
        self.assertEqual(response.status_code, 200)
        return {"X-CSRF-Token": response.json["csrf_token"]}

    def post_news(self, headers=None):
        return self.client.post("/api/v1/news", headers=headers, data={
            "data": json.dumps({
                "title": "Pronóstico de lluvias",
                "body_html": "<p><strong>Lluvia</strong> prevista.</p>",
                "gallery": [{"file": "photo", "alt": "Nubes"}],
                "author": "Nombre enviado por el cliente",
            }),
            "cover": make_image(),
            "photo": make_image(),
        })

    def test_creates_public_news_with_images_and_authenticated_author(self):
        response = self.post_news(self.login())
        self.assertEqual(response.status_code, 201, response.json)
        item = response.json
        self.assertEqual(item["author"], "María González")
        self.assertEqual(item["body_html"], "<p><strong>Lluvia</strong> prevista.</p>")
        self.assertIsNone(item["updated_by"])
        self.assertIsNone(item["updated_at"])

        public = self.app.test_client()
        self.assertEqual(public.get(response.headers["Location"]).json, item)
        self.assertEqual(public.get("/api/v1/news").json["items"][0]["id"], item["id"])
        for url in [item["cover_url"], item["gallery"][0]["url"]]:
            with public.get(url) as image_response:
                self.assertEqual(image_response.status_code, 200)
                with Image.open(BytesIO(image_response.data)) as image:
                    self.assertEqual((image.format, image.size), ("JPEG", (800, 800)))

    def test_requires_session_csrf_and_valid_input(self):
        self.assertEqual(self.post_news().status_code, 401)
        headers = self.login()
        self.assertEqual(self.post_news().json["error"], "csrf_failed")
        response = self.client.post("/api/v1/news", data={"data": "invalid"},
                                    headers=headers, content_type="multipart/form-data")
        self.assertEqual(response.status_code, 422)
        self.assertIn("data", response.json["fields"])
        self.assertEqual(list(self.media.iterdir()), [])

    def test_removes_files_if_commit_fails(self):
        headers = self.login()
        with (
            patch.object(db.session, "commit", side_effect=SQLAlchemyError("test failure")),
            patch.object(self.app.logger, "exception"),
        ):
            response = self.post_news(headers)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(list(self.media.iterdir()), [])
        self.assertEqual(self.client.get("/api/v1/news").json["total"], 0)

    def test_other_user_updates_news_preserving_author_and_selected_images(self):
        created = self.post_news(self.login())
        original = created.json
        location = created.headers["Location"]
        headers = self.login("juan@example.test")
        updated = self.client.put(location, headers=headers, data={
            "data": json.dumps({
                "title": "Pronóstico actualizado",
                "body_html": "<p><em>Lluvia</em> por la tarde.</p>",
                "gallery": [{"existing_index": 0, "alt": "Nuevo texto alternativo"}],
            }),
        }, content_type="multipart/form-data")
        self.assertEqual(updated.status_code, 200, updated.json)
        item = updated.json
        self.assertEqual(item["author"], original["author"])
        self.assertEqual(item["created_at"], original["created_at"])
        self.assertEqual(item["cover_url"], original["cover_url"])
        self.assertEqual(item["gallery"], [{
            "url": original["gallery"][0]["url"], "alt": "Nuevo texto alternativo",
        }])
        self.assertEqual(item["updated_by"], "Juan Pérez")
        self.assertIsNotNone(item["updated_at"])
        self.assertEqual(item["body_html"], "<p><em>Lluvia</em> por la tarde.</p>")
        self.assertEqual(self.app.test_client().get(location).json, item)

    def test_replaces_cover_and_removes_old_gallery_only_after_success(self):
        headers = self.login()
        created = self.post_news(headers)
        original = created.json
        location = created.headers["Location"]

        def replace_images():
            return self.client.put(location, headers=headers, data={
                "data": json.dumps({"title": "Nueva portada", "body_html": "Actualización", "gallery": []}),
                "cover": make_image(),
            })

        with (
            patch.object(db.session, "commit", side_effect=SQLAlchemyError("test failure")),
            patch.object(self.app.logger, "exception"),
        ):
            self.assertEqual(replace_images().status_code, 500)
        self.assertEqual(self.client.get(location).json, original)
        self.assertEqual(len(list(self.media.iterdir())), 1)

        updated = replace_images()
        self.assertEqual(updated.status_code, 200, updated.json)
        self.assertNotEqual(updated.json["cover_url"], original["cover_url"])
        self.assertEqual(updated.json["gallery"], [])
        self.assertEqual(self.client.get(original["cover_url"]).status_code, 404)
        self.assertEqual(self.client.get(original["gallery"][0]["url"]).status_code, 404)
        with self.client.get(updated.json["cover_url"]) as response:
            self.assertEqual(response.status_code, 200)

    def test_update_requires_session_and_reports_missing_news(self):
        public = self.app.test_client()
        self.assertEqual(public.put("/api/v1/news/999").status_code, 401)
        headers = self.login()
        self.assertEqual(self.client.put("/api/v1/news/999").json["error"], "csrf_failed")
        self.assertEqual(self.client.put("/api/v1/news/999", headers=headers).status_code, 404)

    def test_featured_and_physical_deletion_by_forecaster(self):
        headers = self.login()
        created = self.post_news(headers)
        location = created.headers["Location"]
        self.assertEqual(self.client.patch(location + "/pinned", headers=headers,
                                           json={"pinned": True}).status_code, 403)
        for featured in (True, False):
            response = self.client.patch(location + "/featured", headers=headers, json={"featured": featured})
            self.assertEqual(response.status_code, 200)
            self.assertIs(response.json["featured"], featured)
            self.assertEqual(self.client.get("/api/v1/news?featured=true").json["total"], int(featured))
        self.assertEqual(self.client.delete(location).json["error"], "csrf_failed")
        self.assertEqual(self.client.delete(location, headers=headers).status_code, 204)
        self.assertEqual(self.client.get(location).status_code, 404)
        self.assertEqual(self.client.get("/api/v1/news").json["total"], 0)
        self.assertEqual(list(self.media.iterdir()), [])

    def test_pinning_requires_confirmation_of_the_current_article(self):
        headers = self.login("juan@example.test")
        articles = [self.post_news(headers) for _ in range(3)]

        def pin(index, **payload):
            return self.client.patch(articles[index].headers["Location"] + "/pinned",
                                     headers=headers, json={"pinned": True, **payload})

        first_id, second_id, third_id = [article.json["id"] for article in articles]
        self.assertEqual(pin(0).status_code, 200)
        conflict = pin(1)
        self.assertEqual(conflict.status_code, 409)
        self.assertEqual(conflict.json["fields"]["pinned_id"], first_id)
        self.assertEqual(pin(1, replace_pinned_id=first_id).status_code, 200)
        stale = pin(2, replace_pinned_id=first_id)
        self.assertEqual(stale.status_code, 409)
        self.assertEqual(stale.json["fields"]["pinned_id"], second_id)
        self.assertEqual(pin(2, replace_pinned_id=second_id).status_code, 200)
        pinned = self.client.get("/api/v1/news?pinned=true").json
        self.assertEqual([item["id"] for item in pinned["items"]], [third_id])
        response = self.client.patch(articles[2].headers["Location"] + "/pinned",
                                     headers=headers, json={"pinned": False})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/v1/news?pinned=true").json["total"], 0)
