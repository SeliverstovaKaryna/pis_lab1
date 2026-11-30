from datetime import date, datetime
import os
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


DEFAULT_TIMEZONE = "UTC"
DEFAULT_TOKEN_TTL_SECONDS = 60 * 60 * 24


def app_timezone():
    timezone_name = os.environ.get("APP_TIMEZONE", DEFAULT_TIMEZONE)
    try:
        return ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError:
        return ZoneInfo(DEFAULT_TIMEZONE)


def current_date(timezone=None):
    return datetime.now(timezone or app_timezone()).date()


def normalized_today(today=None):
    if today is None:
        return current_date()
    if isinstance(today, datetime):
        return today.date()
    if isinstance(today, date):
        return today
    return date.fromisoformat(today)


def token_secret():
    return os.environ.get("APP_SECRET_KEY", "local-development-secret")


def token_ttl_seconds():
    raw_value = os.environ.get("APP_TOKEN_TTL_SECONDS")
    if raw_value is None:
        return DEFAULT_TOKEN_TTL_SECONDS
    try:
        return max(1, int(raw_value))
    except ValueError:
        return DEFAULT_TOKEN_TTL_SECONDS
