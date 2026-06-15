"""Search booking screen."""

import customtkinter as ctk

from services.guest_service import GuestService
from ui.theme import COLORS, FONT_BODY, FONT_TITLE
from ui.widgets import DataTable, StatusMessage
from utils.validators import validate_booking_code


class SearchFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.service = GuestService()

        ctk.CTkLabel(
            self, text="Search Booking", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        card = ctk.CTkFrame(self, fg_color=COLORS["card"])
        card.pack(fill="x", padx=20, pady=10)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(padx=15, pady=15)
        ctk.CTkLabel(row, text="Booking Code:", font=FONT_BODY).pack(side="left")
        self.code_entry = ctk.CTkEntry(row, width=150)
        self.code_entry.pack(side="left", padx=10)
        ctk.CTkButton(
            row, text="Search", fg_color=COLORS["accent"], command=self.search
        ).pack(side="left", padx=5)
        ctk.CTkButton(row, text="Show All", command=self.show_all).pack(
            side="left", padx=5
        )

        table_frame = ctk.CTkFrame(self, fg_color=COLORS["card"])
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.table = DataTable(
            table_frame,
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
        self.table.pack(fill="both", expand=True, padx=5, pady=5)
        self.status = StatusMessage(self)
        self.status.pack(pady=5)

    def _guest_to_row(self, guest) -> tuple:
        return (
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

    def search(self) -> None:
        try:
            code = validate_booking_code(self.code_entry.get())
            guest = self.service.get_guest(code)
            if not guest:
                raise ValueError("No booking found for this code.")
            self.table.set_data([self._guest_to_row(guest)])
            self.status.show_info("Booking found.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def show_all(self) -> None:
        try:
            guests = self.service.get_all_guests()
            rows = [self._guest_to_row(g) for g in guests]
            self.table.set_data(rows)
            self.status.show_info(f"Showing {len(rows)} booking(s).")
        except Exception as exc:
            self.status.show_error(str(exc))
