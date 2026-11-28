"""Admin booking management tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.tools.admin.rendering import render_booking, render_bookings
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def list_bookings(
    ctx: Context,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status: Optional[str] = None,
    venue_slug: Optional[str] = None,
    customer_email: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List bookings, newest first, with optional filters.

    Use when the admin wants to see bookings across the platform or find
    them by event date, status, venue or customer. Each line shows the
    booking id that get_booking_details takes. Requires admin role. A
    service token needs the admin:pii scope to use customer_email.

    A booking has two statuses. The status is prebooked, confirmed,
    requested_cancellation or cancelled. The workflow status adds steps such
    as rejected and capture_failed. A rejected booking has the status
    prebooked.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: Event date from (YYYY-MM-DD, or "today", "yesterday", "last week", "last month")
        end_date: Event date until, in the same forms
        status: One of prebooked, confirmed, requested_cancellation,
            cancelled, pending_approval, approved_awaiting_payment, rejected,
            proposals_sent, capture_failed
        venue_slug: Venue slug (from list_venues)
        customer_email: Exact email of the customer
        page: Page number, starting at 1
        page_size: Results per page (30 by default, 100 at most)

    Returns:
        Bookings with event date, venue, status, price, guests and id, and
        the total count

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if status:
            params["status"] = status
        if venue_slug:
            params["venue_slug"] = venue_slug
        if customer_email:
            params["customer_email"] = customer_email
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/admin/bookings/", params=params)
        bookings = response.data.get("bookings", [])

        if not bookings:
            return "No bookings found matching the criteria."

        return render_bookings(response.data)
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)
    except APIError as e:
        return handle_api_error(
            e,
            "booking listing",
            logger,
            "Booking listing endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_bookings: {e}")
        return f"An error occurred while listing bookings: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_booking_details(
    ctx: Context,
    booking_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get one booking by id.

    Use when the admin needs a booking's venue, time, guests, customer,
    price, commission, fee, deposit payment and the times it was confirmed,
    rejected or cancelled. Take the id from list_bookings. Requires admin
    role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: Booking id (UUID from list_bookings)

    Returns:
        Booking details. The customer, the title and the notes read "***"
        when the caller may not see personal data

    Raises:
        NotFoundError: If booking is not found
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(f"/admin/bookings/{booking_id}/")
        return render_booking(response.data.get("booking", {}))
    except NotFoundError:
        return f"Booking with ID '{booking_id}' not found."
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)
    except APIError as e:
        return handle_api_error(
            e,
            "booking details",
            logger,
            f"Booking with ID '{booking_id}' not found.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_details: {e}")
        return f"An error occurred while fetching booking details: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_booking_statistics(
    ctx: Context,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get booking figures for a date range.

    Use when the admin wants counts and money for a period: bookings that
    are not cancelled, confirmed and cancelled bookings, booking value,
    commission and fees, bookings made in the period, and bookings that wait
    for approval or payment, were rejected, or whose deposit capture failed.
    Booking value is what customers pay; commission and fees are the
    platform's share. Bookings count by event date. Without dates the range
    is this year so far. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: First day (YYYY-MM-DD, or "today", "yesterday", "last week", "last month")
        end_date: Last day, in the same forms

    Returns:
        Booking figures

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)

        response = await api_client.get("/admin/bookings/statistics/", params=params)
        stats = response.data.get("statistics", response.data)

        return format_statistics(stats)
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)
    except APIError as e:
        return handle_api_error(
            e,
            "booking statistics",
            logger,
            "Booking statistics endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_statistics: {e}")
        return f"An error occurred while fetching booking statistics: {str(e)}"
