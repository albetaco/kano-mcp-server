"""Admin quote request management tools."""

import logging
from typing import Any, Dict, Optional

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def list_quote_requests(
    context: Dict[str, Any],
    status: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    partner_email: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List quote requests with filtering.

    Args:
        context: MCP context (contains authentication token)
        status: Filter by quote request status
        start_date: Filter requests from this date
        end_date: Filter requests until this date
        partner_email: Filter by partner email
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of quote requests with basic information

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if status:
            params["status"] = status
        if start_date:
            params["start_date"] = parse_date_param(start_date) or start_date
        if end_date:
            params["end_date"] = parse_date_param(end_date) or end_date
        if partner_email:
            params["partner_email"] = partner_email
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/quote-requests/", params=params)
        quote_requests = response.data.get("results", response.data.get("quote_requests", []))

        if not quote_requests:
            return "No quote requests found matching the criteria."

        lines = []
        for i, qr in enumerate(quote_requests, 1):
            lines.append(f"{i}. Quote Request #{qr.get('id', 'N/A')}")
            if "status" in qr:
                lines.append(f"   Status: {qr['status']}")
            if "created_at" in qr:
                lines.append(f"   Created: {qr['created_at']}")

        return "\n".join(lines)
    except APIError as e:
        return handle_api_error(
            e,
            "quote request listing",
            logger,
            "Quote request listing endpoint is not available. This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_quote_requests: {e}")
        return f"An error occurred while listing quote requests: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_quote_request_details(
    context: Dict[str, Any],
    quote_request_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed quote request information.

    Args:
        context: MCP context (contains authentication token)
        quote_request_id: Quote request ID

    Returns:
        Detailed quote request information

    Raises:
        NotFoundError: If quote request is not found
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(f"/admin/quote-requests/{quote_request_id}/")
        qr_data = response.data

        lines = []
        lines.append(f"**Quote Request:** #{qr_data.get('id', 'N/A')}")
        if "status" in qr_data:
            lines.append(f"**Status:** {qr_data['status']}")
        if "created_at" in qr_data:
            lines.append(f"**Created:** {qr_data['created_at']}")
        if "customer" in qr_data:
            customer = qr_data["customer"]
            if isinstance(customer, dict):
                lines.append(f"**Customer:** {customer.get('email', 'N/A')}")
            else:
                lines.append(f"**Customer:** {customer}")

        return "\n".join(lines)
    except NotFoundError:
        return f"Quote request with ID '{quote_request_id}' not found."
    except APIError as e:
        return handle_api_error(
            e,
            "quote request details",
            logger,
            f"Quote request with ID '{quote_request_id}' not found.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_quote_request_details: {e}")
        return f"An error occurred while fetching quote request details: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_quote_request_statistics(
    context: Dict[str, Any],
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get quote request trends and statistics.

    Args:
        context: MCP context (contains authentication token)
        start_date: Start date for statistics (ISO format or natural language)
        end_date: End date for statistics (ISO format or natural language)

    Returns:
        Quote request statistics summary

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            params["start_date"] = parse_date_param(start_date) or start_date
        if end_date:
            params["end_date"] = parse_date_param(end_date) or end_date

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/quote-requests/statistics/", params=params)
        stats = response.data

        return format_statistics(stats)
    except APIError as e:
        return handle_api_error(
            e,
            "quote request statistics",
            logger,
            "Quote request statistics endpoint is not available. This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_quote_request_statistics: {e}")
        return f"An error occurred while fetching quote request statistics: {str(e)}"
