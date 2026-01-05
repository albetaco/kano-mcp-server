from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="PatchedVenueInvoiceInfoRequest")


@_attrs_define
class PatchedVenueInvoiceInfoRequest:
    """Serializer for venue invoice information.

    Attributes:
        business_name (str | Unset):
        vat_number (str | Unset):
        tax_office (str | Unset):
        address (str | Unset):
        email (str | Unset):
        manager_name (str | Unset):
        manager_phone (str | Unset):
        manager_address (str | Unset):
        manager_email (str | Unset):
        iban (str | Unset):
        bank_name (str | Unset):
        bank_account_holder (str | Unset):
        cancellation_policy (str | Unset): Enter your cancellation policy or select from presets below
    """

    business_name: str | Unset = UNSET
    vat_number: str | Unset = UNSET
    tax_office: str | Unset = UNSET
    address: str | Unset = UNSET
    email: str | Unset = UNSET
    manager_name: str | Unset = UNSET
    manager_phone: str | Unset = UNSET
    manager_address: str | Unset = UNSET
    manager_email: str | Unset = UNSET
    iban: str | Unset = UNSET
    bank_name: str | Unset = UNSET
    bank_account_holder: str | Unset = UNSET
    cancellation_policy: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        business_name = self.business_name

        vat_number = self.vat_number

        tax_office = self.tax_office

        address = self.address

        email = self.email

        manager_name = self.manager_name

        manager_phone = self.manager_phone

        manager_address = self.manager_address

        manager_email = self.manager_email

        iban = self.iban

        bank_name = self.bank_name

        bank_account_holder = self.bank_account_holder

        cancellation_policy = self.cancellation_policy

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if business_name is not UNSET:
            field_dict["business_name"] = business_name
        if vat_number is not UNSET:
            field_dict["vat_number"] = vat_number
        if tax_office is not UNSET:
            field_dict["tax_office"] = tax_office
        if address is not UNSET:
            field_dict["address"] = address
        if email is not UNSET:
            field_dict["email"] = email
        if manager_name is not UNSET:
            field_dict["manager_name"] = manager_name
        if manager_phone is not UNSET:
            field_dict["manager_phone"] = manager_phone
        if manager_address is not UNSET:
            field_dict["manager_address"] = manager_address
        if manager_email is not UNSET:
            field_dict["manager_email"] = manager_email
        if iban is not UNSET:
            field_dict["iban"] = iban
        if bank_name is not UNSET:
            field_dict["bank_name"] = bank_name
        if bank_account_holder is not UNSET:
            field_dict["bank_account_holder"] = bank_account_holder
        if cancellation_policy is not UNSET:
            field_dict["cancellation_policy"] = cancellation_policy

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        if not isinstance(self.business_name, Unset):
            files.append(
                (
                    "business_name",
                    (None, str(self.business_name).encode(), "text/plain"),
                )
            )

        if not isinstance(self.vat_number, Unset):
            files.append(
                ("vat_number", (None, str(self.vat_number).encode(), "text/plain"))
            )

        if not isinstance(self.tax_office, Unset):
            files.append(
                ("tax_office", (None, str(self.tax_office).encode(), "text/plain"))
            )

        if not isinstance(self.address, Unset):
            files.append(("address", (None, str(self.address).encode(), "text/plain")))

        if not isinstance(self.email, Unset):
            files.append(("email", (None, str(self.email).encode(), "text/plain")))

        if not isinstance(self.manager_name, Unset):
            files.append(
                ("manager_name", (None, str(self.manager_name).encode(), "text/plain"))
            )

        if not isinstance(self.manager_phone, Unset):
            files.append(
                (
                    "manager_phone",
                    (None, str(self.manager_phone).encode(), "text/plain"),
                )
            )

        if not isinstance(self.manager_address, Unset):
            files.append(
                (
                    "manager_address",
                    (None, str(self.manager_address).encode(), "text/plain"),
                )
            )

        if not isinstance(self.manager_email, Unset):
            files.append(
                (
                    "manager_email",
                    (None, str(self.manager_email).encode(), "text/plain"),
                )
            )

        if not isinstance(self.iban, Unset):
            files.append(("iban", (None, str(self.iban).encode(), "text/plain")))

        if not isinstance(self.bank_name, Unset):
            files.append(
                ("bank_name", (None, str(self.bank_name).encode(), "text/plain"))
            )

        if not isinstance(self.bank_account_holder, Unset):
            files.append(
                (
                    "bank_account_holder",
                    (None, str(self.bank_account_holder).encode(), "text/plain"),
                )
            )

        if not isinstance(self.cancellation_policy, Unset):
            files.append(
                (
                    "cancellation_policy",
                    (None, str(self.cancellation_policy).encode(), "text/plain"),
                )
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        business_name = d.pop("business_name", UNSET)

        vat_number = d.pop("vat_number", UNSET)

        tax_office = d.pop("tax_office", UNSET)

        address = d.pop("address", UNSET)

        email = d.pop("email", UNSET)

        manager_name = d.pop("manager_name", UNSET)

        manager_phone = d.pop("manager_phone", UNSET)

        manager_address = d.pop("manager_address", UNSET)

        manager_email = d.pop("manager_email", UNSET)

        iban = d.pop("iban", UNSET)

        bank_name = d.pop("bank_name", UNSET)

        bank_account_holder = d.pop("bank_account_holder", UNSET)

        cancellation_policy = d.pop("cancellation_policy", UNSET)

        patched_venue_invoice_info_request = cls(
            business_name=business_name,
            vat_number=vat_number,
            tax_office=tax_office,
            address=address,
            email=email,
            manager_name=manager_name,
            manager_phone=manager_phone,
            manager_address=manager_address,
            manager_email=manager_email,
            iban=iban,
            bank_name=bank_name,
            bank_account_holder=bank_account_holder,
            cancellation_policy=cancellation_policy,
        )

        patched_venue_invoice_info_request.additional_properties = d
        return patched_venue_invoice_info_request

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
