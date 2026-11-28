"""Admin system health and analytics tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def check_system_health(
    ctx: Context,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Check that the KanoParty API answers.

    Use when the admin wants to know whether the backend is up. Requires
    admin role. No parameters.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        The health status the API reports, or that the check failed and why

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # The health endpoint answers outside the usual response envelope, so
        # it is read directly instead of through api_client.get().
        response = await api_client.session.get(f"{api_client.base_url}/health/")
        if response.status_code != 200:
            return f"System health check failed: the API answered {response.status_code}."

        status = response.json().get("status", "unknown")
        return f"System health: {status}\nAPI is operational."
    except Exception as e:
        logger.error(f"Error checking system health: {e}")
        return f"System health check failed: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_platform_statistics(
    ctx: Context,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get platform figures for a date range.

    Use when the admin wants an overview: users, new users, venues,
    bookings, booking value, commission, fees and quote requests. Booking
    value is what customers pay, most of which goes to the venues.
    Commission and fees are the platform's share. The confirmed figures
    count confirmed bookings only. Bookings count by event date. Without
    dates the range is this year so far. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: First day (YYYY-MM-DD, or "today", "yesterday", "last week", "last month")
        end_date: Last day, in the same forms

    Returns:
        Platform figures

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)

        response = await api_client.get("/admin/statistics/", params=params)
        # The Mobile API wraps the figures: {"statistics": {...}}
        stats = response.data.get("statistics", response.data)

        return format_statistics(stats)
    except ValueError as e:
        # A date the tool could not read. The message says which forms work.
        return str(e)
    except APIError as e:
        return handle_api_error(
            e,
            "platform statistics",
            logger,
            "Platform statistics endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_platform_statistics: {e}")
        return f"An error occurred while fetching platform statistics: {str(e)}"
