"""Dashboard with hotel statistics."""

import customtkinter as ctk

from services.guest_service import GuestService
from services.room_service import RoomService
from ui.theme import COLORS, FONT_BODY, FONT_HEADING, FONT_TITLE
from ui.widgets import DataTable, StatusMessage


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.room_service = RoomService()
        self.guest_service = GuestService()

        ctk.CTkLabel(
            self, text="Dashboard", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.pack(fill="x", padx=20, pady=10)

        self.status = StatusMessage(self)
        self.status.pack(pady=5)

        self.guests_table_frame = ctk.CTkFrame(self, fg_color=COLORS["card"])
        self.guests_table_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            self.guests_table_frame,
            text="Active Bookings",
            font=FONT_HEADING,
            text_color=COLORS["text"],
        ).pack(anchor="w", padx=15, pady=10)

        self.bookings_table = DataTable(
            self.guests_table_frame,
            columns=[
                "Code",
                "Name",
                "Room",
                "Check-In",
                "Check-Out",
                "Status",
                "Total",
            ],
        )
        self.bookings_table.pack(fill="both", expand=True, padx=5, pady=5)

        ctk.CTkButton(
            self,
            text="Refresh",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.refresh,
        ).pack(pady=10)

        self.refresh()

    def _create_stat_card(self, title: str, value: str, column: int) -> None:
        card = ctk.CTkFrame(self.cards_frame, fg_color=COLORS["card"], corner_radius=10)
        card.grid(row=0, column=column, padx=10, pady=5, sticky="nsew")
        self.cards_frame.grid_columnconfigure(column, weight=1)
        ctk.CTkLabel(
            card, text=title, font=FONT_BODY, text_color=COLORS["text_muted"]
        ).pack(padx=20, pady=(15, 5))
        ctk.CTkLabel(
            card, text=value, font=FONT_TITLE, text_color=COLORS["accent"]
        ).pack(padx=20, pady=(0, 15))

    def refresh(self) -> None:
        try:
            room_stats = self.room_service.count_by_status()
            guest_stats = self.guest_service.count_by_status()
            guests = self.guest_service.get_active_guests()
        except Exception as exc:
            self.status.show_error(f"Could not refresh: {exc}")
            return
        self.status.clear()

        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        vacant = room_stats.get("Vacant", 0)
        occupied = room_stats.get("Occupied", 0)
        checked_in = guest_stats.get("Checked In", 0)
        pending = guest_stats.get("Not Checked In", 0)

        self._create_stat_card("Vacant Rooms", str(vacant), 0)
        self._create_stat_card("Occupied Rooms", str(occupied), 1)
        self._create_stat_card("Checked In", str(checked_in), 2)
        self._create_stat_card("Pending Check-in", str(pending), 3)

        self.bookings_table.set_data(
            [
                (g.code, g.name, g.room, g.check_in, g.check_out, g.status, g.total)
                for g in guests
            ]
        )
        if not guests:
            self.status.show_info("No active bookings.")
