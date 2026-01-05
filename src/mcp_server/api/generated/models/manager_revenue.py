from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.revenue_by_period import RevenueByPeriod
    from ..models.revenue_by_status import RevenueByStatus
    from ..models.revenue_by_venue import RevenueByVenue


T = TypeVar("T", bound="ManagerRevenue")


@_attrs_define
class ManagerRevenue:
    """Serializer for manager revenue data.

    Attributes:
        total_revenue (str):
        revenue_by_venue (list[RevenueByVenue] | None | Unset):
        revenue_by_period (list[RevenueByPeriod] | None | Unset):
        revenue_by_status (list[RevenueByStatus] | Unset):
        commission_total (str | Unset):
        fees_total (str | Unset):
        start_date (datetime.date | Unset):
        end_date (datetime.date | Unset):
    """

    total_revenue: str
    revenue_by_venue: list[RevenueByVenue] | None | Unset = UNSET
    revenue_by_period: list[RevenueByPeriod] | None | Unset = UNSET
    revenue_by_status: list[RevenueByStatus] | Unset = UNSET
    commission_total: str | Unset = UNSET
    fees_total: str | Unset = UNSET
    start_date: datetime.date | Unset = UNSET
    end_date: datetime.date | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        total_revenue = self.total_revenue

        revenue_by_venue: list[dict[str, Any]] | None | Unset
        if isinstance(self.revenue_by_venue, Unset):
            revenue_by_venue = UNSET
        elif isinstance(self.revenue_by_venue, list):
            revenue_by_venue = []
            for revenue_by_venue_type_0_item_data in self.revenue_by_venue:
                revenue_by_venue_type_0_item = (
                    revenue_by_venue_type_0_item_data.to_dict()
                )
                revenue_by_venue.append(revenue_by_venue_type_0_item)

        else:
            revenue_by_venue = self.revenue_by_venue

        revenue_by_period: list[dict[str, Any]] | None | Unset
        if isinstance(self.revenue_by_period, Unset):
            revenue_by_period = UNSET
        elif isinstance(self.revenue_by_period, list):
            revenue_by_period = []
            for revenue_by_period_type_0_item_data in self.revenue_by_period:
                revenue_by_period_type_0_item = (
                    revenue_by_period_type_0_item_data.to_dict()
                )
                revenue_by_period.append(revenue_by_period_type_0_item)

        else:
            revenue_by_period = self.revenue_by_period

        revenue_by_status: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.revenue_by_status, Unset):
            revenue_by_status = []
            for revenue_by_status_item_data in self.revenue_by_status:
                revenue_by_status_item = revenue_by_status_item_data.to_dict()
                revenue_by_status.append(revenue_by_status_item)

        commission_total = self.commission_total

        fees_total = self.fees_total

        start_date: str | Unset = UNSET
        if not isinstance(self.start_date, Unset):
            start_date = self.start_date.isoformat()

        end_date: str | Unset = UNSET
        if not isinstance(self.end_date, Unset):
            end_date = self.end_date.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "total_revenue": total_revenue,
            }
        )
        if revenue_by_venue is not UNSET:
            field_dict["revenue_by_venue"] = revenue_by_venue
        if revenue_by_period is not UNSET:
            field_dict["revenue_by_period"] = revenue_by_period
        if revenue_by_status is not UNSET:
            field_dict["revenue_by_status"] = revenue_by_status
        if commission_total is not UNSET:
            field_dict["commission_total"] = commission_total
        if fees_total is not UNSET:
            field_dict["fees_total"] = fees_total
        if start_date is not UNSET:
            field_dict["start_date"] = start_date
        if end_date is not UNSET:
            field_dict["end_date"] = end_date

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.revenue_by_period import RevenueByPeriod
        from ..models.revenue_by_status import RevenueByStatus
        from ..models.revenue_by_venue import RevenueByVenue

        d = dict(src_dict)
        total_revenue = d.pop("total_revenue")

        def _parse_revenue_by_venue(
            data: object,
        ) -> list[RevenueByVenue] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                revenue_by_venue_type_0 = []
                _revenue_by_venue_type_0 = data
                for revenue_by_venue_type_0_item_data in _revenue_by_venue_type_0:
                    revenue_by_venue_type_0_item = RevenueByVenue.from_dict(
                        revenue_by_venue_type_0_item_data
                    )

                    revenue_by_venue_type_0.append(revenue_by_venue_type_0_item)

                return revenue_by_venue_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[RevenueByVenue] | None | Unset, data)

        revenue_by_venue = _parse_revenue_by_venue(d.pop("revenue_by_venue", UNSET))

        def _parse_revenue_by_period(
            data: object,
        ) -> list[RevenueByPeriod] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                revenue_by_period_type_0 = []
                _revenue_by_period_type_0 = data
                for revenue_by_period_type_0_item_data in _revenue_by_period_type_0:
                    revenue_by_period_type_0_item = RevenueByPeriod.from_dict(
                        revenue_by_period_type_0_item_data
                    )

                    revenue_by_period_type_0.append(revenue_by_period_type_0_item)

                return revenue_by_period_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[RevenueByPeriod] | None | Unset, data)

        revenue_by_period = _parse_revenue_by_period(d.pop("revenue_by_period", UNSET))

        _revenue_by_status = d.pop("revenue_by_status", UNSET)
        revenue_by_status: list[RevenueByStatus] | Unset = UNSET
        if _revenue_by_status is not UNSET:
            revenue_by_status = []
            for revenue_by_status_item_data in _revenue_by_status:
                revenue_by_status_item = RevenueByStatus.from_dict(
                    revenue_by_status_item_data
                )

                revenue_by_status.append(revenue_by_status_item)

        commission_total = d.pop("commission_total", UNSET)

        fees_total = d.pop("fees_total", UNSET)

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

        manager_revenue = cls(
            total_revenue=total_revenue,
            revenue_by_venue=revenue_by_venue,
            revenue_by_period=revenue_by_period,
            revenue_by_status=revenue_by_status,
            commission_total=commission_total,
            fees_total=fees_total,
            start_date=start_date,
            end_date=end_date,
        )

        manager_revenue.additional_properties = d
        return manager_revenue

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
