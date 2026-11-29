"""FastMCP server entry point."""

import logging
from typing import Optional

from fastmcp import FastMCP
from fastmcp.server.auth import AuthProvider, RemoteAuthProvider
from mcp.types import ToolAnnotations
from pydantic import AnyHttpUrl
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp_server.auth.verifier import MobileAPITokenVerifier
from mcp_server.auth.visibility import PUBLIC, RoleToolFilter
from mcp_server.config import settings
from mcp_server.logging_config import setup_logging
from mcp_server.observability import init_observability, trace_tool
from mcp_server.tools.admin import analytics, bookings, quotes, users, venues
from mcp_server.tools.customer import availability as customer_availability
from mcp_server.tools.customer import bookings as customer_bookings
from mcp_server.tools.customer import profile as customer_profile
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

# Configure logging first (JSON or default)
setup_logging()

logger = logging.getLogger(__name__)

# Optional OpenTelemetry (no-op if disabled or not installed)
init_observability()

# Seconds a hosted server waits for calls in flight when it is told to stop.
GRACEFUL_SHUTDOWN_SECONDS = 10


def build_auth() -> Optional[AuthProvider]:
    """
    Choose how requests are authenticated.

    A stdio server has no HTTP requests: it serves one local user.

    A hosted server checks the bearer token of every request with the Mobile
    API. With KANOPARTY_OAUTH_ISSUER set it also tells MCP clients where
    users sign in: it publishes the protected resource metadata, and a 401
    points to that document.

    Returns:
        None for stdio mode, otherwise the token check, with the sign-in
        metadata around it when OAuth sign-in is configured

    Raises:
        ValueError: If OAuth sign-in is only half configured. The server
            would offer a sign-in that cannot finish.
    """
    if not settings.is_hosted:
        return None

    verifier = MobileAPITokenVerifier()
    if not settings.oauth_issuer:
        return verifier

    missing = [
        name
        for name, value in (
            ("KANOPARTY_PUBLIC_URL", settings.public_url),
            ("KANOPARTY_EXCHANGE_TOKEN", settings.exchange_token),
        )
        if not value
    ]
    if missing:
        raise ValueError(
            f"KANOPARTY_OAUTH_ISSUER is set, so {' and '.join(missing)} must be set too."
        )

    return RemoteAuthProvider(
        token_verifier=verifier,
        authorization_servers=[AnyHttpUrl(settings.oauth_issuer)],
        base_url=settings.public_url,
        resource_name=settings.server_name,
    )


# Initialize FastMCP server

# What each tool does to its environment. MCP clients read these hints to
# decide whether a call needs a person's approval, so a tool that only reads
# says so, and a tool that changes something never claims to only read.
READS = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
)
WRITES_SAFE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)
# Writes that cannot be taken back by the caller: a rejection, a deletion, a
# status change or a cancellation request.
WRITES_DESTRUCTIVE = ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=False)

mcp = FastMCP(settings.server_name, auth=build_auth())
mcp.add_middleware(RoleToolFilter())


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    """
    Answer the load balancer's health check.

    Needs no token and does not call the Mobile API, so an outage there does
    not take healthy tasks out of the load balancer.
    """
    return JSONResponse({"status": "ok"})


@mcp.tool(tags={PUBLIC}, annotations=READS)
@trace_tool("health_check")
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
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_user_by_email")(users.get_user_by_email)
)
mcp.tool(tags={"admin"}, annotations=READS)(trace_tool("list_users")(users.list_users))
mcp.tool(tags={"admin"}, annotations=READS)(trace_tool("get_user_details")(users.get_user_details))
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_user_statistics")(users.get_user_statistics)
)

# Venue Management Tools
mcp.tool(tags={"admin"}, annotations=READS)(trace_tool("list_venues")(venues.list_venues))
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_venue_details")(venues.get_venue_details)
)
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_venue_statistics")(venues.get_venue_statistics)
)
mcp.tool(tags={"admin"}, annotations=READS)(trace_tool("search_venues")(venues.search_venues))

# Booking Management Tools
mcp.tool(tags={"admin"}, annotations=READS)(trace_tool("list_bookings")(bookings.list_bookings))
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_booking_details")(bookings.get_booking_details)
)
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_booking_statistics")(bookings.get_booking_statistics)
)

