"""FastMCP server entry point."""

import logging
import sys

from fastmcp import FastMCP

from mcp_server.config import settings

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
from mcp_server.tools.admin import analytics, bookings, quotes, users, venues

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


def main():
    """Run the MCP server."""
    logger.info(f"Starting {settings.server_name} v{settings.server_version}")
    logger.info(f"API Base URL: {settings.api_url}")
    mcp.run()


if __name__ == "__main__":
    main()
