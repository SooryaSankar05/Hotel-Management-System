"""Normalize legacy booking status strings."""

STATUS_NOT_CHECKED_IN = "Not Checked In"
STATUS_CHECKED_IN = "Checked In"
STATUS_CHECKED_OUT = "Checked Out"
STATUS_CANCELLED = "Cancelled"

_LEGACY_MAP = {
    "not checked in": STATUS_NOT_CHECKED_IN,
    "checked in": STATUS_CHECKED_IN,
    "not checked in.": STATUS_NOT_CHECKED_IN,
}


def normalize_status(status: str) -> str:
    if not status:
        return STATUS_NOT_CHECKED_IN
    cleaned = status.strip()
    return _LEGACY_MAP.get(cleaned.lower(), cleaned)
