import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from src.core.database import db
from src.core.models import City, Forecast, User
from src.core.seeds.cities import seed_cities
from src.core.seeds.forecasts import seed_forecasts
from src.web import create_app
from src.web.config import DevelopmentConfig, ProductionConfig
from src.web.news import BUENOS_AIRES

NOW = datetime(2026, 12, 16, 12, 0, tzinfo=BUENOS_AIRES)
URL = "/api/v1/forecasts"


def make_slot(period, temperature=None):
    slot = {
        "period": period, "condition": "despejado",
        "wind": {"intensity": "leves", "direction": "sur"},
    }
    if temperature is not None:
        slot["temperature"] = temperature
    return slot


def make_payload(city_id, publication_date="2026-12-17", publication_time="07:45", split=False):
    temperatures = {"min": 12, "max": 24}
    if split:
        temperatures = {"min_urban": 12, "max_urban": 24, "min_suburban": 10, "max_suburban": 22}
    return {
        "city_id": city_id,
        "publication_date": publication_date,
        "publication_time": publication_time,
        "description": "Jornada templada.",
        "daily_temperatures": [{"day": day, **temperatures} for day in range(1, 5)],
        "days": [
            {"day": 1, "slots": [make_slot("manana", 15), make_slot("tarde", 22), make_slot("noche", 18)]},
            {"day": 2, "slots": [
                make_slot("madrugada", 12), make_slot("manana", 15),
                make_slot("tarde", 24), make_slot("noche", 18),
            ]},
            {"day": 3, "slots": [make_slot("madrugada_manana"), make_slot("tarde_noche")]},
            {"day": 4, "slots": [make_slot("madrugada_manana"), make_slot("tarde_noche")]},
        ],
    }


def first_slot(payload):
    return payload["days"][0]["slots"][0]


