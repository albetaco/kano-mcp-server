"""Text for the records the admin endpoints of the Mobile API return."""

from typing import Any, Dict, List, Optional


def _role_names(roles: Optional[Dict[str, Any]]) -> str:
    roles = roles or {}
    names = [
        name
        for key, name in (
            ("is_admin", "admin"),
            ("is_manager", "manager"),
            ("is_partner", "partner"),
        )
        if roles.get(key)
    ]
    return ", ".join(names) or "customer"


def _day(timestamp: Optional[str]) -> str:
    """The date part of an ISO timestamp."""
    return (timestamp or "")[:10] or "unknown"


def _clock(time_value: Optional[str]) -> str:
    """Hours and minutes of a time such as 14:00:00."""
    return (time_value or "")[:5]


def _page_line(noun: str, shown: int, data: Dict[str, Any]) -> str:
    """Say how many records are shown and whether there are more."""
    count = data.get("count", shown)
    line = f"{noun}: showing {shown} of {count}."
    if data.get("next"):
        line += " Ask for the next page to see more."
    return line


def render_users(data: Dict[str, Any]) -> str:
    users: List[Dict[str, Any]] = data.get("users", [])
    lines = [_page_line("Users", len(users), data)]
    for number, user in enumerate(users, 1):
        name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
        parts = [
            user.get("email") or "no email",
            name or "no name",
            f"roles: {_role_names(user.get('roles'))}",
            f"joined {_day(user.get('date_joined'))}",
            f"id {user.get('id')}",
        ]
        if user.get("is_active") is False:
            parts.insert(3, "inactive")
        lines.append(f"{number}. " + " | ".join(parts))
    return "\n".join(lines)


def render_user(user: Dict[str, Any]) -> str:
    name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
    lines = [
        f"**User:** {user.get('email') or 'no email'}",
        f"**Id:** {user.get('id')}",
        f"**Name:** {name or 'no name'}",
        f"**Roles:** {_role_names(user.get('roles'))}",
        f"**Active:** {'yes' if user.get('is_active') else 'no'}",
        f"**Joined:** {_day(user.get('date_joined'))}",
    ]
    if "phone" in user:
        lines.append(f"**Phone:** {user.get('phone') or 'none'}")
    if "last_login" in user:
        lines.append(f"**Last login:** {user.get('last_login') or 'never'}")
    if "manager_venues" in user:
        venues = ", ".join(user.get("manager_venues") or []) or "none"
        lines.append(f"**Manages venues:** {venues}")
    if user.get("partner_slug"):
        lines.append(f"**Partner profile:** {user['partner_slug']}")
    if "bookings_count" in user:
        lines.append(f"**Bookings:** {user['bookings_count']}")
    if "quote_requests_count" in user:
        lines.append(f"**Quote requests:** {user['quote_requests_count']}")
    return "\n".join(lines).replace("**Bookings:**", "Bookings:")


def render_venues(data: Dict[str, Any]) -> str:
    venues: List[Dict[str, Any]] = data.get("venues", [])
    lines = [_page_line("Venues", len(venues), data)]
    for number, venue in enumerate(venues, 1):
        state = "active" if venue.get("is_active") else "inactive"
        lines.append(
            f"{number}. {venue.get('name')} (slug: {venue.get('slug')}) | "
            f"{venue.get('address') or 'no address'} | {state}"
        )
    return "\n".join(lines)


def render_venue(venue: Dict[str, Any]) -> str:
    spaces = ", ".join(space.get("name", "") for space in venue.get("spaces") or [])
    lines = [
        f"**Venue:** {venue.get('name')}",
        f"**Slug:** {venue.get('slug')}",
        f"**Address:** {venue.get('address') or 'none'}",
        f"**State:** {'active' if venue.get('is_active') else 'inactive'}, "
        f"{'registered' if venue.get('is_registered') else 'not registered'}",
        f"**Phone:** {venue.get('phone') or 'none'}",
        f"**Website:** {venue.get('website') or 'none'}",
        f"**Spaces:** {spaces or 'none'}",
        f"Bookings: {venue.get('bookings_count', 0)}",
        f"**Created:** {_day(venue.get('created_at'))}",
    ]
    return "\n".join(lines)


def _booking_statuses(booking: Dict[str, Any]) -> str:
    status = booking.get("status")
    workflow = booking.get("workflow_status")
    if workflow and workflow != status:
        return f"{status} (workflow: {workflow})"
    return str(status)


def _venue_name(booking: Dict[str, Any]) -> str:
    venue = booking.get("venue") or {}
    return f"{venue.get('name')} (slug: {venue.get('slug')})"


