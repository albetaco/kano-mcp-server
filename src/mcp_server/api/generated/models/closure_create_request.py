from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="ClosureCreateRequest")


@_attrs_define
class ClosureCreateRequest:
    """Serializer for creating closures.

    Attributes:
        venue_slug (str):
        space_slug (str):
        start_date (datetime.date):
        end_date (datetime.date):
        days_of_week (list[int] | Unset):
    """

    venue_slug: str
    space_slug: str
    start_date: datetime.date
    end_date: datetime.date
    days_of_week: list[int] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        venue_slug = self.venue_slug

        space_slug = self.space_slug

        start_date = self.start_date.isoformat()

        end_date = self.end_date.isoformat()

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

        days_of_week = cast(list[int], d.pop("days_of_week", UNSET))

        closure_create_request = cls(
            venue_slug=venue_slug,
            space_slug=space_slug,
            start_date=start_date,
            end_date=end_date,
            days_of_week=days_of_week,
        )

        closure_create_request.additional_properties = d
        return closure_create_request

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
