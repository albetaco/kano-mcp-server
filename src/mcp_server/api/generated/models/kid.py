from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="Kid")


@_attrs_define
class Kid:
    """Serializer for kid (Person) data.

    Attributes:
        first_name (str):
        birth_date (datetime.date):
        gender (str):
        id (UUID | Unset):
        age (int | Unset): Calculate age from birth date.
    """

    first_name: str
    birth_date: datetime.date
    gender: str
    id: UUID | Unset = UNSET
    age: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        first_name = self.first_name

        birth_date = self.birth_date.isoformat()

        gender = self.gender

        id: str | Unset = UNSET
        if not isinstance(self.id, Unset):
            id = str(self.id)

        age = self.age

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "first_name": first_name,
                "birth_date": birth_date,
                "gender": gender,
            }
        )
        if id is not UNSET:
            field_dict["id"] = id
        if age is not UNSET:
            field_dict["age"] = age

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        first_name = d.pop("first_name")

        birth_date = isoparse(d.pop("birth_date")).date()

        gender = d.pop("gender")

        _id = d.pop("id", UNSET)
        id: UUID | Unset
        if isinstance(_id, Unset):
            id = UNSET
        else:
            id = UUID(_id)

        age = d.pop("age", UNSET)

        kid = cls(
            first_name=first_name,
            birth_date=birth_date,
            gender=gender,
            id=id,
            age=age,
        )

        kid.additional_properties = d
        return kid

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
