from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.quote_request_detail import QuoteRequestDetail
    from ..models.quote_request_detail_response_meta import (
        QuoteRequestDetailResponseMeta,
    )


T = TypeVar("T", bound="QuoteRequestDetailResponse")


@_attrs_define
class QuoteRequestDetailResponse:
    """OpenAPI response wrapper for quote request detail endpoint.

    Attributes:
        data (QuoteRequestDetail): Serializer for detailed QuoteRequest objects including quotes.
        meta (QuoteRequestDetailResponseMeta):
        errors (list[Any]):
    """

    data: QuoteRequestDetail
    meta: QuoteRequestDetailResponseMeta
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
        from ..models.quote_request_detail import QuoteRequestDetail
        from ..models.quote_request_detail_response_meta import (
            QuoteRequestDetailResponseMeta,
        )

        d = dict(src_dict)
        data = QuoteRequestDetail.from_dict(d.pop("data"))

        meta = QuoteRequestDetailResponseMeta.from_dict(d.pop("meta"))

        errors = cast(list[Any], d.pop("errors"))

        quote_request_detail_response = cls(
            data=data,
            meta=meta,
            errors=errors,
        )

        quote_request_detail_response.additional_properties = d
        return quote_request_detail_response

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
