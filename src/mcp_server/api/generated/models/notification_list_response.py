from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.notification_list_response_data import NotificationListResponseData
    from ..models.notification_list_response_meta import NotificationListResponseMeta


T = TypeVar("T", bound="NotificationListResponse")


@_attrs_define
class NotificationListResponse:
    """Serializer for notification list response.

    Attributes:
        data (NotificationListResponseData):
        meta (NotificationListResponseMeta):
        errors (list[Any]):
    """

    data: NotificationListResponseData
    meta: NotificationListResponseMeta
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
        from ..models.notification_list_response_data import (
            NotificationListResponseData,
        )
        from ..models.notification_list_response_meta import (
            NotificationListResponseMeta,
        )

        d = dict(src_dict)
        data = NotificationListResponseData.from_dict(d.pop("data"))

        meta = NotificationListResponseMeta.from_dict(d.pop("meta"))

        errors = cast(list[Any], d.pop("errors"))

        notification_list_response = cls(
            data=data,
            meta=meta,
            errors=errors,
        )

        notification_list_response.additional_properties = d
        return notification_list_response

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
