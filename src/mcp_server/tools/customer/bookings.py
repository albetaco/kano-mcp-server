"""Customer booking management tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.audit import audit_log
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def list_my_bookings(
    ctx: Context,
    status: Optional[str] = None,
    upcoming_only: bool = False,
    past_only: bool = False,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List the current user's bookings, with optional filters.

    Use when the user asks "What are my bookings?", "Show my upcoming
    bookings", or "My past reservations." Filter by status or time.
    Requires authentication.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        status: Filter by status (confirmed, pending, cancelled, completed)
        upcoming_only: Only show upcoming bookings (default: False)
        past_only: Only show past bookings (default: False)
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of your bookings

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params = {}
        if status:
            params["status"] = status
        if upcoming_only:
            params["upcoming"] = "true"
        if past_only:
            params["past"] = "true"
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/bookings/my/", params=params)
        bookings = response.data.get("results", response.data.get("bookings", []))

        if not bookings:
            if upcoming_only:
                return "You don't have any upcoming bookings."
            elif past_only:
                return "You don't have any past bookings."
            else:
                return "You don't have any bookings yet."

        return format_booking_list(bookings, upcoming_only, past_only)
    except APIError as e:
        return handle_api_error(e, "booking listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_my_bookings: {e}")
        return f"An error occurred while listing bookings: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_booking_details(
    ctx: Context,
    booking_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a specific booking by ID.

    Use when the user asks about one booking (e.g. "Details for my booking
    ABC123", "When is my party at Sunset Hall?"). Only returns the user's own
    bookings. Requires authentication.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: The booking ID (from list_my_bookings or confirmation)

    Returns:
        Detailed booking information

    Raises:
        PermissionError: If user is not authenticated or doesn't own this booking
        NotFoundError: If booking is not found
    """
    try:
        response = await api_client.get(f"/bookings/{booking_id}/")
        booking = response.data

        return format_booking_details(booking)
    except NotFoundError:
        return f"Booking '{booking_id}' not found or you don't have access to it."
    except APIError as e:
        return handle_api_error(
            e,
            "booking details",
            logger,
            f"Booking '{booking_id}' not found or you don't have access to it.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_details: {e}")
        return f"An error occurred while fetching booking details: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def cancel_booking(
    ctx: Context,
    booking_id: str,
    reason: Optional[str] = None,
    confirm: bool = False,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Cancel one of the user's bookings.

    Use when the user wants to cancel a reservation. Must call with confirm=True
    to actually cancel; first call may return a confirmation prompt. Only the
    user's own bookings can be cancelled. Requires authentication.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: The booking ID to cancel
        reason: Reason for cancellation (optional)
        confirm: Must be True to confirm cancellation

    Returns:
        Cancellation confirmation or refund information

    Raises:
        PermissionError: If user is not authenticated or doesn't own this booking
        NotFoundError: If booking is not found
    """
    if not confirm:
        return (
            "⚠️ **Cancellation requires confirmation.**\n\n"
            f"To cancel booking '{booking_id}', call cancel_booking again with confirm=True.\n"
            "Note: Cancellation policies may apply. Check booking details for refund information."
        )

    try:
        data = {"action": "cancel"}
        if reason:
            data["reason"] = reason

        response = await api_client.post(f"/bookings/{booking_id}/cancel/", data=data)
        result = response.data

        audit_log(
            action="booking.cancel",
            resource_type="booking",
            resource_id=booking_id,
            outcome="success",
            reason=reason,
            user_profile=user_profile,
        )

        return format_cancellation_result(booking_id, result)
    except NotFoundError:
        return f"Booking '{booking_id}' not found or you don't have access to it."
    except APIError as e:
        # Check if it's a policy violation
        error_str = str(e).lower()
        if "cannot cancel" in error_str or "policy" in error_str:
            return (
                f"❌ Cannot cancel booking '{booking_id}'.\n"
                f"This booking may be too close to the event date or has already started.\n"
                f"Please contact support for assistance."
            )
        return handle_api_error(
            e,
            "booking cancellation",
            logger,
            f"Booking '{booking_id}' not found or you don't have access to it.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in cancel_booking: {e}")
        return f"An error occurred while cancelling booking: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_booking_history(
    ctx: Context,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    venue_slug: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get your past bookings (history) with optional date and venue filters.

    Use when the user asks "Where have I booked before?" or "My past
    reservations at venue X." Requires authentication. Dates: ISO or
    natural language. venue_slug from search or get_venue_details.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: Filter from this date (ISO or natural language)
        end_date: Filter until this date (ISO or natural language)
        venue_slug: Filter by specific venue (optional)
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        Booking history with statistics

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params = {"past": "true"}
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if venue_slug:
            params["venue_slug"] = venue_slug
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/bookings/my/", params=params)
        bookings = response.data.get("results", response.data.get("bookings", []))

        return format_booking_history(bookings, start_date, end_date)
    except APIError as e:
        return handle_api_error(e, "booking history", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_history: {e}")
        return f"An error occurred while fetching booking history: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_booking_reminders(
    ctx: Context,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get reminders for the user's upcoming bookings (what's next).

    Use when the user asks "What do I have coming up?" or "When is my
    next booking?" Requires authentication. No parameters; returns
    upcoming reservations in chronological order.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        List of upcoming booking reminders

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        # Get upcoming bookings
        response = await api_client.get("/bookings/my/", params={"upcoming": "true"})
        bookings = response.data.get("results", response.data.get("bookings", []))

        if not bookings:
            return "🎉 No upcoming bookings. Ready to book your next event?"

        return format_booking_reminders(bookings)
    except APIError as e:
        return handle_api_error(e, "booking reminders", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_reminders: {e}")
        return f"An error occurred while fetching reminders: {str(e)}"


# Helper functions


def safe_float(value: Any, default: float = 0.0) -> float:
    """
    Safely convert a value to float.

    Handles None, empty strings, and invalid formats gracefully.

    Args:
        value: Value to convert
        default: Default value if conversion fails

    Returns:
        Float value or default
    """
    if value is None:
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


# Helper formatters


def format_booking_list(
    bookings: List[Dict[str, Any]], upcoming_only: bool, past_only: bool
) -> str:
    """Format booking list for display."""
    if upcoming_only:
        title = "**Your Upcoming Bookings**"
    elif past_only:
        title = "**Your Past Bookings**"
    else:
        title = "**Your Bookings**"

    lines = [title]
    lines.append(f"\nTotal: {len(bookings)} booking(s)\n")

    for i, booking in enumerate(bookings, 1):
        status_emoji = get_status_emoji(booking.get("status", "pending"))
        lines.append(f"{i}. {status_emoji} **Booking #{booking.get('id', 'N/A')}**")

        # Venue info
        venue = booking.get("venue", {})
        if isinstance(venue, dict):
            lines.append(f"   📍 Venue: {venue.get('name', 'N/A')}")
        elif venue:
            lines.append(f"   📍 Venue: {venue}")

        # Date and time
        if "date" in booking:
            lines.append(f"   📅 Date: {booking['date']}")
        if "start_time" in booking:
            time_str = booking["start_time"]
            if "end_time" in booking:
                time_str += f" - {booking['end_time']}"
            lines.append(f"   🕐 Time: {time_str}")

        # Status
        lines.append(f"   📋 Status: {booking.get('status', 'N/A').title()}")

        # Price
        if "total_price" in booking:
            lines.append(f"   💰 Total: €{booking['total_price']}")

        lines.append("")  # Empty line between bookings

    return "\n".join(lines)


def format_booking_details(booking: Dict[str, Any]) -> str:
    """Format detailed booking information for display."""
    lines = []

    # Header with status
    status_emoji = get_status_emoji(booking.get("status", "pending"))
    lines.append(f"{status_emoji} **Booking #{booking.get('id', 'N/A')}**")
    lines.append(f"**Status:** {booking.get('status', 'N/A').title()}")

    # Venue information
    venue = booking.get("venue", {})
    lines.append("\n**Venue:**")
    if isinstance(venue, dict):
        lines.append(f"  📍 {venue.get('name', 'N/A')}")
        if "address" in venue:
            lines.append(f"  📌 {venue['address']}")
        if "phone" in venue:
            lines.append(f"  📞 {venue['phone']}")
    elif venue:
        lines.append(f"  📍 {venue}")

    # Date and time
    lines.append("\n**Date & Time:**")
    if "date" in booking:
        lines.append(f"  📅 Date: {booking['date']}")
    if "start_time" in booking:
        lines.append(f"  🕐 Start: {booking['start_time']}")
    if "end_time" in booking:
        lines.append(f"  🕕 End: {booking['end_time']}")
    if "duration" in booking:
        lines.append(f"  ⏱️ Duration: {booking['duration']}")

    # Space info
    if "space" in booking:
        space = booking["space"]
        lines.append("\n**Space:**")
        if isinstance(space, dict):
            lines.append(f"  🏠 {space.get('name', 'N/A')}")
            if "capacity" in space:
                lines.append(f"  👥 Capacity: {space['capacity']}")
        elif space:
            lines.append(f"  🏠 {space}")

    # Guest count
    if "guest_count" in booking:
        lines.append(f"\n**Guests:** {booking['guest_count']}")

    # Services
    if "services" in booking and booking["services"]:
        lines.append("\n**Services:**")
        for service in booking["services"]:
            if isinstance(service, dict):
                name = service.get("name", "N/A")
                price = service.get("price", "")
                price_str = f" - €{price}" if price else ""
                lines.append(f"  • {name}{price_str}")
            else:
                lines.append(f"  • {service}")

    # Pricing breakdown
    lines.append("\n**Pricing:**")
    if "base_price" in booking:
        lines.append(f"  💵 Base Price: €{booking['base_price']}")
    if "services_total" in booking:
        lines.append(f"  🛎️ Services: €{booking['services_total']}")
    if "discount" in booking and booking["discount"]:
        lines.append(f"  🏷️ Discount: -€{booking['discount']}")
    if "total_price" in booking:
        lines.append(f"  💰 **Total: €{booking['total_price']}**")

    # Payment status
    if "payment_status" in booking:
        payment_emoji = "✅" if booking["payment_status"] == "paid" else "⏳"
        lines.append(f"\n**Payment:** {payment_emoji} {booking['payment_status'].title()}")

    # Special requests
    if "special_requests" in booking and booking["special_requests"]:
        lines.append(f"\n**Special Requests:**\n{booking['special_requests']}")

    # Cancellation policy
    if "cancellation_policy" in booking:
        lines.append(f"\n**Cancellation Policy:**\n{booking['cancellation_policy']}")

    # Timestamps
    if "created_at" in booking:
        lines.append(f"\n📆 Booked on: {booking['created_at'][:10]}")

    return "\n".join(lines)


def format_cancellation_result(booking_id: str, result: Dict[str, Any]) -> str:
    """Format cancellation result for display."""
    lines = [f"✅ **Booking #{booking_id} Cancelled**"]

    if "refund" in result:
        refund = result["refund"]
        lines.append("\n**Refund Information:**")
        if isinstance(refund, dict):
            if "amount" in refund:
                lines.append(f"  💰 Refund Amount: €{refund['amount']}")
            if "method" in refund:
                lines.append(f"  💳 Refund Method: {refund['method']}")
            if "estimated_days" in refund:
                lines.append(f"  📅 Expected in: {refund['estimated_days']} business days")
        else:
            lines.append(f"  💰 Refund: €{refund}")

    if "cancellation_fee" in result:
        lines.append(f"\n💸 Cancellation Fee: €{result['cancellation_fee']}")

    if "message" in result:
        lines.append(f"\n📝 {result['message']}")

    lines.append("\nYou will receive a confirmation email shortly.")

    return "\n".join(lines)


def format_booking_history(
    bookings: List[Dict[str, Any]], start_date: Optional[str], end_date: Optional[str]
) -> str:
    """Format booking history for display."""
    lines = ["**Your Booking History**"]

    if start_date or end_date:
        period = f"{start_date or 'Beginning'} to {end_date or 'Now'}"
        lines.append(f"*Period: {period}*")

    if not bookings:
        lines.append("\nNo bookings found for this period.")
        return "\n".join(lines)

    # Calculate statistics
    total_bookings = len(bookings)
    completed = sum(1 for b in bookings if b.get("status") == "completed")
    cancelled = sum(1 for b in bookings if b.get("status") == "cancelled")
    total_spent = sum(
        safe_float(b.get("total_price")) for b in bookings if b.get("status") != "cancelled"
    )

    lines.append(f"\n**Summary:**")
    lines.append(f"  📊 Total Bookings: {total_bookings}")
    lines.append(f"  ✅ Completed: {completed}")
    lines.append(f"  ❌ Cancelled: {cancelled}")
    lines.append(f"  💰 Total Spent: €{total_spent:.2f}")

    # Group by venue
    venues_count: Dict[str, int] = {}
    for booking in bookings:
        venue = booking.get("venue", {})
        venue_name = venue.get("name", "Unknown") if isinstance(venue, dict) else str(venue)
        venues_count[venue_name] = venues_count.get(venue_name, 0) + 1

    if venues_count:
        lines.append("\n**Venues Visited:**")
        for venue_name, count in sorted(venues_count.items(), key=lambda x: x[1], reverse=True)[:5]:
            lines.append(f"  • {venue_name}: {count} booking(s)")

    # Recent bookings
    lines.append("\n**Recent Bookings:**")
    for booking in bookings[:5]:
        venue = booking.get("venue", {})
        venue_name = venue.get("name", "N/A") if isinstance(venue, dict) else str(venue)
        date = booking.get("date", "N/A")
        status_emoji = get_status_emoji(booking.get("status", ""))
        lines.append(f"  {status_emoji} {date} - {venue_name}")

    return "\n".join(lines)


def format_booking_reminders(bookings: List[Dict[str, Any]]) -> str:
    """Format booking reminders for display."""
    lines = ["**📅 Upcoming Booking Reminders**"]

    for booking in bookings[:5]:
        venue = booking.get("venue", {})
        venue_name = venue.get("name", "N/A") if isinstance(venue, dict) else str(venue)
        date = booking.get("date", "N/A")
        start_time = booking.get("start_time", "")

        lines.append(f"\n🔔 **{venue_name}**")
        lines.append(f"   📅 {date}")
        if start_time:
            lines.append(f"   🕐 {start_time}")

        # Days until event
        if "days_until" in booking:
            days = booking["days_until"]
            if days == 0:
                lines.append("   ⚡ **TODAY!**")
            elif days == 1:
                lines.append("   ⚡ **TOMORROW!**")
            else:
                lines.append(f"   📆 In {days} days")

        # Reminder tips
        if booking.get("status") == "pending":
            lines.append("   ⚠️ Payment pending - complete your booking")

        lines.append(f"   🔗 Details: get_booking_details('{booking.get('id', '')}')")

    if len(bookings) > 5:
        lines.append(f"\n... and {len(bookings) - 5} more upcoming booking(s)")

    return "\n".join(lines)


def get_status_emoji(status: str) -> str:
    """Get emoji for booking status."""
    status_emojis = {
        "pending": "⏳",
        "confirmed": "✅",
        "completed": "🎉",
        "cancelled": "❌",
        "refunded": "💸",
        "no_show": "👻",
    }
    return status_emojis.get(status.lower(), "📋")
