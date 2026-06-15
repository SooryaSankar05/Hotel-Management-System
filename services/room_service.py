"""Room data access and availability queries."""

from typing import List, Optional

from database.connection import get_db
from models import Room

STATUS_VACANT = "Vacant"
STATUS_OCCUPIED = "Occupied"


class RoomService:
    def __init__(self) -> None:
        self.db = get_db()

    def get_all_rooms(self) -> List[Room]:
        cursor = self.db.cursor()
        try:
            cursor.execute("SELECT Roomno, Rtype, Options, Status, Price FROM room")
            return [Room.from_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def get_vacant_rooms(
        self, room_type: str, options: str
    ) -> List[Room]:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                SELECT Roomno, Rtype, Options, Status, Price
                FROM room
                WHERE Rtype = %s AND Options = %s AND Status = %s
                """,
                (room_type, options, STATUS_VACANT),
            )
            return [Room.from_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def get_room(self, room_no: str) -> Optional[Room]:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                SELECT Roomno, Rtype, Options, Status, Price
                FROM room WHERE Roomno = %s
                """,
                (room_no,),
            )
            row = cursor.fetchone()
            return Room.from_row(row) if row else None
        finally:
            cursor.close()

    def set_room_status(self, room_no: str, status: str) -> None:
        with self.db.transaction() as cursor:
            cursor.execute(
                "UPDATE room SET Status = %s WHERE Roomno = %s",
                (status, room_no),
            )

    def count_by_status(self) -> dict:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                "SELECT Status, COUNT(*) FROM room GROUP BY Status"
            )
            return {row[0]: row[1] for row in cursor.fetchall()}
        finally:
            cursor.close()
