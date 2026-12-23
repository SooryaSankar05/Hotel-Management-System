"""Reusable UI widgets."""

import customtkinter as ctk
from tkinter import ttk

from ui.theme import COLORS, FONT_BODY, FONT_HEADING

# Same order as Guest.as_tuple()
GUEST_COLUMNS = [
    "Code",
    "Name",
    "Reg Date",
    "Room",
    "Check-In",
    "Check-Out",
    "Status",
    "Days",
    "Total",
    "Charged",
]


class DataTable(ctk.CTkFrame):
    """Scrollable table built on ttk.Treeview."""

    def __init__(self, master, columns, **kwargs):
        super().__init__(master, fg_color=COLORS["card"], **kwargs)
        self.columns = columns
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Hotel.Treeview",
            background=COLORS["card"],
            foreground=COLORS["text"],
            fieldbackground=COLORS["card"],
            borderwidth=0,
            font=FONT_BODY,
        )
        style.configure(
            "Hotel.Treeview.Heading",
            background=COLORS["sidebar"],
            foreground=COLORS["text"],
            font=FONT_HEADING,
        )
        style.map(
            "Hotel.Treeview",
            background=[("selected", COLORS["accent"])],
        )

        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            style="Hotel.Treeview",
            height=12,
        )
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=110)

        scrollbar = ctk.CTkScrollbar(self, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

    def set_data(self, rows):
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            values = ["" if value is None else value for value in row]
            self.tree.insert("", "end", values=values)

    def get_selected(self):
        selected = self.tree.selection()
        if not selected:
            return None
        return self.tree.item(selected[0], "values")


class StatusMessage(ctk.CTkLabel):
    """Inline status / error message label."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            text="",
            font=FONT_BODY,
            text_color=COLORS["text_muted"],
            **kwargs,
        )

    def show_info(self, message: str) -> None:
        self.configure(text=message, text_color=COLORS["success"])

    def show_error(self, message: str) -> None:
        self.configure(text=message, text_color=COLORS["accent"])

    def clear(self) -> None:
        self.configure(text="", text_color=COLORS["text_muted"])
