"""Integration tests for hotel management services."""

import threading
import unittest
from datetime import date, timedelta

from database.connection import DatabaseManager, get_db
from database.migrate_statuses import migrate_statuses
from services.booking_service import BookingService
from services.food_service import FoodService
from services.guest_service import GuestService
from services.room_service import RoomService
from tests import reset_test_database
from utils.date_utils import calculate_stay_days

ROOM = "D201"  # Double Room, Single Bath, 80 per night
TODAY = date.today()


def day(offset: int) -> date:
    return TODAY + timedelta(days=offset)


class TestDateUtils(unittest.TestCase):
    def test_calculate_stay_days(self):
        self.assertEqual(calculate_stay_days(date(2026, 6, 10), date(2026, 6, 15)), 5)

    def test_invalid_stay_days(self):
        with self.assertRaises(ValueError):
            calculate_stay_days(date(2026, 6, 15), date(2026, 6, 10))


class DatabaseTestCase(unittest.TestCase):
    def setUp(self):
        reset_test_database()
        self.addCleanup(get_db().close)
        self.guests = GuestService()
        self.rooms = RoomService()

    def book(self, start: int, end: int, room: str = ROOM):
        return self.guests.create_booking("Test Guest", TODAY, room, day(start), day(end))

    def move_to(self, code: int, start: int, end: int) -> None:
        """Put a booking on past dates, as if time had gone by."""
        with get_db().transaction() as cursor:
            cursor.execute(
                "UPDATE guest SET checkin = %s, checkout = %s WHERE code = %s",
                (day(start), day(end), code),
            )

    def room_status(self) -> str:
        return self.rooms.get_room(ROOM).status


class TestBookingDates(DatabaseTestCase):
    def test_future_booking_leaves_room_free_today(self):
        guest = self.book(30, 33)
        self.assertEqual((guest.days, guest.total), (3, 240))
        self.assertEqual(self.room_status(), "Vacant")
        self.book(0, 2)

    def test_overlapping_dates_are_rejected(self):
        self.book(10, 15)
        for start, end in [(10, 15), (9, 11), (14, 16), (11, 12), (9, 16)]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                self.book(start, end)

    def test_same_day_turnover_is_allowed(self):
        self.book(10, 15)
        self.book(15, 17)
        self.book(8, 10)

    def test_search_hides_only_rooms_booked_for_those_dates(self):
        self.book(10, 15)
        search = BookingService().find_vacant_rooms

        def found(start, end):
            return ROOM in [r.room_no for r in search(1, 1, day(start), day(end))]

        self.assertFalse(found(14, 16))
        self.assertTrue(found(15, 16))

    def test_past_check_in_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "past"):
            self.book(-1, 2)
        code = self.book(1, 2).code
        with self.assertRaisesRegex(ValueError, "past"):
            self.guests.update_dates(code, day(-1), day(2))

    def test_staying_guest_can_extend(self):
        code = self.book(0, 2).code
        self.guests.check_in(code)
        self.move_to(code, -1, 1)
        self.assertEqual(self.guests.update_dates(code, day(-1), day(3)).days, 4)

    def test_unknown_room_is_rejected(self):
        with self.assertRaises(ValueError):
            self.book(1, 2, room="NOPE")

    def test_changing_dates_checks_other_bookings_but_not_itself(self):
        guest = self.book(10, 15)
        self.book(20, 25)
        updated = self.guests.update_dates(guest.code, day(12), day(20))
        self.assertEqual((updated.days, updated.total), (8, 640))
        with self.assertRaises(ValueError):
            self.guests.update_dates(guest.code, day(12), day(21))


class TestTwoPCs(DatabaseTestCase):
    def test_reads_see_changes_from_another_pc(self):
        self.assertEqual(self.room_status(), "Vacant")
        other_pc = DatabaseManager()
        self.addCleanup(other_pc.close)
        with other_pc.transaction() as cursor:
            cursor.execute("UPDATE room SET Status = 'Occupied' WHERE Roomno = %s", (ROOM,))
        self.assertEqual(self.room_status(), "Occupied")

    def test_only_one_pc_can_book_the_room(self):
        barrier = threading.Barrier(2, timeout=30)
        results = []

        def book_from_new_pc():
            service = GuestService()
            service.db = DatabaseManager()
            try:
                service.db.connect()
                barrier.wait()
                service.create_booking("Test Guest", TODAY, ROOM, day(1), day(3))
                results.append("booked")
            except ValueError:
                results.append("rejected")
            finally:
                service.db.close()

        threads = [threading.Thread(target=book_from_new_pc) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sorted(results), ["booked", "rejected"])


