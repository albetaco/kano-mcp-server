"""Text for the records the customer endpoints of the Mobile API return."""

from typing import Any, Dict, List, Optional, Tuple

# What the venue answers leave out on purpose. The model reads this so that it
# does not look for it, and knows where a booking is made.
NOT_SHOWN = (
    "A venue's address, phone and website are not shown. A booking or a quote "
    "request is made on the venue's page on the site (the link above)."
)
NO_PARTY_SIZE = (
    "No party size was given, so 'fits' means only that the time slot still takes a party."
)
SPACE_REASONS = {
    "closed": "closed on this date",
    "no_time_slots": "no time slots on this weekday",
}


def _has_price(amount: Any) -> bool:
    """Whether an amount is a price above zero."""
    try:
        return float(amount) > 0
    except (TypeError, ValueError):
        return False


def _day(timestamp: Optional[str]) -> str:
    """The date part of an ISO timestamp."""
    return (timestamp or "")[:10]


def _people(kids: Any, adults: Any, joiner: str = ", ") -> str:
    return f"{kids or 0} children{joiner}{adults or 0} adults"


def _status(status: Optional[Dict[str, Any]]) -> str:
    """
    A booking's state: the label for people, and the stable code.

    The label comes in the language of the user's account. The code is the
    same in every language, so it is shown next to it.
    """
    status = status or {}
    label = status.get("label") or ""
    code = status.get("code") or "unknown"
    return f"{label} ({code})" if label else code


def _page_line(noun: str, shown: int, data: Dict[str, Any]) -> str:
    """Say how many records are shown and whether there are more."""
    line = f"{noun}: showing {shown} of {data.get('count', shown)}."
    if data.get("next"):
        line += " Ask for the next page to see more."
    return line


def _booking_mode(venue: Dict[str, Any]) -> str:
    """How a venue of the search results is booked."""
    if venue.get("phone_contact_only"):
        number = venue.get("phone_contact_number") or "number not on record"
        return f"takes bookings by phone only: {number}"
    if venue.get("is_registered"):
        return "takes bookings on the site"
    return "takes quote requests only"


def _venue_line(number: int, venue: Dict[str, Any]) -> str:
    parts = [f"**{venue.get('name')}** (slug: {venue.get('slug')})"]
    if venue.get("types"):
        parts.append(", ".join(venue["types"]))
    prices = []
    if _has_price(venue.get("base_fee")):
        prices.append(f"space from €{venue['base_fee']}")
    if _has_price(venue.get("child_menu_price")):
        prices.append(f"child menu from €{venue['child_menu_price']}")
    if prices:
        parts.append(", ".join(prices))
    parts.append(_booking_mode(venue))
    if venue.get("url"):
        parts.append(venue["url"])
    return f"{number}. " + " | ".join(parts)


def render_venue_search(data: Dict[str, Any]) -> str:
    venues: List[Dict[str, Any]] = data.get("venues") or []
    adjacent: List[Dict[str, Any]] = data.get("adjacent_venues") or []
    area = data.get("matched_area")

    lines = []
    if area:
        lines.append(f"Area matched: {area.get('name')} ({area.get('kind')}).")
    if venues:
        lines.append(f"Venues: showing {len(venues)}. A search returns 10 at most.")
        lines.extend(_venue_line(number, venue) for number, venue in enumerate(venues, 1))
    else:
        lines.append("No venues found.")
    if adjacent:
        lines.append("Near that area:")
        lines.extend(_venue_line(number, venue) for number, venue in enumerate(adjacent, 1))
    if venues or adjacent:
        lines.append(NOT_SHOWN)
    return "\n".join(lines)


def render_venue_filters(data: Dict[str, Any]) -> str:
    def names(values: Any) -> str:
        return ", ".join(str(value) for value in values or []) or "none"

    def place_names(places: Any) -> str:
        return names([place.get("name") for place in places or []])

    return "\n".join(
        [
            f"Venue types: {names(data.get('venue_types'))}",
            f"Space types: {names(data.get('space_types'))}",
            f"Amenities: {names(data.get('amenities'))}",
            f"Areas: {place_names(data.get('areas'))}",
            f"Municipalities: {place_names(data.get('municipalities'))}",
            "Pass these names to customer_search_venues as they are written here.",
        ]
    )


