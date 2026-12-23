"""Check-out operations."""

from services.guest_service import GuestService


class CheckoutService:
    def __init__(self) -> None:
        self.guest_service = GuestService()

    def check_out(self, code: int) -> float:
        return self.guest_service.check_out(code)

    def get_guest_for_checkout(self, code: int):
        return self.guest_service.get_guest(code)

    def get_food_total(self, code: int) -> float:
        return self.guest_service.get_food_total(code)
