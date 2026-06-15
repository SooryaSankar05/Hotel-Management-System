"""Main CustomTkinter application window."""

import customtkinter as ctk

from ui.frames.booking import BookingFrame
from ui.frames.cancel import CancelFrame
from ui.frames.checkin import CheckinFrame
from ui.frames.checkout import CheckoutFrame
from ui.frames.dashboard import DashboardFrame
from ui.frames.room_service import RoomServiceFrame
from ui.frames.search import SearchFrame
from ui.frames.update import UpdateFrame
from ui.theme import COLORS, FONT_BODY, FONT_HEADING


class HotelApp(ctk.CTk):
    NAV_ITEMS = [
        ("Dashboard", "dashboard"),
        ("Booking", "booking"),
        ("Room Service", "room_service"),
        ("Check-In", "checkin"),
        ("Check-Out", "checkout"),
        ("Search", "search"),
        ("Update", "update"),
        ("Cancel", "cancel"),
    ]

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Hotel Management System")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(fg_color=COLORS["bg"])

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content_area()
        self.show_frame("dashboard")

    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0, fg_color=COLORS["sidebar"]
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="Grand Hotel",
            font=FONT_HEADING,
            text_color=COLORS["accent"],
        ).pack(pady=(25, 5))
        ctk.CTkLabel(
            sidebar,
            text="Management System",
            font=FONT_BODY,
            text_color=COLORS["text_muted"],
        ).pack(pady=(0, 25))

        self.nav_buttons = {}
        for label, key in self.NAV_ITEMS:
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                anchor="w",
                fg_color="transparent",
                hover_color=COLORS["card"],
                text_color=COLORS["text"],
                command=lambda k=key: self.show_frame(k),
            )
            btn.pack(fill="x", padx=15, pady=4)
            self.nav_buttons[key] = btn

    def _build_content_area(self) -> None:
        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg"])
        self.content.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.frames = {
            "dashboard": DashboardFrame(self.content),
            "booking": BookingFrame(self.content),
            "room_service": RoomServiceFrame(self.content),
            "checkin": CheckinFrame(self.content),
            "checkout": CheckoutFrame(self.content),
            "search": SearchFrame(self.content),
            "update": UpdateFrame(self.content),
            "cancel": CancelFrame(self.content),
        }
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

    def show_frame(self, name: str) -> None:
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(fg_color=COLORS["card"])
            else:
                btn.configure(fg_color="transparent")

        frame = self.frames[name]
        frame.tkraise()
        if hasattr(frame, "refresh"):
            frame.refresh()

    def on_closing(self) -> None:
        from database.connection import get_db

        get_db().close()
        self.destroy()
