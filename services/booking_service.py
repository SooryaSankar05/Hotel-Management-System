"""Booking workflow helpers."""

from datetime import date
from typing import Dict, List, Tuple

from models import Guest, Room
from services.guest_service import GuestService
from services.room_service import RoomService
from utils.date_utils import calculate_stay_days

ROOM_CATALOG: Dict[int, Tuple[str, Dict[int, str]]] = {
    1: (
        "Double Room",
        {1: "Single Bath", 2: "Double Bath"},
    ),
    2: (
        "Penthouse",
        {1: "Double Room + 1 kids Room", 2: "Triple Room + 2 kids Room"},
    ),
    3: (
        "Single Room",
        {1: "Single Bed", 2: "Double Bed"},
    ),
    4: (
        "Suite Room",
        {
            1: "Single Room- Single Bath",
            2: "Double Room- Double Bath",
            3: "Triple Room- Triple Bath",
        },
    ),
}


class BookingService:
    def __init__(self) -> None:
        self.room_service = RoomService()
        self.guest_service = GuestService()

    def get_room_types(self) -> List[Tuple[int, str]]:
        return [(key, value[0]) for key, value in ROOM_CATALOG.items()]

    def get_room_options(self, room_type_id: int) -> List[Tuple[int, str]]:
        if room_type_id not in ROOM_CATALOG:
            raise ValueError("Invalid room type.")
        return list(ROOM_CATALOG[room_type_id][1].items())

    def find_vacant_rooms(
        self, room_type_id: int, option_id: int, check_in: date, check_out: date
    ) -> List[Room]:
        if room_type_id not in ROOM_CATALOG:
            raise ValueError("Invalid room type.")
        room_type, options = ROOM_CATALOG[room_type_id]
        if option_id not in options:
            raise ValueError("Invalid room option.")
        calculate_stay_days(check_in, check_out)
        return self.room_service.get_vacant_rooms(
            room_type, options[option_id], check_in, check_out
        )

    def create_booking(
        self,
        name: str,
        reg_date: date,
        room_no: str,
        check_in: date,
        check_out: date,
    ) -> Guest:
        return self.guest_service.create_booking(
            name=name,
            reg_date=reg_date,
            room_no=room_no,
            check_in=check_in,
            check_out=check_out,
        )
