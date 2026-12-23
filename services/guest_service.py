"""Guest booking data access."""

import random
from datetime import date
from typing import List, Optional

from database.connection import get_db
from models import Guest
from services.room_service import STATUS_OCCUPIED, STATUS_VACANT, RoomService
from utils.date_utils import calculate_stay_days
from utils.status import STATUS_CHECKED_IN, STATUS_NOT_CHECKED_IN


class GuestService:
    def __init__(self) -> None:
        self.db = get_db()
        self.room_service = RoomService()

    def _generate_unique_code(self) -> int:
        cursor = self.db.cursor()
        try:
            for _ in range(50):
                code = random.randint(1000, 9999)
                cursor.execute("SELECT code FROM guest WHERE code = %s", (code,))
                if not cursor.fetchone():
                    return code
            raise RuntimeError("Unable to generate unique booking code.")
        finally:
            cursor.close()

    def get_guest(self, code: int) -> Optional[Guest]:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                SELECT code, Name, Regdate, Room, checkin, checkout,
                       Status, Days, Total
                FROM guest WHERE code = %s
                """,
                (code,),
            )
            row = cursor.fetchone()
            return Guest.from_row(row) if row else None
        finally:
            cursor.close()

    def get_all_guests(self) -> List[Guest]:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                SELECT code, Name, Regdate, Room, checkin, checkout,
                       Status, Days, Total
                FROM guest ORDER BY checkin
                """
            )
            return [Guest.from_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def create_booking(
        self,
        name: str,
        reg_date: date,
        room_no: str,
        check_in: date,
        check_out: date,
    ) -> Guest:
        room = self.room_service.get_room(room_no)
        if not room:
            raise ValueError(f"Room {room_no} does not exist.")
        if room.status != STATUS_VACANT:
            raise ValueError(f"Room {room_no} is not available.")

        days = calculate_stay_days(check_in, check_out)
        total = days * room.price
        code = self._generate_unique_code()

        guest = Guest(
            code=code,
            name=name,
            reg_date=reg_date,
            room=room_no,
            check_in=check_in,
            check_out=check_out,
            status=STATUS_NOT_CHECKED_IN,
            days=days,
            total=total,
        )

        with self.db.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO guest
                (code, Name, Regdate, Room, checkin, checkout, Status, Days, Total)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                guest.as_tuple(),
            )
            cursor.execute(
                "UPDATE room SET Status = %s WHERE Roomno = %s",
                (STATUS_OCCUPIED, room_no),
            )
        return guest

    def update_name(self, code: int, name: str) -> Guest:
        with self.db.transaction() as cursor:
            cursor.execute(
                "UPDATE guest SET Name = %s WHERE code = %s",
                (name, code),
            )
        guest = self.get_guest(code)
        if not guest:
            raise ValueError("Guest not found after update.")
        return guest

    def update_dates(
        self, code: int, check_in: date, check_out: date
    ) -> Guest:
        guest = self.get_guest(code)
        if not guest:
            raise ValueError("Invalid booking code.")

        days = calculate_stay_days(check_in, check_out)
        room = self.room_service.get_room(guest.room)
        if not room:
            raise ValueError("Associated room not found.")
        total = days * room.price

        with self.db.transaction() as cursor:
            cursor.execute(
                """
                UPDATE guest
                SET checkin = %s, checkout = %s, Days = %s, Total = %s
                WHERE code = %s
                """,
                (check_in, check_out, days, total, code),
            )
        updated = self.get_guest(code)
        if not updated:
            raise ValueError("Guest not found after update.")
        return updated

    def check_in(self, code: int) -> Guest:
        guest = self.get_guest(code)
        if not guest:
            raise ValueError("Invalid booking code.")
        if guest.status == STATUS_CHECKED_IN:
            raise ValueError("Guest has already checked in.")

        today = date.today()
        if today < guest.check_in:
            raise ValueError(
                f"Check-in is not allowed before {guest.check_in}."
            )

        with self.db.transaction() as cursor:
            cursor.execute(
                "UPDATE guest SET Status = %s WHERE code = %s",
                (STATUS_CHECKED_IN, code),
            )
        updated = self.get_guest(code)
        if not updated:
            raise ValueError("Guest not found after check-in.")
        return updated

    def check_out(self, code: int) -> None:
        guest = self.get_guest(code)
        if not guest:
            raise ValueError("Invalid booking code.")
        if guest.status == STATUS_NOT_CHECKED_IN:
            raise ValueError("Guest has not checked in yet.")

        with self.db.transaction() as cursor:
            cursor.execute("DELETE FROM guest WHERE code = %s", (code,))
            cursor.execute(
                "UPDATE room SET Status = %s WHERE Roomno = %s",
                (STATUS_VACANT, guest.room),
            )

    def cancel_booking(self, code: int) -> float:
        guest = self.get_guest(code)
        if not guest:
            raise ValueError("Invalid booking code.")
        if guest.status == STATUS_CHECKED_IN:
            raise ValueError("Guest has already checked in. Use check-out instead.")

        charge = round(guest.total * 0.1, 2)
        with self.db.transaction() as cursor:
            cursor.execute("DELETE FROM guest WHERE code = %s", (code,))
            cursor.execute(
                "UPDATE room SET Status = %s WHERE Roomno = %s",
                (STATUS_VACANT, guest.room),
            )
        return charge

    def count_by_status(self) -> dict:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                "SELECT Status, COUNT(*) FROM guest GROUP BY Status"
            )
            return {row[0]: row[1] for row in cursor.fetchall()}
        finally:
            cursor.close()
