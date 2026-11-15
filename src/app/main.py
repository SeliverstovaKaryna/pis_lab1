from datetime import date, datetime, timedelta, timezone
import json
from urllib.parse import parse_qs


EXERCISES = [
    {"id": "EX-001", "name": "Running"},
    {"id": "EX-002", "name": "Swimming"},
    {"id": "EX-003", "name": "Cycling"},
    {"id": "EX-004", "name": "Jumping Jacks"},
    {"id": "EX-005", "name": "Push-ups"},
    {"id": "EX-006", "name": "Squats"},
    {"id": "EX-007", "name": "Pull-ups"},
    {"id": "EX-008", "name": "Walking"},
    {"id": "EX-009", "name": "Yoga"},
    {"id": "EX-010", "name": "Plank"},
]

ERROR_MESSAGES = {
    "BAD_REQUEST": "Invalid query parameter combination.",
    "UNAUTHORIZED": "Missing or invalid access token.",
    "FORBIDDEN": "The resource belongs to another user.",
    "NOT_FOUND": "Resource not found.",
    "CONFLICT": "Resource conflict.",
    "VALIDATION_ERROR": "Validation error.",
}

STATUS_BY_ERROR_CODE = {
    "BAD_REQUEST": 400,
    "UNAUTHORIZED": 401,
    "FORBIDDEN": 403,
    "NOT_FOUND": 404,
    "CONFLICT": 409,
    "VALIDATION_ERROR": 422,
}

REASON_PHRASES = {
    200: "OK",
    201: "Created",
    204: "No Content",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    409: "Conflict",
    422: "Unprocessable Entity",
}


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
        normalized, error = self.validate_entry_body(body)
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

        normalized, validation = self.validate_entry_body(body)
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

    def validate_entry_body(self, body):
        missing = required_fields(body, ["exercise_id", "duration_minutes", "performed_date"])
        if missing:
            return None, validation_error(missing)

        exercise = exercise_by_id(body["exercise_id"])
        if exercise is None:
            return None, validation_error([{"field": "exercise_id", "reason": "not_found"}])

        duration = body["duration_minutes"]
        if not isinstance(duration, int) or duration < 1 or duration > 1440:
            return None, validation_error([{"field": "duration_minutes", "reason": "out_of_range"}])

        performed_date, date_error = parse_date(body["performed_date"], "performed_date")
        if date_error:
            return None, date_error
        if performed_date != self.today:
            return None, validation_error([{"field": "performed_date", "reason": "not_current_date"}])

        notes = body.get("notes")
        if notes is not None and (not isinstance(notes, str) or len(notes) > 1000):
            return None, validation_error([{"field": "notes", "reason": "too_long"}])

        return {
            "exercise": exercise,
            "duration_minutes": duration,
            "performed_date": performed_date.isoformat(),
            "notes": notes,
        }, None


def required_fields(body, fields):
    if not isinstance(body, dict):
        return [{"field": "body", "reason": "required"}]
    return [{"field": field, "reason": "required"} for field in fields if field not in body]


def validation_error(details):
    return error_response("VALIDATION_ERROR", status=422, details=details)


def error_response(code, status=None, details=None):
    body = {
        "error": {
            "code": code,
            "message": ERROR_MESSAGES[code],
        }
    }
    if details is not None:
        body["error"]["details"] = details
    return status or STATUS_BY_ERROR_CODE[code], body


def reason_phrase(status):
    return REASON_PHRASES.get(status, "OK")


def current_timestamp():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def public_user(user):
    return {
        "id": user["id"],
        "login": user["login"],
        "created_at": user["created_at"],
        "updated_at": user["updated_at"],
    }


def public_entry(entry):
    return {
        "id": entry["id"],
        "exercise": entry["exercise"],
        "duration_minutes": entry["duration_minutes"],
        "performed_date": entry["performed_date"],
        "notes": entry["notes"],
        "created_at": entry["created_at"],
        "updated_at": entry["updated_at"],
    }


def exercise_by_id(exercise_id):
    for exercise in EXERCISES:
        if exercise["id"] == exercise_id:
            return dict(exercise)
    return None


def first_query_value(query, name):
    values = query.get(name)
    if not values:
        return None
    return values[0]


def parse_date(value, field):
    try:
        return date.fromisoformat(value), None
    except (TypeError, ValueError):
        return None, validation_error([{"field": field, "reason": "invalid_date"}])


def date_bounds_from_query(query):
    raw_from = first_query_value(query, "date_from")
    raw_to = first_query_value(query, "date_to")
    date_from = None
    date_to = None

    if raw_from:
        date_from, error = parse_date(raw_from, "date_from")
        if error:
            return None, error
    if raw_to:
        date_to, error = parse_date(raw_to, "date_to")
        if error:
            return None, error
    if date_from and date_to and date_from > date_to:
        return None, error_response("BAD_REQUEST", status=400)
    return (date_from, date_to), None


def entry_matches(entry, bounds, exercise_name):
    date_from, date_to = bounds
    performed = date.fromisoformat(entry["performed_date"])
    if date_from and performed < date_from:
        return False
    if date_to and performed > date_to:
        return False
    if exercise_name and exercise_name.lower() not in entry["exercise"]["name"].lower():
        return False
    return True


def summary_period_bounds(period, anchor):
    if period == "day":
        return anchor, anchor
    if period == "week":
        start = anchor - timedelta(days=anchor.weekday())
        return start, start + timedelta(days=6)
    if period == "month":
        start = anchor.replace(day=1)
        next_month = start.replace(year=start.year + 1, month=1) if start.month == 12 else start.replace(month=start.month + 1)
        return start, next_month - timedelta(days=1)
    return anchor.replace(month=1, day=1), anchor.replace(month=12, day=31)
