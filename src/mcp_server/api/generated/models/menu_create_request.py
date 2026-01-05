from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="MenuCreateRequest")


@_attrs_define
class MenuCreateRequest:
    """Serializer for creating menus.

    Attributes:
        name (str):
        type_ (str):
        price (str):
        description (str | Unset):
        order (int | Unset):  Default: 0.
        serves (int | Unset):  Default: 1.
        customizable_quantity (bool | Unset):  Default: False.
    """

    name: str
    type_: str
    price: str
    description: str | Unset = UNSET
    order: int | Unset = 0
    serves: int | Unset = 1
    customizable_quantity: bool | Unset = False
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        type_ = self.type_

        price = self.price

        description = self.description

        order = self.order

        serves = self.serves

        customizable_quantity = self.customizable_quantity

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "type": type_,
                "price": price,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if order is not UNSET:
            field_dict["order"] = order
        if serves is not UNSET:
            field_dict["serves"] = serves
        if customizable_quantity is not UNSET:
            field_dict["customizable_quantity"] = customizable_quantity

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(("name", (None, str(self.name).encode(), "text/plain")))

        files.append(("type", (None, str(self.type_).encode(), "text/plain")))

        files.append(("price", (None, str(self.price).encode(), "text/plain")))

        if not isinstance(self.description, Unset):
            files.append(
                ("description", (None, str(self.description).encode(), "text/plain"))
            )

        if not isinstance(self.order, Unset):
            files.append(("order", (None, str(self.order).encode(), "text/plain")))

        if not isinstance(self.serves, Unset):
            files.append(("serves", (None, str(self.serves).encode(), "text/plain")))

        if not isinstance(self.customizable_quantity, Unset):
            files.append(
                (
                    "customizable_quantity",
                    (None, str(self.customizable_quantity).encode(), "text/plain"),
                )
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        name = d.pop("name")

        type_ = d.pop("type")

        price = d.pop("price")

        description = d.pop("description", UNSET)

        order = d.pop("order", UNSET)

        serves = d.pop("serves", UNSET)

        customizable_quantity = d.pop("customizable_quantity", UNSET)

        menu_create_request = cls(
            name=name,
            type_=type_,
            price=price,
            description=description,
            order=order,
            serves=serves,
            customizable_quantity=customizable_quantity,
        )

        menu_create_request.additional_properties = d
        return menu_create_request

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
