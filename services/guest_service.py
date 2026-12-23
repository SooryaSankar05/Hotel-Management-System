"""Guest booking data access."""

import random
from datetime import date
from typing import List, Optional

from database.connection import get_db
from models import Guest, Room
from services.room_service import OVERLAPPING_BOOKING, STATUS_OCCUPIED, STATUS_VACANT
from utils.date_utils import calculate_stay_days
from utils.status import (
    STATUS_CANCELLED,
    STATUS_CHECKED_IN,
    STATUS_CHECKED_OUT,
    STATUS_NOT_CHECKED_IN,
)


class GuestService:
    def __init__(self) -> None:
        self.db = get_db()

    def _generate_unique_code(self) -> int:
        cursor = self.db.cursor()
        try:
            for _ in range(50):
                code = random.randint(100000, 999999)
                cursor.execute("SELECT code FROM guest WHERE code = %s", (code,))
                if not cursor.fetchone():
                    return code
            raise RuntimeError("Unable to generate unique booking code.")
        finally:
            cursor.close()

    def lock_open_booking(self, cursor, code: int) -> Guest:
        """Lock a booking until the transaction ends, so two PCs cannot both change it."""
        cursor.execute(
            """
            SELECT code, Name, Regdate, Room, checkin, checkout,
                   Status, Days, Total, Charge
            FROM guest WHERE code = %s FOR UPDATE
            """,
            (code,),
        )
        row = cursor.fetchone()
        if not row:
            raise ValueError("Invalid booking code.")
        guest = Guest.from_row(row)
        if guest.status in (STATUS_CHECKED_OUT, STATUS_CANCELLED):
            raise ValueError(f"This booking is closed ({guest.status}).")
        return guest

    def _lock_free_room(
        self,
        cursor,
        room_no: str,
        check_in: date,
        check_out: date,
        ignore_code: int = 0,
    ) -> Room:
        """Lock the room first, so the overlap check sees every saved booking."""
        cursor.execute(
            """
            SELECT Roomno, Rtype, Options, Status, Price
            FROM room WHERE Roomno = %s FOR UPDATE
            """,
            (room_no,),
        )
        row = cursor.fetchone()
        if not row:
            raise ValueError(f"Room {room_no} does not exist.")
        cursor.execute(
            f"""
            SELECT code FROM guest
            WHERE Room = %s AND code <> %s AND {OVERLAPPING_BOOKING}
            LIMIT 1
            """,
            (room_no, ignore_code, check_out, check_in),
        )
        if cursor.fetchone():
            raise ValueError(f"Room {room_no} is already booked for those dates.")
        return Room.from_row(row)

    def get_guest(self, code: int) -> Optional[Guest]:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                SELECT code, Name, Regdate, Room, checkin, checkout,
                       Status, Days, Total, Charge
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
                       Status, Days, Total, Charge
                FROM guest ORDER BY checkin
                """
            )
            return [Guest.from_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def get_active_guests(self) -> List[Guest]:
        closed = (STATUS_CHECKED_OUT, STATUS_CANCELLED)
        return [g for g in self.get_all_guests() if g.status not in closed]

    def create_booking(
        self,
        name: str,
        reg_date: date,
        room_no: str,
        check_in: date,
        check_out: date,
    ) -> Guest:
        days = calculate_stay_days(check_in, check_out)
        if check_in < date.today():
            raise ValueError("Check-in date cannot be in the past.")
        with self.db.transaction() as cursor:
            room = self._lock_free_room(cursor, room_no, check_in, check_out)
            guest = Guest(
                code=self._generate_unique_code(),
                name=name,
                reg_date=reg_date,
                room=room.room_no,
                check_in=check_in,
                check_out=check_out,
                status=STATUS_NOT_CHECKED_IN,
                days=days,
                total=days * room.price,
            )
            cursor.execute(
                """
                INSERT INTO guest
                (code, Name, Regdate, Room, checkin, checkout, Status, Days, Total,
                 Charge)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                guest.as_tuple(),
            )
        return guest

    def update_name(self, code: int, name: str) -> Guest:
        with self.db.transaction() as cursor:
            self.lock_open_booking(cursor, code)
            cursor.execute(
                "UPDATE guest SET Name = %s WHERE code = %s",
                (name, code),
            )
        return self.get_guest(code)

    def update_dates(
        self, code: int, check_in: date, check_out: date
    ) -> Guest:
        days = calculate_stay_days(check_in, check_out)
        with self.db.transaction() as cursor:
            guest = self.lock_open_booking(cursor, code)
            # An unchanged past date is fine: a staying guest can extend.
            if check_in != guest.check_in and check_in < date.today():
                raise ValueError("Check-in date cannot be in the past.")
            room = self._lock_free_room(
                cursor, guest.room, check_in, check_out, ignore_code=code
            )
            cursor.execute(
                """
                UPDATE guest
                SET checkin = %s, checkout = %s, Days = %s, Total = %s
                WHERE code = %s
                """,
                (check_in, check_out, days, days * room.price, code),
            )
        return self.get_guest(code)

    def check_in(self, code: int) -> Guest:
        with self.db.transaction() as cursor:
            guest = self.lock_open_booking(cursor, code)
            if guest.status == STATUS_CHECKED_IN:
                raise ValueError("Guest has already checked in.")
            today = date.today()
            if today < guest.check_in:
                raise ValueError(
                    f"Check-in is not allowed before {guest.check_in}."
                )
            # After check-out day the room may belong to the next booking.
            if today >= guest.check_out:
                raise ValueError(f"This booking ended on {guest.check_out}.")

            cursor.execute(
                "UPDATE room SET Status = %s WHERE Roomno = %s AND Status <> %s",
                (STATUS_OCCUPIED, guest.room, STATUS_OCCUPIED),
            )
            if cursor.rowcount == 0:
                raise ValueError(
                    f"Room {guest.room} is still occupied. Check out that guest first."
                )
            cursor.execute(
                "UPDATE guest SET Status = %s WHERE code = %s",
                (STATUS_CHECKED_IN, code),
            )
        return self.get_guest(code)

    def get_food_total(self, code: int) -> float:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                """
                SELECT COALESCE(SUM(Quantity * Price), 0)
                FROM food_order WHERE guest_code = %s
                """,
                (code,),
            )
            return float(cursor.fetchone()[0])
        finally:
            cursor.close()

    def _close(self, cursor, code: int, status: str, charge: float) -> None:
        cursor.execute(
            """
            UPDATE guest SET Status = %s, Charge = %s, ClosedAt = NOW()
            WHERE code = %s
            """,
            (status, charge, code),
        )

    def check_out(self, code: int) -> float:
        with self.db.transaction() as cursor:
            guest = self.lock_open_booking(cursor, code)
            if guest.status != STATUS_CHECKED_IN:
                raise ValueError("Guest has not checked in yet.")
            charge = round(guest.total + self.get_food_total(code), 2)
            self._close(cursor, code, STATUS_CHECKED_OUT, charge)
            cursor.execute(
                "UPDATE room SET Status = %s WHERE Roomno = %s",
                (STATUS_VACANT, guest.room),
            )
        return charge

    def cancel_booking(self, code: int) -> float:
        with self.db.transaction() as cursor:
            guest = self.lock_open_booking(cursor, code)
            if guest.status == STATUS_CHECKED_IN:
                raise ValueError(
                    "Guest has already checked in. Use check-out instead."
                )
            self._close(cursor, code, STATUS_CANCELLED, guest.cancellation_charge)
        return guest.cancellation_charge

    def count_by_status(self) -> dict:
        cursor = self.db.cursor()
        try:
            cursor.execute(
                "SELECT Status, COUNT(*) FROM guest GROUP BY Status"
            )
            return {row[0]: row[1] for row in cursor.fetchall()}
        finally:
            cursor.close()
