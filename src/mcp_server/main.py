"""FastMCP server entry point."""

import logging
import sys

from fastmcp import FastMCP

from mcp_server.config import settings
from mcp_server.tools.admin import analytics, bookings, quotes, users, venues
from mcp_server.tools.customer import availability as customer_availability
from mcp_server.tools.customer import bookings as customer_bookings
from mcp_server.tools.customer import profile as customer_profile
from mcp_server.tools.customer import support as customer_support
from mcp_server.tools.customer import venues as customer_venues
from mcp_server.tools.manager import bookings as manager_bookings
from mcp_server.tools.manager import calendar as manager_calendar
from mcp_server.tools.manager import notifications as manager_notifications
from mcp_server.tools.manager import quotes as manager_quotes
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
    Check if the MCP server is running and ready to handle requests.

    Use when the user or system wants to verify the server is up (e.g. after
    startup or for monitoring). No authentication required.

    Returns:
        Health status message confirming the server is ready.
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

# Register manager tools (use unique names for tools that exist in other roles)
# Manager Venue Tools
mcp.tool()(manager_venues.list_my_venues)
mcp.tool(name="manager_get_venue_details")(manager_venues.get_venue_details)
mcp.tool()(manager_venues.update_venue)
mcp.tool(name="manager_get_venue_statistics")(manager_venues.get_venue_statistics)
mcp.tool()(manager_venues.list_venue_spaces)
mcp.tool()(manager_venues.list_venue_services)

# Manager Booking Tools
mcp.tool(name="manager_list_bookings")(manager_bookings.list_bookings)
mcp.tool(name="manager_get_booking_details")(manager_bookings.get_booking_details)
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
mcp.tool(name="manager_list_notifications")(manager_notifications.list_notifications)
mcp.tool(name="manager_mark_notification_read")(manager_notifications.mark_notification_read)

# Manager Quote Request Tools
mcp.tool(name="manager_list_quote_requests")(manager_quotes.list_quote_requests)
mcp.tool(name="manager_get_quote_request_details")(manager_quotes.get_quote_request_details)

# Register partner tools (use unique names for tools that exist in other roles)
# Partner Quote Request Management Tools
mcp.tool(name="partner_list_quote_requests")(partner_quotes.list_quote_requests)
mcp.tool(name="partner_get_quote_request_details")(partner_quotes.get_quote_request_details)
mcp.tool()(partner_quotes.accept_quote_request)
mcp.tool()(partner_quotes.reject_quote_request)
mcp.tool(name="partner_get_quote_request_statistics")(partner_quotes.get_quote_request_statistics)

# Partner Service Management Tools
mcp.tool()(partner_services.list_services)
mcp.tool()(partner_services.get_service_details)
mcp.tool()(partner_services.create_service)
mcp.tool()(partner_services.update_service)
mcp.tool()(partner_services.delete_service)

# Partner Notification Tools
mcp.tool(name="partner_list_notifications")(partner_notifications.list_notifications)
mcp.tool(name="partner_mark_notification_read")(partner_notifications.mark_notification_read)

# Register customer tools (use unique names for tools that exist in other roles)
# Customer Venue Discovery Tools
mcp.tool(name="customer_search_venues")(customer_venues.search_venues)
mcp.tool()(customer_venues.filter_venues)
mcp.tool(name="customer_get_venue_details")(customer_venues.get_venue_details)
mcp.tool()(customer_venues.get_venue_recommendations)

# Customer Availability Checking Tools
mcp.tool()(customer_availability.check_venue_availability)
mcp.tool()(customer_availability.get_available_time_slots)
mcp.tool()(customer_availability.check_space_availability)
mcp.tool()(customer_availability.check_multiple_venues_availability)

# Customer Booking Management Tools
mcp.tool()(customer_bookings.list_my_bookings)
mcp.tool(name="customer_get_booking_details")(customer_bookings.get_booking_details)
mcp.tool()(customer_bookings.cancel_booking)
mcp.tool()(customer_bookings.get_booking_history)
mcp.tool()(customer_bookings.get_booking_reminders)

# Customer Profile Management Tools
mcp.tool()(customer_profile.get_profile)
mcp.tool()(customer_profile.update_profile)
mcp.tool()(customer_profile.get_account_settings)

# Customer Support & Information Tools
mcp.tool()(customer_support.get_faq_answers)
mcp.tool()(customer_support.get_contact_information)
mcp.tool()(customer_support.get_platform_information)


def main():
    """Run the MCP server."""
    logger.info(f"Starting {settings.server_name} v{settings.server_version}")
    logger.info(f"API Base URL: {settings.api_url}")
    mcp.run()


if __name__ == "__main__":
    main()
