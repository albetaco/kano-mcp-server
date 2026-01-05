from enum import Enum


class ManagerCalendarEventsRetrieveEventType(str, Enum):
    ALL = "all"
    BOOKINGS = "bookings"
    CLOSURES = "closures"
    DISCOUNTS = "discounts"

    def __str__(self) -> str:
        return str(self.value)
