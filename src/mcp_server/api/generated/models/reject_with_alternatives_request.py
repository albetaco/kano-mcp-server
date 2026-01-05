from __future__ import annotations

import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from .. import types
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.manager_quote_submission_request import ManagerQuoteSubmissionRequest


T = TypeVar("T", bound="RejectWithAlternativesRequest")


@_attrs_define
class RejectWithAlternativesRequest:
    """Serializer for rejecting a quote request with alternatives.

    Attributes:
        quotes (list[ManagerQuoteSubmissionRequest]):
        reason (str | Unset):
    """

    quotes: list[ManagerQuoteSubmissionRequest]
    reason: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        quotes = []
        for quotes_item_data in self.quotes:
            quotes_item = quotes_item_data.to_dict()
            quotes.append(quotes_item)

        reason = self.reason

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "quotes": quotes,
            }
        )
        if reason is not UNSET:
            field_dict["reason"] = reason

        return field_dict

    def to_multipart(self) -> types.RequestFiles:
        files: types.RequestFiles = []

        for quotes_item_element in self.quotes:
            files.append(
                (
                    "quotes",
                    (
                        None,
                        json.dumps(quotes_item_element.to_dict()).encode(),
                        "application/json",
                    ),
                )
            )

        if not isinstance(self.reason, Unset):
            files.append(("reason", (None, str(self.reason).encode(), "text/plain")))

        for prop_name, prop in self.additional_properties.items():
            files.append((prop_name, (None, str(prop).encode(), "text/plain")))

        return files

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.manager_quote_submission_request import (
            ManagerQuoteSubmissionRequest,
        )

        d = dict(src_dict)
        quotes = []
        _quotes = d.pop("quotes")
        for quotes_item_data in _quotes:
            quotes_item = ManagerQuoteSubmissionRequest.from_dict(quotes_item_data)

            quotes.append(quotes_item)

        reason = d.pop("reason", UNSET)

        reject_with_alternatives_request = cls(
            quotes=quotes,
            reason=reason,
        )

        reject_with_alternatives_request.additional_properties = d
        return reject_with_alternatives_request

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
