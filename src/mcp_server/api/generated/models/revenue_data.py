from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.manager_revenue import ManagerRevenue


T = TypeVar("T", bound="RevenueData")


@_attrs_define
class RevenueData:
    """Data wrapper for revenue response.

    Attributes:
        revenue (ManagerRevenue): Serializer for manager revenue data.
    """

    revenue: ManagerRevenue
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        revenue = self.revenue.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "revenue": revenue,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.manager_revenue import ManagerRevenue

        d = dict(src_dict)
        revenue = ManagerRevenue.from_dict(d.pop("revenue"))

        revenue_data = cls(
            revenue=revenue,
        )

        revenue_data.additional_properties = d
        return revenue_data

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
