from enum import Enum


class PartnerQuoteRequestsRetrieveStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    NEW = "NEW"
    SENT_TO_PARENT = "SENT_TO_PARENT"

    def __str__(self) -> str:
        return str(self.value)
