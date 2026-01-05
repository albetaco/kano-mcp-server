"""Customer availability checking tools."""

import asyncio
import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def check_venue_availability(
    ctx: Context,
    venue_slug: str,
    date: str,
    guest_count: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Check venue availability for a specific date.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: The venue's unique slug identifier
        date: Date to check (ISO format YYYY-MM-DD or natural language like "next Saturday")
        guest_count: Expected number of guests (optional)

    Returns:
        Availability information for the specified date

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If venue is not found
    """
    try:
        parsed_date = parse_date_param(date)
        params = {"date": parsed_date or date}
        if guest_count:
            params["guest_count"] = guest_count

        response = await api_client.get(f"/venues/{venue_slug}/availability/", params=params)
        availability = response.data

        return format_venue_availability(venue_slug, parsed_date or date, availability)
    except NotFoundError:
        return f"Venue '{venue_slug}' not found."
    except APIError as e:
        return handle_api_error(e, "availability check", logger, f"Venue '{venue_slug}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in check_venue_availability: {e}")
        return f"An error occurred while checking availability: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_available_time_slots(
    ctx: Context,
    venue_slug: str,
    date: str,
    space_id: Optional[str] = None,
    duration_hours: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get available time slots for a venue on a specific date.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: The venue's unique slug identifier
        date: Date to check (ISO format YYYY-MM-DD or natural language)
        space_id: Specific space to check (optional)
        duration_hours: Required booking duration in hours (optional)

    Returns:
        List of available time slots

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If venue is not found
    """
    try:
        parsed_date = parse_date_param(date)
        params = {"date": parsed_date or date}
        if space_id:
            params["space_id"] = space_id
        if duration_hours:
            params["duration"] = duration_hours

        response = await api_client.get(f"/venues/{venue_slug}/time-slots/", params=params)
        time_slots = response.data.get("time_slots", response.data.get("slots", []))

        return format_time_slots(venue_slug, parsed_date or date, time_slots, space_id)
    except NotFoundError:
        return f"Venue '{venue_slug}' not found."
    except APIError as e:
        return handle_api_error(e, "time slots", logger, f"Venue '{venue_slug}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in get_available_time_slots: {e}")
        return f"An error occurred while fetching time slots: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def check_space_availability(
    ctx: Context,
    venue_slug: str,
    space_id: str,
    date: str,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Check availability for a specific space within a venue.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: The venue's unique slug identifier
        space_id: The space ID to check
        date: Date to check (ISO format YYYY-MM-DD or natural language)
        start_time: Desired start time (HH:MM format, optional)
        end_time: Desired end time (HH:MM format, optional)

    Returns:
        Space availability information

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If venue or space is not found
    """
    try:
        parsed_date = parse_date_param(date)
        params = {"date": parsed_date or date}
        if start_time:
            params["start_time"] = start_time
        if end_time:
            params["end_time"] = end_time

        response = await api_client.get(
            f"/venues/{venue_slug}/spaces/{space_id}/availability/", params=params
        )
        availability = response.data

        return format_space_availability(venue_slug, space_id, parsed_date or date, availability)
    except NotFoundError:
        return f"Venue '{venue_slug}' or space '{space_id}' not found."
    except APIError as e:
        return handle_api_error(
            e,
            "space availability",
            logger,
            f"Venue '{venue_slug}' or space '{space_id}' not found.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in check_space_availability: {e}")
        return f"An error occurred while checking space availability: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def check_multiple_venues_availability(
    ctx: Context,
    venue_slugs: str,
    date: str,
    guest_count: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Check availability for multiple venues at once.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slugs: Comma-separated list of venue slugs
        date: Date to check (ISO format YYYY-MM-DD or natural language)
        guest_count: Expected number of guests (optional)

    Returns:
        Availability information for all specified venues

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        slugs = [s.strip() for s in venue_slugs.split(",")]
        if len(slugs) > 10:
            return "Please limit your request to 10 venues at a time."

        parsed_date = parse_date_param(date)

        async def fetch_venue_availability(slug: str) -> Dict[str, Any]:
            """Fetch availability for a single venue."""
            try:
                params = {"date": parsed_date or date}
                if guest_count:
                    params["guest_count"] = guest_count
                response = await api_client.get(f"/venues/{slug}/availability/", params=params)
                return {"venue_slug": slug, "available": True, "data": response.data}
            except NotFoundError:
                return {"venue_slug": slug, "available": False, "error": "Not found"}
            except APIError as e:
                return {"venue_slug": slug, "available": False, "error": str(e)}

        # Fetch all venues concurrently for better performance
        results = await asyncio.gather(*[fetch_venue_availability(slug) for slug in slugs])

        return format_multiple_availability(list(results), parsed_date or date)
    except Exception as e:
        logger.error(f"Unexpected error in check_multiple_venues_availability: {e}")
        return f"An error occurred while checking availability: {str(e)}"


# Helper formatters


def format_venue_availability(venue_slug: str, date: str, availability: Dict[str, Any]) -> str:
    """Format venue availability for display."""
    lines = [f"**Availability for {venue_slug}**"]
    lines.append(f"📅 Date: {date}")

    # Overall availability status
    is_available = availability.get("available", availability.get("is_available", False))
    if is_available:
        lines.append("✅ **Status: Available**")
    else:
        lines.append("❌ **Status: Not Available**")
        if "reason" in availability:
            lines.append(f"   Reason: {availability['reason']}")

    # Available slots
    if "slots" in availability or "time_slots" in availability:
        slots = availability.get("slots", availability.get("time_slots", []))
        if slots:
            lines.append("\n**Available Time Slots:**")
            for slot in slots[:10]:
                start = slot.get("start_time", slot.get("start", ""))
                end = slot.get("end_time", slot.get("end", ""))
                lines.append(f"  • {start} - {end}")

    # Available spaces
    if "spaces" in availability:
        spaces = availability["spaces"]
        if spaces:
            lines.append("\n**Available Spaces:**")
            for space in spaces:
                name = space.get("name", "N/A")
                capacity = space.get("capacity", "N/A")
                price = space.get("price", "N/A")
                lines.append(f"  • {name} (capacity: {capacity}, €{price})")

    # Pricing info
    if "pricing" in availability:
        pricing = availability["pricing"]
        lines.append("\n**Pricing:**")
        if "base_price" in pricing:
            lines.append(f"  💵 Base Price: €{pricing['base_price']}")
        if "total_estimate" in pricing:
            lines.append(f"  💰 Estimated Total: €{pricing['total_estimate']}")

    # Special notes
    if "notes" in availability:
        lines.append(f"\n📝 Note: {availability['notes']}")

    return "\n".join(lines)


def format_time_slots(
    venue_slug: str, date: str, time_slots: List[Dict[str, Any]], space_id: Optional[str]
) -> str:
    """Format available time slots for display."""
    lines = [f"**Available Time Slots**"]
    lines.append(f"📍 Venue: {venue_slug}")
    lines.append(f"📅 Date: {date}")
    if space_id:
        lines.append(f"🏠 Space: {space_id}")

    if not time_slots:
        lines.append("\n❌ No available time slots for this date.")
        lines.append("💡 Try checking a different date or space.")
        return "\n".join(lines)

    lines.append(f"\n✅ Found {len(time_slots)} available slot(s):\n")

    for i, slot in enumerate(time_slots, 1):
        start = slot.get("start_time", slot.get("start", "N/A"))
        end = slot.get("end_time", slot.get("end", "N/A"))
        duration = slot.get("duration", "")

        lines.append(f"{i}. **{start} - {end}**")

        if duration:
            lines.append(f"   ⏱️ Duration: {duration}")

        if "price" in slot:
            lines.append(f"   💵 Price: €{slot['price']}")

        if "capacity" in slot:
            lines.append(f"   👥 Available capacity: {slot['capacity']}")

        if "space_name" in slot:
            lines.append(f"   🏠 Space: {slot['space_name']}")

    return "\n".join(lines)


def format_space_availability(
    venue_slug: str, space_id: str, date: str, availability: Dict[str, Any]
) -> str:
    """Format space availability for display."""
    lines = [f"**Space Availability**"]
    lines.append(f"📍 Venue: {venue_slug}")
    lines.append(f"🏠 Space: {space_id}")
    lines.append(f"📅 Date: {date}")

    # Space details
    if "space" in availability:
        space = availability["space"]
        if "name" in space:
            lines.append(f"\n**{space['name']}**")
        if "capacity" in space:
            lines.append(f"  👥 Capacity: {space['capacity']}")
        if "description" in space:
            description = str(space["description"])
            if len(description) > 100:
                description = f"{description[:100]}..."
            lines.append(f"  📝 {description}")

    # Availability status
    is_available = availability.get("available", availability.get("is_available", False))
    if is_available:
        lines.append("\n✅ **Available**")
    else:
        lines.append("\n❌ **Not Available**")
        if "reason" in availability:
            lines.append(f"   Reason: {availability['reason']}")

    # Available slots
    if "slots" in availability:
        slots = availability["slots"]
        if slots:
            lines.append("\n**Available Slots:**")
            for slot in slots[:10]:
                start = slot.get("start_time", slot.get("start", ""))
                end = slot.get("end_time", slot.get("end", ""))
                price = slot.get("price", "")
                price_str = f" - €{price}" if price else ""
                lines.append(f"  • {start} - {end}{price_str}")

    # Pricing
    if "pricing" in availability:
        pricing = availability["pricing"]
        lines.append("\n**Pricing:**")
        if "hourly_rate" in pricing:
            lines.append(f"  💵 Hourly: €{pricing['hourly_rate']}")
        if "base_price" in pricing:
            lines.append(f"  💰 Base: €{pricing['base_price']}")

    return "\n".join(lines)


def format_multiple_availability(results: List[Dict[str, Any]], date: str) -> str:
    """Format multiple venue availability for display."""
    lines = [f"**Availability Check for {date}**"]
    lines.append(f"\nChecked {len(results)} venue(s):\n")

    available_venues = []
    unavailable_venues = []

    for result in results:
        if result.get("available") and not result.get("error"):
            available_venues.append(result)
        else:
            unavailable_venues.append(result)

    # Show available venues first
    if available_venues:
        lines.append("✅ **Available:**")
        for result in available_venues:
            venue = result["venue_slug"]
            data = result.get("data", {})
            slots_count = len(data.get("slots", data.get("time_slots", [])))
            lines.append(f"  • {venue}")
            if slots_count > 0:
                lines.append(f"    ({slots_count} time slots available)")

    # Then show unavailable venues
    if unavailable_venues:
        lines.append("\n❌ **Not Available:**")
        for result in unavailable_venues:
            venue = result["venue_slug"]
            error = result.get("error", "")
            lines.append(f"  • {venue}")
            if error and error != "Not found":
                lines.append(f"    ({error})")

    # Summary
    lines.append(
        f"\n**Summary:** {len(available_venues)} available, {len(unavailable_venues)} unavailable"
    )

    return "\n".join(lines)
