"""Booking form and room selection."""

from datetime import date

import customtkinter as ctk

from services.booking_service import BookingService
from ui.theme import COLORS, FONT_BODY, FONT_HEADING, FONT_TITLE
from ui.widgets import DataTable, StatusMessage
from utils.validators import validate_date_string, validate_name


class BookingFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.service = BookingService()
        self.selected_room = ctk.StringVar(value="")

        ctk.CTkLabel(
            self, text="New Booking", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        form = ctk.CTkFrame(self, fg_color=COLORS["card"])
        form.pack(fill="x", padx=20, pady=10)

        row1 = ctk.CTkFrame(form, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(row1, text="Room Type:", font=FONT_BODY).pack(side="left")
        self.room_type = ctk.CTkComboBox(
            row1,
            values=[label for _, label in self.service.get_room_types()],
            command=self._on_room_type_change,
            width=200,
            state="readonly",
        )
        self.room_type.pack(side="left", padx=10)
        if self.room_type.cget("values"):
            self.room_type.set(self.room_type.cget("values")[0])

        row2 = ctk.CTkFrame(form, fg_color="transparent")
        row2.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(row2, text="Option:", font=FONT_BODY).pack(side="left")
        self.room_option = ctk.CTkComboBox(
            row2, values=[], width=280, state="readonly"
        )
        self.room_option.pack(side="left", padx=10)

        self.entries = {}
        self._add_entry(form, "Check-in (YYYY-MM-DD)", "check_in")
        self._add_entry(form, "Check-out (YYYY-MM-DD)", "check_out")

        ctk.CTkButton(
            form,
            text="Search Vacant Rooms",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.search_rooms,
        ).pack(pady=10)

        table_frame = ctk.CTkFrame(self, fg_color=COLORS["card"])
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        ctk.CTkLabel(
            table_frame, text="Available Rooms", font=FONT_HEADING
        ).pack(anchor="w", padx=15, pady=10)
        self.rooms_table = DataTable(
            table_frame, columns=["Room No", "Type", "Option", "Price"]
        )
        self.rooms_table.pack(fill="both", expand=True, padx=5, pady=5)

        guest_form = ctk.CTkFrame(self, fg_color=COLORS["card"])
        guest_form.pack(fill="x", padx=20, pady=10)

        fields = [
            ("Guest Name", "name"),
            ("Registration Date (YYYY-MM-DD)", "reg_date"),
            ("Room Number", "room_no"),
        ]
        for label, key in fields:
            self._add_entry(guest_form, label, key)

        self.entries["reg_date"].insert(0, str(date.today()))

        ctk.CTkButton(
            guest_form,
            text="Confirm Booking",
            fg_color=COLORS["success"],
            hover_color="#27ae60",
            command=self.confirm_booking,
        ).pack(pady=15)

        self.status = StatusMessage(self)
        self.status.pack(pady=5)
        self._on_room_type_change(self.room_type.get())

    def _add_entry(self, parent, label: str, key: str) -> None:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(row, text=label, font=FONT_BODY, width=220, anchor="w").pack(
            side="left"
        )
        entry = ctk.CTkEntry(row, width=250)
        entry.pack(side="left", padx=10)
        self.entries[key] = entry

    def _read_dates(self) -> tuple:
        return (
            validate_date_string(self.entries["check_in"].get(), "Check-in date"),
            validate_date_string(self.entries["check_out"].get(), "Check-out date"),
        )

    def _get_room_type_id(self) -> int:
        label = self.room_type.get()
        for rid, name in self.service.get_room_types():
            if name == label:
                return rid
        return 1

    def _get_option_id(self) -> int:
        label = self.room_option.get()
        for oid, name in self.service.get_room_options(self._get_room_type_id()):
            if name == label:
                return oid
        return 1

    def _on_room_type_change(self, _value) -> None:
        options = self.service.get_room_options(self._get_room_type_id())
        labels = [name for _, name in options]
        self.room_option.configure(values=labels)
        if labels:
            self.room_option.set(labels[0])

    def search_rooms(self) -> None:
        try:
            rooms = self.service.find_vacant_rooms(
                self._get_room_type_id(), self._get_option_id(), *self._read_dates()
            )
            rows = [(r.room_no, r.room_type, r.options, r.price) for r in rooms]
            self.rooms_table.set_data(rows)
            if rows:
                self.entries["room_no"].delete(0, "end")
                self.entries["room_no"].insert(0, rows[0][0])
                self.status.show_info(f"Found {len(rows)} vacant room(s).")
            else:
                self.status.show_error("No vacant rooms for these dates.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def confirm_booking(self) -> None:
        try:
            name = validate_name(self.entries["name"].get())
            reg_date = validate_date_string(
                self.entries["reg_date"].get(), "Registration date"
            )
            room_no = self.entries["room_no"].get().strip()
            check_in, check_out = self._read_dates()
            if not room_no:
                raise ValueError("Room number is required.")

            guest = self.service.create_booking(
                name=name,
                reg_date=reg_date,
                room_no=room_no,
                check_in=check_in,
                check_out=check_out,
            )
            # search_rooms() sets its own status and pre-fills the next vacant room
            self.search_rooms()
            self.entries["room_no"].delete(0, "end")
            self.status.show_info(
                f"Booking confirmed! Code: {guest.code} | Total: {guest.total}"
            )
        except Exception as exc:
            self.status.show_error(str(exc))
