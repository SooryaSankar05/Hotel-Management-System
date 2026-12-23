"""Check-out screen."""

import customtkinter as ctk
from tkinter import messagebox

from services.checkout_service import CheckoutService
from ui.theme import COLORS, FONT_BODY, FONT_TITLE
from ui.widgets import StatusMessage
from utils.validators import validate_booking_code


class CheckoutFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.service = CheckoutService()

        ctk.CTkLabel(
            self, text="Guest Check-Out", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        card = ctk.CTkFrame(self, fg_color=COLORS["card"])
        card.pack(fill="x", padx=20, pady=20)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(padx=20, pady=20)
        ctk.CTkLabel(row, text="Booking Code:", font=FONT_BODY).pack(side="left")
        self.code_entry = ctk.CTkEntry(row, width=150)
        self.code_entry.pack(side="left", padx=10)

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(pady=10)
        ctk.CTkButton(
            btn_row,
            text="Load Booking",
            command=self.load_booking,
        ).pack(side="left", padx=5)
        ctk.CTkButton(
            btn_row,
            text="Process Check-Out",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.process_checkout,
        ).pack(side="left", padx=5)

        self.details = ctk.CTkTextbox(
            self, font=FONT_BODY, fg_color=COLORS["card"], text_color=COLORS["text"]
        )
        self.details.pack(fill="both", expand=True, padx=20, pady=10)
        self.status = StatusMessage(self)
        self.status.pack(pady=5)
        self._current_code = None

    def load_booking(self) -> None:
        try:
            code = validate_booking_code(self.code_entry.get())
            guest = self.service.get_guest_for_checkout(code)
            if not guest:
                raise ValueError("Invalid booking code.")
            self._current_code = code
            food = self.service.get_food_total(code)
            self.details.delete("1.0", "end")
            self.details.insert(
                "end",
                f"Name: {guest.name}\n"
                f"Room: {guest.room}\n"
                f"Check-in: {guest.check_in}\n"
                f"Check-out: {guest.check_out}\n"
                f"Status: {guest.status}\n"
                f"Room total: {guest.total}\n"
                f"Room service: {food}\n"
                f"Total due: {round(guest.total + food, 2)}\n",
            )
            self.status.show_info("Booking loaded.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def process_checkout(self) -> None:
        try:
            code = validate_booking_code(self.code_entry.get())
            guest = self.service.get_guest_for_checkout(code)
            if not guest:
                raise ValueError("Invalid booking code.")
            due = round(guest.total + self.service.get_food_total(code), 2)

            if not messagebox.askyesno(
                "Confirm Check-Out",
                f"Process check-out for {guest.name}?\nTotal due: {due}",
            ):
                return

            charge = self.service.check_out(code)
            self.details.delete("1.0", "end")
            self._current_code = None
            self.status.show_info(f"Check-out complete. Charged: {charge}. Room freed.")
        except Exception as exc:
            self.status.show_error(str(exc))
