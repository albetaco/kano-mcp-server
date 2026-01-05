"""Manager booking management tools."""

import logging
from typing import Any, Dict, Optional

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_booking, format_booking_list
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def list_bookings(
    context: Dict[str, Any],
    venue_slug: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status: Optional[str] = None,
    customer_email: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List bookings for your venues.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Filter by specific venue (optional)
        start_date: Filter bookings from this date (ISO format or natural language)
        end_date: Filter bookings until this date (ISO format or natural language)
        status: Filter by booking status (pending, confirmed, cancelled, completed)
        customer_email: Filter by customer email
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of bookings matching the criteria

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
        if status:
            params["status"] = status
        if customer_email:
            params["customer_email"] = customer_email
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/manager/bookings/", params=params)
        bookings = response.data.get("results", response.data.get("bookings", []))

        if not bookings:
            return "No bookings found matching the criteria."

        return format_booking_list(bookings)
    except APIError as e:
        return handle_api_error(e, "booking listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_bookings: {e}")
        return f"An error occurred while listing bookings: {str(e)}"


@require_role([UserRoles.MANAGER])
async def get_booking_details(
    context: Dict[str, Any],
    booking_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a booking.

    Args:
        context: MCP context (contains authentication token)
        booking_id: Booking ID

    Returns:
        Detailed booking information including customer, venue, payment status

    Raises:
        PermissionError: If user doesn't have access to the booking
        NotFoundError: If booking is not found
    """
    try:
        response = await api_client.get(f"/manager/bookings/{booking_id}/")
        booking_data = response.data

        return format_booking_detailed(booking_data)
    except NotFoundError:
        return f"Booking '{booking_id}' not found."
    except APIError as e:
        return handle_api_error(e, "booking details", logger, f"Booking '{booking_id}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_details: {e}")
        return f"An error occurred while fetching booking details: {str(e)}"


@require_role([UserRoles.MANAGER])
async def update_booking_status(
    context: Dict[str, Any],
    booking_id: str,
    status: str,
    reason: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Update the status of a booking (approve, reject, cancel).

    Args:
        context: MCP context (contains authentication token)
        booking_id: Booking ID
        status: New status (confirmed, cancelled, rejected)
        reason: Reason for status change (optional, recommended for rejections)

    Returns:
        Updated booking information

    Raises:
        PermissionError: If user doesn't have access to the booking
        ValueError: If status is invalid
    """
    valid_statuses = ["confirmed", "cancelled", "rejected", "completed"]
    if status.lower() not in valid_statuses:
        return f"Invalid status '{status}'. Valid statuses: {', '.join(valid_statuses)}"

    try:
        update_data = {"status": status.lower()}
        if reason:
            update_data["status_reason"] = reason

        response = await api_client.patch(f"/manager/bookings/{booking_id}/", data=update_data)
        booking_data = response.data

        status_msg = f"Booking status updated to '{status}'."
        if reason:
            status_msg += f" Reason: {reason}"

        return f"{status_msg}\n\n{format_booking_detailed(booking_data)}"
    except NotFoundError:
        return f"Booking '{booking_id}' not found."
    except APIError as e:
        return handle_api_error(e, "booking update", logger)
    except Exception as e:
        logger.error(f"Unexpected error in update_booking_status: {e}")
        return f"An error occurred while updating booking: {str(e)}"


@require_role([UserRoles.MANAGER])
async def create_quick_booking(
    context: Dict[str, Any],
    venue_slug: str,
    space_id: str,
    customer_name: str,
    customer_phone: str,
    start_time: str,
    end_time: str,
    customer_email: Optional[str] = None,
    notes: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Create a quick booking for walk-in customers.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Venue slug identifier
        space_id: Space ID to book
        customer_name: Customer's name
        customer_phone: Customer's phone number
        start_time: Booking start time (ISO format)
        end_time: Booking end time (ISO format)
        customer_email: Customer's email (optional)
        notes: Additional notes (optional)

    Returns:
        Created booking information

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        booking_data = {
            "venue_slug": venue_slug,
            "space_id": space_id,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "start_time": parse_date_param(start_time) or start_time,
            "end_time": parse_date_param(end_time) or end_time,
        }

        if customer_email:
            booking_data["customer_email"] = customer_email
        if notes:
            booking_data["notes"] = notes

        response = await api_client.post("/manager/bookings/quick/", data=booking_data)
        created_booking = response.data

        return f"Booking created successfully.\n\n{format_booking_detailed(created_booking)}"
    except APIError as e:
        return handle_api_error(e, "quick booking creation", logger)
    except Exception as e:
        logger.error(f"Unexpected error in create_quick_booking: {e}")
        return f"An error occurred while creating booking: {str(e)}"


@require_role([UserRoles.MANAGER])
async def search_bookings(
    context: Dict[str, Any],
    query: str,
    venue_slug: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Search bookings by customer name, email, or phone.

    Args:
        context: MCP context (contains authentication token)
        query: Search query (customer name, email, or phone)
        venue_slug: Filter by specific venue (optional)

    Returns:
        List of matching bookings

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {"search": query}
        if venue_slug:
            params["venue_slug"] = venue_slug

        response = await api_client.get("/manager/bookings/", params=params)
        bookings = response.data.get("results", response.data.get("bookings", []))

        if not bookings:
            return f"No bookings found matching '{query}'."

        return f"Found {len(bookings)} booking(s) matching '{query}':\n\n{format_booking_list(bookings)}"
    except APIError as e:
        return handle_api_error(e, "booking search", logger)
    except Exception as e:
        logger.error(f"Unexpected error in search_bookings: {e}")
        return f"An error occurred while searching bookings: {str(e)}"


# Helper formatters


def format_booking_detailed(booking_data: Dict[str, Any]) -> str:
    """Format detailed booking data for display."""
    lines = []
    lines.append(f"**Booking ID:** {booking_data.get('id', 'N/A')}")

    # Customer info
    if "customer" in booking_data:
        customer = booking_data["customer"]
        if isinstance(customer, dict):
            customer_name = customer.get("name", customer.get("full_name", "N/A"))
            lines.append(f"**Customer:** {customer_name}")
            if "email" in customer:
                lines.append(f"**Email:** {customer['email']}")
            if "phone" in customer:
                lines.append(f"**Phone:** {customer['phone']}")
        else:
            lines.append(f"**Customer:** {customer}")

    # Venue info
    if "venue" in booking_data:
        venue = booking_data["venue"]
        if isinstance(venue, dict):
            lines.append(f"**Venue:** {venue.get('name', 'N/A')}")
        else:
            lines.append(f"**Venue:** {venue}")

    # Space info
    if "space" in booking_data:
        space = booking_data["space"]
        if isinstance(space, dict):
            lines.append(f"**Space:** {space.get('name', 'N/A')}")
        else:
            lines.append(f"**Space:** {space}")

    # Time info
    if "start_time" in booking_data:
        lines.append(f"**Start Time:** {booking_data['start_time']}")
    if "end_time" in booking_data:
        lines.append(f"**End Time:** {booking_data['end_time']}")
    if "date" in booking_data:
        lines.append(f"**Date:** {booking_data['date']}")

    # Status
    if "status" in booking_data:
        lines.append(f"**Status:** {booking_data['status']}")

    # Payment info
    if "total_price" in booking_data:
        lines.append(f"**Total Price:** €{booking_data['total_price']}")
    if "payment_status" in booking_data:
        lines.append(f"**Payment Status:** {booking_data['payment_status']}")

    # Notes
    if "notes" in booking_data and booking_data["notes"]:
        lines.append(f"**Notes:** {booking_data['notes']}")

    return "\n".join(lines)
