from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types

T = TypeVar("T", bound="ConfirmPaymentRequestRequest")


@_attrs_define
class ConfirmPaymentRequestRequest:
    """Serializer for confirm payment request.

    Attributes:
        payment_intent_id (str):
        booking_id (UUID):
    """

    payment_intent_id: str
    booking_id: UUID
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payment_intent_id = self.payment_intent_id

        booking_id = str(self.booking_id)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "payment_intent_id": payment_intent_id,
                "booking_id": booking_id,
            }
        )

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(
            (
                "payment_intent_id",
                (None, str(self.payment_intent_id).encode(), "text/plain"),
            )
        )

        files.append(("booking_id", (None, str(self.booking_id), "text/plain")))

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        payment_intent_id = d.pop("payment_intent_id")

        booking_id = UUID(d.pop("booking_id"))

        confirm_payment_request_request = cls(
            payment_intent_id=payment_intent_id,
            booking_id=booking_id,
        )

        confirm_payment_request_request.additional_properties = d
        return confirm_payment_request_request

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
