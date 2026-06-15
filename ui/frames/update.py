"""Update booking screen."""

import customtkinter as ctk

from services.guest_service import GuestService
from ui.theme import COLORS, FONT_BODY, FONT_TITLE
from ui.widgets import DataTable, StatusMessage
from utils.validators import validate_booking_code, validate_date_string, validate_name


class UpdateFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.service = GuestService()
        self.current_guest = None

        ctk.CTkLabel(
            self, text="Update Booking", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        load_card = ctk.CTkFrame(self, fg_color=COLORS["card"])
        load_card.pack(fill="x", padx=20, pady=10)
        row = ctk.CTkFrame(load_card, fg_color="transparent")
        row.pack(padx=15, pady=15)
        ctk.CTkLabel(row, text="Booking Code:", font=FONT_BODY).pack(side="left")
        self.code_entry = ctk.CTkEntry(row, width=150)
        self.code_entry.pack(side="left", padx=10)
        ctk.CTkButton(row, text="Load", command=self.load_guest).pack(side="left")

        self.table = DataTable(
            self,
            columns=[
                "Code",
                "Name",
                "Reg Date",
                "Room",
                "Check-In",
                "Check-Out",
                "Status",
                "Days",
                "Total",
            ],
        )
        self.table.pack(fill="x", padx=20, pady=10)

        edit_card = ctk.CTkFrame(self, fg_color=COLORS["card"])
        edit_card.pack(fill="x", padx=20, pady=10)

        name_row = ctk.CTkFrame(edit_card, fg_color="transparent")
        name_row.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(name_row, text="New Name:", font=FONT_BODY, width=140).pack(
            side="left"
        )
        self.name_entry = ctk.CTkEntry(name_row, width=250)
        self.name_entry.pack(side="left", padx=10)
        ctk.CTkButton(name_row, text="Update Name", command=self.update_name).pack(
            side="left"
        )

        date_row = ctk.CTkFrame(edit_card, fg_color="transparent")
        date_row.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(
            date_row, text="Check-in (YYYY-MM-DD):", font=FONT_BODY, width=140
        ).pack(side="left")
        self.checkin_entry = ctk.CTkEntry(date_row, width=120)
        self.checkin_entry.pack(side="left", padx=5)
        ctk.CTkLabel(date_row, text="Check-out:", font=FONT_BODY).pack(side="left")
        self.checkout_entry = ctk.CTkEntry(date_row, width=120)
        self.checkout_entry.pack(side="left", padx=5)
        ctk.CTkButton(date_row, text="Update Dates", command=self.update_dates).pack(
            side="left", padx=10
        )

        self.status = StatusMessage(self)
        self.status.pack(pady=5)

    def _display_guest(self, guest) -> None:
        self.current_guest = guest
        self.table.set_data(
            [
                (
                    guest.code,
                    guest.name,
                    guest.reg_date,
                    guest.room,
                    guest.check_in,
                    guest.check_out,
                    guest.status,
                    guest.days,
                    guest.total,
                )
            ]
        )
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, guest.name)
        self.checkin_entry.delete(0, "end")
        self.checkin_entry.insert(0, str(guest.check_in))
        self.checkout_entry.delete(0, "end")
        self.checkout_entry.insert(0, str(guest.check_out))

    def load_guest(self) -> None:
        try:
            code = validate_booking_code(self.code_entry.get())
            guest = self.service.get_guest(code)
            if not guest:
                raise ValueError("Invalid booking code.")
            self._display_guest(guest)
            self.status.show_info("Booking loaded.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def update_name(self) -> None:
        try:
            if not self.current_guest:
                raise ValueError("Load a booking first.")
            name = validate_name(self.name_entry.get())
            guest = self.service.update_name(self.current_guest.code, name)
            self._display_guest(guest)
            self.status.show_info("Name updated.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def update_dates(self) -> None:
        try:
            if not self.current_guest:
                raise ValueError("Load a booking first.")
            check_in = validate_date_string(
                self.checkin_entry.get(), "Check-in date"
            )
            check_out = validate_date_string(
                self.checkout_entry.get(), "Check-out date"
            )
            guest = self.service.update_dates(
                self.current_guest.code, check_in, check_out
            )
            self._display_guest(guest)
            self.status.show_info("Dates updated. Total recalculated.")
        except Exception as exc:
            self.status.show_error(str(exc))
