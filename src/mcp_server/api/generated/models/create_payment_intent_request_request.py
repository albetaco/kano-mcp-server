from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

T = TypeVar("T", bound="CreatePaymentIntentRequestRequest")


@_attrs_define
class CreatePaymentIntentRequestRequest:
    """Serializer for create payment intent request.

    Attributes:
        booking_id (UUID):
        amount (str):
        currency (str | Unset):  Default: 'eur'.
    """

    booking_id: UUID
    amount: str
    currency: str | Unset = "eur"
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        booking_id = str(self.booking_id)

        amount = self.amount

        currency = self.currency

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "booking_id": booking_id,
                "amount": amount,
            }
        )
        if currency is not UNSET:
            field_dict["currency"] = currency

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        files.append(("booking_id", (None, str(self.booking_id), "text/plain")))

        files.append(("amount", (None, str(self.amount).encode(), "text/plain")))

        if not isinstance(self.currency, Unset):
            files.append(
                ("currency", (None, str(self.currency).encode(), "text/plain"))
            )

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        booking_id = UUID(d.pop("booking_id"))

        amount = d.pop("amount")

        currency = d.pop("currency", UNSET)

        create_payment_intent_request_request = cls(
            booking_id=booking_id,
            amount=amount,
            currency=currency,
        )

        create_payment_intent_request_request.additional_properties = d
        return create_payment_intent_request_request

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
