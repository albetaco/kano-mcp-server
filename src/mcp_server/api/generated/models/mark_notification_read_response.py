from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.mark_notification_read_response_data import (
        MarkNotificationReadResponseData,
    )
    from ..models.mark_notification_read_response_meta import (
        MarkNotificationReadResponseMeta,
    )


T = TypeVar("T", bound="MarkNotificationReadResponse")


@_attrs_define
class MarkNotificationReadResponse:
    """Serializer for mark notification as read response.

    Attributes:
        data (MarkNotificationReadResponseData):
        meta (MarkNotificationReadResponseMeta):
        errors (list[Any]):
    """

    data: MarkNotificationReadResponseData
    meta: MarkNotificationReadResponseMeta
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
        from ..models.mark_notification_read_response_data import (
            MarkNotificationReadResponseData,
        )
        from ..models.mark_notification_read_response_meta import (
            MarkNotificationReadResponseMeta,
        )

        d = dict(src_dict)
        data = MarkNotificationReadResponseData.from_dict(d.pop("data"))

        meta = MarkNotificationReadResponseMeta.from_dict(d.pop("meta"))

        errors = cast(list[Any], d.pop("errors"))

        mark_notification_read_response = cls(
            data=data,
            meta=meta,
            errors=errors,
        )

        mark_notification_read_response.additional_properties = d
        return mark_notification_read_response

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
