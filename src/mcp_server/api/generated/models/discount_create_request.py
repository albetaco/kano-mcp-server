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

T = TypeVar("T", bound="DiscountCreateRequest")


@_attrs_define
class DiscountCreateRequest:
    """Serializer for creating discounts.

    Attributes:
        venue_slug (str):
        space_slug (str):
        start_date (datetime.date):
        end_date (datetime.date):
        discount_code (str):
        discount_amount (str):
        discount_units (DiscountUnitsEnum): * `PERCENTAGE` - Ποσοστό
            * `FLAT` - Σταθερό
        days_of_week (list[int] | Unset):
    """

    venue_slug: str
    space_slug: str
    start_date: datetime.date
    end_date: datetime.date
    discount_code: str
    discount_amount: str
    discount_units: DiscountUnitsEnum
    days_of_week: list[int] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        venue_slug = self.venue_slug

        space_slug = self.space_slug

        start_date = self.start_date.isoformat()

        end_date = self.end_date.isoformat()

        discount_code = self.discount_code

        discount_amount = self.discount_amount

        discount_units = self.discount_units.value

        days_of_week: list[int] | Unset = UNSET
        if not isinstance(self.days_of_week, Unset):
            days_of_week = self.days_of_week

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "venue_slug": venue_slug,
                "space_slug": space_slug,
                "start_date": start_date,
                "end_date": end_date,
                "discount_code": discount_code,
                "discount_amount": discount_amount,
                "discount_units": discount_units,
            }
        )
        if days_of_week is not UNSET:
            field_dict["days_of_week"] = days_of_week

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(
            ("venue_slug", (None, str(self.venue_slug).encode(), "text/plain"))
        )

        files.append(
            ("space_slug", (None, str(self.space_slug).encode(), "text/plain"))
        )

        files.append(
            ("start_date", (None, self.start_date.isoformat().encode(), "text/plain"))
        )

        files.append(
            ("end_date", (None, self.end_date.isoformat().encode(), "text/plain"))
        )

        files.append(
            ("discount_code", (None, str(self.discount_code).encode(), "text/plain"))
        )

        files.append(
            (
                "discount_amount",
                (None, str(self.discount_amount).encode(), "text/plain"),
            )
        )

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
        venue_slug = d.pop("venue_slug")

        space_slug = d.pop("space_slug")

        start_date = isoparse(d.pop("start_date")).date()

        end_date = isoparse(d.pop("end_date")).date()

        discount_code = d.pop("discount_code")

        discount_amount = d.pop("discount_amount")

        discount_units = DiscountUnitsEnum(d.pop("discount_units"))

        days_of_week = cast(list[int], d.pop("days_of_week", UNSET))

        discount_create_request = cls(
            venue_slug=venue_slug,
            space_slug=space_slug,
            start_date=start_date,
            end_date=end_date,
            discount_code=discount_code,
            discount_amount=discount_amount,
            discount_units=discount_units,
            days_of_week=days_of_week,
        )

        discount_create_request.additional_properties = d
        return discount_create_request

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
