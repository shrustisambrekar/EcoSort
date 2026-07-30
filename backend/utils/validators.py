import re
import datetime

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email):
    return bool(email) and bool(EMAIL_RE.match(email))


def is_valid_password(password):
    return bool(password) and len(password) >= 6


def is_valid_date(value):
    """Checks for a well-formed YYYY-MM-DD date, not just a plausible-looking string."""
    if not value:
        return False
    try:
        datetime.datetime.strptime(value, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def require_fields(data, fields):
    """Returns a list of missing/empty required fields from a request body."""
    return [f for f in fields if data.get(f) in (None, "")]
