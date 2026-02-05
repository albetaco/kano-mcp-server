"""Manager booking management tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.audit import audit_log
from mcp_server.utils.error_handlers import (
    create_not_found_error,
    create_validation_error,
    handle_api_error,
    handle_empty_results,
    with_error_handling,
)
from mcp_server.utils.formatters import format_booking_list
from mcp_server.utils.parsers import parse_date_param
from mcp_server.utils.validators import InputValidator, ValidationError, ValidationErrorCode

logger = logging.getLogger(__name__)


def _validate_booking_filters(
    venue_slug: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status: Optional[str] = None,
    customer_email: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
) -> tuple[List[ValidationError], Dict[str, Any]]:
    """
    Validate booking filter parameters.

    Returns:
        Tuple of (list of validation errors, validated params dict)
    """
    errors = []
    params = {}

    # Validate venue slug if provided
    if venue_slug:
        error = InputValidator.validate_slug(venue_slug, "venue_slug")
        if error:
            errors.append(error)
        else:
            params["venue_slug"] = venue_slug

    # Validate date range
    if start_date or end_date:
        date_errors, parsed_start, parsed_end = InputValidator.validate_date_range(
            start_date, end_date
        )
        errors.extend(date_errors)
        if parsed_start:
            params["start_date"] = parsed_start.isoformat()
        if parsed_end:
            params["end_date"] = parsed_end.isoformat()

    # Validate status
    if status:
        error, normalized = InputValidator.validate_status(
            status, "status", InputValidator.VALID_BOOKING_STATUSES
        )
        if error:
            errors.append(error)
        elif normalized:
            params["status"] = normalized

    # Validate customer email
    if customer_email:
        error = InputValidator.validate_email(customer_email, "customer_email")
        if error:
            errors.append(error)
        else:
            params["customer_email"] = customer_email

    # Validate pagination
    pagination_errors, pagination_params = InputValidator.validate_pagination(page, page_size)
    errors.extend(pagination_errors)
    params.update(pagination_params)

    return errors, params


@require_role([UserRoles.MANAGER])
async def list_bookings(
    ctx: Context,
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
    List bookings for venues you manage, with optional filters.

    Use when the manager wants to see reservations, filter by date/status/venue
    or customer. Requires manager role. Context: venue_slug from list_my_venues
    if filtering by venue. Dates: ISO (YYYY-MM-DD) or natural language
    (e.g. "next week"). Use get_booking_details with a booking id from results.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Filter by specific venue (optional; slug from list_my_venues)
        start_date: Filter bookings from this date (ISO or natural language)
        end_date: Filter bookings until this date (ISO or natural language)
        status: Filter by booking status (pending, confirmed, cancelled, completed)
        customer_email: Filter by customer email
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        List of bookings matching the criteria

    Raises:
        PermissionError: If user doesn't have manager role
    """
    # Validate inputs
    errors, params = _validate_booking_filters(
        venue_slug=venue_slug,
        start_date=start_date,
        end_date=end_date,
        status=status,
        customer_email=customer_email,
        page=page,
        page_size=page_size,
    )

    if errors:
        return create_validation_error(errors).format()

    try:
        response = await api_client.get("/manager/bookings/", params=params)
        bookings = response.data.get("results", response.data.get("bookings", []))

        # Handle empty results with helpful message
        empty_msg = handle_empty_results(
            bookings,
            "bookings",
            filters_applied=bool(params),
        )
        if empty_msg:
            return empty_msg

        return format_booking_list(bookings)

    except APIError as e:
        return handle_api_error(e, "booking listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_bookings: {e}", exc_info=True)
        return f"❌ An error occurred while listing bookings: {str(e)}"