def _ages(venue: Dict[str, Any]) -> Optional[str]:
    # The API sends 0 for a venue that set no limit, so 0 counts as not set.
    youngest = venue.get("minimum_age") or None
    oldest = venue.get("maximum_age") or None
    if youngest is not None and oldest is not None:
        return f"Ages: {youngest} to {oldest}"
    if youngest is not None:
        return f"Ages: from {youngest}"
    if oldest is not None:
        return f"Ages: up to {oldest}"
    return None


def _venue_booking_lines(venue: Dict[str, Any]) -> List[str]:
    url = venue.get("url") or ""
    if venue.get("phone_contact_only"):
        number = venue.get("phone_contact_number") or "number not on record"
        lines = [f"Booking: this venue takes bookings by phone only. Call {number}."]
        if venue.get("phone_contact_hours"):
            lines.append(f"Calling hours: {venue['phone_contact_hours']}")
        if venue.get("phone_contact_instructions"):
            lines.append(f"When calling: {venue['phone_contact_instructions']}")
        return lines
    if venue.get("books_online"):
        return [f"Booking: can be booked on the site: {url}"]
    return [f"Booking: takes quote requests only, on its page on the site: {url}"]


def render_venue(venue: Dict[str, Any]) -> str:
    lines = [f"**{venue.get('name')}** (slug: {venue.get('slug')})"]
    if venue.get("description"):
        lines.append(venue["description"])
    ages = _ages(venue)
    if ages:
        lines.append(ages)
    lines.extend(_venue_booking_lines(venue))

    spaces: List[Dict[str, Any]] = venue.get("spaces") or []
    if spaces:
        lines.append("Spaces:")
        for space in spaces:
            line = (
                f"- {space.get('name')}: up to {space.get('max_children', 0)} children "
                f"and {space.get('max_adults', 0)} adults"
            )
            if _has_price(space.get("base_fee")):
                line += f", base fee €{space['base_fee']}"
            lines.append(line)

    # The API repeats the venue's menus under each space. Each is listed once.
    menus: List[Tuple[Any, Any, Any]] = []
    for space in spaces:
        for menu in space.get("menus") or []:
            key = (menu.get("name"), menu.get("kind"), menu.get("price"))
            if key not in menus:
                menus.append(key)
    if menus:
        lines.append("Menus:")
        for name, kind, price in menus:
            lines.append(f"- {name} ({str(kind or '').lower()}): €{price}")

    services: List[Dict[str, Any]] = venue.get("services") or []
    if services:
        lines.append("Services:")
        for service in services:
            line = f"- {service.get('name')}: €{service.get('price')}"
            if service.get("is_required"):
                line += " (required)"
            lines.append(line)

    if venue.get("photo_count"):
        lines.append(f"Photos: {venue['photo_count']}")
    if not venue.get("phone_contact_only"):
        lines.append("The venue's address, phone and website are not shown.")
    return "\n".join(lines)


def fitting_slots(data: Dict[str, Any]) -> List[str]:
    """The time slots a party fits, as 'Space 17:00-20:00'."""
    return [
        f"{space.get('name')} {slot.get('start_time')}-{slot.get('end_time')}"
        for space in data.get("spaces") or []
        if space.get("available")
        for slot in space.get("time_slots") or []
        if slot.get("fits")
    ]


def _party(data: Dict[str, Any]) -> str:
    """The party an availability answer is for, or an empty string when no size was given."""
    kids, adults = data.get("kids") or 0, data.get("adults") or 0
    if not kids and not adults:
        return ""
    return _people(kids, adults, joiner=" and ")


def render_availability(data: Dict[str, Any]) -> str:
    venue = data.get("venue") or {}
    party = _party(data)
    header = f"**{venue.get('name')}** on {data.get('date')}"
    lines = [f"{header}, for {party}." if party else f"{header}."]

    spaces: List[Dict[str, Any]] = data.get("spaces") or []
    for space in spaces:
        if not space.get("available"):
            reason = SPACE_REASONS.get(space.get("reason"), "not open on this date")
            lines.append(f"- {space.get('name')}: not available: {reason}.")
            continue
        slots = "; ".join(
            f"{slot.get('start_time')}-{slot.get('end_time')} "
            + ("fits" if slot.get("fits") else "does not fit")
            for slot in space.get("time_slots") or []
        )
        lines.append(f"- {space.get('name')}: open. Time slots: {slots}.")
    if not spaces:
        lines.append("This venue has no spaces that can be booked.")

    fits = len(fitting_slots(data))
    if fits:
        lines.append(f"The party fits {fits} time slot{'s' if fits != 1 else ''}.")
    else:
        lines.append("No time slot fits this party on this date.")
    if not party:
        lines.append(NO_PARTY_SIZE)

    url = data.get("url") or ""
    if data.get("phone_contact_number"):
        lines.append(f"This venue takes bookings by phone only: {data['phone_contact_number']}.")
    elif data.get("books_online"):
        lines.append(f"A booking is made on the site: {url}")
    else:
        lines.append(
            f"This venue takes no online bookings. Send it a quote request on the site: {url}"
        )
    return "\n".join(lines)


