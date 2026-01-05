from enum import Enum


class ManagerQuoteRequestsRetrieveStatus(str, Enum):
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    NEW = "new"
    SENT_TO_PARENT = "sent_to_parent"

    def __str__(self) -> str:
        return str(self.value)
