from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

T = TypeVar("T", bound="KidRequest")


@_attrs_define
class KidRequest:
    """Serializer for kid (Person) data.

    Attributes:
        first_name (str):
        birth_date (datetime.date):
        gender (str):
    """

    first_name: str
    birth_date: datetime.date
    gender: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        first_name = self.first_name

        birth_date = self.birth_date.isoformat()

        gender = self.gender

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "first_name": first_name,
                "birth_date": birth_date,
                "gender": gender,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        first_name = d.pop("first_name")

        birth_date = isoparse(d.pop("birth_date")).date()

        gender = d.pop("gender")

        kid_request = cls(
            first_name=first_name,
            birth_date=birth_date,
            gender=gender,
        )

        kid_request.additional_properties = d
        return kid_request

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
