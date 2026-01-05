from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

T = TypeVar("T", bound="ManagerStatistics")


@_attrs_define
class ManagerStatistics:
    """Serializer for manager statistics across all venues.

    Attributes:
        total_bookings (int):
        total_revenue (str):
        average_booking_value (str):
        occupancy_rate (None | str):
        quote_requests_count (int):
        conversion_rate (None | str):
        start_date (datetime.date):
        end_date (datetime.date):
    """

    total_bookings: int
    total_revenue: str
    average_booking_value: str
    occupancy_rate: None | str
    quote_requests_count: int
    conversion_rate: None | str
    start_date: datetime.date
    end_date: datetime.date
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        total_bookings = self.total_bookings

        total_revenue = self.total_revenue

        average_booking_value = self.average_booking_value

        occupancy_rate: None | str
        occupancy_rate = self.occupancy_rate

        quote_requests_count = self.quote_requests_count

        conversion_rate: None | str
        conversion_rate = self.conversion_rate

        start_date = self.start_date.isoformat()

        end_date = self.end_date.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "total_bookings": total_bookings,
                "total_revenue": total_revenue,
                "average_booking_value": average_booking_value,
                "occupancy_rate": occupancy_rate,
                "quote_requests_count": quote_requests_count,
                "conversion_rate": conversion_rate,
                "start_date": start_date,
                "end_date": end_date,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        total_bookings = d.pop("total_bookings")

        total_revenue = d.pop("total_revenue")

        average_booking_value = d.pop("average_booking_value")

        def _parse_occupancy_rate(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        occupancy_rate = _parse_occupancy_rate(d.pop("occupancy_rate"))

        quote_requests_count = d.pop("quote_requests_count")

        def _parse_conversion_rate(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        conversion_rate = _parse_conversion_rate(d.pop("conversion_rate"))

        start_date = isoparse(d.pop("start_date")).date()

        end_date = isoparse(d.pop("end_date")).date()

        manager_statistics = cls(
            total_bookings=total_bookings,
            total_revenue=total_revenue,
            average_booking_value=average_booking_value,
            occupancy_rate=occupancy_rate,
            quote_requests_count=quote_requests_count,
            conversion_rate=conversion_rate,
            start_date=start_date,
            end_date=end_date,
        )

        manager_statistics.additional_properties = d
        return manager_statistics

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
