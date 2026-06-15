"""Input validation helpers."""

import re
from datetime import date


def validate_booking_code(code: str) -> int:
    if not str(code).strip().isdigit():
        raise ValueError("Booking code must be numeric.")
    return int(code)


def validate_name(name: str) -> str:
    cleaned = name.strip()
    if len(cleaned) < 2:
        raise ValueError("Name must be at least 2 characters.")
    return cleaned


def validate_date_string(value: str, field_name: str = "date") -> date:
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", value.strip()):
        raise ValueError(f"{field_name} must be in YYYY-MM-DD format.")
    from utils.date_utils import parse_date

    return parse_date(value)
