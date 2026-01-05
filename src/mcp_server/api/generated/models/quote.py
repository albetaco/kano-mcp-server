from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.customer_status_enum import CustomerStatusEnum
from ..types import UNSET, Unset

T = TypeVar("T", bound="Quote")


@_attrs_define
class Quote:
    """Serializer for Quote objects within a QuoteRequest.

    Attributes:
        start_time (datetime.datetime):
        id (UUID | Unset):
        end_time (datetime.datetime | None | Unset):
        price (None | str | Unset):
        details (str | Unset):
        customer_status (CustomerStatusEnum | Unset): * `1` - Εκκρεμεί
            * `2` - Δεν υπάρχει απάντηση
            * `3` - Αποδέχτηκε
            * `4` - Απορρίφθηκε
        created_at (datetime.datetime | Unset):
        updated_at (datetime.datetime | Unset):
    """

    start_time: datetime.datetime
    id: UUID | Unset = UNSET
    end_time: datetime.datetime | None | Unset = UNSET
    price: None | str | Unset = UNSET
    details: str | Unset = UNSET
    customer_status: CustomerStatusEnum | Unset = UNSET
    created_at: datetime.datetime | Unset = UNSET
    updated_at: datetime.datetime | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        start_time = self.start_time.isoformat()

        id: str | Unset = UNSET
        if not isinstance(self.id, Unset):
            id = str(self.id)

        end_time: None | str | Unset
        if isinstance(self.end_time, Unset):
            end_time = UNSET
        elif isinstance(self.end_time, datetime.datetime):
            end_time = self.end_time.isoformat()
        else:
            end_time = self.end_time

        price: None | str | Unset
        if isinstance(self.price, Unset):
            price = UNSET
        else:
            price = self.price

        details = self.details

        customer_status: int | Unset = UNSET
        if not isinstance(self.customer_status, Unset):
            customer_status = self.customer_status.value

        created_at: str | Unset = UNSET
        if not isinstance(self.created_at, Unset):
            created_at = self.created_at.isoformat()

        updated_at: str | Unset = UNSET
        if not isinstance(self.updated_at, Unset):
            updated_at = self.updated_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "start_time": start_time,
            }
        )
        if id is not UNSET:
            field_dict["id"] = id
        if end_time is not UNSET:
            field_dict["end_time"] = end_time
        if price is not UNSET:
            field_dict["price"] = price
        if details is not UNSET:
            field_dict["details"] = details
        if customer_status is not UNSET:
            field_dict["customer_status"] = customer_status
        if created_at is not UNSET:
            field_dict["created_at"] = created_at
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        start_time = isoparse(d.pop("start_time"))

        _id = d.pop("id", UNSET)
        id: UUID | Unset
        if isinstance(_id, Unset):
            id = UNSET
        else:
            id = UUID(_id)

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

        def _parse_price(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        price = _parse_price(d.pop("price", UNSET))

        details = d.pop("details", UNSET)

        _customer_status = d.pop("customer_status", UNSET)
        customer_status: CustomerStatusEnum | Unset
        if isinstance(_customer_status, Unset):
            customer_status = UNSET
        else:
            customer_status = CustomerStatusEnum(_customer_status)

        _created_at = d.pop("created_at", UNSET)
        created_at: datetime.datetime | Unset
        if isinstance(_created_at, Unset):
            created_at = UNSET
        else:
            created_at = isoparse(_created_at)

        _updated_at = d.pop("updated_at", UNSET)
        updated_at: datetime.datetime | Unset
        if isinstance(_updated_at, Unset):
            updated_at = UNSET
        else:
            updated_at = isoparse(_updated_at)

        quote = cls(
            start_time=start_time,
            id=id,
            end_time=end_time,
            price=price,
            details=details,
            customer_status=customer_status,
            created_at=created_at,
            updated_at=updated_at,
        )

        quote.additional_properties = d
        return quote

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
