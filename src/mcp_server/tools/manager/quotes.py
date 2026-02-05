"""Manager quote request management tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def list_quote_requests(
    ctx: Context,
    venue_slug: Optional[str] = None,
    status: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List quote requests for venues you manage, with optional filters.

    Use when the manager wants to see customer quote requests for their
    venues (e.g. to track or forward to partners). Requires manager role.
    venue_slug from list_my_venues; get quote_request_id from results to
    call manager_get_quote_request_details. Dates: ISO or natural language.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Filter by venue slug (optional; from list_my_venues)
        status: Filter by status (new, in_progress, sent_to_parent, confirmed)
        start_date: Filter from this date (ISO or natural language)
        end_date: Filter until this date (ISO or natural language)
        page: Page number for pagination (optional)
        page_size: Number of results per page (max 100)

    Returns:
        List of quote requests with venue, date, status, and created_at

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {}
        if venue_slug:
            params["venue_slug"] = venue_slug
        if status:
            params["status"] = status
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = min(page_size, 100)

        response = await api_client.get(
            "/manager/quote-requests/", params=params if params else None
        )
        quote_requests = response.data.get("results", response.data.get("data", []))
        meta = response.data.get("meta", {})
        total = meta.get("total_count", meta.get("count"))

        if not quote_requests:
            return "No quote requests found for your venues."

        return _format_quote_request_list(quote_requests, total=total)
    except APIError as e:
        return handle_api_error(
            e,
            "quote request listing",
            logger,
            "Quote request listing is not available for your venues.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_quote_requests: {e}")
        return f"An error occurred while listing quote requests: {str(e)}"


@require_role([UserRoles.MANAGER])
async def get_quote_request_details(
    ctx: Context,
    quote_request_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a quote request for a venue you manage.

    Use when the manager needs full quote request details (customer, event
    date, quotes from partners). Requires manager role. Context:
    quote_request_id from manager_list_quote_requests (UUID).

    Args:
        ctx: FastMCP context (injected by FastMCP)
        quote_request_id: Quote request ID (UUID from manager_list_quote_requests)

    Returns:
        Detailed quote request information

    Raises:
        PermissionError: If user doesn't have manager role
        NotFoundError: If quote request is not found or not accessible
    """
    try:
        response = await api_client.get(f"/manager/quote-requests/{quote_request_id}/")
        qr = response.data
        return _format_quote_request_detailed(qr)
    except NotFoundError:
        return f"Quote request '{quote_request_id}' not found."
    except APIError as e:
        return handle_api_error(
            e,
            "quote request details",
            logger,
            f"Quote request '{quote_request_id}' not found or not accessible.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_quote_request_details: {e}")
        return f"An error occurred while fetching quote request details: {str(e)}"


def _format_quote_request_list(
    quote_requests: List[Dict[str, Any]], total: Optional[int] = None
) -> str:
    """Format list of quote requests for display."""
    lines = ["**Quote requests (your venues):**"]
    if total is not None:
        lines.append(f"Total: {total}\n")
    for i, qr in enumerate(quote_requests, 1):
        venue = qr.get("venue_name") or qr.get("venue_slug") or "—"
        status = qr.get("status", qr.get("provider_status", "—"))
        date = qr.get("date") or qr.get("created_at", "—")
        created = qr.get("created_at", "")
        qr_id = qr.get("id", "N/A")
        lines.append(f"{i}. **{venue}** — {date} — {status}")
        lines.append(f"   ID: {qr_id}" + (f" · Created: {created}" if created else ""))
    return "\n".join(lines)


def _format_quote_request_detailed(qr: Dict[str, Any]) -> str:
    """Format a single quote request for display."""
    lines = []
    lines.append(f"**Quote request:** {qr.get('id', 'N/A')}")
    lines.append(f"**Venue:** {qr.get('venue_name', qr.get('venue_slug', 'N/A'))}")
    lines.append(f"**Status:** {qr.get('status', 'N/A')}")
    if "date" in qr:
        lines.append(f"**Event date:** {qr['date']}")
    if "adults" in qr or "kids" in qr:
        lines.append(f"**Guests:** adults {qr.get('adults', 0)}, kids {qr.get('kids', 0)}")
    if "message" in qr and qr["message"]:
        lines.append(f"**Message:** {qr['message']}")
    if "created_at" in qr:
        lines.append(f"**Created:** {qr['created_at']}")
    if "quotes" in qr and qr["quotes"]:
        lines.append("**Quotes:**")
        for q in qr["quotes"]:
            lines.append(f"  — {q.get('quoted_price', '')} {q.get('message', '')}")
    return "\n".join(lines)
