from src.app.catalog import exercise_by_id
from src.app.query import parse_date
from src.app.responses import validation_error


def required_fields(body, fields):
    if not isinstance(body, dict):
        return [{"field": "body", "reason": "required"}]
    return [{"field": field, "reason": "required"} for field in fields if field not in body]


def validate_entry_body(body, today):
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
    if performed_date != today:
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
