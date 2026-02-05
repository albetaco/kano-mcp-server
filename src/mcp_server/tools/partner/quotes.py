"""Partner quote request management tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.audit import audit_log
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.PARTNER])
async def list_quote_requests(
    ctx: Context,
    status: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    customer_email: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List quote requests sent to your partner account, with optional filters.

    Use when the partner wants to see incoming quote requests, filter by
    status or date, or find requests from a specific customer. Requires partner role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        status: Filter by status (pending, accepted, rejected, expired)
        start_date: Filter from this date (ISO YYYY-MM-DD or natural language e.g. "last week")
        end_date: Filter until this date (ISO or natural language)
        customer_email: Filter by customer email
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of quote requests matching the criteria

    Raises:
        PermissionError: If user doesn't have partner role
    """
    try:
        params = {}
        if status:
            params["status"] = status
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if customer_email:
            params["customer_email"] = customer_email
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/partner/quote-requests/", params=params)
        quote_requests = response.data.get("results", response.data.get("quote_requests", []))

        if not quote_requests:
            return "No quote requests found matching the criteria."

        return format_quote_request_list(quote_requests)
    except APIError as e:
        return handle_api_error(e, "quote request listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_quote_requests: {e}")
        return f"An error occurred while listing quote requests: {str(e)}"