def render_bookings(data: Dict[str, Any]) -> str:
    bookings: List[Dict[str, Any]] = data.get("bookings", [])
    lines = [_page_line("Bookings", len(bookings), data)]
    for number, booking in enumerate(bookings, 1):
        lines.append(
            f"{number}. {booking.get('date')} {_clock(booking.get('start_time'))}-"
            f"{_clock(booking.get('end_time'))} | {_venue_name(booking)} | "
            f"{_booking_statuses(booking)} | {booking.get('price')} | "
            f"{booking.get('adults')} adults, {booking.get('kids')} kids | "
            f"id {booking.get('id')}"
        )
    return "\n".join(lines)


def render_booking(booking: Dict[str, Any]) -> str:
    customer = booking.get("customer") or {}
    deposit = booking.get("deposit_payment") or {}
    if deposit.get("captured_at"):
        deposit_state = f"captured {deposit['captured_at']}"
    elif deposit.get("authorized_at"):
        deposit_state = f"authorized {deposit['authorized_at']}, not captured"
    else:
        deposit_state = "none"
    lines = [
        f"**Booking:** {booking.get('id')}",
        f"**Title:** {booking.get('title') or 'none'}",
        f"**Event:** {booking.get('date')} {_clock(booking.get('start_time'))}-"
        f"{_clock(booking.get('end_time'))}",
        f"**Venue:** {_venue_name(booking)}, space {(booking.get('space') or {}).get('name')}",
        f"**Status:** {_booking_statuses(booking)}",
        f"**Guests:** {booking.get('adults')} adults, {booking.get('kids')} kids",
        f"**Customer:** {customer.get('name') or 'no name'}, "
        f"{customer.get('email') or 'no email'}, {customer.get('phone') or 'no phone'}",
        f"**Price:** {booking.get('price')}",
        f"**Commission:** {booking.get('commission')}",
        f"**Booking fee:** {booking.get('booking_fee')}",
        f"**Deposit payment:** {deposit_state}",
    ]
    if deposit.get("amount_charged"):
        lines.append(
            f"**Deposit charged:** {deposit['amount_charged']} {deposit.get('currency') or ''}".strip()
        )
    if booking.get("customer_note"):
        lines.append(f"**Customer note:** {booking['customer_note']}")
    for label, key in (
        ("Confirmed", "confirmed_at"),
        ("Rejected", "rejected_at"),
        ("Cancellation requested", "cancellation_requested_at"),
        ("Cancelled", "cancelled_at"),
    ):
        if booking.get(key):
            lines.append(f"**{label}:** {booking[key]}")
    if booking.get("cancellation_reason"):
        lines.append(f"**Cancellation reason:** {booking['cancellation_reason']}")
    lines.append(f"**Created:** {booking.get('created_at')}")
    return "\n".join(lines)


def _quote_request_line(item: Dict[str, Any]) -> str:
    return (
        f"to {item.get('provider_type')} {item.get('provider_name')} | "
        f"provider {item.get('provider_status')}, request {item.get('request_status')} | "
        f"{item.get('quotes_count', 0)} quote(s)"
    )


def render_quote_requests(data: Dict[str, Any]) -> str:
    items: List[Dict[str, Any]] = data.get("quote_requests", [])
    lines = [_page_line("Quote requests", len(items), data)]
    for number, item in enumerate(items, 1):
        lines.append(
            f"{number}. event {item.get('date')} | {_quote_request_line(item)} | "
            f"created {_day(item.get('created_at'))} | id {item.get('id')}"
        )
    return "\n".join(lines)


def render_quote_request(item: Dict[str, Any]) -> str:
    customer = item.get("customer") or {}
    lines = [
        f"**Quote request:** {item.get('id')}",
        f"**Sent to:** {item.get('provider_type')} {item.get('provider_name')}",
        f"**Provider answer:** {item.get('provider_status')}",
        f"**Outcome:** {item.get('request_status')}",
        f"**Event date:** {item.get('date')}",
        f"**Guests:** {item.get('adults')} adults, {item.get('kids')} kids",
        f"**Child age:** {item.get('child_age') if item.get('child_age') is not None else 'not given'}",
        f"**Message:** {item.get('message') or 'none'}",
        f"**Customer:** {customer.get('name') or 'no name'}, "
        f"{customer.get('email') or 'no email'}",
        f"**Created:** {item.get('created_at')}",
        f"**Answered:** {item.get('response_date') or 'not yet'}",
    ]
    quotes = item.get("quotes") or []
    lines.append(f"**Quotes:** {len(quotes)}")
    for number, quote in enumerate(quotes, 1):
        deposit = "deposit paid" if quote.get("deposit_paid") else "no deposit paid"
        lines.append(
            f"{number}. {quote.get('price')} | {quote.get('start_time')} | "
            f"customer {quote.get('customer_status')} | {deposit}"
        )
        if quote.get("details"):
            lines.append(f"   {quote['details']}")
    return "\n".join(lines)
