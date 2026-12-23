"""Tests that drive the real screens."""

import unittest
from datetime import date, timedelta
from unittest.mock import patch

from tests import reset_test_database
from ui.app import HotelApp


def fill(entry, value) -> None:
    entry.delete(0, "end")
    entry.insert(0, str(value))


class TestScreens(unittest.TestCase):
    def setUp(self):
        reset_test_database()
        self.app = HotelApp()
        self.addCleanup(self.app.on_closing)

    def test_dropdowns_do_not_accept_typing(self):
        booking = self.app.frames["booking"]
        food = self.app.frames["room_service"]
        for box in (booking.room_type, booking.room_option, food.dish_combo):
            self.assertEqual(box.cget("state"), "readonly")
        booking.room_type.set("Suite Room")
        booking._on_room_type_change("Suite Room")
        self.assertEqual(booking.room_option.get(), "Single Room- Single Bath")

    def test_dashboard_keeps_numbers_and_shows_error_when_database_fails(self):
        dashboard = self.app.frames["dashboard"]
        with patch.object(
            dashboard.guest_service, "get_active_guests", side_effect=OSError("db down")
        ):
            dashboard.refresh()
        self.assertIn("db down", dashboard.status.cget("text"))
        self.assertEqual(len(dashboard.cards_frame.winfo_children()), 4)
        dashboard.refresh()
        self.assertEqual(dashboard.status.cget("text"), "No active bookings.")

    def test_book_order_food_and_check_out(self):
        app = self.app
        booking = app.frames["booking"]
        fill(booking.entries["name"], "Test Guest")
        fill(booking.entries["check_in"], date.today())
        fill(booking.entries["check_out"], date.today() + timedelta(days=1))
        booking.search_rooms()
        self.assertEqual(booking.entries["room_no"].get(), "D201")
        booking.confirm_booking()
        self.assertIn("Booking confirmed", booking.status.cget("text"))
        self.assertEqual(booking.entries["room_no"].get(), "")
        code = booking.service.guest_service.get_active_guests()[0].code
        self.assertIn(str(code), booking.status.cget("text"))

        dashboard = app.frames["dashboard"]
        dashboard.refresh()
        rows = dashboard.bookings_table.tree.get_children()
        self.assertEqual(len(rows), 1)
        self.assertEqual(
            dashboard.bookings_table.tree.item(rows[0], "values")[:3],
            (str(code), "Test Guest", "D201"),
        )

        checkin = app.frames["checkin"]
        fill(checkin.code_entry, code)
        checkin.process_checkin()
        self.assertEqual(checkin.status.cget("text"), "Check-in successful!")

        food = app.frames["room_service"]
        fill(food.code_entry, code)
        for menu in ("2. Chinese Dish", "3. Soup"):
            food.dish_combo.set(menu)
            food.load_menu()
            fill(food.item_no, 1)
            fill(food.qty_entry, 1)
            food.add_to_order()
        self.assertEqual(len(food.order_items), 2)
        food.place_order()
        self.assertIn("Order saved", food.status.cget("text"))

        checkout = app.frames["checkout"]
        fill(checkout.code_entry, code)
        checkout.load_booking()
        self.assertIn("Total due: 82", checkout.details.get("1.0", "end"))
        with patch("ui.frames.checkout.messagebox.askyesno", return_value=True):
            checkout.process_checkout()
        self.assertIn("Charged: 82", checkout.status.cget("text"))

        app.show_frame("dashboard")
        self.assertEqual(dashboard.bookings_table.tree.get_children(), ())
        for name in ("search", "update", "cancel"):
            frame = app.frames[name]
            fill(frame.code_entry, code)
            (frame.search if name == "search" else frame.load_guest)()
            row = frame.table.tree.item(frame.table.tree.get_children()[0], "values")
            self.assertEqual((row[6], row[9][:2]), ("Checked Out", "82"))


if __name__ == "__main__":
    unittest.main()