def render_availability_of_many(
    date: str,
    kids: Optional[int],
    adults: Optional[int],
    results: List[Tuple[str, str, Any]],
) -> str:
    """
    Compare venues on one date.

    Args:
        date: The date that was asked for
        kids: Children in the party, or None when not given
        adults: Adults in the party, or None when not given
        results: One (slug, outcome, payload) per venue. The outcome is "ok"
            with the API's data, "not_found", or "failed" with a message.
    """
    party = _party({"kids": kids, "adults": adults})
    lines = [f"Availability on {date} for {party}:" if party else f"Availability on {date}:"]
    fit = 0
    for slug, outcome, payload in results:
        if outcome == "not_found":
            lines.append(f"- {slug}: not found.")
        elif outcome == "failed":
            lines.append(f"- {slug}: could not be checked. {payload}")
        else:
            name = (payload.get("venue") or {}).get("name") or slug
            slots = fitting_slots(payload)
            # A venue that is not booked on the site has no time slot to
            # fit. "Does not fit" would say the wrong thing about it.
            if payload.get("phone_contact_number"):
                lines.append(
                    f"- {name} ({slug}): takes bookings by phone only: "
                    f"{payload['phone_contact_number']}."
                )
            elif payload.get("books_online") is False:
                lines.append(f"- {name} ({slug}): takes quote requests on the site, not bookings.")
            elif slots:
                fit += 1
                lines.append(f"- {name} ({slug}): fits. {'; '.join(slots)}")
            else:
                lines.append(f"- {name} ({slug}): does not fit.")
    total = len(results)
    lines.append(f"{fit} of {total} venue{'s' if total != 1 else ''} fit the party.")
    if not party:
        lines.append(NO_PARTY_SIZE)
    return "\n".join(lines)


def render_bookings(data: Dict[str, Any]) -> str:
    bookings: List[Dict[str, Any]] = data.get("bookings") or []
    lines = [_page_line("Bookings", len(bookings), data)]
    for number, booking in enumerate(bookings, 1):
        venue = booking.get("venue") or {}
        parts = [
            f"{booking.get('date')} {booking.get('start_time')}-{booking.get('end_time')}",
            f"{venue.get('name')}, {booking.get('space')}",
            _status(booking.get("status")),
            _people(booking.get("kids"), booking.get("adults")),
        ]
        if booking.get("title"):
            parts.insert(1, booking["title"])
        if booking.get("price") is not None:
            parts.append(f"€{booking['price']}")
        if booking.get("is_shared_with_me"):
            parts.append("shared with you")
        parts.append(f"id {booking.get('id')}")
        lines.append(f"{number}. " + " | ".join(parts))
    return "\n".join(lines)


def _chosen(items: Any, with_kind: bool = False) -> str:
    """The menus or services of a booking on one line."""
    parts = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        text = str(item.get("name") or "unnamed")
        if with_kind and item.get("kind"):
            text += f" ({str(item['kind']).lower()})"
        if item.get("price") is not None:
            text += f" €{item['price']}"
        if item.get("quantity") not in (None, 1):
            text += f", quantity {item['quantity']}"
        if item.get("per_person"):
            text += ", per person"
        parts.append(text)
    return "; ".join(parts)


