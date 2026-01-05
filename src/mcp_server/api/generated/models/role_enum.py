from enum import Enum


class RoleEnum(str, Enum):
    OWNER = "OWNER"
    STAFF = "STAFF"

    def __str__(self) -> str:
        return str(self.value)
