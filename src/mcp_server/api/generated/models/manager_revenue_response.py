from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.manager_revenue_response_meta import ManagerRevenueResponseMeta
    from ..models.revenue_data import RevenueData


T = TypeVar("T", bound="ManagerRevenueResponse")


@_attrs_define
class ManagerRevenueResponse:
    """OpenAPI response wrapper for manager revenue endpoint.

    Attributes:
        data (RevenueData): Data wrapper for revenue response.
        meta (ManagerRevenueResponseMeta):
        errors (list[Any]):
    """

    data: RevenueData
    meta: ManagerRevenueResponseMeta
    errors: list[Any]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = self.data.to_dict()

        meta = self.meta.to_dict()

        errors = self.errors

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "data": data,
                "meta": meta,
                "errors": errors,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.manager_revenue_response_meta import ManagerRevenueResponseMeta
        from ..models.revenue_data import RevenueData

        d = dict(src_dict)
        data = RevenueData.from_dict(d.pop("data"))

        meta = ManagerRevenueResponseMeta.from_dict(d.pop("meta"))

        errors = cast(list[Any], d.pop("errors"))

        manager_revenue_response = cls(
            data=data,
            meta=meta,
            errors=errors,
        )

        manager_revenue_response.additional_properties = d
        return manager_revenue_response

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
