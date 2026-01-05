from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="PartnerSignAgreementRequest")


@_attrs_define
class PartnerSignAgreementRequest:
    """Serializer for signing partner agreement.

    Attributes:
        agreement_version (str | Unset):
        signature_data (str | Unset):
    """

    agreement_version: str | Unset = UNSET
    signature_data: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        agreement_version = self.agreement_version

        signature_data = self.signature_data

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if agreement_version is not UNSET:
            field_dict["agreement_version"] = agreement_version
        if signature_data is not UNSET:
            field_dict["signature_data"] = signature_data

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        if not isinstance(self.agreement_version, Unset):
            files.append(
                (
                    "agreement_version",
                    (None, str(self.agreement_version).encode(), "text/plain"),
                )
            )

        if not isinstance(self.signature_data, Unset):
            files.append(
                (
                    "signature_data",
                    (None, str(self.signature_data).encode(), "text/plain"),
                )
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        agreement_version = d.pop("agreement_version", UNSET)

        signature_data = d.pop("signature_data", UNSET)

        partner_sign_agreement_request = cls(
            agreement_version=agreement_version,
            signature_data=signature_data,
        )

        partner_sign_agreement_request.additional_properties = d
        return partner_sign_agreement_request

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
