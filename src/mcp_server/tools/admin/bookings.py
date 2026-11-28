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
    List all platform bookings with optional date, status, venue, and customer filters.

    Use when the admin needs to see bookings across the platform, audit by
    date range, or find bookings for a specific venue or customer. Requires
    admin role. Dates: ISO (YYYY-MM-DD) or natural language (e.g. "last month").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: Filter bookings from this date (ISO or natural language e.g. "2025-01-01")
        end_date: Filter bookings until this date (ISO or natural language)
        status: Filter by booking status (e.g. confirmed, cancelled)
        venue_slug: Filter by venue slug (from list_venues)
        customer_email: Filter by customer email
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        List of bookings with basic information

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
    Get detailed information about any booking by ID (admin view).

    Use when the admin needs full booking details including customer, venue,
    and payment. Requires admin role. Context: booking_id from list_bookings
    (UUID format).

    Args:
        ctx: FastMCP context (injected by FastMCP)
        booking_id: Booking ID (UUID, from list_bookings or reports)

    Returns:
        Detailed booking information including payment information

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
    Get platform-wide booking trends and statistics over a date range.

    Use when the admin wants aggregate booking metrics (counts, trends) for
    a period. Requires admin role. Dates: ISO or natural language
    (e.g. "last quarter").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: Start date for statistics (ISO YYYY-MM-DD or natural language)
        end_date: End date for statistics (ISO or natural language)

    Returns:
        Booking statistics summary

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
