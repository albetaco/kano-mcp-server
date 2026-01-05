from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="ManagerQuoteSubmissionRequest")


@_attrs_define
class ManagerQuoteSubmissionRequest:
    """Serializer for accepting a quote request with quote submissions (manager API).

    Attributes:
        start_time (datetime.datetime):
        price (str):
        end_time (datetime.datetime | None | Unset):
        details (str | Unset):
        space_slug (None | str | Unset):
    """

    start_time: datetime.datetime
    price: str
    end_time: datetime.datetime | None | Unset = UNSET
    details: str | Unset = UNSET
    space_slug: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        start_time = self.start_time.isoformat()

        price = self.price

        end_time: None | str | Unset
        if isinstance(self.end_time, Unset):
            end_time = UNSET
        elif isinstance(self.end_time, datetime.datetime):
            end_time = self.end_time.isoformat()
        else:
            end_time = self.end_time

        details = self.details

        space_slug: None | str | Unset
        if isinstance(self.space_slug, Unset):
            space_slug = UNSET
        else:
            space_slug = self.space_slug

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "start_time": start_time,
                "price": price,
            }
        )
        if end_time is not UNSET:
            field_dict["end_time"] = end_time
        if details is not UNSET:
            field_dict["details"] = details
        if space_slug is not UNSET:
            field_dict["space_slug"] = space_slug

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        start_time = isoparse(d.pop("start_time"))

        price = d.pop("price")

        def _parse_end_time(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                end_time_type_0 = isoparse(data)

                return end_time_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        end_time = _parse_end_time(d.pop("end_time", UNSET))

        details = d.pop("details", UNSET)

        def _parse_space_slug(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        space_slug = _parse_space_slug(d.pop("space_slug", UNSET))

        manager_quote_submission_request = cls(
            start_time=start_time,
            price=price,
            end_time=end_time,
            details=details,
            space_slug=space_slug,
        )

        manager_quote_submission_request.additional_properties = d
        return manager_quote_submission_request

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
