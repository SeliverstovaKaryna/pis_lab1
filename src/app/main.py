from datetime import date, datetime, timezone
import json
from urllib.parse import parse_qs

from src.app.catalog import EXERCISES
from src.app.query import (
    date_bounds_from_query,
    entry_matches,
    first_query_value,
    parse_date,
    summary_period_bounds,
)
from src.app.responses import error_response, reason_phrase, validation_error
from src.app.serializers import public_entry, public_user
from src.app.validation import required_fields, validate_entry_body


def create_app(today=None):
    return SportsActivityApi(today=today or date.today())


class SportsActivityApi:
    def __init__(self, today):
        self.today = today
        self.users_by_login = {}
        self.users_by_id = {}
        self.tokens = {}
        self.entries = {}
        self.next_user_id = 1
        self.next_entry_id = 1
        self.next_sequence = 1

    def __call__(self, environ, start_response):
        method = environ["REQUEST_METHOD"].upper()
        path = environ.get("PATH_INFO", "")
        query = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=True)

        try:
            status, body = self.dispatch(method, path, query, self.read_json(environ), environ)
        except ValueError:
            status, body = error_response("VALIDATION_ERROR", details=[{"field": "body", "reason": "invalid_json"}])

        headers = []
        if body is None:
            payload = b""
        else:
            payload = json.dumps(body).encode("utf-8")
            headers.append(("Content-Type", "application/json"))

        headers.append(("Content-Length", str(len(payload))))
        start_response(f"{status} {reason_phrase(status)}", headers)
        return [payload]

    def read_json(self, environ):
        length = int(environ.get("CONTENT_LENGTH") or 0)
        if length == 0:
            return None
        raw_body = environ["wsgi.input"].read(length).decode("utf-8")
        return json.loads(raw_body)

    def dispatch(self, method, path, query, body, environ):
        if not path.startswith("/api/v1"):
            return error_response("NOT_FOUND", status=404)

        route = path.removeprefix("/api/v1")
        if method == "POST" and route == "/auth/register":
            return self.register(body)
        if method == "POST" and route == "/auth/login":
            return self.login(body)

        current_user, auth_error = self.current_user(environ)
        if auth_error:
            return auth_error

        if method == "GET" and route == "/users/me":
            return 200, public_user(current_user)
        if method == "GET" and route == "/exercises":
            return 200, EXERCISES
        if route == "/activity-entries":
            if method == "GET":
                return self.list_entries(current_user, query)
            if method == "POST":
                return self.create_entry(current_user, body)
        if route.startswith("/activity-entries/"):
            entry_id = route.rsplit("/", 1)[1]
            if method == "GET":
                return self.get_entry(current_user, entry_id)
            if method == "PUT":
                return self.update_entry(current_user, entry_id, body)
            if method == "DELETE":
                return self.delete_entry(current_user, entry_id)
        if method == "GET" and route == "/activity-summary":
            return self.activity_summary(current_user, query)

        return error_response("NOT_FOUND", status=404)

    def register(self, body):
        missing = required_fields(body, ["login", "password"])
        if missing:
            return validation_error(missing)

        login = body["login"]
        if login in self.users_by_login:
            return error_response("CONFLICT", status=409)

        timestamp = current_timestamp()
        user = {
            "id": f"usr_{self.next_user_id}",
            "login": login,
            "password": body["password"],
            "created_at": timestamp,
            "updated_at": timestamp,
        }
        self.next_user_id += 1
        self.users_by_login[login] = user
        self.users_by_id[user["id"]] = user
        return 201, public_user(user)

    def login(self, body):
        missing = required_fields(body, ["login", "password"])
        if missing:
            return validation_error(missing)

        user = self.users_by_login.get(body["login"])
        if user is None or user["password"] != body["password"]:
            return error_response("UNAUTHORIZED", status=401)

        token = f"token_{user['id']}"
        self.tokens[token] = user["id"]
        return 200, {"access_token": token, "token_type": "bearer"}

    def current_user(self, environ):
        auth_header = environ.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            return None, error_response("UNAUTHORIZED", status=401)

        token = auth_header.removeprefix("Bearer ")
        user_id = self.tokens.get(token)
        if user_id is None:
            return None, error_response("UNAUTHORIZED", status=401)
        return self.users_by_id[user_id], None

    def create_entry(self, user, body):
        normalized, error = validate_entry_body(body, self.today)
        if error:
            return error

        timestamp = current_timestamp()
        entry = {
            "id": f"act_{self.next_entry_id}",
            "user_id": user["id"],
            "exercise": normalized["exercise"],
            "duration_minutes": normalized["duration_minutes"],
            "performed_date": normalized["performed_date"],
            "notes": normalized["notes"],
            "created_at": timestamp,
            "updated_at": timestamp,
            "_sequence": self.next_sequence,
        }
        self.next_entry_id += 1
        self.next_sequence += 1
        self.entries[entry["id"]] = entry
        return 201, public_entry(entry)

    def list_entries(self, user, query):
        bounds, error = date_bounds_from_query(query)
        if error:
            return error
        exercise_name = first_query_value(query, "exercise_name")

        entries = [
            entry for entry in self.entries.values()
            if entry["user_id"] == user["id"]
            and entry_matches(entry, bounds, exercise_name)
        ]
        entries.sort(key=lambda item: (item["performed_date"], item["_sequence"]), reverse=True)
        return 200, [public_entry(entry) for entry in entries]

    def get_entry(self, user, entry_id):
        entry, error = self.owned_entry(user, entry_id)
        if error:
            return error
        return 200, public_entry(entry)

    def update_entry(self, user, entry_id, body):
        entry, error = self.owned_entry(user, entry_id)
        if error:
            return error

        normalized, validation = validate_entry_body(body, self.today)
        if validation:
            return validation

        entry.update({
            "exercise": normalized["exercise"],
            "duration_minutes": normalized["duration_minutes"],
            "performed_date": normalized["performed_date"],
            "notes": normalized["notes"],
            "updated_at": current_timestamp(),
        })
        return 200, public_entry(entry)

    def delete_entry(self, user, entry_id):
        _, error = self.owned_entry(user, entry_id)
        if error:
            return error
        del self.entries[entry_id]
        return 204, None

    def activity_summary(self, user, query):
        period = first_query_value(query, "period")
        raw_date = first_query_value(query, "date")
        exercise_name = first_query_value(query, "exercise_name")
        if period not in {"day", "week", "month", "year"}:
            return validation_error([{"field": "period", "reason": "invalid"}])

        anchor, date_error = parse_date(raw_date, "date")
        if date_error:
            return date_error

        date_from, date_to = summary_period_bounds(period, anchor)
        matching = [
            entry for entry in self.entries.values()
            if entry["user_id"] == user["id"]
            and entry_matches(entry, (date_from, date_to), exercise_name)
        ]
        totals = {}
        for entry in matching:
            exercise_id = entry["exercise"]["id"]
            if exercise_id not in totals:
                totals[exercise_id] = {"exercise": entry["exercise"], "total_minutes": 0}
            totals[exercise_id]["total_minutes"] += entry["duration_minutes"]

        items = sorted(totals.values(), key=lambda item: item["exercise"]["name"])
        return 200, {
            "period": period,
            "date_from": date_from.isoformat(),
            "date_to": date_to.isoformat(),
            "exercise_name": exercise_name,
            "total_minutes": sum(item["total_minutes"] for item in items),
            "items": items,
        }

    def owned_entry(self, user, entry_id):
        entry = self.entries.get(entry_id)
        if entry is None:
            return None, error_response("NOT_FOUND", status=404)
        if entry["user_id"] != user["id"]:
            return None, error_response("FORBIDDEN", status=403)
        return entry, None

def current_timestamp():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
