"""Check-in screen."""

import customtkinter as ctk

from services.checkin_service import CheckinService
from ui.theme import COLORS, FONT_BODY, FONT_TITLE
from ui.widgets import StatusMessage
from utils.validators import validate_booking_code


class CheckinFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.service = CheckinService()

        ctk.CTkLabel(
            self, text="Guest Check-In", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        card = ctk.CTkFrame(self, fg_color=COLORS["card"])
        card.pack(fill="x", padx=20, pady=20)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(padx=20, pady=20)
        ctk.CTkLabel(row, text="Booking Code:", font=FONT_BODY).pack(side="left")
        self.code_entry = ctk.CTkEntry(row, width=150)
        self.code_entry.pack(side="left", padx=10)

        ctk.CTkButton(
            card,
            text="Check In",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.process_checkin,
        ).pack(pady=10)

        self.result = ctk.CTkTextbox(
            self, font=FONT_BODY, fg_color=COLORS["card"], text_color=COLORS["text"]
        )
        self.result.pack(fill="both", expand=True, padx=20, pady=10)
        self.status = StatusMessage(self)
        self.status.pack(pady=5)

    def process_checkin(self) -> None:
        try:
            code = validate_booking_code(self.code_entry.get())
            guest = self.service.check_in(code)
            self.result.delete("1.0", "end")
            self.result.insert(
                "end",
                f"Guest: {guest.name}\n"
                f"Room: {guest.room}\n"
                f"Check-out Date: {guest.check_out}\n"
                f"Status: {guest.status}\n",
            )
            self.status.show_info("Check-in successful!")
        except Exception as exc:
            self.status.show_error(str(exc))