@require_role([UserRoles.MANAGER])
async def get_booking_details(
    ctx: Context,
    booking_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a booking at one of your venues.

    Use when the manager needs full details (customer, venue, payment) for a
    specific reservation. Requires manager role. Context: booking_id from
    manager_list_bookings or search_bookings (UUID).

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: Booking ID (UUID, from list_bookings or search_bookings)

    Returns:
        Detailed booking information including customer, venue, payment status

    Raises:
        PermissionError: If user doesn't have access to the booking
        NotFoundError: If booking is not found
    """
    # Validate booking_id
    error = InputValidator.validate_uuid(booking_id, "booking_id", required=True)
    if error:
        return create_validation_error([error]).format()

    try:
        response = await api_client.get(f"/manager/bookings/{booking_id}/")
        booking_data = response.data

        return format_booking_detailed(booking_data)

    except NotFoundError:
        return create_not_found_error("Booking", booking_id).format()
    except APIError as e:
        return handle_api_error(e, "booking details", logger, f"Booking '{booking_id}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_details: {e}", exc_info=True)
        return f"❌ An error occurred while fetching booking details: {str(e)}"


@require_role([UserRoles.MANAGER])
async def update_booking_status(
    ctx: Context,
    booking_id: str,
    status: str,
    reason: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Update the status of a booking (confirm, cancel, or reject).

    Use when the manager wants to approve, reject, or cancel a reservation.
    Requires manager role. Context: booking_id from manager_list_bookings.
    Provide reason when rejecting. status must be: confirmed, cancelled, or
    rejected.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: Booking ID (UUID)
        status: New status (confirmed, cancelled, rejected)
        reason: Reason for status change (optional; recommended for rejections)

    Returns:
        Updated booking information

    Raises:
        PermissionError: If user doesn't have access to the booking
        ValueError: If status is invalid
    """
    errors = []

    # Validate booking_id
    uuid_error = InputValidator.validate_uuid(booking_id, "booking_id", required=True)
    if uuid_error:
        errors.append(uuid_error)

    # Validate status
    status_error, normalized_status = InputValidator.validate_status(
        status, "status", InputValidator.VALID_BOOKING_STATUSES, required=True
    )
    if status_error:
        errors.append(status_error)

    # Validate reason length if provided
    if reason:
        reason_error = InputValidator.validate_text_length(reason, "reason", max_length=500)
        if reason_error:
            errors.append(reason_error)

    if errors:
        return create_validation_error(errors).format()

    try:
        update_data = {"status": normalized_status}
        if reason:
            update_data["status_reason"] = reason

        response = await api_client.patch(f"/manager/bookings/{booking_id}/", data=update_data)
        booking_data = response.data

        audit_log(
            action="booking.status_change",
            resource_type="booking",
            resource_id=booking_id,
            outcome="success",
            reason=reason,
            user_profile=user_profile,
            status=normalized_status,
        )

        status_msg = f"✅ Booking status updated to '{normalized_status}'."
        if reason:
            status_msg += f" Reason: {reason}"

        return f"{status_msg}\n\n{format_booking_detailed(booking_data)}"

    except NotFoundError:
        return create_not_found_error("Booking", booking_id).format()
    except APIError as e:
        return handle_api_error(e, "booking update", logger)
    except Exception as e:
        logger.error(f"Unexpected error in update_booking_status: {e}", exc_info=True)
        return f"❌ An error occurred while updating booking: {str(e)}"


@require_role([UserRoles.MANAGER])
async def create_quick_booking(
    ctx: Context,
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
    Create a quick (walk-in) booking for a customer at a venue you manage.

    Use when the manager is recording an on-site or phone booking. Requires
    manager role. Context: venue_slug from list_my_venues; space_id from
    list_venue_spaces for that venue. start_time and end_time: ISO datetime
    or natural language (e.g. "2025-02-10T14:00", "tomorrow 3pm").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug (from list_my_venues)
        space_id: Space ID to book (UUID from list_venue_spaces)
        customer_name: Customer's name (required)
        customer_phone: Customer's phone number (required)
        start_time: Booking start time (ISO datetime or natural language)
        end_time: Booking end time (ISO datetime or natural language)
        customer_email: Customer's email (optional)
        notes: Additional notes (optional)

    Returns:
        Created booking information

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    errors = []

    # Validate required fields
    slug_error = InputValidator.validate_slug(venue_slug, "venue_slug", required=True)
    if slug_error:
        errors.append(slug_error)

    space_error = InputValidator.validate_uuid(space_id, "space_id", required=True)
    if space_error:
        errors.append(space_error)

    name_error = InputValidator.validate_text_length(
        customer_name, "customer_name", required=True, min_length=2, max_length=100
    )
    if name_error:
        errors.append(name_error)

    phone_error = InputValidator.validate_phone(customer_phone, "customer_phone", required=True)
    if phone_error:
        errors.append(phone_error)

    # Validate dates
    start_error, parsed_start = InputValidator.validate_date(
        start_time, "start_time", required=True
    )
    if start_error:
        errors.append(start_error)

    end_error, parsed_end = InputValidator.validate_date(end_time, "end_time", required=True)
    if end_error:
        errors.append(end_error)

    # Validate optional email
    if customer_email:
        email_error = InputValidator.validate_email(customer_email, "customer_email")
        if email_error:
            errors.append(email_error)

    # Validate optional notes
    if notes:
        notes_error = InputValidator.validate_text_length(notes, "notes", max_length=1000)
        if notes_error:
            errors.append(notes_error)

    if errors:
        return create_validation_error(errors).format()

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

        audit_log(
            action="booking.create_quick",
            resource_type="booking",
            resource_id=created_booking.get("id"),
            outcome="success",
            user_profile=user_profile,
            venue_slug=venue_slug,
        )

        return f"✅ Booking created successfully.\n\n{format_booking_detailed(created_booking)}"

    except APIError as e:
        return handle_api_error(e, "quick booking creation", logger)
    except Exception as e:
        logger.error(f"Unexpected error in create_quick_booking: {e}", exc_info=True)
        return f"❌ An error occurred while creating booking: {str(e)}"


@require_role([UserRoles.MANAGER])
async def search_bookings(
    ctx: Context,
    query: str,
    venue_slug: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Search bookings for your venues by customer name, email, or phone.

    Use when the manager is looking up a reservation by customer (e.g. "find
    booking for John Smith"). Requires manager role. Optionally restrict to
    one venue via venue_slug from list_my_venues.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        query: Search query—customer name, email, or phone (min 2 characters)
        venue_slug: Filter by specific venue (optional; from list_my_venues)

    Returns:
        List of matching bookings

    Raises:
        PermissionError: If user doesn't have manager role
    """
    errors = []

    # Validate search query
    query_error = InputValidator.validate_text_length(
        query, "query", required=True, min_length=2, max_length=100
    )
    if query_error:
        errors.append(query_error)

    # Validate optional venue slug
    if venue_slug:
        slug_error = InputValidator.validate_slug(venue_slug, "venue_slug")
        if slug_error:
            errors.append(slug_error)

    if errors:
        return create_validation_error(errors).format()

    try:
        params = {"search": query}
        if venue_slug:
            params["venue_slug"] = venue_slug

        response = await api_client.get("/manager/bookings/", params=params)
        bookings = response.data.get("results", response.data.get("bookings", []))

        # Handle empty results
        empty_msg = handle_empty_results(
            bookings,
            "bookings",
            filters_applied=True,
        )
        if empty_msg:
            return f"🔍 Search: '{query}'\n\n{empty_msg}"

        return (
            f"🔍 Found {len(bookings)} booking(s) matching '{query}':\n\n"
            f"{format_booking_list(bookings)}"
        )

    except APIError as e:
        return handle_api_error(e, "booking search", logger)
    except Exception as e:
        logger.error(f"Unexpected error in search_bookings: {e}", exc_info=True)
        return f"❌ An error occurred while searching bookings: {str(e)}"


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
            lines.append(f"👤 **Customer:** {customer_name}")
            if "email" in customer:
                lines.append(f"📧 **Email:** {customer['email']}")
            if "phone" in customer:
                lines.append(f"📱 **Phone:** {customer['phone']}")
        else:
            lines.append(f"👤 **Customer:** {customer}")

    # Venue info
    if "venue" in booking_data:
        venue = booking_data["venue"]
        if isinstance(venue, dict):
            lines.append(f"🏢 **Venue:** {venue.get('name', 'N/A')}")
        else:
            lines.append(f"🏢 **Venue:** {venue}")

    # Space info
    if "space" in booking_data:
        space = booking_data["space"]
        if isinstance(space, dict):
            lines.append(f"🚪 **Space:** {space.get('name', 'N/A')}")
        else:
            lines.append(f"🚪 **Space:** {space}")

    # Time info
    if "start_time" in booking_data:
        lines.append(f"⏰ **Start Time:** {booking_data['start_time']}")
    if "end_time" in booking_data:
        lines.append(f"⏱️ **End Time:** {booking_data['end_time']}")
    if "date" in booking_data:
        lines.append(f"📅 **Date:** {booking_data['date']}")

    # Status with emoji
    if "status" in booking_data:
        status = booking_data["status"]
        status_emoji = {
            "pending": "⏳",
            "confirmed": "✅",
            "cancelled": "❌",
            "rejected": "🚫",
            "completed": "✓",
        }.get(status.lower(), "❓")
        lines.append(f"{status_emoji} **Status:** {status}")

    # Payment info
    if "total_price" in booking_data:
        lines.append(f"💰 **Total Price:** €{booking_data['total_price']}")
    if "payment_status" in booking_data:
        lines.append(f"💳 **Payment Status:** {booking_data['payment_status']}")

    # Notes
    if "notes" in booking_data and booking_data["notes"]:
        lines.append(f"📝 **Notes:** {booking_data['notes']}")

    return "\n".join(lines)
