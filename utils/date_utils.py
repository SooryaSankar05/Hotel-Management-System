"""Date parsing and stay-duration helpers."""

from datetime import date, datetime


def parse_date(value: str) -> date:
    """Parse YYYY-MM-DD string into a date object."""
    return datetime.strptime(value.strip(), "%Y-%m-%d").date()


def calculate_stay_days(check_in: date, check_out: date) -> int:
    """Return number of nights between check-in and check-out."""
    days = (check_out - check_in).days
    if days <= 0:
        raise ValueError("Check-out must be after check-in.")
    return days