@require_role([UserRoles.PARTNER])
async def get_quote_request_details(
    ctx: Context,
    quote_request_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a specific quote request by ID.

    Use when the partner needs full details (customer, event, venue) before
    accepting or rejecting. Call after list_quote_requests to get IDs.
    Requires partner role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        quote_request_id: The quote request ID (UUID)

    Returns:
        Detailed quote request information

    Raises:
        PermissionError: If user doesn't have partner role
        NotFoundError: If quote request is not found
    """
    try:
        response = await api_client.get(f"/partner/quote-requests/{quote_request_id}/")
        quote_request = response.data

        return format_quote_request_detailed(quote_request)
    except NotFoundError:
        return f"Quote request '{quote_request_id}' not found."
    except APIError as e:
        return handle_api_error(
            e, "quote request details", logger, f"Quote request '{quote_request_id}' not found."
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_quote_request_details: {e}")
        return f"An error occurred while fetching quote request details: {str(e)}"


@require_role([UserRoles.PARTNER])
async def accept_quote_request(
    ctx: Context,
    quote_request_id: str,
    quoted_price: float,
    message: Optional[str] = None,
    valid_until: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Accept a quote request and submit your quoted price to the customer.

    Use when the partner wants to respond to a quote request with a price and
    optional message. quoted_price must be positive. Requires partner role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        quote_request_id: The quote request ID to accept
        quoted_price: Your quoted price for the service (positive number)
        message: Optional message to the customer
        valid_until: Quote validity date (ISO YYYY-MM-DD or natural language e.g. "next Friday")

    Returns:
        Confirmation of quote submission

    Raises:
        PermissionError: If user doesn't have partner role
        ValueError: If quoted_price is invalid
    """
    if quoted_price <= 0:
        return "Quoted price must be a positive number."

    try:
        data = {
            "action": "accept",
            "quoted_price": quoted_price,
        }

        if message:
            data["message"] = message
        if valid_until:
            data["valid_until"] = parse_date_param(valid_until)

        response = await api_client.post(
            f"/partner/quote-requests/{quote_request_id}/respond/", data=data
        )
        result = response.data

        audit_log(
            action="quote.accept",
            resource_type="quote_request",
            resource_id=quote_request_id,
            outcome="success",
            user_profile=user_profile,
        )

        return format_quote_acceptance(result, quoted_price)
    except NotFoundError:
        return f"Quote request '{quote_request_id}' not found."
    except APIError as e:
        return handle_api_error(
            e, "quote acceptance", logger, f"Quote request '{quote_request_id}' not found."
        )
    except Exception as e:
        logger.error(f"Unexpected error in accept_quote_request: {e}")
        return f"An error occurred while accepting quote request: {str(e)}"


@require_role([UserRoles.PARTNER])
async def reject_quote_request(
    ctx: Context,
    quote_request_id: str,
    reason: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Reject a quote request (decline to quote).

    Use when the partner cannot or does not want to fulfill the request.
    Optionally provide a reason for the customer. Requires partner role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        quote_request_id: The quote request ID to reject
        reason: Optional reason for rejection (recommended for customer clarity)

    Returns:
        Confirmation of rejection

    Raises:
        PermissionError: If user doesn't have partner role
    """
    try:
        data = {"action": "reject"}

        if reason:
            data["reason"] = reason

        await api_client.post(f"/partner/quote-requests/{quote_request_id}/respond/", data=data)

        audit_log(
            action="quote.reject",
            resource_type="quote_request",
            resource_id=quote_request_id,
            outcome="success",
            reason=reason,
            user_profile=user_profile,
        )

        reason_text = f" Reason: {reason}" if reason else ""
        return f"✅ Quote request '{quote_request_id}' has been rejected.{reason_text}"
    except NotFoundError:
        return f"Quote request '{quote_request_id}' not found."
    except APIError as e:
        return handle_api_error(
            e, "quote rejection", logger, f"Quote request '{quote_request_id}' not found."
        )
    except Exception as e:
        logger.error(f"Unexpected error in reject_quote_request: {e}")
        return f"An error occurred while rejecting quote request: {str(e)}"


@require_role([UserRoles.PARTNER])
async def get_quote_request_statistics(
    ctx: Context,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get quote request statistics and history for your partner account.

    Use when the partner wants to see how many quotes they've received or
    submitted over a period. Requires partner role. Dates: ISO or natural
    language (e.g. "last month").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: Start date for statistics (ISO or natural language)
        end_date: End date for statistics (ISO or natural language)

    Returns:
        Quote request statistics summary

    Raises:
        PermissionError: If user doesn't have partner role
    """
    try:
        params = {}
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)

        response = await api_client.get("/partner/quote-requests/statistics/", params=params)
        stats = response.data

        return format_quote_statistics(stats)
    except APIError as e:
        return handle_api_error(e, "quote request statistics", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_quote_request_statistics: {e}")
        return f"An error occurred while fetching quote statistics: {str(e)}"


# Helper formatters


def format_quote_request_list(quote_requests: List[Dict[str, Any]]) -> str:
    """Format list of quote requests for display."""
    if not quote_requests:
        return "No quote requests found."

    lines = ["**Quote Requests:**"]

    for i, qr in enumerate(quote_requests, 1):
        status_emoji = get_status_emoji(qr.get("status", "pending"))
        lines.append(f"\n{i}. {status_emoji} **{qr.get('id', 'N/A')}**")

        if "customer" in qr:
            customer = qr["customer"]
            if isinstance(customer, dict):
                lines.append(f"   Customer: {customer.get('email', 'N/A')}")
            else:
                lines.append(f"   Customer: {customer}")

        if "event_date" in qr:
            lines.append(f"   Event Date: {qr['event_date']}")

        if "service_type" in qr:
            lines.append(f"   Service: {qr['service_type']}")

        if "status" in qr:
            lines.append(f"   Status: {qr['status'].title()}")

        if "created_at" in qr:
            lines.append(f"   Received: {qr['created_at'][:10]}")

    return "\n".join(lines)


def format_quote_request_detailed(quote_request: Dict[str, Any]) -> str:
    """Format detailed quote request for display."""
    lines = []
    qr_id = quote_request.get("id", "N/A")
    status_emoji = get_status_emoji(quote_request.get("status", "pending"))

    lines.append(f"{status_emoji} **Quote Request: {qr_id}**")
    lines.append(f"**Status:** {quote_request.get('status', 'N/A').title()}")

    # Customer info
    if "customer" in quote_request:
        customer = quote_request["customer"]
        if isinstance(customer, dict):
            lines.append(f"\n**Customer Information:**")
            if "full_name" in customer:
                lines.append(f"  Name: {customer['full_name']}")
            if "email" in customer:
                lines.append(f"  Email: {customer['email']}")
            if "phone" in customer:
                lines.append(f"  Phone: {customer['phone']}")

    # Event details
    lines.append(f"\n**Event Details:**")
    if "event_date" in quote_request:
        lines.append(f"  Date: {quote_request['event_date']}")
    if "event_type" in quote_request:
        lines.append(f"  Type: {quote_request['event_type']}")
    if "guest_count" in quote_request:
        lines.append(f"  Guests: {quote_request['guest_count']}")
    if "service_type" in quote_request:
        lines.append(f"  Service: {quote_request['service_type']}")

    # Description/notes
    if "description" in quote_request:
        desc = quote_request["description"]
        if len(desc) > 300:
            desc = desc[:300] + "..."
        lines.append(f"\n**Description:**\n{desc}")

    if "special_requests" in quote_request:
        lines.append(f"\n**Special Requests:**\n{quote_request['special_requests']}")

    # Budget if provided
    if "budget" in quote_request:
        lines.append(f"\n**Customer Budget:** €{quote_request['budget']}")

    # Quote response if exists
    if "quote" in quote_request and quote_request["quote"]:
        quote = quote_request["quote"]
        lines.append(f"\n**Your Quote:**")
        if "quoted_price" in quote:
            lines.append(f"  Price: €{quote['quoted_price']}")
        if "valid_until" in quote:
            lines.append(f"  Valid Until: {quote['valid_until']}")
        if "message" in quote:
            lines.append(f"  Message: {quote['message']}")

    # Timestamps
    lines.append(f"\n**Timeline:**")
    if "created_at" in quote_request:
        lines.append(f"  Received: {quote_request['created_at']}")
    if "updated_at" in quote_request:
        lines.append(f"  Last Updated: {quote_request['updated_at']}")
    if "expires_at" in quote_request:
        lines.append(f"  Expires: {quote_request['expires_at']}")

    return "\n".join(lines)


def format_quote_acceptance(result: Dict[str, Any], quoted_price: float) -> str:
    """Format quote acceptance confirmation."""
    lines = ["✅ **Quote Submitted Successfully!**"]
    lines.append(f"\n**Quoted Price:** €{quoted_price}")

    if "valid_until" in result:
        lines.append(f"**Valid Until:** {result['valid_until']}")

    if "quote_id" in result:
        lines.append(f"**Quote ID:** {result['quote_id']}")

    lines.append(
        "\nThe customer will be notified of your quote. "
        "You'll receive a notification when they respond."
    )

    return "\n".join(lines)


def format_quote_statistics(stats: Dict[str, Any]) -> str:
    """Format quote request statistics for display."""
    lines = ["**Quote Request Statistics**"]

    # Summary counts
    if "total" in stats:
        lines.append(f"\n📊 **Overview:**")
        lines.append(f"  Total Requests: {stats['total']}")

    if "by_status" in stats:
        status_counts = stats["by_status"]
        lines.append(f"\n**By Status:**")
        for status, count in status_counts.items():
            emoji = get_status_emoji(status)
            lines.append(f"  {emoji} {status.title()}: {count}")

    # Conversion rate
    if "conversion_rate" in stats:
        lines.append(f"\n📈 **Conversion Rate:** {stats['conversion_rate']}%")

    # Average response time
    if "avg_response_time" in stats:
        lines.append(f"⏱️ **Avg Response Time:** {stats['avg_response_time']}")

    # Revenue from quotes
    if "total_revenue" in stats:
        lines.append(f"💰 **Total Revenue:** €{stats['total_revenue']}")

    if "average_quote_value" in stats:
        lines.append(f"💵 **Average Quote Value:** €{stats['average_quote_value']}")

    # Period comparison
    if "previous_period" in stats and "current_period" in stats:
        prev = stats["previous_period"]
        curr = stats["current_period"]
        if prev > 0:
            change = ((curr - prev) / prev) * 100
            trend = "📈" if change >= 0 else "📉"
            lines.append(f"\n{trend} **vs Previous Period:** {change:+.1f}%")

    # If stats is flat (no nested structure), use generic formatter
    if not any(
        key in stats
        for key in [
            "total",
            "by_status",
            "conversion_rate",
            "avg_response_time",
            "total_revenue",
            "average_quote_value",
        ]
    ):
        return format_statistics(stats)

    return "\n".join(lines)


def get_status_emoji(status: str) -> str:
    """Get emoji for quote request status."""
    status_emojis = {
        "pending": "⏳",
        "accepted": "✅",
        "rejected": "❌",
        "expired": "⏰",
        "completed": "🎉",
        "cancelled": "🚫",
    }
    return status_emojis.get(status.lower(), "📋")
