from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from .. import types
from ..models.discount_units_enum import DiscountUnitsEnum
from ..types import UNSET, Unset

T = TypeVar("T", bound="PatchedDiscountUpdateRequest")


@_attrs_define
class PatchedDiscountUpdateRequest:
    """Serializer for updating discounts (partial updates supported).

    Attributes:
        start_date (datetime.date | Unset):
        end_date (datetime.date | Unset):
        discount_code (str | Unset):
        discount_amount (str | Unset):
        discount_units (DiscountUnitsEnum | Unset): * `PERCENTAGE` - Ποσοστό
            * `FLAT` - Σταθερό
        days_of_week (list[int] | Unset):
    """

    start_date: datetime.date | Unset = UNSET
    end_date: datetime.date | Unset = UNSET
    discount_code: str | Unset = UNSET
    discount_amount: str | Unset = UNSET
    discount_units: DiscountUnitsEnum | Unset = UNSET
    days_of_week: list[int] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        start_date: str | Unset = UNSET
        if not isinstance(self.start_date, Unset):
            start_date = self.start_date.isoformat()

        end_date: str | Unset = UNSET
        if not isinstance(self.end_date, Unset):
            end_date = self.end_date.isoformat()

        discount_code = self.discount_code

        discount_amount = self.discount_amount

        discount_units: str | Unset = UNSET
        if not isinstance(self.discount_units, Unset):
            discount_units = self.discount_units.value

        days_of_week: list[int] | Unset = UNSET
        if not isinstance(self.days_of_week, Unset):
            days_of_week = self.days_of_week

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if start_date is not UNSET:
            field_dict["start_date"] = start_date
        if end_date is not UNSET:
            field_dict["end_date"] = end_date
        if discount_code is not UNSET:
            field_dict["discount_code"] = discount_code
        if discount_amount is not UNSET:
            field_dict["discount_amount"] = discount_amount
        if discount_units is not UNSET:
            field_dict["discount_units"] = discount_units
        if days_of_week is not UNSET:
            field_dict["days_of_week"] = days_of_week

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        if not isinstance(self.start_date, Unset):
            files.append(
                (
                    "start_date",
                    (None, self.start_date.isoformat().encode(), "text/plain"),
                )
            )

        if not isinstance(self.end_date, Unset):
            files.append(
                ("end_date", (None, self.end_date.isoformat().encode(), "text/plain"))
            )

        if not isinstance(self.discount_code, Unset):
            files.append(
                (
                    "discount_code",
                    (None, str(self.discount_code).encode(), "text/plain"),
                )
            )

        if not isinstance(self.discount_amount, Unset):
            files.append(
                (
                    "discount_amount",
                    (None, str(self.discount_amount).encode(), "text/plain"),
                )
            )

        if not isinstance(self.discount_units, Unset):
            files.append(
                (
                    "discount_units",
                    (None, str(self.discount_units.value).encode(), "text/plain"),
                )
            )

        if not isinstance(self.days_of_week, Unset):
            for days_of_week_item_element in self.days_of_week:
                files.append(
                    (
                        "days_of_week",
                        (None, str(days_of_week_item_element).encode(), "text/plain"),
                    )
                )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _start_date = d.pop("start_date", UNSET)
        start_date: datetime.date | Unset
        if isinstance(_start_date, Unset):
            start_date = UNSET
        else:
            start_date = isoparse(_start_date).date()

        _end_date = d.pop("end_date", UNSET)
        end_date: datetime.date | Unset
        if isinstance(_end_date, Unset):
            end_date = UNSET
        else:
            end_date = isoparse(_end_date).date()

        discount_code = d.pop("discount_code", UNSET)

        discount_amount = d.pop("discount_amount", UNSET)

        _discount_units = d.pop("discount_units", UNSET)
        discount_units: DiscountUnitsEnum | Unset
        if isinstance(_discount_units, Unset):
            discount_units = UNSET
        else:
            discount_units = DiscountUnitsEnum(_discount_units)

        days_of_week = cast(list[int], d.pop("days_of_week", UNSET))

        patched_discount_update_request = cls(
            start_date=start_date,
            end_date=end_date,
            discount_code=discount_code,
            discount_amount=discount_amount,
            discount_units=discount_units,
            days_of_week=days_of_week,
        )

        patched_discount_update_request.additional_properties = d
        return patched_discount_update_request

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