# System Health & Analytics Tools
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("check_system_health")(analytics.check_system_health)
)
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_platform_statistics")(analytics.get_platform_statistics)
)

# Quote Request Management Tools
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("list_quote_requests")(quotes.list_quote_requests)
)
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_quote_request_details")(quotes.get_quote_request_details)
)
mcp.tool(tags={"admin"}, annotations=READS)(
    trace_tool("get_quote_request_statistics")(quotes.get_quote_request_statistics)
)

# Register manager tools (use unique names for tools that exist in other roles)
# Manager Venue Tools
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("list_my_venues")(manager_venues.list_my_venues)
)
mcp.tool(name="manager_get_venue_details", tags={"manager"}, annotations=READS)(
    trace_tool("manager_get_venue_details")(manager_venues.get_venue_details)
)
mcp.tool(tags={"manager"}, annotations=WRITES_SAFE)(
    trace_tool("update_venue")(manager_venues.update_venue)
)
mcp.tool(name="manager_get_venue_statistics", tags={"manager"}, annotations=READS)(
    trace_tool("manager_get_venue_statistics")(manager_venues.get_venue_statistics)
)
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("list_venue_spaces")(manager_venues.list_venue_spaces)
)
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("list_venue_services")(manager_venues.list_venue_services)
)

# Manager Booking Tools
mcp.tool(name="manager_list_bookings", tags={"manager"}, annotations=READS)(
    trace_tool("manager_list_bookings")(manager_bookings.list_bookings)
)
mcp.tool(name="manager_get_booking_details", tags={"manager"}, annotations=READS)(
    trace_tool("manager_get_booking_details")(manager_bookings.get_booking_details)
)
mcp.tool(tags={"manager"}, annotations=WRITES_DESTRUCTIVE)(
    trace_tool("update_booking_status")(manager_bookings.update_booking_status)
)
mcp.tool(tags={"manager"}, annotations=WRITES_SAFE)(
    trace_tool("create_quick_booking")(manager_bookings.create_quick_booking)
)
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("search_bookings")(manager_bookings.search_bookings)
)

# Manager Calendar & Availability Tools
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("get_calendar_events")(manager_calendar.get_calendar_events)
)
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("check_availability")(manager_calendar.check_availability)
)
mcp.tool(tags={"manager"}, annotations=WRITES_SAFE)(
    trace_tool("add_closure")(manager_calendar.add_closure)
)
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("list_discounts")(manager_calendar.list_discounts)
)

# Manager Revenue & Statistics Tools
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("get_revenue")(manager_revenue.get_revenue)
)
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("get_statistics")(manager_revenue.get_statistics)
)
mcp.tool(tags={"manager"}, annotations=READS)(
    trace_tool("analyze_venue_performance")(manager_revenue.analyze_venue_performance)
)

# Manager Notification Tools
mcp.tool(name="manager_list_notifications", tags={"manager"}, annotations=READS)(
    trace_tool("manager_list_notifications")(manager_notifications.list_notifications)
)
mcp.tool(name="manager_mark_notification_read", tags={"manager"}, annotations=WRITES_SAFE)(
    trace_tool("manager_mark_notification_read")(manager_notifications.mark_notification_read)
)

# Manager Quote Request Tools
mcp.tool(name="manager_list_quote_requests", tags={"manager"}, annotations=READS)(
    trace_tool("manager_list_quote_requests")(manager_quotes.list_quote_requests)
)
mcp.tool(name="manager_get_quote_request_details", tags={"manager"}, annotations=READS)(
    trace_tool("manager_get_quote_request_details")(manager_quotes.get_quote_request_details)
)

# Register partner tools (use unique names for tools that exist in other roles)
# Partner Quote Request Management Tools
mcp.tool(name="partner_list_quote_requests", tags={"partner"}, annotations=READS)(
    trace_tool("partner_list_quote_requests")(partner_quotes.list_quote_requests)
)
mcp.tool(name="partner_get_quote_request_details", tags={"partner"}, annotations=READS)(
    trace_tool("partner_get_quote_request_details")(partner_quotes.get_quote_request_details)
)
mcp.tool(tags={"partner"}, annotations=WRITES_SAFE)(
    trace_tool("accept_quote_request")(partner_quotes.accept_quote_request)
)
mcp.tool(tags={"partner"}, annotations=WRITES_DESTRUCTIVE)(
    trace_tool("reject_quote_request")(partner_quotes.reject_quote_request)
)
mcp.tool(name="partner_get_quote_request_statistics", tags={"partner"}, annotations=READS)(
    trace_tool("partner_get_quote_request_statistics")(partner_quotes.get_quote_request_statistics)
)

