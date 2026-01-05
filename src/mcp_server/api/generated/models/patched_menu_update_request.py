from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="PatchedMenuUpdateRequest")


@_attrs_define
class PatchedMenuUpdateRequest:
    """Serializer for updating menus (partial updates supported).

    Attributes:
        name (str | Unset):
        type_ (str | Unset):
        description (str | Unset):
        price (str | Unset):
        order (int | Unset):
        serves (int | Unset):
        customizable_quantity (bool | Unset):
    """

    name: str | Unset = UNSET
    type_: str | Unset = UNSET
    description: str | Unset = UNSET
    price: str | Unset = UNSET
    order: int | Unset = UNSET
    serves: int | Unset = UNSET
    customizable_quantity: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        type_ = self.type_

        description = self.description

        price = self.price

        order = self.order

        serves = self.serves

        customizable_quantity = self.customizable_quantity

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if name is not UNSET:
            field_dict["name"] = name
        if type_ is not UNSET:
            field_dict["type"] = type_
        if description is not UNSET:
            field_dict["description"] = description
        if price is not UNSET:
            field_dict["price"] = price
        if order is not UNSET:
            field_dict["order"] = order
        if serves is not UNSET:
            field_dict["serves"] = serves
        if customizable_quantity is not UNSET:
            field_dict["customizable_quantity"] = customizable_quantity

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        if not isinstance(self.name, Unset):
            files.append(("name", (None, str(self.name).encode(), "text/plain")))

        if not isinstance(self.type_, Unset):
            files.append(("type", (None, str(self.type_).encode(), "text/plain")))

        if not isinstance(self.description, Unset):
            files.append(
                ("description", (None, str(self.description).encode(), "text/plain"))
            )

        if not isinstance(self.price, Unset):
            files.append(("price", (None, str(self.price).encode(), "text/plain")))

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
        name = d.pop("name", UNSET)

        type_ = d.pop("type", UNSET)

        description = d.pop("description", UNSET)

        price = d.pop("price", UNSET)

        order = d.pop("order", UNSET)

        serves = d.pop("serves", UNSET)

        customizable_quantity = d.pop("customizable_quantity", UNSET)

        patched_menu_update_request = cls(
            name=name,
            type_=type_,
            description=description,
            price=price,
            order=order,
            serves=serves,
            customizable_quantity=customizable_quantity,
        )

        patched_menu_update_request.additional_properties = d
        return patched_menu_update_request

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
