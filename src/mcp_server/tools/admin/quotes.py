"""Admin quote request management tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.tools.admin.rendering import render_quote_request, render_quote_requests
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def list_quote_requests(
    ctx: Context,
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
    List quote requests, newest first, with optional filters.

    Use when the admin wants to see quote requests across the platform or
    find them by status, date or partner. Each line shows the id that
    get_quote_request_details takes. Requires admin role. A service token
    needs the admin:pii scope to use partner_email.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        status: The provider's answer (pending, no_response, accepted,
            rejected) or the outcome (in_progress, fulfilled, not_fulfilled)
        start_date: Made from (YYYY-MM-DD, or "today", "yesterday", "last week", "last month")
        end_date: Made until, in the same forms
        partner_email: Email of the partner the request was sent to
        page: Page number, starting at 1
        page_size: Results per page (30 by default, 100 at most)

    Returns:
        Quote requests with event date, provider, both statuses, number of
        quotes and id, and the total count

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if status:
            params["status"] = status
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if partner_email:
            params["partner_email"] = partner_email
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/admin/quote-requests/", params=params)
        if not response.data.get("quote_requests"):
            return "No quote requests found matching the criteria."

        return render_quote_requests(response.data)
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)
    except APIError as e:
        return handle_api_error(
            e,
            "quote request listing",
            logger,
            "Quote request listing endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_quote_requests: {e}")
        return f"An error occurred while listing quote requests: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_quote_request_details(
    ctx: Context,
    quote_request_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get one quote request by id.

    Use when the admin needs to know where a quote request went (a venue or
    a partner), the provider's answer, the outcome, the event date and
    guests, the customer, and the quotes the provider sent. Take the id from
    list_quote_requests. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        quote_request_id: Quote request id (UUID from list_quote_requests)

    Returns:
        Quote request details. The customer, the message, the child's age
        and the text of each quote read "***" when the caller may not see
        personal data

    Raises:
        NotFoundError: If quote request is not found
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(f"/admin/quote-requests/{quote_request_id}/")
        return render_quote_request(response.data.get("quote_request", {}))
    except NotFoundError:
        return f"Quote request with ID '{quote_request_id}' not found."
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)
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
    ctx: Context,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get quote request figures for a date range.

    Use when the admin wants counts for a period: requests made, sent to
    venues and to partners, by the provider's answer, by outcome, how many
    were answered, and the average hours until the answer. Without dates
    the range is this year so far. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: First day (YYYY-MM-DD, or "today", "yesterday", "last week", "last month")
        end_date: Last day, in the same forms

    Returns:
        Quote request figures

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)

        response = await api_client.get("/admin/quote-requests/statistics/", params=params)
        stats = response.data.get("statistics", response.data)

        return format_statistics(stats)
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)
    except APIError as e:
        return handle_api_error(
            e,
            "quote request statistics",
            logger,
            "Quote request statistics endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_quote_request_statistics: {e}")
        return f"An error occurred while fetching quote request statistics: {str(e)}"
