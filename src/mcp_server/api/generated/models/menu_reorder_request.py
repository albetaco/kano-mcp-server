from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types

T = TypeVar("T", bound="MenuReorderRequest")


@_attrs_define
class MenuReorderRequest:
    """Serializer for reordering menus.

    Attributes:
        menu_ids (list[UUID]):
    """

    menu_ids: list[UUID]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        menu_ids = []
        for menu_ids_item_data in self.menu_ids:
            menu_ids_item = str(menu_ids_item_data)
            menu_ids.append(menu_ids_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "menu_ids": menu_ids,
            }
        )

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        for menu_ids_item_element in self.menu_ids:
            files.append(("menu_ids", (None, str(menu_ids_item_element), "text/plain")))

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        menu_ids = []
        _menu_ids = d.pop("menu_ids")
        for menu_ids_item_data in _menu_ids:
            menu_ids_item = UUID(menu_ids_item_data)

            menu_ids.append(menu_ids_item)

        menu_reorder_request = cls(
            menu_ids=menu_ids,
        )

        menu_reorder_request.additional_properties = d
        return menu_reorder_request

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
