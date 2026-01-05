from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="SpaceCreateRequest")


@_attrs_define
class SpaceCreateRequest:
    """Serializer for creating spaces.

    Attributes:
        venue_slug (str):
        name (str):
        description (None | str | Unset):
        is_active (bool | Unset):  Default: True.
        min_children (int | Unset):  Default: 0.
        max_children (int | Unset):  Default: 0.
        min_adults (int | Unset):  Default: 0.
        max_adults (int | Unset):  Default: 0.
        min_guests (int | Unset):  Default: 0.
        max_guests (int | Unset):  Default: 0.
        max_parties (int | None | Unset):
        base_fee (str | Unset):  Default: '0.00'.
        private_booking_price (None | str | Unset):
        deposit_private_space (int | None | Unset):
    """

    venue_slug: str
    name: str
    description: None | str | Unset = UNSET
    is_active: bool | Unset = True
    min_children: int | Unset = 0
    max_children: int | Unset = 0
    min_adults: int | Unset = 0
    max_adults: int | Unset = 0
    min_guests: int | Unset = 0
    max_guests: int | Unset = 0
    max_parties: int | None | Unset = UNSET
    base_fee: str | Unset = "0.00"
    private_booking_price: None | str | Unset = UNSET
    deposit_private_space: int | None | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        venue_slug = self.venue_slug

        name = self.name

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        is_active = self.is_active

        min_children = self.min_children

        max_children = self.max_children

        min_adults = self.min_adults

        max_adults = self.max_adults

        min_guests = self.min_guests

        max_guests = self.max_guests

        max_parties: int | None | Unset
        if isinstance(self.max_parties, Unset):
            max_parties = UNSET
        else:
            max_parties = self.max_parties

        base_fee = self.base_fee

        private_booking_price: None | str | Unset
        if isinstance(self.private_booking_price, Unset):
            private_booking_price = UNSET
        else:
            private_booking_price = self.private_booking_price

        deposit_private_space: int | None | Unset
        if isinstance(self.deposit_private_space, Unset):
            deposit_private_space = UNSET
        else:
            deposit_private_space = self.deposit_private_space

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "venue_slug": venue_slug,
                "name": name,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if is_active is not UNSET:
            field_dict["is_active"] = is_active
        if min_children is not UNSET:
            field_dict["min_children"] = min_children
        if max_children is not UNSET:
            field_dict["max_children"] = max_children
        if min_adults is not UNSET:
            field_dict["min_adults"] = min_adults
        if max_adults is not UNSET:
            field_dict["max_adults"] = max_adults
        if min_guests is not UNSET:
            field_dict["min_guests"] = min_guests
        if max_guests is not UNSET:
            field_dict["max_guests"] = max_guests
        if max_parties is not UNSET:
            field_dict["max_parties"] = max_parties
        if base_fee is not UNSET:
            field_dict["base_fee"] = base_fee
        if private_booking_price is not UNSET:
            field_dict["private_booking_price"] = private_booking_price
        if deposit_private_space is not UNSET:
            field_dict["deposit_private_space"] = deposit_private_space

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(
            ("venue_slug", (None, str(self.venue_slug).encode(), "text/plain"))
        )

        files.append(("name", (None, str(self.name).encode(), "text/plain")))

        if not isinstance(self.description, Unset):
            if isinstance(self.description, str):
                files.append(
                    (
                        "description",
                        (None, str(self.description).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "description",
                        (None, str(self.description).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.is_active, Unset):
            files.append(
                ("is_active", (None, str(self.is_active).encode(), "text/plain"))
            )

        if not isinstance(self.min_children, Unset):
            files.append(
                ("min_children", (None, str(self.min_children).encode(), "text/plain"))
            )

        if not isinstance(self.max_children, Unset):
            files.append(
                ("max_children", (None, str(self.max_children).encode(), "text/plain"))
            )

        if not isinstance(self.min_adults, Unset):
            files.append(
                ("min_adults", (None, str(self.min_adults).encode(), "text/plain"))
            )

        if not isinstance(self.max_adults, Unset):
            files.append(
                ("max_adults", (None, str(self.max_adults).encode(), "text/plain"))
            )

        if not isinstance(self.min_guests, Unset):
            files.append(
                ("min_guests", (None, str(self.min_guests).encode(), "text/plain"))
            )

        if not isinstance(self.max_guests, Unset):
            files.append(
                ("max_guests", (None, str(self.max_guests).encode(), "text/plain"))
            )

        if not isinstance(self.max_parties, Unset):
            if isinstance(self.max_parties, int):
                files.append(
                    (
                        "max_parties",
                        (None, str(self.max_parties).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "max_parties",
                        (None, str(self.max_parties).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.base_fee, Unset):
            files.append(
                ("base_fee", (None, str(self.base_fee).encode(), "text/plain"))
            )

        if not isinstance(self.private_booking_price, Unset):
            if isinstance(self.private_booking_price, str):
                files.append(
                    (
                        "private_booking_price",
                        (None, str(self.private_booking_price).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "private_booking_price",
                        (None, str(self.private_booking_price).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.deposit_private_space, Unset):
            if isinstance(self.deposit_private_space, int):
                files.append(
                    (
                        "deposit_private_space",
                        (None, str(self.deposit_private_space).encode(), "text/plain"),
                    )
                )
            else:
                files.append(
                    (
                        "deposit_private_space",
                        (None, str(self.deposit_private_space).encode(), "text/plain"),
                    )
                )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        venue_slug = d.pop("venue_slug")

        name = d.pop("name")

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        is_active = d.pop("is_active", UNSET)

        min_children = d.pop("min_children", UNSET)

        max_children = d.pop("max_children", UNSET)

        min_adults = d.pop("min_adults", UNSET)

        max_adults = d.pop("max_adults", UNSET)

        min_guests = d.pop("min_guests", UNSET)

        max_guests = d.pop("max_guests", UNSET)

        def _parse_max_parties(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        max_parties = _parse_max_parties(d.pop("max_parties", UNSET))

        base_fee = d.pop("base_fee", UNSET)

        def _parse_private_booking_price(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        private_booking_price = _parse_private_booking_price(
            d.pop("private_booking_price", UNSET)
        )

        def _parse_deposit_private_space(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        deposit_private_space = _parse_deposit_private_space(
            d.pop("deposit_private_space", UNSET)
        )

        space_create_request = cls(
            venue_slug=venue_slug,
            name=name,
            description=description,
            is_active=is_active,
            min_children=min_children,
            max_children=max_children,
            min_adults=min_adults,
            max_adults=max_adults,
            min_guests=min_guests,
            max_guests=max_guests,
            max_parties=max_parties,
            base_fee=base_fee,
            private_booking_price=private_booking_price,
            deposit_private_space=deposit_private_space,
        )

        space_create_request.additional_properties = d
        return space_create_request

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
