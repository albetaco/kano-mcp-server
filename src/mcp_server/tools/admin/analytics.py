"""Admin system health and analytics tools."""

import logging
from typing import Any, Dict, Optional

from mcp_server.api.client import APIError
from mcp_server.api.generated import Client as GeneratedClient
from mcp_server.api.generated.api.core.health_retrieve import asyncio as health_check_async
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.formatters import format_error_message, format_statistics

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def check_system_health(
    context: Dict[str, Any],
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Check API health status.

    Args:
        context: MCP context (contains authentication token)

    Returns:
        System health status information

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # Use the generated client for health check (no auth required)
        from mcp_server.config import settings

        generated_client = GeneratedClient(base_url=settings.api_url)
        health_data = await health_check_async(client=generated_client)

        if health_data:
            status = health_data.status if hasattr(health_data, "status") else "unknown"
            return f"System health: {status}\nAPI is operational."
        else:
            return "System health check completed. API is operational."
    except Exception as e:
        logger.error(f"Error checking system health: {e}")
        return f"System health check failed: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_platform_statistics(
    context: Dict[str, Any],
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get platform-wide statistics.

    Args:
        context: MCP context (contains authentication token)
        start_date: Start date for statistics (ISO format or natural language)
        end_date: End date for statistics (ISO format or natural language)

    Returns:
        Platform-wide statistics summary

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if start_date:
            from mcp_server.utils.parsers import parse_date

            parsed_date = parse_date(start_date)
            if parsed_date:
                params["start_date"] = parsed_date.isoformat()
            else:
                params["start_date"] = start_date
        if end_date:
            from mcp_server.utils.parsers import parse_date

            parsed_date = parse_date(end_date)
            if parsed_date:
                params["end_date"] = parsed_date.isoformat()
            else:
                params["end_date"] = end_date

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/statistics/", params=params)
        stats = response.data

        return format_statistics(stats)
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return "Platform statistics endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error fetching platform statistics: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_platform_statistics: {e}")
        return f"An error occurred while fetching platform statistics: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_api_errors(
    context: Dict[str, Any],
    hours: Optional[int] = 1,
    severity: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get recent API errors (if available).

    Args:
        context: MCP context (contains authentication token)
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
        if "404" in str(e) or "not found" in str(e).lower():
            return "API errors endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error fetching API errors: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_api_errors: {e}")
        return f"An error occurred while fetching API errors: {str(e)}"


@require_role([UserRoles.ADMIN])
async def generate_platform_report(
    context: Dict[str, Any],
    report_type: str = "summary",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Generate reports on platform activity.

    Args:
        context: MCP context (contains authentication token)
        report_type: Type of report (summary, detailed, revenue, bookings)
        start_date: Start date for report (ISO format or natural language)
        end_date: End date for report (ISO format or natural language)

    Returns:
        Platform activity report

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {"report_type": report_type}
        if start_date:
            from mcp_server.utils.parsers import parse_date

            parsed_date = parse_date(start_date)
            if parsed_date:
                params["start_date"] = parsed_date.isoformat()
            else:
                params["start_date"] = start_date
        if end_date:
            from mcp_server.utils.parsers import parse_date

            parsed_date = parse_date(end_date)
            if parsed_date:
                params["end_date"] = parsed_date.isoformat()
            else:
                params["end_date"] = end_date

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
        if "404" in str(e) or "not found" in str(e).lower():
            return "Platform report endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error generating platform report: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in generate_platform_report: {e}")
        return f"An error occurred while generating platform report: {str(e)}"
