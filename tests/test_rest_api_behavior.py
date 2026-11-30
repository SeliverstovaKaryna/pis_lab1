import json
from datetime import date, timedelta
from io import BytesIO
from unittest.mock import patch
from pathlib import Path
import sys
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


from src.app.main import create_app


class RestApiBehaviorTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app(today=date(2026, 11, 15))

    def request(self, method, path, body=None, token=None, accept=None):
        response_status = None
        response_headers = {}
        payload = b"" if body is None else json.dumps(body).encode("utf-8")

        def start_response(status, headers):
            nonlocal response_status, response_headers
            response_status = int(status.split()[0])
            response_headers = dict(headers)

        environ = {
            "REQUEST_METHOD": method,
            "PATH_INFO": path.split("?", 1)[0],
            "QUERY_STRING": path.split("?", 1)[1] if "?" in path else "",
            "CONTENT_LENGTH": str(len(payload)),
            "CONTENT_TYPE": "application/json",
            "wsgi.input": BytesIO(payload),
        }
        if token:
            environ["HTTP_AUTHORIZATION"] = f"Bearer {token}"
        if accept:
            environ["HTTP_ACCEPT"] = accept

        chunks = list(self.app(environ, start_response))
        raw_body = b"".join(chunks).decode("utf-8")
        try:
            parsed_body = None if raw_body == "" else json.loads(raw_body)
        except json.JSONDecodeError:
            parsed_body = raw_body
        return response_status, response_headers, parsed_body

    def register_and_login(self, login="user12345", password="secret-password"):
        status, _, user = self.request("POST", "/api/v1/auth/register", {
            "login": login,
            "password": password,
        })
        self.assertEqual(status, 201)

        status, _, token_body = self.request("POST", "/api/v1/auth/login", {
            "login": login,
            "password": password,
        })
        self.assertEqual(status, 200)
        return user, token_body["access_token"]

    def create_entry(self, token, exercise_id="EX-001", minutes=30, performed_date="2026-11-15", notes="Morning run"):
        return self.request("POST", "/api/v1/activity-entries", {
            "exercise_id": exercise_id,
            "duration_minutes": minutes,
            "performed_date": performed_date,
            "notes": notes,
        }, token=token)

    def test_api_index_is_public_and_auth_forms_explain_post_method(self):
        index_status, _, index_body = self.request("GET", "/api/v1")
        register_get_status, _, register_get_body = self.request("GET", "/api/v1/auth/register")

        self.assertEqual(index_status, 200)
        self.assertEqual(index_body["status"], "running")
        self.assertEqual(index_body["public_endpoints"][0]["method"], "POST")
        self.assertEqual(register_get_status, 405)
        self.assertEqual(register_get_body["error"]["code"], "METHOD_NOT_ALLOWED")
        self.assertEqual(register_get_body["error"]["details"][0]["reason"], "use_post")

    def test_browser_links_render_html_ui_without_breaking_private_json_api(self):
        index_html_status, index_headers, index_html = self.request(
            "GET",
            "/api/v1",
            accept="text/html",
        )
        register_html_status, register_headers, register_html = self.request(
            "GET",
            "/api/v1/auth/register",
            accept="text/html",
        )
        exercise_html_status, exercise_headers, exercise_html = self.request(
            "GET",
            "/api/v1/exercises",
            accept="text/html",
        )
        entries_html_status, entries_headers, entries_html = self.request(
            "GET",
            "/api/v1/activity-entries",
            accept="text/html",
        )
        json_status, _, json_body = self.request("GET", "/api/v1/activity-entries")

        self.assertEqual(index_html_status, 200)
        self.assertIn("text/html", index_headers["Content-Type"])
        self.assertIn("Sports Activity Control", index_html)
        self.assertEqual(register_html_status, 200)
        self.assertIn("text/html", register_headers["Content-Type"])
        self.assertIn("Create account", register_html)
        self.assertEqual(exercise_html_status, 200)
        self.assertIn("text/html", exercise_headers["Content-Type"])
        self.assertIn("Exercise Catalog", exercise_html)
        self.assertIn("Calories", exercise_html)
        self.assertEqual(entries_html_status, 200)
        self.assertIn("text/html", entries_headers["Content-Type"])
        self.assertIn("Activity Entries", entries_html)
        self.assertIn("Calories", entries_html)
        self.assertEqual(json_status, 401)
        self.assertEqual(json_body["error"]["code"], "UNAUTHORIZED")

    def test_auth_register_login_and_current_user(self):
        user, token = self.register_and_login()

        self.assertEqual(user["login"], "user12345")
        self.assertNotIn("password", user)
        self.assertNotIn("password_hash", user)
        self.assertTrue(token)

        status, _, current_user = self.request("GET", "/api/v1/users/me", token=token)

        self.assertEqual(status, 200)
        self.assertEqual(current_user["id"], user["id"])

    def test_auth_hashes_passwords_and_rejects_tampered_tokens(self):
        user, token = self.register_and_login(password="plain-password")
        stored_user = self.app.users_by_id[user["id"]]
        tampered_token = token[:-1] + ("a" if token[-1] != "a" else "b")

        status, _, body = self.request("GET", "/api/v1/users/me", token=tampered_token)

        self.assertNotEqual(stored_user["password_hash"], "plain-password")
        self.assertTrue(stored_user["password_hash"].startswith("pbkdf2_sha256$"))
        self.assertEqual(status, 401)
        self.assertEqual(body["error"]["code"], "UNAUTHORIZED")

    def test_create_app_uses_configured_timezone_for_current_date(self):
        timezone_now = datetime_like(2026, 11, 16)
        with patch.dict("os.environ", {"APP_TIMEZONE": "Europe/Kyiv"}):
            with patch("src.app.config.datetime", timezone_now):
                app = create_app()

        self.assertEqual(app.today, date(2026, 11, 16))

    def test_auth_rejects_duplicate_login_bad_login_and_missing_token(self):
        self.register_and_login()

        duplicate_status, _, duplicate_body = self.request("POST", "/api/v1/auth/register", {
            "login": "user12345",
            "password": "another-password",
        })
        bad_login_status, _, bad_login_body = self.request("POST", "/api/v1/auth/login", {
            "login": "user12345",
            "password": "wrong-password",
        })
        private_status, _, private_body = self.request("GET", "/api/v1/users/me")

        self.assertEqual(duplicate_status, 409)
        self.assertEqual(duplicate_body["error"]["code"], "CONFLICT")
        self.assertEqual(bad_login_status, 401)
        self.assertEqual(bad_login_body["error"]["code"], "UNAUTHORIZED")
        self.assertEqual(private_status, 401)
        self.assertEqual(private_body["error"]["code"], "UNAUTHORIZED")

    def test_exercise_catalog_is_private_and_english(self):
        _, token = self.register_and_login()
        expected_exercises = [
            {"id": "EX-001", "name": "Running", "calories_per_minute": 10},
            {"id": "EX-002", "name": "Swimming", "calories_per_minute": 8},
            {"id": "EX-003", "name": "Cycling", "calories_per_minute": 7},
            {"id": "EX-004", "name": "Jumping Jacks", "calories_per_minute": 8},
            {"id": "EX-005", "name": "Push-ups", "calories_per_minute": 7},
            {"id": "EX-006", "name": "Squats", "calories_per_minute": 6},
            {"id": "EX-007", "name": "Pull-ups", "calories_per_minute": 8},
            {"id": "EX-008", "name": "Walking", "calories_per_minute": 4},
            {"id": "EX-009", "name": "Yoga", "calories_per_minute": 3},
            {"id": "EX-010", "name": "Plank", "calories_per_minute": 4},
        ]

        unauthorized_status, _, _ = self.request("GET", "/api/v1/exercises")
        status, _, exercises = self.request("GET", "/api/v1/exercises", token=token)

        self.assertEqual(unauthorized_status, 401)
        self.assertEqual(status, 200)
        self.assertEqual(exercises, expected_exercises)

    def test_create_activity_entry_positive_and_validation_boundaries(self):
        _, token = self.register_and_login()

        created_status, _, created = self.create_entry(token, minutes=1, notes="")
        max_status, _, max_created = self.create_entry(token, exercise_id="EX-003", minutes=1440, notes=None)
        invalid_exercise_status, _, invalid_exercise = self.create_entry(token, exercise_id="EX-999")
        too_small_status, _, too_small = self.create_entry(token, minutes=0)
        too_large_status, _, too_large = self.create_entry(token, minutes=1441)
        wrong_date_status, _, wrong_date = self.create_entry(token, performed_date="2026-11-14")
        long_notes_status, _, long_notes = self.create_entry(token, notes="x" * 1001)

        self.assertEqual(created_status, 201)
        self.assertEqual(created["duration_minutes"], 1)
        self.assertEqual(created["calories_burned"], 10)
        self.assertEqual(created["notes"], "")
        self.assertEqual(max_status, 201)
        self.assertEqual(max_created["duration_minutes"], 1440)
        self.assertEqual(max_created["calories_burned"], 10080)
        self.assertEqual(max_created["notes"], None)
        self.assertEqual(invalid_exercise_status, 422)
        self.assertEqual(invalid_exercise["error"]["code"], "VALIDATION_ERROR")
        self.assertEqual(too_small_status, 422)
        self.assertEqual(too_small["error"]["details"][0]["field"], "duration_minutes")
        self.assertEqual(too_large_status, 422)
        self.assertEqual(too_large["error"]["details"][0]["field"], "duration_minutes")
        self.assertEqual(wrong_date_status, 422)
        self.assertEqual(wrong_date["error"]["details"][0]["field"], "performed_date")
        self.assertEqual(long_notes_status, 422)
        self.assertEqual(long_notes["error"]["details"][0]["field"], "notes")

    def test_activity_entries_are_owned_filtered_and_sorted(self):
        _, owner_token = self.register_and_login()
        _, other_token = self.register_and_login(login="other-user", password="other-password")

        self.create_entry(owner_token, exercise_id="EX-001", minutes=30, notes="First run")
        self.create_entry(owner_token, exercise_id="EX-003", minutes=45, notes="Ride")
        self.create_entry(other_token, exercise_id="EX-001", minutes=90, notes="Other run")

        status, _, entries = self.request("GET", "/api/v1/activity-entries", token=owner_token)
        filtered_status, _, filtered = self.request(
            "GET",
            "/api/v1/activity-entries?date_from=2026-11-15&date_to=2026-11-15&exercise_name=run",
            token=owner_token,
        )
        bad_range_status, _, bad_range = self.request(
            "GET",
            "/api/v1/activity-entries?date_from=2026-11-16&date_to=2026-11-15",
            token=owner_token,
        )

        self.assertEqual(status, 200)
        self.assertEqual([entry["notes"] for entry in entries], ["Ride", "First run"])
        self.assertEqual(filtered_status, 200)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["exercise"]["name"], "Running")
        self.assertEqual(bad_range_status, 400)
        self.assertEqual(bad_range["error"]["code"], "BAD_REQUEST")

    def test_activity_entry_get_update_delete_and_ownership(self):
        _, owner_token = self.register_and_login()
        _, other_token = self.register_and_login(login="other-user", password="other-password")
        _, _, created = self.create_entry(owner_token)
        entry_path = f"/api/v1/activity-entries/{created['id']}"

        other_get_status, _, other_get = self.request("GET", entry_path, token=other_token)
        update_status, _, updated = self.request("PUT", entry_path, {
            "exercise_id": "EX-003",
            "duration_minutes": 60,
            "performed_date": "2026-11-15",
            "notes": "Updated ride",
        }, token=owner_token)
        invalid_update_status, _, invalid_update = self.request("PUT", entry_path, {
            "exercise_id": "EX-003",
            "duration_minutes": 0,
            "performed_date": "2026-11-15",
        }, token=owner_token)
        other_delete_status, _, other_delete = self.request("DELETE", entry_path, token=other_token)
        delete_status, _, delete_body = self.request("DELETE", entry_path, token=owner_token)
        after_delete_status, _, after_delete = self.request("GET", entry_path, token=owner_token)

        self.assertEqual(other_get_status, 403)
        self.assertEqual(other_get["error"]["code"], "FORBIDDEN")
        self.assertEqual(update_status, 200)
        self.assertEqual(updated["exercise"]["name"], "Cycling")
        self.assertEqual(updated["duration_minutes"], 60)
        self.assertEqual(updated["calories_burned"], 420)
        self.assertEqual(invalid_update_status, 422)
        self.assertEqual(invalid_update["error"]["code"], "VALIDATION_ERROR")
        self.assertEqual(other_delete_status, 403)
        self.assertEqual(other_delete["error"]["code"], "FORBIDDEN")
        self.assertEqual(delete_status, 204)
        self.assertIsNone(delete_body)
        self.assertEqual(after_delete_status, 404)
        self.assertEqual(after_delete["error"]["code"], "NOT_FOUND")

    def test_activity_summary_periods_filters_and_empty_result(self):
        _, token = self.register_and_login()
        self.create_entry(token, exercise_id="EX-001", minutes=30)
        self.create_entry(token, exercise_id="EX-003", minutes=45)

        day_status, _, day_summary = self.request(
            "GET",
            "/api/v1/activity-summary?period=day&date=2026-11-15",
            token=token,
        )
        filtered_status, _, filtered_summary = self.request(
            "GET",
            "/api/v1/activity-summary?period=week&date=2026-11-15&exercise_name=run",
            token=token,
        )
        empty_status, _, empty_summary = self.request(
            "GET",
            f"/api/v1/activity-summary?period=day&date={(date(2026, 11, 15) + timedelta(days=1)).isoformat()}",
            token=token,
        )
        bad_period_status, _, bad_period = self.request(
            "GET",
            "/api/v1/activity-summary?period=quarter&date=2026-11-15",
            token=token,
        )

        self.assertEqual(day_status, 200)
        self.assertEqual(day_summary["date_from"], "2026-11-15")
        self.assertEqual(day_summary["date_to"], "2026-11-15")
        self.assertEqual(day_summary["total_minutes"], 75)
        self.assertEqual(day_summary["total_calories"], 615)
        self.assertEqual(filtered_status, 200)
        self.assertEqual(filtered_summary["date_from"], "2026-11-09")
        self.assertEqual(filtered_summary["date_to"], "2026-11-15")
        self.assertEqual(filtered_summary["total_minutes"], 30)
        self.assertEqual(filtered_summary["total_calories"], 300)
        self.assertEqual(empty_status, 200)
        self.assertEqual(empty_summary["total_minutes"], 0)
        self.assertEqual(empty_summary["total_calories"], 0)
        self.assertEqual(empty_summary["items"], [])
        self.assertEqual(bad_period_status, 422)
        self.assertEqual(bad_period["error"]["code"], "VALIDATION_ERROR")


class datetime_like:
    def __init__(self, year, month, day):
        self.value = date(year, month, day)

    def now(self, timezone):
        return self

    def date(self):
        return self.value


if __name__ == "__main__":
    unittest.main()
