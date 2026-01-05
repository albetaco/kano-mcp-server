from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="RevenueByPeriod")


@_attrs_define
class RevenueByPeriod:
    """Serializer for revenue breakdown by period (month/year).

    Attributes:
        period (str):
        total_revenue (str):
        bookings_count (int):
    """

    period: str
    total_revenue: str
    bookings_count: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        period = self.period

        total_revenue = self.total_revenue

        bookings_count = self.bookings_count

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "period": period,
                "total_revenue": total_revenue,
                "bookings_count": bookings_count,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        period = d.pop("period")

        total_revenue = d.pop("total_revenue")

        bookings_count = d.pop("bookings_count")

        revenue_by_period = cls(
            period=period,
            total_revenue=total_revenue,
            bookings_count=bookings_count,
        )

        revenue_by_period.additional_properties = d
        return revenue_by_period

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
