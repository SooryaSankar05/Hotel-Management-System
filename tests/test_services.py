"""Integration tests for hotel management services."""

import unittest
from datetime import date, timedelta

from database.connection import DatabaseManager, get_db
from services.booking_service import BookingService
from services.checkin_service import CheckinService
from services.checkout_service import CheckoutService
from services.food_service import FoodService
from services.guest_service import GuestService
from services.room_service import RoomService
from utils.config import get_db_config
from utils.date_utils import calculate_stay_days


def setUpModule():
    # These tests delete bookings, so never run them on the real database.
    if not get_db_config().database.endswith("_test"):
        raise RuntimeError("Set DB_NAME to a database ending in _test to run tests.")


class TestDateUtils(unittest.TestCase):
    def test_calculate_stay_days(self):
        check_in = date(2026, 6, 10)
        check_out = date(2026, 6, 15)
        self.assertEqual(calculate_stay_days(check_in, check_out), 5)

    def test_invalid_stay_days(self):
        with self.assertRaises(ValueError):
            calculate_stay_days(date(2026, 6, 15), date(2026, 6, 10))


class TestRoomService(unittest.TestCase):
    def setUp(self):
        self.service = RoomService()

    def test_get_all_rooms(self):
        rooms = self.service.get_all_rooms()
        self.assertGreater(len(rooms), 0)

    def test_count_by_status(self):
        counts = self.service.count_by_status()
        self.assertIn("Vacant", counts)


class TestConnection(unittest.TestCase):
    def test_reads_see_changes_from_another_pc(self):
        other_pc = DatabaseManager()
        self.addCleanup(other_pc.close)
        service = RoomService()
        service.set_room_status("S101", "Vacant")
        self.assertEqual(service.get_room("S101").status, "Vacant")
        with other_pc.transaction() as cursor:
            cursor.execute("UPDATE room SET Status = 'Occupied' WHERE Roomno = 'S101'")
        self.assertEqual(service.get_room("S101").status, "Occupied")
        service.set_room_status("S101", "Vacant")


class TestGuestWorkflow(unittest.TestCase):
    """End-to-end booking lifecycle test using a temporary room."""

    @classmethod
    def setUpClass(cls):
        cls.db = get_db()
        cls.guest_service = GuestService()
        cls.booking_service = BookingService()
        cls.checkin_service = CheckinService()
        cls.checkout_service = CheckoutService()
        cls.test_room = "D201"
        cls.test_code = None

        cursor = cls.db.cursor()
        cursor.execute(
            "UPDATE room SET Status = 'Vacant' WHERE Roomno = %s", (cls.test_room,)
        )
        cursor.execute("DELETE FROM guest WHERE Room = %s", (cls.test_room,))
        cursor.close()

    @classmethod
    def tearDownClass(cls):
        cursor = cls.db.cursor()
        if cls.test_code:
            cursor.execute("DELETE FROM guest WHERE code = %s", (cls.test_code,))
        cursor.execute(
            "UPDATE room SET Status = 'Vacant' WHERE Roomno = %s", (cls.test_room,)
        )
        cursor.close()
        cls.db.close()

    def test_01_create_booking(self):
        check_in = date.today()
        check_out = check_in + timedelta(days=3)
        guest = self.booking_service.create_booking(
            name="Test Guest",
            reg_date=date.today(),
            room_no=self.test_room,
            check_in=check_in,
            check_out=check_out,
        )
        TestGuestWorkflow.test_code = guest.code
        self.assertEqual(guest.days, 3)
        self.assertEqual(guest.status, "Not Checked In")

        room = RoomService().get_room(self.test_room)
        self.assertEqual(room.status, "Occupied")

    def test_02_search_booking(self):
        guest = self.guest_service.get_guest(self.test_code)
        self.assertIsNotNone(guest)
        self.assertEqual(guest.name, "Test Guest")

    def test_03_update_name(self):
        guest = self.guest_service.update_name(self.test_code, "Updated Guest")
        self.assertEqual(guest.name, "Updated Guest")

    def test_04_update_dates(self):
        check_in = date.today()
        check_out = check_in + timedelta(days=5)
        guest = self.guest_service.update_dates(
            self.test_code, check_in, check_out
        )
        self.assertEqual(guest.days, 5)

    def test_05_check_in(self):
        guest = self.checkin_service.check_in(self.test_code)
        self.assertEqual(guest.status, "Checked In")

    def test_05b_cancel_rejected_after_check_in(self):
        with self.assertRaises(ValueError):
            self.guest_service.cancel_booking(self.test_code)
        self.assertIsNotNone(self.guest_service.get_guest(self.test_code))

    def test_06_food_service(self):
        food_service = FoodService()
        food_service.validate_booking_code(self.test_code)
        menu = food_service.get_menu(2)
        self.assertGreater(len(menu), 0)
        total = food_service.calculate_order_total(
            menu, [(menu[0].item, 2)]
        )
        self.assertGreater(total, 0)

    def test_07_check_out(self):
        self.checkout_service.check_out(self.test_code)
        guest = self.guest_service.get_guest(self.test_code)
        self.assertIsNone(guest)
        room = RoomService().get_room(self.test_room)
        self.assertEqual(room.status, "Vacant")
        TestGuestWorkflow.test_code = None

    def test_08_cancel_booking(self):
        check_in = date.today() + timedelta(days=10)
        check_out = check_in + timedelta(days=2)
        guest = self.booking_service.create_booking(
            name="Cancel Test",
            reg_date=date.today(),
            room_no=self.test_room,
            check_in=check_in,
            check_out=check_out,
        )
        charge = self.guest_service.cancel_booking(guest.code)
        self.assertEqual(charge, round(guest.total * 0.1, 2))
        room = RoomService().get_room(self.test_room)
        self.assertEqual(room.status, "Vacant")


if __name__ == "__main__":
    unittest.main()
