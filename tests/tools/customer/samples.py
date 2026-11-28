"""
Answers of the Mobile API's customer endpoints, in the shapes the API returns.

Each function gives the `data` part of one answer. A test changes the fields
it is about and leaves the rest as the API would send it.
"""

from typing import Any, Dict
from unittest.mock import AsyncMock, MagicMock


def answers(data: Dict[str, Any]) -> AsyncMock:
    """An API client method that answers with the given data part."""
    return AsyncMock(return_value=MagicMock(data=data))


def venue_summary(**fields: Any) -> Dict[str, Any]:
    venue = {
        "name": "Party Palace",
        "slug": "party-palace",
        "base_fee": "100.00",
        "child_menu_price": "12.00",
        "price_label": "€100.00 + €12.00/παιδί",
        "photo_url": "https://media.example/palace-1.jpg",
        "photo_urls": ["https://media.example/palace-1.jpg"],
        "is_registered": True,
        "phone_contact_only": False,
        "phone_contact_number": "",
        "types": ["Playground"],
        "url": "https://www.kanoparty.gr/venues/party-palace/",
    }
    venue.update(fields)
    return venue


def venue_search(**fields: Any) -> Dict[str, Any]:
    data = {
        "venues": [venue_summary()],
        "adjacent_venues": [],
        "matched_area": None,
        "count": 1,
    }
    data.update(fields)
    return data


def venue_filters() -> Dict[str, Any]:
    return {
        "venue_types": ["Bar", "Playground"],
        "space_types": ["Garden", "Hall"],
        "amenities": ["Parking", "Pool"],
        "areas": [{"name": "Kifisia", "slug": "kifisia", "keywords": ["kifisia"]}],
        "municipalities": [{"name": "Athens", "slug": "athens", "keywords": []}],
    }


def venue_detail(**fields: Any) -> Dict[str, Any]:
    menus = [
        {"name": "Kids menu", "kind": "CHILD", "price": "12.00"},
        {"name": "Buffet", "kind": "ADULT", "price": "18.00"},
    ]
    venue = {
        "name": "Party Palace",
        "slug": "party-palace",
        "description": "A big hall with a garden.",
        "minimum_age": 3,
        "maximum_age": 10,
        "spaces": [
            {
                "name": "Main Hall",
                "max_children": 20,
                "max_adults": 30,
                "base_fee": "100.00",
                "menus": menus,
            },
            {
                "name": "Garden",
                "max_children": 15,
                "max_adults": 20,
                "base_fee": "80.00",
                "menus": menus,
            },
        ],
        "services": [
            {"name": "Clown", "price": "50.00", "is_required": False},
            {"name": "Cleaning", "price": "20.00", "is_required": True},
        ],
        "photo_count": 12,
        "photos": [
            {
                "url": "https://media.example/palace-1.jpg",
                "thumbnail_url": "https://media.example/palace-1-thumb.jpg",
            }
        ],
        "phone_contact_only": False,
        "books_online": True,
        "url": "https://www.kanoparty.gr/venues/party-palace/",
    }
    venue.update(fields)
    return venue


def availability(**fields: Any) -> Dict[str, Any]:
    data = {
        "venue": {"name": "Party Palace", "slug": "party-palace"},
        "date": "2030-01-05",
        "kids": 10,
        "adults": 15,
        "books_online": True,
        "url": "https://www.kanoparty.gr/venues/party-palace/",
        "spaces": [
            {
                "name": "Main Hall",
                "available": True,
                "reason": None,
                "time_slots": [
                    {"start_time": "10:00", "end_time": "13:00", "fits": False},
                    {"start_time": "17:00", "end_time": "20:00", "fits": True},
                ],
            },
            {
                "name": "Garden",
                "available": False,
                "reason": "closed",
                "time_slots": [],
            },
            {
                "name": "Roof",
                "available": False,
                "reason": "no_time_slots",
                "time_slots": [],
            },
        ],
    }
    data.update(fields)
    return data


def booking_row(**fields: Any) -> Dict[str, Any]:
    row = {
        "id": "0b0f7a52-0000-4000-8000-000000000001",
        "title": "Anna turns six",
        "venue": {"name": "Party Palace", "slug": "party-palace"},
        "space": "Main Hall",
        "date": "2030-01-05",
        "start_time": "17:00",
        "end_time": "20:00",
        "kids": 5,
        "adults": 10,
        "status": {"code": "confirmed", "label": "Επιβεβαιωμένη"},
        "price": "200.00",
        "is_shared_with_me": False,
        "can_request_cancellation": True,
        "url": "https://www.kanoparty.gr/bookings/7c1d0000-0000-4000-8000-000000000009/",
    }
    row.update(fields)
    return row


def booking_list(**fields: Any) -> Dict[str, Any]:
    data = {"bookings": [booking_row()], "count": 1, "next": None, "previous": None}
    data.update(fields)
    return data


def booking_detail(**fields: Any) -> Dict[str, Any]:
    booking = booking_row()
    booking.update(
        {
            "is_private": True,
            "menus": [{"name": "Kids menu", "kind": "CHILD", "price": "12.00"}],
            "services": [{"name": "Clown", "price": "50.00", "quantity": 1}],
            "customer_note": "Nut allergy",
            "deposit": 50,
            "price_before_discount": "220.00",
            "cancellation_policy": {
                "cancellation": "Free until 7 days before the party.",
                "reschedule": "One change of date until 3 days before.",
                "additional_terms": "No confetti.",
                "fee_note": "The KanoParty fee is not returned.",
            },
            "confirmed_at": "2029-12-01T10:15:00+02:00",
            "rejected_at": None,
            "cancellation_requested_at": None,
            "cancelled_at": None,
            "cancellation_reason": "",
        }
    )
    booking.update(fields)
    return booking


def cancellation_request(**booking_fields: Any) -> Dict[str, Any]:
    booking_fields.setdefault(
        "status", {"code": "requested_cancellation", "label": "Requested cancellation"}
    )
    booking_fields.setdefault("can_request_cancellation", False)
    booking_fields.setdefault("cancellation_requested_at", "2029-12-20T09:00:00+02:00")
    booking_fields.setdefault("cancellation_reason", "We moved away")
    return {
        "booking": booking_detail(**booking_fields),
        "cancelled": False,
        "refunded": False,
        "message": (
            "The cancellation request was sent. The booking is not cancelled yet: "
            "the venue or KanoParty staff confirm it. This request refunds nothing."
        ),
    }


def account(**user_fields: Any) -> Dict[str, Any]:
    user = {
        "id": "5a000000-0000-4000-8000-000000000001",
        "email": "parent@example.com",
        "first_name": "Anna",
        "last_name": "Parent",
        "phone": "+306944000111",
    }
    user.update(user_fields)
    completed = sum(1 for key in ("first_name", "last_name", "phone") if user[key])
    return {"account": {"user": user, "profile_completion": completed / 3}}
