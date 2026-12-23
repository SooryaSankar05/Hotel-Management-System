"""Room service / food ordering screen."""

import customtkinter as ctk

from services.food_service import DISH_CATEGORIES, FoodService
from ui.theme import COLORS, FONT_BODY, FONT_HEADING, FONT_TITLE
from ui.widgets import DataTable, StatusMessage
from utils.validators import validate_booking_code


class RoomServiceFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.service = FoodService()
        self.menu_items = []
        self.order_items = []
        self.order_code = None

        ctk.CTkLabel(
            self, text="Room Service", font=FONT_TITLE, text_color=COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 10))

        top = ctk.CTkFrame(self, fg_color=COLORS["card"])
        top.pack(fill="x", padx=20, pady=10)

        row1 = ctk.CTkFrame(top, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(row1, text="Booking Code:", font=FONT_BODY).pack(side="left")
        self.code_entry = ctk.CTkEntry(row1, width=120)
        self.code_entry.pack(side="left", padx=10)

        row2 = ctk.CTkFrame(top, fg_color="transparent")
        row2.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(row2, text="Dish Category:", font=FONT_BODY).pack(side="left")
        self.dish_combo = ctk.CTkComboBox(
            row2,
            values=[f"{k}. {v}" for k, v in DISH_CATEGORIES.items()],
            width=220,
            state="readonly",
        )
        self.dish_combo.pack(side="left", padx=10)
        if self.dish_combo.cget("values"):
            self.dish_combo.set(self.dish_combo.cget("values")[0])

        ctk.CTkButton(
            top,
            text="Load Menu",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.load_menu,
        ).pack(pady=10)

        menu_frame = ctk.CTkFrame(self, fg_color=COLORS["card"])
        menu_frame.pack(fill="both", expand=True, padx=20, pady=5)
        ctk.CTkLabel(menu_frame, text="Menu", font=FONT_HEADING).pack(
            anchor="w", padx=15, pady=5
        )
        self.menu_table = DataTable(
            menu_frame, columns=["S.No", "Item", "Price"]
        )
        self.menu_table.pack(fill="both", expand=True, padx=5, pady=5)

        order_frame = ctk.CTkFrame(self, fg_color=COLORS["card"])
        order_frame.pack(fill="x", padx=20, pady=10)
        order_row = ctk.CTkFrame(order_frame, fg_color="transparent")
        order_row.pack(padx=15, pady=10)
        ctk.CTkLabel(order_row, text="Item S.No:", font=FONT_BODY).pack(side="left")
        self.item_no = ctk.CTkEntry(order_row, width=60)
        self.item_no.pack(side="left", padx=5)
        ctk.CTkLabel(order_row, text="Qty:", font=FONT_BODY).pack(side="left")
        self.qty_entry = ctk.CTkEntry(order_row, width=60)
        self.qty_entry.pack(side="left", padx=5)
        ctk.CTkButton(order_row, text="Add to Order", command=self.add_to_order).pack(
            side="left", padx=10
        )
        ctk.CTkButton(
            order_row,
            text="Place Order",
            fg_color=COLORS["success"],
            hover_color="#27ae60",
            command=self.place_order,
        ).pack(side="left", padx=5)

        self.order_label = ctk.CTkLabel(
            order_frame, text="Order: (empty)", font=FONT_BODY, anchor="w"
        )
        self.order_label.pack(fill="x", padx=15, pady=10)

        self.status = StatusMessage(self)
        self.status.pack(pady=5)

    def _get_dish_choice(self) -> int:
        return int(self.dish_combo.get().split(".")[0])

    def load_menu(self) -> None:
        try:
            code = validate_booking_code(self.code_entry.get())
            self.service.validate_booking_code(code)
            self.menu_items = self.service.get_menu(self._get_dish_choice())
            rows = [
                (idx + 1, item.item, item.price)
                for idx, item in enumerate(self.menu_items)
            ]
            self.menu_table.set_data(rows)
            # Keep the order across menus, but never carry it to another guest.
            if code != self.order_code:
                self.order_code = code
                self.order_items = []
                self.order_label.configure(text="Order: (empty)")
            self.status.show_info(f"Loaded {len(rows)} menu items.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def add_to_order(self) -> None:
        try:
            if not self.menu_items:
                raise ValueError("Load the menu first.")
            sno = int(self.item_no.get())
            qty = int(self.qty_entry.get())
            if sno < 1 or sno > len(self.menu_items):
                raise ValueError("Invalid item number.")
            if qty <= 0:
                raise ValueError("Quantity must be positive.")
            item = self.menu_items[sno - 1]
            self.order_items.append((item, qty))
            summary = ", ".join(f"{i.item} x{q}" for i, q in self.order_items)
            self.order_label.configure(
                text=f"Order for {self.order_code}: {summary}"
            )
            self.status.show_info("Item added.")
        except Exception as exc:
            self.status.show_error(str(exc))

    def place_order(self) -> None:
        try:
            total = self.service.place_order(self.order_code, self.order_items)
            self.status.show_info(
                f"Order saved to the bill. Total: {total} Rupees."
            )
            self.order_items = []
            self.order_label.configure(text="Order: (empty)")
        except Exception as exc:
            self.status.show_error(str(exc))
