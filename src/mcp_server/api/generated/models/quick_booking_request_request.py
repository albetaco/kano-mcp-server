from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="QuickBookingRequestRequest")


@_attrs_define
class QuickBookingRequestRequest:
    """Serializer for quick booking creation request.

    Attributes:
        venue_slug (str):
        space_slug (str):
        date (datetime.date):
        start_time (str):
        end_time (str):
        adults (int):
        kids (int):
        customer_name (str):
        customer_email (str):
        customer_phone (str):
        customer_note (str | Unset):
        is_private (bool | Unset):  Default: False.
    """

    venue_slug: str
    space_slug: str
    date: datetime.date
    start_time: str
    end_time: str
    adults: int
    kids: int
    customer_name: str
    customer_email: str
    customer_phone: str
    customer_note: str | Unset = UNSET
    is_private: bool | Unset = False
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        venue_slug = self.venue_slug

        space_slug = self.space_slug

        date = self.date.isoformat()

        start_time = self.start_time

        end_time = self.end_time

        adults = self.adults

        kids = self.kids

        customer_name = self.customer_name

        customer_email = self.customer_email

        customer_phone = self.customer_phone

        customer_note = self.customer_note

        is_private = self.is_private

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "venue_slug": venue_slug,
                "space_slug": space_slug,
                "date": date,
                "start_time": start_time,
                "end_time": end_time,
                "adults": adults,
                "kids": kids,
                "customer_name": customer_name,
                "customer_email": customer_email,
                "customer_phone": customer_phone,
            }
        )
        if customer_note is not UNSET:
            field_dict["customer_note"] = customer_note
        if is_private is not UNSET:
            field_dict["is_private"] = is_private

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(
            ("venue_slug", (None, str(self.venue_slug).encode(), "text/plain"))
        )

        files.append(
            ("space_slug", (None, str(self.space_slug).encode(), "text/plain"))
        )

        files.append(("date", (None, self.date.isoformat().encode(), "text/plain")))

        files.append(
            ("start_time", (None, str(self.start_time).encode(), "text/plain"))
        )

        files.append(("end_time", (None, str(self.end_time).encode(), "text/plain")))

        files.append(("adults", (None, str(self.adults).encode(), "text/plain")))

        files.append(("kids", (None, str(self.kids).encode(), "text/plain")))

        files.append(
            ("customer_name", (None, str(self.customer_name).encode(), "text/plain"))
        )

        files.append(
            ("customer_email", (None, str(self.customer_email).encode(), "text/plain"))
        )

        files.append(
            ("customer_phone", (None, str(self.customer_phone).encode(), "text/plain"))
        )

        if not isinstance(self.customer_note, Unset):
            files.append(
                (
                    "customer_note",
                    (None, str(self.customer_note).encode(), "text/plain"),
                )
            )

        if not isinstance(self.is_private, Unset):
            files.append(
                ("is_private", (None, str(self.is_private).encode(), "text/plain"))
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        venue_slug = d.pop("venue_slug")

        space_slug = d.pop("space_slug")

        date = isoparse(d.pop("date")).date()

        start_time = d.pop("start_time")

        end_time = d.pop("end_time")

        adults = d.pop("adults")

        kids = d.pop("kids")

        customer_name = d.pop("customer_name")

        customer_email = d.pop("customer_email")

        customer_phone = d.pop("customer_phone")

        customer_note = d.pop("customer_note", UNSET)

        is_private = d.pop("is_private", UNSET)

        quick_booking_request_request = cls(
            venue_slug=venue_slug,
            space_slug=space_slug,
            date=date,
            start_time=start_time,
            end_time=end_time,
            adults=adults,
            kids=kids,
            customer_name=customer_name,
            customer_email=customer_email,
            customer_phone=customer_phone,
            customer_note=customer_note,
            is_private=is_private,
        )

        quick_booking_request_request.additional_properties = d
        return quick_booking_request_request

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
