from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="PatchedPartnerProfileUpdateRequest")


@_attrs_define
class PatchedPartnerProfileUpdateRequest:
    """Serializer for updating partner profile.

    Attributes:
        name (None | str | Unset):
        description (str | Unset):
        email (str | Unset):
        phone (str | Unset):
        website (str | Unset):
        partner_types (list[str] | Unset):
        service_areas (list[str] | Unset):
        provides_out_of_area_service (bool | Unset): Επιλέξτε αν μπορείτε να παρέχετε υπηρεσίες εκτός των κύριων
            περιοχών σας
        out_of_area_charges (str | Unset): Περιγράψτε τις χρεώσεις σας για υπηρεσίες εκτός των κύριων περιοχών σας
            (π.χ., '0,40 € ανά χλμ', '50 € σταθερή χρέωση μετακίνησης', 'Διαπραγματεύσιμη ανάλογα με την απόσταση')
    """

    name: None | str | Unset = UNSET
    description: str | Unset = UNSET
    email: str | Unset = UNSET
    phone: str | Unset = UNSET
    website: str | Unset = UNSET
    partner_types: list[str] | Unset = UNSET
    service_areas: list[str] | Unset = UNSET
    provides_out_of_area_service: bool | Unset = UNSET
    out_of_area_charges: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name: None | str | Unset
        if isinstance(self.name, Unset):
            name = UNSET
        else:
            name = self.name

        description = self.description

        email = self.email

        phone = self.phone

        website = self.website

        partner_types: list[str] | Unset = UNSET
        if not isinstance(self.partner_types, Unset):
            partner_types = self.partner_types

        service_areas: list[str] | Unset = UNSET
        if not isinstance(self.service_areas, Unset):
            service_areas = self.service_areas

        provides_out_of_area_service = self.provides_out_of_area_service

        out_of_area_charges = self.out_of_area_charges

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if name is not UNSET:
            field_dict["name"] = name
        if description is not UNSET:
            field_dict["description"] = description
        if email is not UNSET:
            field_dict["email"] = email
        if phone is not UNSET:
            field_dict["phone"] = phone
        if website is not UNSET:
            field_dict["website"] = website
        if partner_types is not UNSET:
            field_dict["partner_types"] = partner_types
        if service_areas is not UNSET:
            field_dict["service_areas"] = service_areas
        if provides_out_of_area_service is not UNSET:
            field_dict["provides_out_of_area_service"] = provides_out_of_area_service
        if out_of_area_charges is not UNSET:
            field_dict["out_of_area_charges"] = out_of_area_charges

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        if not isinstance(self.name, Unset):
            if isinstance(self.name, str):
                files.append(("name", (None, str(self.name).encode(), "text/plain")))
            else:
                files.append(("name", (None, str(self.name).encode(), "text/plain")))

        if not isinstance(self.description, Unset):
            files.append(
                ("description", (None, str(self.description).encode(), "text/plain"))
            )

        if not isinstance(self.email, Unset):
            files.append(("email", (None, str(self.email).encode(), "text/plain")))

        if not isinstance(self.phone, Unset):
            files.append(("phone", (None, str(self.phone).encode(), "text/plain")))

        if not isinstance(self.website, Unset):
            files.append(("website", (None, str(self.website).encode(), "text/plain")))

        if not isinstance(self.partner_types, Unset):
            for partner_types_item_element in self.partner_types:
                files.append(
                    (
                        "partner_types",
                        (None, str(partner_types_item_element).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.service_areas, Unset):
            for service_areas_item_element in self.service_areas:
                files.append(
                    (
                        "service_areas",
                        (None, str(service_areas_item_element).encode(), "text/plain"),
                    )
                )

        if not isinstance(self.provides_out_of_area_service, Unset):
            files.append(
                (
                    "provides_out_of_area_service",
                    (
                        None,
                        str(self.provides_out_of_area_service).encode(),
                        "text/plain",
                    ),
                )
            )

        if not isinstance(self.out_of_area_charges, Unset):
            files.append(
                (
                    "out_of_area_charges",
                    (None, str(self.out_of_area_charges).encode(), "text/plain"),
                )
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)

        def _parse_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        name = _parse_name(d.pop("name", UNSET))

        description = d.pop("description", UNSET)

        email = d.pop("email", UNSET)

        phone = d.pop("phone", UNSET)

        website = d.pop("website", UNSET)

        partner_types = cast(list[str], d.pop("partner_types", UNSET))

        service_areas = cast(list[str], d.pop("service_areas", UNSET))

        provides_out_of_area_service = d.pop("provides_out_of_area_service", UNSET)

        out_of_area_charges = d.pop("out_of_area_charges", UNSET)

        patched_partner_profile_update_request = cls(
            name=name,
            description=description,
            email=email,
            phone=phone,
            website=website,
            partner_types=partner_types,
            service_areas=service_areas,
            provides_out_of_area_service=provides_out_of_area_service,
            out_of_area_charges=out_of_area_charges,
        )

        patched_partner_profile_update_request.additional_properties = d
        return patched_partner_profile_update_request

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
