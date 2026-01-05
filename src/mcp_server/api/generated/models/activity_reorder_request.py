from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types

T = TypeVar("T", bound="ActivityReorderRequest")


@_attrs_define
class ActivityReorderRequest:
    """Serializer for reordering activities.

    Attributes:
        activity_ids (list[UUID]):
    """

    activity_ids: list[UUID]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        activity_ids = []
        for activity_ids_item_data in self.activity_ids:
            activity_ids_item = str(activity_ids_item_data)
            activity_ids.append(activity_ids_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "activity_ids": activity_ids,
            }
        )

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        for activity_ids_item_element in self.activity_ids:
            files.append(
                ("activity_ids", (None, str(activity_ids_item_element), "text/plain"))
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        activity_ids = []
        _activity_ids = d.pop("activity_ids")
        for activity_ids_item_data in _activity_ids:
            activity_ids_item = UUID(activity_ids_item_data)

            activity_ids.append(activity_ids_item)

        activity_reorder_request = cls(
            activity_ids=activity_ids,
        )

        activity_reorder_request.additional_properties = d
        return activity_reorder_request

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
