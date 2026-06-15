"""Room service / food ordering."""

from datetime import datetime
from typing import Dict, List, Tuple

from database.connection import get_db
from models import FoodItem
from services.guest_service import GuestService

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
        if not self.guest_service.get_guest(code):
            raise ValueError("Invalid booking code.")

    def calculate_order_total(
        self, menu: List[FoodItem], order: List[Tuple[str, int]]
    ) -> float:
        price_map = {item.item: item.price for item in menu}
        total = 0.0
        for item_name, qty in order:
            if item_name not in price_map:
                raise ValueError(f"Unknown menu item: {item_name}")
            if qty <= 0:
                raise ValueError("Quantity must be positive.")
            total += price_map[item_name] * qty
        return round(total, 2)
