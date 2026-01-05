"""Admin booking management tools."""

import logging
from typing import Any, Dict, Optional

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.formatters import format_booking, format_booking_list, format_error_message
from mcp_server.utils.parsers import parse_date, parse_date_range

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def list_bookings(
    context: Dict[str, Any],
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
    List bookings with various filters.

    Args:
        context: MCP context (contains authentication token)
        start_date: Filter bookings from this date (ISO format or natural language)
        end_date: Filter bookings until this date (ISO format or natural language)
        status: Filter by booking status
        venue_slug: Filter by venue slug
        customer_email: Filter by customer email
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of bookings with basic information

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            parsed_date = parse_date(start_date)
            if parsed_date:
                params["start_date"] = parsed_date.isoformat()
            else:
                params["start_date"] = start_date
        if end_date:
            parsed_date = parse_date(end_date)
            if parsed_date:
                params["end_date"] = parsed_date.isoformat()
            else:
                params["end_date"] = end_date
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
        if "404" in str(e) or "not found" in str(e).lower():
            return "Booking listing endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error listing bookings: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in list_bookings: {e}")
        return f"An error occurred while listing bookings: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_booking_details(
    context: Dict[str, Any],
    booking_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed booking information.

    Args:
        context: MCP context (contains authentication token)
        booking_id: Booking ID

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
        if "404" in str(e) or "not found" in str(e).lower():
            return f"Booking with ID '{booking_id}' not found."
        logger.error(f"Error fetching booking details: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_details: {e}")
        return f"An error occurred while fetching booking details: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_booking_statistics(
    context: Dict[str, Any],
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get booking trends and statistics.

    Args:
        context: MCP context (contains authentication token)
        start_date: Start date for statistics (ISO format or natural language)
        end_date: End date for statistics (ISO format or natural language)

    Returns:
        Booking statistics summary

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            parsed_date = parse_date(start_date)
            if parsed_date:
                params["start_date"] = parsed_date.isoformat()
            else:
                params["start_date"] = start_date
        if end_date:
            parsed_date = parse_date(end_date)
            if parsed_date:
                params["end_date"] = parsed_date.isoformat()
            else:
                params["end_date"] = end_date

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/bookings/statistics/", params=params)
        stats = response.data

        from mcp_server.utils.formatters import format_statistics

        return format_statistics(stats)
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return "Booking statistics endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error fetching booking statistics: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_booking_statistics: {e}")
        return f"An error occurred while fetching booking statistics: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_payment_transactions(
    context: Dict[str, Any],
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    status: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    View payment transactions and revenue reports.

    Args:
        context: MCP context (contains authentication token)
        start_date: Filter transactions from this date
        end_date: Filter transactions until this date
        status: Filter by payment status
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        Payment transactions and revenue information

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            parsed_date = parse_date(start_date)
            if parsed_date:
                params["start_date"] = parsed_date.isoformat()
            else:
                params["start_date"] = start_date
        if end_date:
            parsed_date = parse_date(end_date)
            if parsed_date:
                params["end_date"] = parsed_date.isoformat()
            else:
                params["end_date"] = end_date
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
        if "404" in str(e) or "not found" in str(e).lower():
            return "Payment transactions endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error fetching payment transactions: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_payment_transactions: {e}")
        return f"An error occurred while fetching payment transactions: {str(e)}"
