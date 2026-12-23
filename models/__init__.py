"""Data models for hotel entities."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Room:
    room_no: str
    room_type: str
    options: str
    status: str
    price: int

    @classmethod
    def from_row(cls, row: tuple) -> "Room":
        return cls(
            room_no=row[0],
            room_type=row[1],
            options=row[2],
            status=row[3],
            price=int(row[4]),
        )


@dataclass
class Guest:
    code: int
    name: str
    reg_date: date
    room: str
    check_in: date
    check_out: date
    status: str
    days: int
    total: int
    charge: Optional[float] = None  # final amount billed, set when the booking closes

    @classmethod
    def from_row(cls, row: tuple) -> "Guest":
        from utils.status import normalize_status

        return cls(
            code=int(row[0]),
            name=row[1],
            reg_date=row[2],
            room=row[3],
            check_in=row[4],
            check_out=row[5],
            status=normalize_status(row[6]),
            days=int(row[7]),
            total=int(row[8]),
            charge=None if row[9] is None else float(row[9]),
        )

    @property
    def cancellation_charge(self) -> float:
        return round(self.total * 0.1, 2)

    def as_tuple(self) -> tuple:
        return (
            self.code,
            self.name,
            self.reg_date,
            self.room,
            self.check_in,
            self.check_out,
            self.status,
            self.days,
            self.total,
            self.charge,
        )


@dataclass
class FoodItem:
    code: str
    meal_type: Optional[str]
    dish: str
    item: str
    price: float

    @classmethod
    def from_row(cls, row: tuple) -> "FoodItem":
        return cls(
            code=row[0],
            meal_type=row[1],
            dish=row[2],
            item=row[3],
            price=float(row[4]),
        )