class ForecastsTest(unittest.TestCase):
    def setUp(self):
        with patch.object(DevelopmentConfig, "SQLALCHEMY_DATABASE_URI", "sqlite://"):
            self.app = create_app("development")
        self.app.config.update(TESTING=True)
        result = self.app.test_cli_runner().invoke(args=["db", "upgrade"])
        self.assertEqual(result.exit_code, 0, result.output or str(result.exception))
        with self.app.app_context():
            self.addCleanup(db.engine.dispose)
            now = datetime.now(timezone.utc)
            for name, email in (("María", "maria@example.test"), ("Juan", "juan@example.test")):
                user = User(first_name=name, last_name="Prueba", email=email, created_at=now, updated_at=now)
                user.set_password("local-test-password")
                db.session.add(user)
            seed_cities()
            self.cities = {city.name: city.id for city in City.query}
        self.set_now(NOW)
        self.public = self.app.test_client()
        self.client, self.headers = self.login("maria@example.test")

    def set_now(self, now):
        patcher = patch("src.web.api.forecasts.local_now", return_value=now)
        patcher.start()
        self.addCleanup(patcher.stop)

    def login(self, email):
        client = self.app.test_client()
        response = client.post("/api/v1/auth/login", json={"email": email, "password": "local-test-password"})
        self.assertEqual(response.status_code, 200)
        return client, {"X-CSRF-Token": response.json["csrf_token"]}

    def create(self, payload=None, status=201, **options):
        payload = payload or make_payload(self.cities["Tandil"], **options)
        response = self.client.post(URL, json=payload, headers=self.headers)
        self.assertEqual(response.status_code, status, response.json)
        return response.json

    def public_items(self, query=""):
        return self.public.get(f"{URL}/public{query}").json["items"]

    def test_create_and_read(self):
        created = self.create()
        self.assertEqual(created["status"], "unpublished")
        self.assertEqual(created["created_by"]["name"], "María Prueba")
        self.assertIsNone(created["updated_by"])
        self.assertIsNone(created["updated_at"])
        self.assertEqual(created["warnings"], [])
        self.assertEqual([day["date"] for day in created["days"]],
                         ["2026-12-17", "2026-12-18", "2026-12-19", "2026-12-20"])
        self.assertEqual(created["daily_temperatures"][0], {"day": 1, "min": 12, "max": 24})
        self.assertEqual(self.client.get(f"{URL}/{created['id']}").json, created)

    def test_private_routes_require_session_and_csrf(self):
        self.assertEqual(self.public.get(URL).status_code, 401)
        self.assertEqual(self.public.get(f"{URL}/1").status_code, 401)
        response = self.client.post(URL, json=make_payload(self.cities["Tandil"]))
        self.assertEqual(response.json["error"], "csrf_failed")

    def test_demo_mode_enters_as_forecaster_only_when_enabled(self):
        self.assertEqual(self.public.get("/api/v1/auth/me").status_code, 401)
        self.app.config["DEMO_WITHOUT_LOGIN"] = True
        me = self.public.get("/api/v1/auth/me").json
        self.assertEqual(me["role"], "PRONOSTICADOR")
        payload = make_payload(self.cities["Tandil"])
        self.assertEqual(self.public.post(URL, json=payload).json["error"], "csrf_failed")
        response = self.public.post(URL, json=payload, headers={"X-CSRF-Token": me["csrf_token"]})
        self.assertEqual(response.status_code, 201)
        self.assertFalse(ProductionConfig.DEMO_WITHOUT_LOGIN)

    def test_split_city_uses_both_zones(self):
        city = self.cities["La Plata"]
        fields = self.create(make_payload(city), status=422)["fields"]
        self.assertIn("daily_temperatures.1.min_urban", fields)
        payload = make_payload(city, split=True)
        first_slot(payload)["temperature"] = 10
        created = self.create(payload)
        self.assertEqual(created["daily_temperatures"][0]["min_suburban"], 10)

    def test_blocking_validations(self):
        cases = [
            (lambda p: p.pop("city_id"), "city_id"),
            (lambda p: p.update(city_id=9999), "city_id"),
            (lambda p: p.update(city_id=True), "city_id"),
            (lambda p: p.update(publication_date="20261217"), "publication_date"),
            (lambda p: p.update(publication_time="24:00"), "publication_time"),
            (lambda p: p.update(description="x" * 2001), "description"),
            (lambda p: p["daily_temperatures"].pop(), "daily_temperatures.4"),
            (lambda p: p["daily_temperatures"][2].pop("min"), "daily_temperatures.3.min"),
            (lambda p: p["daily_temperatures"][2].update(min=30), "daily_temperatures.3.min"),
            (lambda p: p["daily_temperatures"][2].update(max=10 ** 400), "daily_temperatures.3.max"),
            (lambda p: p["days"].pop(), "days.4"),
            (lambda p: p["days"][0]["slots"].pop(), "days.1.slots.noche"),
            (lambda p: p["days"][0]["slots"].append(make_slot("madrugada", 15)), "days.1.slots"),
            (lambda p: p["days"][0]["slots"].append(make_slot("tarde", 15)), "days.1.slots.tarde"),
            (lambda p: first_slot(p).update(condition="granizo"), "days.1.slots.manana.condition"),
            (lambda p: first_slot(p).update(condition="lloviznas"),
             "days.1.slots.manana.precipitation_probability"),
            (lambda p: first_slot(p).pop("temperature"), "days.1.slots.manana.temperature"),
            (lambda p: first_slot(p).update(temperature=25), "days.1.slots.manana.temperature"),
            (lambda p: first_slot(p)["wind"].pop("direction"), "days.1.slots.manana.wind.direction"),
            (lambda p: first_slot(p)["wind"].update(gusts_kmh="70"), "days.1.slots.manana.wind.gusts_kmh"),
        ]
        for number, (change, field) in enumerate(cases):
            with self.subTest(case=number, field=field):
                payload = make_payload(self.cities["Tandil"])
                change(payload)
                self.assertEqual(list(self.create(payload, status=422)["fields"]), [field])
        for body in ([], None, "texto"):
            response = self.client.post(URL, json=body, headers=self.headers)
            self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get(URL).json["total"], 0)

    def test_warnings_do_not_block(self):
        payload = make_payload(self.cities["Tandil"])
        payload["daily_temperatures"][2].update(min=-12, max=46)
        payload["days"][1]["slots"][3]["wind"]["gusts_kmh"] = 151
        first_slot(payload)["wind"]["gusts_kmh"] = -5
        created = self.create(payload)
        self.assertEqual({warning["code"] for warning in created["warnings"]},
                         {"low_temperature", "high_temperature", "high_gusts", "negative_gusts"})

    def test_warning_limits_are_exclusive(self):
        payload = make_payload(self.cities["Tandil"])
        payload["daily_temperatures"][2].update(min=-10, max=45)
        payload["days"][1]["slots"][3]["wind"]["gusts_kmh"] = 150
        self.assertEqual(self.create(payload)["warnings"], [])

    def test_edit_keeps_author_and_records_editor(self):
        created = self.create()
        client, headers = self.login("juan@example.test")
        payload = make_payload(self.cities["La Plata"], split=True)
        first_slot(payload).update(condition="lluvias", precipitation_probability="10-40")
        response = client.put(f"{URL}/{created['id']}", json=payload, headers=headers)
        self.assertEqual(response.status_code, 200, response.json)
        self.assertEqual(response.json["created_by"]["name"], "María Prueba")
        self.assertEqual(response.json["updated_by"]["name"], "Juan Prueba")
        self.assertIsNotNone(response.json["updated_at"])
        self.assertEqual(response.json["city"]["name"], "La Plata")
        self.assertNotIn("min", response.json["daily_temperatures"][0])
        self.assertEqual(response.json["days"][0]["slots"][0]["precipitation_probability"], "10-40")

    def test_failed_edit_leaves_forecast_unchanged(self):
        created = self.create()
        payload = make_payload(self.cities["Tandil"])
        payload["days"].pop()
        response = self.client.put(f"{URL}/{created['id']}", json=payload, headers=self.headers)
        self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get(f"{URL}/{created['id']}").json, created)

    def test_published_forecast_cannot_be_edited(self):
        created = self.create(publication_date="2026-12-16", publication_time="12:00")
        self.assertEqual(created["status"], "published")
        response = self.client.put(
            f"{URL}/{created['id']}", json=make_payload(self.cities["Tandil"]), headers=self.headers
        )
        self.assertEqual((response.status_code, response.json["error"]), (409, "already_published"))

    def test_delete_is_logical_and_hides_forecast(self):
        created = self.create(publication_date="2026-12-16")
        path = f"{URL}/{created['id']}"
        self.assertEqual(self.client.delete(path, headers=self.headers).status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(self.client.delete(path, headers=self.headers).status_code, 404)
        self.assertEqual(self.client.get(URL).json["total"], 0)
        self.assertEqual(self.public_items(), [])
        with self.app.app_context():
            self.assertIsNotNone(db.session.get(Forecast, created["id"]).deleted_at)

    def test_list_is_paginated_by_publication(self):
        for day in ("2026-12-18", "2026-12-16", "2026-12-20"):
            self.create(publication_date=day)
        result = self.client.get(f"{URL}?per_page=2").json
        self.assertEqual([item["publication_date"] for item in result["items"]], ["2026-12-20", "2026-12-18"])
        self.assertEqual((result["total"], result["page"], result["per_page"]), (3, 1, 2))
        for query in ("page=0", "page=x", "per_page=16"):
            self.assertEqual(self.client.get(f"{URL}?{query}").status_code, 422)

    def test_publishes_automatically_at_its_time(self):
        self.create(publication_date="2026-12-16", publication_time="12:01")
        self.assertEqual(self.public_items(), [])
        self.set_now(NOW + timedelta(minutes=1))
        items = self.public_items()
        self.assertEqual(len(items), 1)
        self.assertNotIn("created_by", items[0])
        self.assertNotIn("updated_by", items[0])

    def test_public_shows_latest_per_city_and_filters(self):
        for day in ("2026-12-15", "2026-12-16", "2026-12-17"):
            self.create(publication_date=day)
        self.create(make_payload(self.cities["La Plata"], "2026-12-16", split=True))
        self.assertEqual(
            [(item["city"]["name"], item["publication_date"]) for item in self.public_items()],
            [("La Plata", "2026-12-16"), ("Tandil", "2026-12-16")],
        )
        query = f"?city={self.cities['Tandil']}&date="
        self.assertEqual(len(self.public_items(query + "2026-12-15")), 1)
        self.assertEqual(self.public_items(query + "2026-12-17"), [])
        self.assertEqual(self.public.get(f"{URL}/public{query}ayer").status_code, 422)
        # El 20/12 ya venció el del 16 (cubría hasta el 19) y sigue vigente el del 17.
        self.set_now(NOW + timedelta(days=4))
        self.assertEqual([item["publication_date"] for item in self.public_items()], ["2026-12-17"])

    def test_disabled_city_is_hidden(self):
        self.create(publication_date="2026-12-16")
        with self.app.app_context():
            db.session.get(City, self.cities["Tandil"]).enabled = False
            db.session.commit()
        self.assertEqual(self.public_items(), [])
        self.assertEqual(len(self.public.get("/api/v1/cities").json["items"]), 4)
        self.assertIn("city_id", self.create(status=422)["fields"])

    def test_city_seed_is_idempotent(self):
        with self.app.app_context():
            seed_cities()
            self.assertEqual(City.query.count(), 5)
            self.assertEqual([c.name for c in City.query.filter_by(splits_urban_suburban=True)], ["La Plata"])

    def test_forecast_seed_is_idempotent_and_valid(self):
        with self.app.app_context():
            seed_forecasts(NOW)
            seed_forecasts(NOW)
            self.assertEqual(Forecast.query.count(), 7)
        self.assertEqual(len(self.public_items()), 5)
        pending = [x for x in self.client.get(URL).json["items"] if x["status"] == "unpublished"]
        self.assertEqual({item["city"]["name"] for item in pending}, {"La Plata", "Tandil"})
        # Los datos de muestra cumplen las mismas reglas que una carga real.
        for item in self.public_items():
            payload = {**item, "city_id": item["city"]["id"]}
            self.assertEqual(self.create(payload)["warnings"], [])

    def test_forecast_seed_is_visible_before_usual_time(self):
        early = NOW.replace(hour=3)
        self.set_now(early)
        with self.app.app_context():
            seed_forecasts(early)
        self.assertEqual(len(self.public_items()), 5)


if __name__ == "__main__":
    unittest.main()
