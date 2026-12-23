"""Cancel booking screen."""

import customtkinter as ctk
from tkinter import messagebox

from services.guest_service import GuestService
from ui.theme import COLORS, FONT_BODY, FONT_TITLE
from ui.widgets import GUEST_COLUMNS, DataTable, StatusMessage
from utils.status import STATUS_NOT_CHECKED_IN
from utils.validators import validate_booking_code


class CancelFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.service = GuestService()
        self.current_guest = None

        ctk.CTkLabel(
            self, text="Cancel Booking", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        card = ctk.CTkFrame(self, fg_color=COLORS["card"])
        card.pack(fill="x", padx=20, pady=10)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(padx=15, pady=15)
        ctk.CTkLabel(row, text="Booking Code:", font=FONT_BODY).pack(side="left")
        self.code_entry = ctk.CTkEntry(row, width=150)
        self.code_entry.pack(side="left", padx=10)
        ctk.CTkButton(row, text="Load", command=self.load_guest).pack(side="left", padx=5)
        ctk.CTkButton(
            row,
            text="Cancel Booking",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.cancel_booking,
        ).pack(side="left", padx=5)

        self.table = DataTable(
            self,
            columns=GUEST_COLUMNS,
        )
        self.table.pack(fill="both", expand=True, padx=20, pady=10)

        self.charge_label = ctk.CTkLabel(
            self, text="", font=FONT_BODY, text_color=COLORS["warning"]
        )
        self.charge_label.pack(pady=5)
        self.status = StatusMessage(self)
        self.status.pack(pady=5)

    def load_guest(self) -> None:
        try:
            code = validate_booking_code(self.code_entry.get())
            guest = self.service.get_guest(code)
            if not guest:
                raise ValueError("Invalid booking code.")
            self.current_guest = guest
            self.table.set_data([guest.as_tuple()])
            text = ""
            if guest.status == STATUS_NOT_CHECKED_IN:
                text = f"Cancellation charge (10%): {guest.cancellation_charge}"
            self.charge_label.configure(text=text)
            self.status.show_info("Booking loaded.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def cancel_booking(self) -> None:
        try:
            if not self.current_guest:
                raise ValueError("Load a booking first.")
            charge = self.current_guest.cancellation_charge
            if not messagebox.askyesno(
                "Confirm Cancellation",
                f"Cancel booking for {self.current_guest.name}?\n"
                f"Cancellation charge: {charge}",
            ):
                return
            charge = self.service.cancel_booking(self.current_guest.code)
            self.current_guest = None
            self.table.set_data([])
            self.charge_label.configure(text="")
            self.status.show_info(f"Booking cancelled. Charge: {charge}")
        except Exception as exc:
            self.status.show_error(str(exc))
