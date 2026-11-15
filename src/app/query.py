from datetime import date, timedelta

from src.app.responses import error_response, validation_error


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
