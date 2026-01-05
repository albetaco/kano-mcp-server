from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.provider_status_enum import ProviderStatusEnum
from ..models.request_status_enum import RequestStatusEnum
from ..models.status_enum import StatusEnum
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.quote import Quote


T = TypeVar("T", bound="QuoteRequestDetail")


@_attrs_define
class QuoteRequestDetail:
    """Serializer for detailed QuoteRequest objects including quotes.

    Attributes:
        date (datetime.date):
        adults (int):
        kids (int):
        id (UUID | Unset):
        venue_name (str | Unset):
        venue_slug (str | Unset):
        customer_email (str | Unset):
        customer_name (str | Unset):
        child_age (int | None | Unset): Ηλικία του παιδιού που γιορτάζει
        is_private (bool | Unset):
        message (str | Unset):
        status (StatusEnum | Unset): * `new` - Νέο
            * `in_progress` - Σε εξέλιξη
            * `sent_to_parent` - Στάλθηκε στον γονέα
            * `confirmed` - Επιβεβαιωμένο
        provider_status (ProviderStatusEnum | Unset): * `1` - Εκκρεμεί
            * `2` - Δεν υπάρχει απάντηση
            * `3` - Αποδέχτηκε
            * `4` - Απορρίφθηκε
        request_status (RequestStatusEnum | Unset): * `1` - Σε εξέλιξη
            * `2` - Εκπληρώθηκε
            * `3` - Δεν εκπληρώθηκε
        quotes (list[Quote] | Unset):
        created_at (datetime.datetime | Unset):
        updated_at (datetime.datetime | Unset):
    """

    date: datetime.date
    adults: int
    kids: int
    id: UUID | Unset = UNSET
    venue_name: str | Unset = UNSET
    venue_slug: str | Unset = UNSET
    customer_email: str | Unset = UNSET
    customer_name: str | Unset = UNSET
    child_age: int | None | Unset = UNSET
    is_private: bool | Unset = UNSET
    message: str | Unset = UNSET
    status: StatusEnum | Unset = UNSET
    provider_status: ProviderStatusEnum | Unset = UNSET
    request_status: RequestStatusEnum | Unset = UNSET
    quotes: list[Quote] | Unset = UNSET
    created_at: datetime.datetime | Unset = UNSET
    updated_at: datetime.datetime | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        date = self.date.isoformat()

        adults = self.adults

        kids = self.kids

        id: str | Unset = UNSET
        if not isinstance(self.id, Unset):
            id = str(self.id)

        venue_name = self.venue_name

        venue_slug = self.venue_slug

        customer_email = self.customer_email

        customer_name = self.customer_name

        child_age: int | None | Unset
        if isinstance(self.child_age, Unset):
            child_age = UNSET
        else:
            child_age = self.child_age

        is_private = self.is_private

        message = self.message

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        provider_status: int | Unset = UNSET
        if not isinstance(self.provider_status, Unset):
            provider_status = self.provider_status.value

        request_status: int | Unset = UNSET
        if not isinstance(self.request_status, Unset):
            request_status = self.request_status.value

        quotes: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.quotes, Unset):
            quotes = []
            for quotes_item_data in self.quotes:
                quotes_item = quotes_item_data.to_dict()
                quotes.append(quotes_item)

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
                "date": date,
                "adults": adults,
                "kids": kids,
            }
        )
        if id is not UNSET:
            field_dict["id"] = id
        if venue_name is not UNSET:
            field_dict["venue_name"] = venue_name
        if venue_slug is not UNSET:
            field_dict["venue_slug"] = venue_slug
        if customer_email is not UNSET:
            field_dict["customer_email"] = customer_email
        if customer_name is not UNSET:
            field_dict["customer_name"] = customer_name
        if child_age is not UNSET:
            field_dict["child_age"] = child_age
        if is_private is not UNSET:
            field_dict["is_private"] = is_private
        if message is not UNSET:
            field_dict["message"] = message
        if status is not UNSET:
            field_dict["status"] = status
        if provider_status is not UNSET:
            field_dict["provider_status"] = provider_status
        if request_status is not UNSET:
            field_dict["request_status"] = request_status
        if quotes is not UNSET:
            field_dict["quotes"] = quotes
        if created_at is not UNSET:
            field_dict["created_at"] = created_at
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.quote import Quote

        d = dict(src_dict)
        date = isoparse(d.pop("date")).date()

        adults = d.pop("adults")

        kids = d.pop("kids")

        _id = d.pop("id", UNSET)
        id: UUID | Unset
        if isinstance(_id, Unset):
            id = UNSET
        else:
            id = UUID(_id)

        venue_name = d.pop("venue_name", UNSET)

        venue_slug = d.pop("venue_slug", UNSET)

        customer_email = d.pop("customer_email", UNSET)

        customer_name = d.pop("customer_name", UNSET)

        def _parse_child_age(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        child_age = _parse_child_age(d.pop("child_age", UNSET))

        is_private = d.pop("is_private", UNSET)

        message = d.pop("message", UNSET)

        _status = d.pop("status", UNSET)
        status: StatusEnum | Unset
        if isinstance(_status, Unset):
            status = UNSET
        else:
            status = StatusEnum(_status)

        _provider_status = d.pop("provider_status", UNSET)
        provider_status: ProviderStatusEnum | Unset
        if isinstance(_provider_status, Unset):
            provider_status = UNSET
        else:
            provider_status = ProviderStatusEnum(_provider_status)

        _request_status = d.pop("request_status", UNSET)
        request_status: RequestStatusEnum | Unset
        if isinstance(_request_status, Unset):
            request_status = UNSET
        else:
            request_status = RequestStatusEnum(_request_status)

        _quotes = d.pop("quotes", UNSET)
        quotes: list[Quote] | Unset = UNSET
        if _quotes is not UNSET:
            quotes = []
            for quotes_item_data in _quotes:
                quotes_item = Quote.from_dict(quotes_item_data)

                quotes.append(quotes_item)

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

        quote_request_detail = cls(
            date=date,
            adults=adults,
            kids=kids,
            id=id,
            venue_name=venue_name,
            venue_slug=venue_slug,
            customer_email=customer_email,
            customer_name=customer_name,
            child_age=child_age,
            is_private=is_private,
            message=message,
            status=status,
            provider_status=provider_status,
            request_status=request_status,
            quotes=quotes,
            created_at=created_at,
            updated_at=updated_at,
        )

        quote_request_detail.additional_properties = d
        return quote_request_detail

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
