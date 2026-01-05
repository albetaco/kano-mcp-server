"""FastMCP server entry point."""

import logging
import sys

from fastmcp import FastMCP

from mcp_server.config import settings
from mcp_server.tools.admin import analytics, bookings, quotes, users, venues
from mcp_server.tools.manager import bookings as manager_bookings
from mcp_server.tools.manager import calendar as manager_calendar
from mcp_server.tools.manager import notifications as manager_notifications
from mcp_server.tools.manager import revenue as manager_revenue
from mcp_server.tools.manager import venues as manager_venues
from mcp_server.tools.partner import notifications as partner_notifications
from mcp_server.tools.partner import quotes as partner_quotes
from mcp_server.tools.partner import services as partner_services

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP(settings.server_name)


@mcp.tool()
async def health_check() -> str:
    """
    Check if the MCP server is running.

    Returns:
        Health status message
    """
    return "MCP Server is running and ready to process requests."


# Register admin tools
# User Management Tools
mcp.tool()(users.get_user_by_email)
mcp.tool()(users.list_users)
mcp.tool()(users.get_user_details)
mcp.tool()(users.get_user_statistics)

# Venue Management Tools
mcp.tool()(venues.list_venues)
mcp.tool()(venues.get_venue_details)
mcp.tool()(venues.get_venue_statistics)
mcp.tool()(venues.search_venues)

# Booking Management Tools
mcp.tool()(bookings.list_bookings)
mcp.tool()(bookings.get_booking_details)
mcp.tool()(bookings.get_booking_statistics)
mcp.tool()(bookings.get_payment_transactions)

# System Health & Analytics Tools
mcp.tool()(analytics.check_system_health)
mcp.tool()(analytics.get_platform_statistics)
mcp.tool()(analytics.get_api_errors)
mcp.tool()(analytics.generate_platform_report)

# Quote Request Management Tools
mcp.tool()(quotes.list_quote_requests)
mcp.tool()(quotes.get_quote_request_details)
mcp.tool()(quotes.get_quote_request_statistics)

# Register manager tools
# Manager Venue Tools
mcp.tool()(manager_venues.list_my_venues)
mcp.tool()(manager_venues.get_venue_details)
mcp.tool()(manager_venues.update_venue)
mcp.tool()(manager_venues.get_venue_statistics)
mcp.tool()(manager_venues.list_venue_spaces)
mcp.tool()(manager_venues.list_venue_services)

# Manager Booking Tools
mcp.tool()(manager_bookings.list_bookings)
mcp.tool()(manager_bookings.get_booking_details)
mcp.tool()(manager_bookings.update_booking_status)
mcp.tool()(manager_bookings.create_quick_booking)
mcp.tool()(manager_bookings.search_bookings)

# Manager Calendar & Availability Tools
mcp.tool()(manager_calendar.get_calendar_events)
mcp.tool()(manager_calendar.check_availability)
mcp.tool()(manager_calendar.add_closure)
mcp.tool()(manager_calendar.list_discounts)

# Manager Revenue & Statistics Tools
mcp.tool()(manager_revenue.get_revenue)
mcp.tool()(manager_revenue.get_statistics)
mcp.tool()(manager_revenue.analyze_venue_performance)

# Manager Notification Tools
mcp.tool()(manager_notifications.list_notifications)
mcp.tool()(manager_notifications.mark_notification_read)

# Register partner tools
# Partner Quote Request Management Tools
mcp.tool()(partner_quotes.list_quote_requests)
mcp.tool()(partner_quotes.get_quote_request_details)
mcp.tool()(partner_quotes.accept_quote_request)
mcp.tool()(partner_quotes.reject_quote_request)
mcp.tool()(partner_quotes.get_quote_request_statistics)

# Partner Service Management Tools
mcp.tool()(partner_services.list_services)
mcp.tool()(partner_services.get_service_details)
mcp.tool()(partner_services.create_service)
mcp.tool()(partner_services.update_service)
mcp.tool()(partner_services.delete_service)

# Partner Notification Tools
mcp.tool()(partner_notifications.list_notifications)
mcp.tool()(partner_notifications.mark_notification_read)


def main():
    """Run the MCP server."""
    logger.info(f"Starting {settings.server_name} v{settings.server_version}")
    logger.info(f"API Base URL: {settings.api_url}")
    mcp.run()


if __name__ == "__main__":
    main()
