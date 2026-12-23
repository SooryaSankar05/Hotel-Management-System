"""One-time migration to normalize legacy status values."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.connection import get_db


def migrate_statuses() -> None:
    db = get_db()
    updates = [
        ("UPDATE guest SET Status = 'Not Checked In' WHERE LOWER(Status) IN ('not checked in', 'not checked in.')",),
        ("UPDATE guest SET Status = 'Checked In' WHERE LOWER(Status) = 'checked in'",),
        ("UPDATE room SET Status = 'Vacant' WHERE LOWER(Status) = 'vacant'",),
        ("UPDATE room SET Status = 'Occupied' WHERE LOWER(Status) = 'occupied'",),
    ]
    with db.transaction() as cursor:
        for (sql,) in updates:
            cursor.execute(sql)
    print("Status migration complete.")


if __name__ == "__main__":
    migrate_statuses()
