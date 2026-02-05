"""Manager revenue and statistics tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role, require_venue_access
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def get_revenue(
    ctx: Context,
    venue_slug: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    period: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get revenue reports for venues you manage.

    Use when the manager needs income breakdown over a period. Requires
    manager role. Optionally filter by venue_slug (from list_my_venues).
    period: daily, weekly, or monthly aggregation. Dates: ISO or natural
    language (e.g. "last month").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Filter by specific venue (optional; from list_my_venues)
        start_date: Start date for report (ISO or natural language e.g. "last month")
        end_date: End date for report (ISO or natural language)
        period: Aggregation period (daily, weekly, monthly)

    Returns:
        Revenue report with breakdown

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {}
        if venue_slug:
            params["venue_slug"] = venue_slug
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)
        if period:
            params["period"] = period

        response = await api_client.get("/manager/revenue/", params=params)
        revenue_data = response.data

        return format_revenue_report(revenue_data)
    except APIError as e:
        return handle_api_error(e, "revenue report", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_revenue: {e}")
        return f"An error occurred while fetching revenue: {str(e)}"


@require_role([UserRoles.MANAGER])
async def get_statistics(
    ctx: Context,
    venue_slug: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get booking statistics and trends for your venues over a date range.

    Use when the manager wants counts, occupancy, or trends. Requires
    manager role. Optionally filter by venue_slug (from list_my_venues).
    Dates: ISO or natural language.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Filter by specific venue (optional; from list_my_venues)
        start_date: Start date for statistics (ISO or natural language)
        end_date: End date for statistics (ISO or natural language)

    Returns:
        Statistics summary with booking trends

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {}
        if venue_slug:
            params["venue_slug"] = venue_slug
        if start_date:
            params["start_date"] = parse_date_param(start_date)
        if end_date:
            params["end_date"] = parse_date_param(end_date)

        response = await api_client.get("/manager/statistics/", params=params)
        stats = response.data

        return format_manager_statistics(stats)
    except APIError as e:
        return handle_api_error(e, "statistics", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_statistics: {e}")
        return f"An error occurred while fetching statistics: {str(e)}"


@require_venue_access("venue_slug")
async def analyze_venue_performance(
    ctx: Context,
    venue_slug: str,
    period: str = "last_month",
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Analyze performance metrics for a single venue you manage.

    Use when the manager wants a combined view of stats and revenue for one
    venue. Requires manager role and venue access. venue_slug from
    list_my_venues. period: last_week, last_month, last_quarter, or last_year.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug (from list_my_venues)
        period: Analysis period (last_week, last_month, last_quarter, last_year)

    Returns:
        Comprehensive venue performance analysis

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        # Get venue statistics
        stats_response = await api_client.get(f"/manager/venues/{venue_slug}/statistics/")
        stats = stats_response.data

        # Get revenue
        revenue_response = await api_client.get(
            "/manager/revenue/",
            params={"venue_slug": venue_slug, "period": period},
        )
        revenue = revenue_response.data

        return format_venue_performance(venue_slug, stats, revenue, period)
    except APIError as e:
        return handle_api_error(e, "venue performance analysis", logger)
    except Exception as e:
        logger.error(f"Unexpected error in analyze_venue_performance: {e}")
        return f"An error occurred while analyzing venue performance: {str(e)}"


# Helper formatters


def format_revenue_report(revenue_data: Dict[str, Any]) -> str:
    """Format revenue report for display."""
    lines = ["**Revenue Report**"]

    # Total revenue
    if "total" in revenue_data:
        lines.append(f"\n💰 **Total Revenue:** €{revenue_data['total']}")

    # Period breakdown
    if "breakdown" in revenue_data:
        lines.append("\n**Breakdown:**")
        for period, amount in revenue_data["breakdown"].items():
            lines.append(f"  • {period}: €{amount}")

    # By venue
    if "by_venue" in revenue_data:
        lines.append("\n**By Venue:**")
        for venue, amount in revenue_data["by_venue"].items():
            lines.append(f"  • {venue}: €{amount}")

    # Comparison
    if "previous_period" in revenue_data:
        prev = revenue_data["previous_period"]
        current = revenue_data.get("total", 0)
        if prev > 0:
            change = ((current - prev) / prev) * 100
            trend = "📈" if change >= 0 else "📉"
            lines.append(f"\n{trend} **vs Previous Period:** {change:+.1f}%")

    # Pending payments
    if "pending" in revenue_data:
        lines.append(f"\n⏳ **Pending Payments:** €{revenue_data['pending']}")

    return "\n".join(lines)


def format_manager_statistics(stats: Dict[str, Any]) -> str:
    """Format manager statistics for display."""
    lines = ["**Statistics Summary**"]

    # Booking stats
    if "bookings" in stats:
        bookings = stats["bookings"]
        lines.append("\n📊 **Booking Statistics:**")
        if "total" in bookings:
            lines.append(f"  • Total Bookings: {bookings['total']}")
        if "confirmed" in bookings:
            lines.append(f"  • Confirmed: {bookings['confirmed']}")
        if "pending" in bookings:
            lines.append(f"  • Pending: {bookings['pending']}")
        if "cancelled" in bookings:
            lines.append(f"  • Cancelled: {bookings['cancelled']}")
        if "completed" in bookings:
            lines.append(f"  • Completed: {bookings['completed']}")

    # Revenue summary
    if "revenue" in stats:
        revenue = stats["revenue"]
        lines.append("\n💰 **Revenue:**")
        if "total" in revenue:
            lines.append(f"  • Total: €{revenue['total']}")
        if "average_booking" in revenue:
            lines.append(f"  • Average Booking: €{revenue['average_booking']}")

    # Occupancy
    if "occupancy" in stats:
        occupancy = stats["occupancy"]
        lines.append("\n📈 **Occupancy:**")
        if "rate" in occupancy:
            lines.append(f"  • Rate: {occupancy['rate']}%")
        if "peak_days" in occupancy:
            lines.append(f"  • Peak Days: {', '.join(occupancy['peak_days'])}")

    # Customer stats
    if "customers" in stats:
        customers = stats["customers"]
        lines.append("\n👥 **Customers:**")
        if "total" in customers:
            lines.append(f"  • Total Unique: {customers['total']}")
        if "returning" in customers:
            lines.append(f"  • Returning: {customers['returning']}")
        if "new" in customers:
            lines.append(f"  • New: {customers['new']}")

    # If stats is flat, use generic formatter
    if not any(key in stats for key in ["bookings", "revenue", "occupancy", "customers"]):
        return format_statistics(stats)

    return "\n".join(lines)


def format_venue_performance(
    venue_slug: str,
    stats: Dict[str, Any],
    revenue: Dict[str, Any],
    period: str,
) -> str:
    """Format venue performance analysis."""
    period_display = period.replace("_", " ").title()
    lines = [f"**Venue Performance Analysis: {venue_slug}**"]
    lines.append(f"*Period: {period_display}*")

    # Key metrics
    lines.append("\n**Key Metrics:**")

    # Bookings
    total_bookings = stats.get("total_bookings", stats.get("bookings", {}).get("total", "N/A"))
    lines.append(f"  📅 Total Bookings: {total_bookings}")

    # Revenue
    total_revenue = revenue.get("total", "N/A")
    lines.append(f"  💰 Total Revenue: €{total_revenue}")

    # Occupancy
    if "occupancy_rate" in stats:
        lines.append(f"  📊 Occupancy Rate: {stats['occupancy_rate']}%")

    # Average booking value
    if total_bookings != "N/A" and total_revenue != "N/A":
        try:
            avg = float(total_revenue) / float(total_bookings)
            lines.append(f"  💵 Average Booking Value: €{avg:.2f}")
        except (ValueError, ZeroDivisionError):
            # Safely ignore calculation errors (e.g., zero bookings or non-numeric values)
            # and omit average booking value from the report
            logger.debug(
                "Unable to compute average booking value for venue '%s' "
                "with total_revenue=%r, total_bookings=%r",
                venue_slug,
                total_revenue,
                total_bookings,
            )

    # Trends
    lines.append("\n**Trends:**")
    if "trend" in stats:
        trend = stats["trend"]
        if trend > 0:
            lines.append(f"  📈 Bookings are up {trend}% vs previous period")
        elif trend < 0:
            lines.append(f"  📉 Bookings are down {abs(trend)}% vs previous period")
        else:
            lines.append("  ➡️ Bookings are stable vs previous period")
    else:
        lines.append("  No trend data available")

    # Recommendations
    lines.append("\n**Recommendations:**")
    if "occupancy_rate" in stats and stats["occupancy_rate"] < 50:
        lines.append("  • Consider running promotions to increase bookings")
    if "peak_days" in stats:
        lines.append(f"  • Peak days: {', '.join(stats.get('peak_days', []))}")

    return "\n".join(lines)