class TestStay(DatabaseTestCase):
    def test_checkout_keeps_the_booking_and_the_charge(self):
        code = self.book(0, 3).code
        self.guests.check_in(code)
        self.assertEqual(self.room_status(), "Occupied")

        self.assertEqual(self.guests.check_out(code), 240)
        guest = self.guests.get_guest(code)
        self.assertEqual((guest.status, guest.charge), ("Checked Out", 240))
        self.assertEqual(self.room_status(), "Vacant")
        self.assertEqual(self.guests.get_active_guests(), [])
        self.assertEqual(len(self.guests.get_all_guests()), 1)
        self.book(0, 3)

    def test_cancel_keeps_the_booking_and_frees_the_dates(self):
        code = self.book(10, 12).code
        self.assertEqual(self.guests.cancel_booking(code), 16)
        guest = self.guests.get_guest(code)
        self.assertEqual((guest.status, guest.charge), ("Cancelled", 16))
        self.book(10, 12)

    def test_closed_booking_cannot_be_changed(self):
        code = self.book(0, 2).code
        self.guests.cancel_booking(code)
        for action in (
            lambda: self.guests.check_in(code),
            lambda: self.guests.check_out(code),
            lambda: self.guests.cancel_booking(code),
            lambda: self.guests.update_name(code, "New Name"),
            lambda: self.guests.update_dates(code, day(1), day(2)),
        ):
            with self.assertRaisesRegex(ValueError, "closed"):
                action()

    def test_check_in_rules(self):
        early = self.book(5, 6).code
        ended = self.book(0, 3).code
        self.move_to(ended, -3, 0)
        for code in (early, ended):
            with self.assertRaises(ValueError):
                self.guests.check_in(code)

    def test_check_in_waits_for_the_last_guest_to_leave(self):
        staying = self.book(0, 2)
        self.guests.check_in(staying.code)
        self.move_to(staying.code, -2, 0)
        arriving = self.book(0, 2).code
        with self.assertRaisesRegex(ValueError, "still occupied"):
            self.guests.check_in(arriving)
        self.assertEqual(self.guests.get_guest(arriving).status, "Not Checked In")
        self.guests.check_out(staying.code)
        self.guests.check_in(arriving)

    def test_checked_in_guest_cannot_cancel_and_others_cannot_check_out(self):
        code = self.book(0, 2).code
        with self.assertRaises(ValueError):
            self.guests.check_out(code)
        self.guests.check_in(code)
        with self.assertRaises(ValueError):
            self.guests.cancel_booking(code)

    def test_update_name(self):
        code = self.book(1, 2).code
        self.assertEqual(self.guests.update_name(code, "New Name").name, "New Name")


class TestStatusMigration(DatabaseTestCase):
    def test_old_status_with_full_stop_is_counted(self):
        code = self.book(1, 2).code
        with get_db().transaction() as cursor:
            cursor.execute(
                "UPDATE guest SET Status = 'not checked in.' WHERE code = %s", (code,)
            )
        migrate_statuses()
        self.assertEqual(self.guests.count_by_status(), {"Not Checked In": 1})


class TestFood(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        self.food = FoodService()
        self.noodles = self.food.get_menu(2)[0]
        self.soup = self.food.get_menu(3)[0]

    def test_orders_from_several_menus_are_added_to_the_bill(self):
        code = self.book(0, 1).code
        self.guests.check_in(code)
        first = self.food.place_order(code, [(self.noodles, 2), (self.soup, 1)])
        second = self.food.place_order(code, [(self.soup, 3)])
        expected = round(self.noodles.price * 2 + self.soup.price * 4, 2)
        self.assertAlmostEqual(first + second, expected)
        self.assertAlmostEqual(self.guests.check_out(code), 80 + expected)
        self.assertAlmostEqual(self.guests.get_guest(code).charge, 80 + expected)

    def test_bad_orders_are_not_saved(self):
        code = self.book(0, 1).code
        with self.assertRaises(ValueError):  # not checked in
            self.food.place_order(code, [(self.soup, 1)])
        self.guests.check_in(code)
        for order in ([], [(self.soup, 1), (self.soup, 0)]):
            with self.assertRaises(ValueError):
                self.food.place_order(code, order)
        self.assertEqual(self.guests.get_food_total(code), 0)


if __name__ == "__main__":
    unittest.main()
