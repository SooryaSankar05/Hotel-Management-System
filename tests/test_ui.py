"""One stay, driven through the real screens."""

import unittest
from datetime import date, timedelta
from unittest.mock import patch

from tests import reset_test_database
from ui.app import HotelApp


def fill(entry, value) -> None:
    entry.delete(0, "end")
    entry.insert(0, str(value))


class TestStayThroughScreens(unittest.TestCase):
    def test_book_order_food_and_check_out(self):
        reset_test_database()
        app = HotelApp()
        self.addCleanup(app.on_closing)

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
        self.assertIn(
            "No active bookings", app.frames["dashboard"].bookings_text.get("1.0", "end")
        )
        for name in ("search", "update", "cancel"):
            frame = app.frames[name]
            fill(frame.code_entry, code)
            (frame.search if name == "search" else frame.load_guest)()
            row = frame.table.tree.item(frame.table.tree.get_children()[0], "values")
            self.assertEqual((row[6], row[9][:2]), ("Checked Out", "82"))


if __name__ == "__main__":
    unittest.main()
