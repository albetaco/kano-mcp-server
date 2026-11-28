"""Admin system health and analytics tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.api.generated import Client as GeneratedClient
from mcp_server.api.generated.api.core import health_retrieve
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.config import settings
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
    Check KanoParty API health status (connectivity and operational state).

    Use when the admin wants to verify the backend API is up and responding.
    Requires admin role. No parameters; call after login to confirm API access.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        System health status information

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # Use the generated client for health check (no auth required)
        generated_client = GeneratedClient(base_url=settings.api_url)
        response = await health_retrieve.asyncio_detailed(client=generated_client)

        if response.parsed:
            status = response.parsed.status if hasattr(response.parsed, "status") else "unknown"
            return f"System health: {status}\nAPI is operational."
        else:
            return "System health check completed. API is operational."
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
    Get platform-wide statistics (users, venues, bookings, revenue) for a date range.

    Use when the admin needs a high-level dashboard or report. Requires admin
    role. Dates: ISO (YYYY-MM-DD) or natural language (e.g. "last month").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        start_date: Start date for statistics (ISO or natural language)
        end_date: End date for statistics (ISO or natural language)

    Returns:
        Platform-wide statistics summary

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


@require_role([UserRoles.ADMIN])
async def get_api_errors(
    ctx: Context,
    hours: Optional[int] = 1,
    severity: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get recent API errors from platform logs (if the endpoint is available).

    Use when the admin is debugging or monitoring platform health. Requires
    admin role. Filter by hours back and optional severity.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        hours: Number of hours to look back (default: 1)
        severity: Filter by error severity (error, warning, critical)

    Returns:
        List of recent API errors

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {"hours": hours}
        if severity:
            params["severity"] = severity

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/errors/", params=params)
        errors = response.data.get("results", response.data.get("errors", []))

        if not errors:
            return f"No API errors found in the last {hours} hour(s)."

        lines = []
        for i, error in enumerate(errors, 1):
            lines.append(f"{i}. {error.get('message', 'Unknown error')}")
            if "timestamp" in error:
                lines.append(f"   Time: {error['timestamp']}")
            if "severity" in error:
                lines.append(f"   Severity: {error['severity']}")

        return "\n".join(lines)
    except APIError as e:
        return handle_api_error(
            e,
            "API errors",
            logger,
            "API errors endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_api_errors: {e}")
        return f"An error occurred while fetching API errors: {str(e)}"


@require_role([UserRoles.ADMIN])
async def generate_platform_report(
    ctx: Context,
    report_type: str = "summary",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Generate a platform activity report (summary, detailed, revenue, or bookings).

    Use when the admin needs an exportable or shareable report. Requires admin
    role. report_type: summary, detailed, revenue, or bookings. Dates: ISO or
    natural language.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        report_type: Type of report (summary, detailed, revenue, bookings)
        start_date: Start date for report (ISO or natural language e.g. "last month")
        end_date: End date for report (ISO or natural language)

    Returns:
        Platform activity report

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {"report_type": report_type}
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/reports/", params=params)
        report = response.data

        # Format report
        lines = []
        lines.append(f"**Platform Report: {report_type.title()}**")
        if "period" in report:
            lines.append(f"**Period:** {report['period']}")
        if "summary" in report:
            lines.append(f"\n**Summary:**\n{report['summary']}")
        if "data" in report:
            lines.append(f"\n**Data:**\n{format_statistics(report['data'])}")

        return "\n".join(lines)
    except APIError as e:
        return handle_api_error(
            e,
            "platform report",
            logger,
            "Platform report endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in generate_platform_report: {e}")
        return f"An error occurred while generating platform report: {str(e)}"
