"""Room service / food ordering."""

from datetime import datetime
from typing import Dict, List, Tuple

from database.connection import get_db
from models import FoodItem, Guest
from services.guest_service import GuestService
from utils.status import STATUS_CHECKED_IN

DISH_CATEGORIES: Dict[int, str] = {
    1: "Indian Dish",
    2: "Chinese Dish",
    3: "Soup",
    4: "Hot Beverage",
    5: "Juice",
}


class FoodService:
    def __init__(self) -> None:
        self.db = get_db()
        self.guest_service = GuestService()

    def _meal_type_for_indian(self) -> str:
        hour = datetime.now().hour
        if hour < 12:
            return "Breakfast"
        if hour < 17:
            return "Lunch"
        return "Dinner"

    def get_menu(self, dish_choice: int) -> List[FoodItem]:
        if dish_choice not in DISH_CATEGORIES:
            raise ValueError("Invalid dish category.")

        dish = DISH_CATEGORIES[dish_choice]
        cursor = self.db.cursor()
        try:
            if dish == "Indian Dish":
                meal_type = self._meal_type_for_indian()
                cursor.execute(
                    """
                    SELECT code, Type, Dish, Item, Price
                    FROM food WHERE Dish = %s AND Type = %s
                    """,
                    (dish, meal_type),
                )
            else:
                cursor.execute(
                    """
                    SELECT code, Type, Dish, Item, Price
                    FROM food WHERE Dish = %s
                    """,
                    (dish,),
                )
            return [FoodItem.from_row(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def validate_booking_code(self, code: int) -> None:
        guest = self.guest_service.get_guest(code)
        if not guest:
            raise ValueError("Invalid booking code.")
        self._require_checked_in(guest)

    def _require_checked_in(self, guest: Guest) -> None:
        if guest.status != STATUS_CHECKED_IN:
            raise ValueError("Room service is only for checked-in guests.")

    def place_order(self, code: int, order: List[Tuple[FoodItem, int]]) -> float:
        """Save the order on the guest's bill and return its total."""
        if not order:
            raise ValueError("Order is empty.")
        if any(qty <= 0 for _, qty in order):
            raise ValueError("Quantity must be positive.")
        with self.db.transaction() as cursor:
            # The lock stops a check-out from missing this order.
            self._require_checked_in(
                self.guest_service.lock_open_booking(cursor, code)
            )
            cursor.executemany(
                """
                INSERT INTO food_order (guest_code, Item, Quantity, Price)
                VALUES (%s, %s, %s, %s)
                """,
                [(code, food.item, qty, food.price) for food, qty in order],
            )
        return round(sum(food.price * qty for food, qty in order), 2)
