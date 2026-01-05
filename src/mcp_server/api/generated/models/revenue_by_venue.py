from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="RevenueByVenue")


@_attrs_define
class RevenueByVenue:
    """Serializer for revenue breakdown by venue.

    Attributes:
        total_revenue (str):
        bookings_count (int):
        venue_id (UUID | Unset):
        venue_name (str | Unset):
        venue_slug (str | Unset):
    """

    total_revenue: str
    bookings_count: int
    venue_id: UUID | Unset = UNSET
    venue_name: str | Unset = UNSET
    venue_slug: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        total_revenue = self.total_revenue

        bookings_count = self.bookings_count

        venue_id: str | Unset = UNSET
        if not isinstance(self.venue_id, Unset):
            venue_id = str(self.venue_id)

        venue_name = self.venue_name

        venue_slug = self.venue_slug

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "total_revenue": total_revenue,
                "bookings_count": bookings_count,
            }
        )
        if venue_id is not UNSET:
            field_dict["venue_id"] = venue_id
        if venue_name is not UNSET:
            field_dict["venue_name"] = venue_name
        if venue_slug is not UNSET:
            field_dict["venue_slug"] = venue_slug

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        total_revenue = d.pop("total_revenue")

        bookings_count = d.pop("bookings_count")

        _venue_id = d.pop("venue_id", UNSET)
        venue_id: UUID | Unset
        if isinstance(_venue_id, Unset):
            venue_id = UNSET
        else:
            venue_id = UUID(_venue_id)

        venue_name = d.pop("venue_name", UNSET)

        venue_slug = d.pop("venue_slug", UNSET)

        revenue_by_venue = cls(
            total_revenue=total_revenue,
            bookings_count=bookings_count,
            venue_id=venue_id,
            venue_name=venue_name,
            venue_slug=venue_slug,
        )

        revenue_by_venue.additional_properties = d
        return revenue_by_venue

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
