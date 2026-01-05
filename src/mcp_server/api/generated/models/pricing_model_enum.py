from enum import Enum


class PricingModelEnum(str, Enum):
    FIXED = "FIXED"
    PER_CHILD = "PER_CHILD"
    PER_HOUR = "PER_HOUR"

    def __str__(self) -> str:
        return str(self.value)
