"""Admin booking management tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_booking, format_booking_list, format_statistics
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

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/bookings/", params=params)
        bookings = response.data.get("results", response.data.get("bookings", []))

        if not bookings:
            return "No bookings found matching the criteria."

        return format_booking_list(bookings)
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
        booking_data = response.data

        return format_booking(booking_data)
    except NotFoundError:
        return f"Booking with ID '{booking_id}' not found."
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

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/bookings/statistics/", params=params)
        stats = response.data

        return format_statistics(stats)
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


@require_role([UserRoles.ADMIN])
async def get_payment_transactions(
    ctx: Context,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    View payment transactions and revenue reports across the platform.

    Use when the admin needs to see payments, reconcile revenue, or filter
    by status/date. Requires admin role. Dates: ISO or natural language.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: Filter transactions from this date (ISO or natural language)
        end_date: Filter transactions until this date (ISO or natural language)
        status: Filter by payment status (e.g. completed, pending, failed)
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        Payment transactions and revenue information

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
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/payments/transactions/", params=params)
        transactions = response.data.get("results", response.data.get("transactions", []))

        if not transactions:
            return "No payment transactions found matching the criteria."

        # Format transactions
        lines = []
        for i, transaction in enumerate(transactions, 1):
            lines.append(f"{i}. Transaction #{transaction.get('id', 'N/A')}")
            if "amount" in transaction:
                lines.append(f"   Amount: {transaction['amount']}")
            if "status" in transaction:
                lines.append(f"   Status: {transaction['status']}")
            if "created_at" in transaction:
                lines.append(f"   Date: {transaction['created_at']}")

        return "\n".join(lines) if lines else "No transactions found."
    except APIError as e:
        return handle_api_error(
            e,
            "payment transactions",
            logger,
            "Payment transactions endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_payment_transactions: {e}")
        return f"An error occurred while fetching payment transactions: {str(e)}"
