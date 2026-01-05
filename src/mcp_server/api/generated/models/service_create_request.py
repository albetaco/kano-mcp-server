from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="ServiceCreateRequest")


@_attrs_define
class ServiceCreateRequest:
    """Serializer for creating services.

    Attributes:
        name (str):
        price (str):
        description (str | Unset):
        is_required (bool | Unset):  Default: False.
        in_required_selection (bool | Unset):  Default: False.
        per_person (bool | Unset):  Default: False.
        customizable_quantity (bool | Unset):  Default: False.
        order (int | Unset):  Default: 0.
    """

    name: str
    price: str
    description: str | Unset = UNSET
    is_required: bool | Unset = False
    in_required_selection: bool | Unset = False
    per_person: bool | Unset = False
    customizable_quantity: bool | Unset = False
    order: int | Unset = 0
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        price = self.price

        description = self.description

        is_required = self.is_required

        in_required_selection = self.in_required_selection

        per_person = self.per_person

        customizable_quantity = self.customizable_quantity

        order = self.order

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "price": price,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if is_required is not UNSET:
            field_dict["is_required"] = is_required
        if in_required_selection is not UNSET:
            field_dict["in_required_selection"] = in_required_selection
        if per_person is not UNSET:
            field_dict["per_person"] = per_person
        if customizable_quantity is not UNSET:
            field_dict["customizable_quantity"] = customizable_quantity
        if order is not UNSET:
            field_dict["order"] = order

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(("name", (None, str(self.name).encode(), "text/plain")))

        files.append(("price", (None, str(self.price).encode(), "text/plain")))

        if not isinstance(self.description, Unset):
            files.append(
                ("description", (None, str(self.description).encode(), "text/plain"))
            )

        if not isinstance(self.is_required, Unset):
            files.append(
                ("is_required", (None, str(self.is_required).encode(), "text/plain"))
            )

        if not isinstance(self.in_required_selection, Unset):
            files.append(
                (
                    "in_required_selection",
                    (None, str(self.in_required_selection).encode(), "text/plain"),
                )
            )

        if not isinstance(self.per_person, Unset):
            files.append(
                ("per_person", (None, str(self.per_person).encode(), "text/plain"))
            )

        if not isinstance(self.customizable_quantity, Unset):
            files.append(
                (
                    "customizable_quantity",
                    (None, str(self.customizable_quantity).encode(), "text/plain"),
                )
            )

        if not isinstance(self.order, Unset):
            files.append(("order", (None, str(self.order).encode(), "text/plain")))

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        name = d.pop("name")

        price = d.pop("price")

        description = d.pop("description", UNSET)

        is_required = d.pop("is_required", UNSET)

        in_required_selection = d.pop("in_required_selection", UNSET)

        per_person = d.pop("per_person", UNSET)

        customizable_quantity = d.pop("customizable_quantity", UNSET)

        order = d.pop("order", UNSET)

        service_create_request = cls(
            name=name,
            price=price,
            description=description,
            is_required=is_required,
            in_required_selection=in_required_selection,
            per_person=per_person,
            customizable_quantity=customizable_quantity,
            order=order,
        )

        service_create_request.additional_properties = d
        return service_create_request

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