# Partner Service Management Tools
mcp.tool(tags={"partner"}, annotations=READS)(
    trace_tool("list_services")(partner_services.list_services)
)
mcp.tool(tags={"partner"}, annotations=READS)(
    trace_tool("get_service_details")(partner_services.get_service_details)
)
mcp.tool(tags={"partner"}, annotations=WRITES_SAFE)(
    trace_tool("create_service")(partner_services.create_service)
)
mcp.tool(tags={"partner"}, annotations=WRITES_SAFE)(
    trace_tool("update_service")(partner_services.update_service)
)
mcp.tool(tags={"partner"}, annotations=WRITES_DESTRUCTIVE)(
    trace_tool("delete_service")(partner_services.delete_service)
)

# Partner Notification Tools
mcp.tool(name="partner_list_notifications", tags={"partner"}, annotations=READS)(
    trace_tool("partner_list_notifications")(partner_notifications.list_notifications)
)
mcp.tool(name="partner_mark_notification_read", tags={"partner"}, annotations=WRITES_SAFE)(
    trace_tool("partner_mark_notification_read")(partner_notifications.mark_notification_read)
)

# Register customer tools (use unique names for tools that exist in other roles)
# Each customer tool calls an endpoint of the Mobile API that exists. A tool
# without one is not registered.
# Customer Venue Discovery Tools
mcp.tool(name="customer_search_venues", tags={"customer"}, annotations=READS)(
    trace_tool("customer_search_venues")(customer_venues.search_venues)
)
mcp.tool(tags={"customer"}, annotations=READS)(
    trace_tool("list_venue_filters")(customer_venues.list_venue_filters)
)
mcp.tool(name="customer_get_venue_details", tags={"customer"}, annotations=READS)(
    trace_tool("customer_get_venue_details")(customer_venues.get_venue_details)
)

# Customer Availability Checking Tools
mcp.tool(tags={"customer"}, annotations=READS)(
    trace_tool("check_venue_availability")(customer_availability.check_venue_availability)
)
mcp.tool(tags={"customer"}, annotations=READS)(
    trace_tool("check_multiple_venues_availability")(
        customer_availability.check_multiple_venues_availability
    )
)

# Customer Booking Tools
mcp.tool(tags={"customer"}, annotations=READS)(
    trace_tool("list_my_bookings")(customer_bookings.list_my_bookings)
)
mcp.tool(name="customer_get_booking_details", tags={"customer"}, annotations=READS)(
    trace_tool("customer_get_booking_details")(customer_bookings.get_booking_details)
)
mcp.tool(tags={"customer"}, annotations=WRITES_DESTRUCTIVE)(
    trace_tool("request_booking_cancellation")(customer_bookings.request_booking_cancellation)
)

# Customer Profile Tools
mcp.tool(tags={"customer"}, annotations=READS)(
    trace_tool("get_profile")(customer_profile.get_profile)
)
mcp.tool(tags={"customer"}, annotations=WRITES_SAFE)(
    trace_tool("update_profile")(customer_profile.update_profile)
)


def build_http_app() -> Starlette:
    """
    Build the ASGI application for hosted mode.

    The app is stateless and answers with plain JSON. It keeps no session, so
    any task behind the load balancer can answer any request, and no response
    stream stays open long enough for a proxy to cut it.

    Returns:
        Starlette application that serves the MCP endpoint and /health
    """
    return mcp.http_app(path=settings.http_path, stateless_http=True, json_response=True)


def main():
    """Run the MCP server."""
    logger.info(f"Starting {settings.server_name} v{settings.server_version}")
    logger.info(f"API Base URL: {settings.api_url}")
    if not settings.is_hosted:
        mcp.run()
        return

    logger.info(f"Serving HTTP on {settings.http_host}:{settings.http_port}{settings.http_path}")
    mcp.run(
        transport="http",
        host=settings.http_host,
        port=settings.http_port,
        path=settings.http_path,
        stateless_http=True,
        json_response=True,
        uvicorn_config={"timeout_graceful_shutdown": GRACEFUL_SHUTDOWN_SECONDS},
    )


if __name__ == "__main__":
    main()
