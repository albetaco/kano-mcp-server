from enum import Enum


class BookingStatusUpdateActionEnum(str, Enum):
    APPROVE = "approve"
    CANCEL = "cancel"
    CONFIRM = "confirm"
    REJECT = "reject"

    def __str__(self) -> str:
        return str(self.value)
