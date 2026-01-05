from enum import Enum


class DiscountUnitsEnum(str, Enum):
    FLAT = "FLAT"
    PERCENTAGE = "PERCENTAGE"

    def __str__(self) -> str:
        return str(self.value)
