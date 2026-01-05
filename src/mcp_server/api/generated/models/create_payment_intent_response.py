from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.create_payment_intent_response_data import (
        CreatePaymentIntentResponseData,
    )
    from ..models.create_payment_intent_response_meta import (
        CreatePaymentIntentResponseMeta,
    )


T = TypeVar("T", bound="CreatePaymentIntentResponse")


@_attrs_define
class CreatePaymentIntentResponse:
    """Serializer for create payment intent response.

    Attributes:
        data (CreatePaymentIntentResponseData):
        meta (CreatePaymentIntentResponseMeta):
        errors (list[Any]):
    """

    data: CreatePaymentIntentResponseData
    meta: CreatePaymentIntentResponseMeta
    errors: list[Any]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = self.data.to_dict()

        meta = self.meta.to_dict()

        errors = self.errors

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "data": data,
                "meta": meta,
                "errors": errors,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.create_payment_intent_response_data import (
            CreatePaymentIntentResponseData,
        )
        from ..models.create_payment_intent_response_meta import (
            CreatePaymentIntentResponseMeta,
        )

        d = dict(src_dict)
        data = CreatePaymentIntentResponseData.from_dict(d.pop("data"))

        meta = CreatePaymentIntentResponseMeta.from_dict(d.pop("meta"))

        errors = cast(list[Any], d.pop("errors"))

        create_payment_intent_response = cls(
            data=data,
            meta=meta,
            errors=errors,
        )

        create_payment_intent_response.additional_properties = d
        return create_payment_intent_response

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
