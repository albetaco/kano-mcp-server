from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.manager_statistics import ManagerStatistics


T = TypeVar("T", bound="StatisticsData")


@_attrs_define
class StatisticsData:
    """Data wrapper for statistics response.

    Attributes:
        statistics (ManagerStatistics): Serializer for manager statistics across all venues.
    """

    statistics: ManagerStatistics
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        statistics = self.statistics.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "statistics": statistics,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.manager_statistics import ManagerStatistics

        d = dict(src_dict)
        statistics = ManagerStatistics.from_dict(d.pop("statistics"))

        statistics_data = cls(
            statistics=statistics,
        )

        statistics_data.additional_properties = d
        return statistics_data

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