def render_booking(booking: Dict[str, Any]) -> str:
    venue = booking.get("venue") or {}
    lines = [
        f"**Booking:** {booking.get('title') or 'no title'}",
        f"**Id:** {booking.get('id')}",
        f"**Status:** {_status(booking.get('status'))}",
        f"**Venue:** {venue.get('name')} (slug: {venue.get('slug')}), {booking.get('space')}",
        f"**When:** {booking.get('date')}, {booking.get('start_time')}-{booking.get('end_time')}",
        f"**Guests:** {_people(booking.get('kids'), booking.get('adults'))}",
    ]
    if booking.get("is_private"):
        lines.append("**Private:** the space is booked for this party alone")

    if booking.get("is_shared_with_me"):
        lines.append("**Payment:** with the person who booked. This booking was shared with you.")
    else:
        if booking.get("price") is not None:
            price = f"**Price:** €{booking['price']}"
            before = booking.get("price_before_discount")
            if before is not None and str(before) != str(booking["price"]):
                price += f" (€{before} before discount)"
            lines.append(price)
        if booking.get("deposit") is not None:
            lines.append(f"**Deposit:** €{booking['deposit']}")

    menus = _chosen(booking.get("menus"), with_kind=True)
    if menus:
        lines.append(f"**Menus:** {menus}")
    services = _chosen(booking.get("services"))
    if services:
        lines.append(f"**Services:** {services}")
    if booking.get("customer_note"):
        lines.append(f"**Note to the venue:** {booking['customer_note']}")

    policy = booking.get("cancellation_policy")
    if policy:
        for label, key in (
            ("Cancellation policy", "cancellation"),
            ("Changes of date", "reschedule"),
            ("Other terms", "additional_terms"),
            ("Fee", "fee_note"),
        ):
            if policy.get(key):
                lines.append(f"**{label}:** {policy[key]}")

    for label, key in (
        ("Confirmed", "confirmed_at"),
        ("Rejected", "rejected_at"),
        ("Cancellation asked for", "cancellation_requested_at"),
        ("Cancelled", "cancelled_at"),
    ):
        if booking.get(key):
            lines.append(f"**{label}:** {_day(booking[key])}")
    if booking.get("cancellation_reason"):
        lines.append(f"**Reason given:** {booking['cancellation_reason']}")
    if booking.get("url"):
        lines.append(f"**Page on the site:** {booking['url']}")

    if booking.get("can_request_cancellation"):
        lines.append("A cancellation can be asked for with request_booking_cancellation.")
    else:
        lines.append("A cancellation cannot be asked for this booking.")
    return "\n".join(lines)


def render_cancellation_prompt(booking_id: str, reason: str) -> str:
    """What the tool says before anything is sent."""
    return "\n".join(
        [
            f'This sends a cancellation request for booking {booking_id}, with the reason: "{reason}".',
            "It is a request: the venue or KanoParty staff confirm it, "
            "and nothing is refunded by it.",
            "To send it, call request_booking_cancellation again with confirm=True.",
        ]
    )


def render_cancellation_request(booking_id: str, data: Dict[str, Any]) -> str:
    """
    What the tool says after the request was recorded.

    The wording is fixed here on purpose. The booking stays in place until
    the venue or staff act, and this call returns no money, so the text must
    never read as if either had happened.
    """
    booking = data.get("booking") or {}
    return "\n".join(
        [
            f"The cancellation request for booking {booking_id} was sent.",
            f"Status: {_status(booking.get('status'))}",
            "This is a request. The venue or KanoParty staff confirm it, "
            "and the booking stays in place until they do.",
            "Nothing is refunded by this request.",
        ]
    )


def _roles(roles: Optional[Dict[str, Any]]) -> str:
    roles = roles or {}
    names = []
    if roles.get("is_admin"):
        names.append("admin")
    if roles.get("is_manager"):
        venues = len(roles.get("manager_venues") or [])
        if venues:
            names.append(f"manager of {venues} venue{'s' if venues != 1 else ''}")
        else:
            names.append("manager")
    if roles.get("is_partner"):
        names.append("partner")
    return ", ".join(names) or "customer"


def render_profile(account: Dict[str, Any], roles: Optional[Dict[str, Any]]) -> str:
    user = account.get("user") or {}
    name = f"{user.get('first_name') or ''} {user.get('last_name') or ''}".strip()
    lines = [
        "**Your profile**",
        f"Name: {name or 'not set'}",
        f"Email: {user.get('email') or 'not set'}",
        f"Phone: {user.get('phone') or 'not set'}",
    ]
    completion = account.get("profile_completion")
    if isinstance(completion, (int, float)):
        lines.append(f"Profile completion: {round(completion * 100)}%")
    lines.append(f"Roles: {_roles(roles)}")
    return "\n".join(lines)
