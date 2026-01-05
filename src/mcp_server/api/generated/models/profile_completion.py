from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="ProfileCompletion")


@_attrs_define
class ProfileCompletion:
    """Serializer for profile completion status.

    Attributes:
        percentage (float):
        missing_fields (list[str]):
        is_complete (bool):
    """

    percentage: float
    missing_fields: list[str]
    is_complete: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        percentage = self.percentage

        missing_fields = self.missing_fields

        is_complete = self.is_complete

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "percentage": percentage,
                "missing_fields": missing_fields,
                "is_complete": is_complete,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        percentage = d.pop("percentage")

        missing_fields = cast(list[str], d.pop("missing_fields"))

        is_complete = d.pop("is_complete")

        profile_completion = cls(
            percentage=percentage,
            missing_fields=missing_fields,
            is_complete=is_complete,
        )

        profile_completion.additional_properties = d
        return profile_completion

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
