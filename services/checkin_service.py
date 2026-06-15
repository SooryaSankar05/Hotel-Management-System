"""Check-in operations."""

from models import Guest
from services.guest_service import GuestService


class CheckinService:
    def __init__(self) -> None:
        self.guest_service = GuestService()

    def check_in(self, code: int) -> Guest:
        return self.guest_service.check_in(code)
