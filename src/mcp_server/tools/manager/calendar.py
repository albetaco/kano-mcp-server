"""Manager calendar and availability tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role, require_venue_access
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def get_calendar_events(
    ctx: Context,
    venue_slug: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    event_type: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get calendar events (bookings, closures, discounts) for your venues.

    Use when the manager wants a calendar view or to see what's scheduled.
    Requires manager role. Optionally filter by venue_slug (from list_my_venues)
    and event_type (booking, closure, discount). Dates: ISO or natural language.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Filter by specific venue (optional; from list_my_venues)
        start_date: Start date for calendar view (ISO or natural language e.g. "this week")
        end_date: End date for calendar view (ISO or natural language)
        event_type: Filter by event type (booking, closure, discount)

    Returns:
        Calendar events within the specified range

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {}
        if venue_slug:
            params["venue_slug"] = venue_slug
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if event_type:
            params["type"] = event_type

        response = await api_client.get("/manager/calendar/events/", params=params)
        events = response.data.get("results", response.data.get("events", []))

        if not events:
            return "No calendar events found for the specified period."

        return format_calendar_events(events)
    except APIError as e:
        return handle_api_error(e, "calendar events", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_calendar_events: {e}")
        return f"An error occurred while fetching calendar events: {str(e)}"


@require_venue_access("venue_slug")
async def check_availability(
    ctx: Context,
    venue_slug: str,
    date: str,
    space_id: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Check availability for a venue you manage (or a specific space) on a date.

    Use when the manager needs to see free/busy slots before creating a
    quick booking or answering a customer. Requires manager role and venue
    access. venue_slug from list_my_venues; space_id from list_venue_spaces
    if checking one space. date: ISO or natural language (e.g. "next Saturday").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug (from list_my_venues)
        date: Date to check (ISO YYYY-MM-DD or natural language)
        space_id: Specific space to check (optional; UUID from list_venue_spaces)

    Returns:
        Availability information with time slots

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        # Parse the date first - use parsed date for both API call and comparison
        parsed_date = parse_date_param(date) or date
        params = {"date": parsed_date}
        if space_id:
            params["space_id"] = space_id

        # Get calendar events for the day
        response = await api_client.get(
            "/manager/calendar/events/",
            params={"venue_slug": venue_slug, **params},
        )
        events = response.data.get("results", response.data.get("events", []))

        # Get closures
        closures_response = await api_client.get(
            "/manager/closures/", params={"venue_slug": venue_slug}
        )
        closures = closures_response.data.get("results", [])

        # Pass the parsed date to ensure proper date comparison
        return format_availability(venue_slug, parsed_date, events, closures)
    except APIError as e:
        return handle_api_error(e, "availability check", logger)
    except Exception as e:
        logger.error(f"Unexpected error in check_availability: {e}")
        return f"An error occurred while checking availability: {str(e)}"


@require_venue_access("venue_slug")
async def add_closure(
    ctx: Context,
    venue_slug: str,
    start_date: str,
    end_date: str,
    reason: Optional[str] = None,
    space_id: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Add a closure period for a venue you manage (or a specific space).

    Use when the venue will be unavailable (maintenance, private event).
    Requires manager role and venue access. Omit space_id to close the
    entire venue. Dates: ISO or natural language (e.g. "Dec 25 2025").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug (from list_my_venues)
        start_date: Closure start date (ISO or natural language)
        end_date: Closure end date (ISO or natural language)
        reason: Reason for closure (optional; e.g. "Maintenance")
        space_id: Specific space to close (optional; omit to close entire venue)

    Returns:
        Confirmation of closure creation

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        closure_data = {
            "venue_slug": venue_slug,
            "start_date": parse_date_param(start_date) or start_date,
            "end_date": parse_date_param(end_date) or end_date,
        }

        if reason:
            closure_data["reason"] = reason
        if space_id:
            closure_data["space_id"] = space_id

        response = await api_client.post("/manager/closures/", data=closure_data)
        closure = response.data

        return format_closure_created(closure)
    except APIError as e:
        return handle_api_error(e, "closure creation", logger)
    except Exception as e:
        logger.error(f"Unexpected error in add_closure: {e}")
        return f"An error occurred while adding closure: {str(e)}"


@require_role([UserRoles.MANAGER])
async def list_discounts(
    ctx: Context,
    venue_slug: Optional[str] = None,
    active_only: bool = True,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List discounts configured for your venues.

    Use when the manager wants to see current or all discounts (promotions,
    seasonal offers). Requires manager role. Filter by venue_slug from
    list_my_venues; active_only=True (default) shows only currently valid.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Filter by specific venue (optional; from list_my_venues)
        active_only: Only show currently active discounts (default: True)

    Returns:
        List of discounts

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {}
        if venue_slug:
            params["venue_slug"] = venue_slug
        if active_only:
            params["active"] = "true"

        response = await api_client.get("/manager/discounts/", params=params)
        discounts = response.data.get("results", response.data.get("discounts", []))

        if not discounts:
            return "No discounts found."

        return format_discount_list(discounts)
    except APIError as e:
        return handle_api_error(e, "discount listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_discounts: {e}")
        return f"An error occurred while listing discounts: {str(e)}"


# Helper formatters


def format_calendar_events(events: List[Dict[str, Any]]) -> str:
    """Format calendar events for display."""
    if not events:
        return "No events found."

    lines = ["**Calendar Events:**"]

    # Group events by date
    events_by_date: Dict[str, List[Dict[str, Any]]] = {}
    for event in events:
        date = event.get("date", event.get("start_date", "Unknown"))
        if date not in events_by_date:
            events_by_date[date] = []
        events_by_date[date].append(event)

    for date, date_events in sorted(events_by_date.items()):
        lines.append(f"\n**{date}:**")
        for event in date_events:
            event_type = event.get("type", "event")
            if event_type == "booking":
                lines.append(
                    f"  📅 Booking: {event.get('customer_name', 'N/A')} "
                    f"({event.get('start_time', '')} - {event.get('end_time', '')})"
                )
            elif event_type == "closure":
                lines.append(f"  🔒 Closure: {event.get('reason', 'No reason provided')}")
            elif event_type == "discount":
                lines.append(
                    f"  🏷️ Discount: {event.get('name', 'N/A')} "
                    f"({event.get('percentage', event.get('amount', 'N/A'))})"
                )
            else:
                lines.append(f"  • {event.get('title', event.get('name', 'Event'))}")

    return "\n".join(lines)


def format_availability(
    venue_slug: str,
    date: str,
    events: List[Dict[str, Any]],
    closures: List[Dict[str, Any]],
) -> str:
    """Format availability information.

    Args:
        venue_slug: Venue identifier
        date: Date to check (expected in ISO format YYYY-MM-DD or with time component)
        events: List of calendar events
        closures: List of venue closures

    Note:
        Date comparison assumes ISO format (YYYY-MM-DD) which sorts lexicographically.
        Natural language dates should be parsed before calling this function.
    """
    lines = [f"**Availability for {venue_slug} on {date}:**"]

    # Extract date portion for comparison (handles both date-only and datetime strings)
    check_date = date[:10] if len(date) >= 10 else date

    # Check for closures
    for closure in closures:
        closure_start = closure.get("start_date", "")[:10] if closure.get("start_date") else ""
        closure_end = closure.get("end_date", "")[:10] if closure.get("end_date") else ""
        if closure_start and closure_end and closure_start <= check_date <= closure_end:
            lines.append(f"\n⚠️ **Venue is closed:** {closure.get('reason', 'No reason')}")
            return "\n".join(lines)

    # Count bookings
    bookings = [e for e in events if e.get("type") == "booking"]
    if bookings:
        lines.append(f"\n**Existing Bookings:** {len(bookings)}")
        for booking in bookings:
            lines.append(
                f"  • {booking.get('start_time', 'N/A')} - "
                f"{booking.get('end_time', 'N/A')}: "
                f"{booking.get('space_name', booking.get('space', 'N/A'))}"
            )
    else:
        lines.append("\n✅ **No bookings for this date.** Venue is available.")

    return "\n".join(lines)


def format_closure_created(closure: Dict[str, Any]) -> str:
    """Format closure creation confirmation."""
    lines = ["✅ **Closure created successfully.**"]
    lines.append(
        f"\n**Period:** {closure.get('start_date', 'N/A')} to " f"{closure.get('end_date', 'N/A')}"
    )

    if "reason" in closure:
        lines.append(f"**Reason:** {closure['reason']}")

    if "space" in closure:
        space = closure["space"]
        if isinstance(space, dict):
            lines.append(f"**Space:** {space.get('name', 'N/A')}")
        else:
            lines.append(f"**Space:** {space}")
    else:
        lines.append("**Scope:** Entire venue")

    return "\n".join(lines)


def format_discount_list(discounts: List[Dict[str, Any]]) -> str:
    """Format list of discounts for display."""
    if not discounts:
        return "No discounts found."

    lines = ["**Discounts:**"]
    for i, discount in enumerate(discounts, 1):
        lines.append(f"\n{i}. **{discount.get('name', 'Unnamed Discount')}**")

        # Discount value
        if "percentage" in discount:
            lines.append(f"   Value: {discount['percentage']}% off")
        elif "amount" in discount:
            lines.append(f"   Value: €{discount['amount']} off")

        # Validity period
        if "start_date" in discount and "end_date" in discount:
            lines.append(f"   Valid: {discount['start_date']} to {discount['end_date']}")

        # Status
        if "active" in discount:
            status = "Active" if discount["active"] else "Inactive"
            lines.append(f"   Status: {status}")

    return "\n".join(lines)
