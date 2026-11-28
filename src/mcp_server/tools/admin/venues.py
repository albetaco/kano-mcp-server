"""Admin venue management tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.tools.admin.rendering import render_venue, render_venues
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
from mcp_server.utils.parsers import parse_search_query

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def list_venues(
    ctx: Context,
    search: Optional[str] = None,
    location: Optional[str] = None,
    manager_email: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List all venues on the platform with optional filters.

    Use when the admin needs to see every venue, find venues by name/location,
    or filter by manager email. Requires admin role. Context: no prior data
    needed; use get_venue_details with a venue_slug from results for details.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        search: Search term (venue name)
        location: Filter by location (city, area)
        manager_email: Filter by manager email address
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        List of venues with basic information (name, slug, location)

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if search:
            params["search"] = search
        if location:
            params["location"] = location
        if manager_email:
            params["manager_email"] = manager_email
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/admin/venues/", params=params)
        venues = response.data.get("venues", [])

        if not venues:
            return "No venues found matching the criteria."

        return render_venues(response.data)
    except APIError as e:
        return handle_api_error(
            e,
            "venue listing",
            logger,
            "Venue listing endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_venues: {e}")
        return f"An error occurred while listing venues: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_venue_details(
    ctx: Context,
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about any venue by slug (admin view).

    Use when the admin needs full venue data: spaces, services, bookings,
    revenue. Requires admin role. Context: venue_slug from list_venues or
    search_venues (e.g. "sunset-hall").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug identifier (URL-friendly, e.g. from list_venues)

    Returns:
        Detailed venue information including spaces, services, bookings, revenue

    Raises:
        NotFoundError: If venue is not found
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(f"/admin/venues/{venue_slug}/")
        return render_venue(response.data.get("venue", {}))
    except NotFoundError:
        return f"Venue with slug '{venue_slug}' not found."
    except APIError as e:
        return handle_api_error(
            e,
            "venue details",
            logger,
            f"Venue with slug '{venue_slug}' not found.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_details: {e}")
        return f"An error occurred while fetching venue details: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_venue_statistics(
    ctx: Context,
    venue_slug: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get venue performance metrics for one venue or platform-wide.

    Use when the admin wants performance stats: omit venue_slug for
    platform-wide metrics, or pass a slug for a single venue. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Optional venue slug; if omitted, returns platform-wide statistics

    Returns:
        Venue performance metrics (bookings, revenue, etc.)

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        endpoint = "/admin/venues/statistics/"
        if venue_slug:
            endpoint = f"/admin/venues/{venue_slug}/statistics/"

        response = await api_client.get(endpoint)
        stats = response.data.get("statistics", response.data)

        return format_statistics(stats)
    except APIError as e:
        return handle_api_error(
            e,
            "venue statistics",
            logger,
            "Venue statistics endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_statistics: {e}")
        return f"An error occurred while fetching venue statistics: {str(e)}"


@require_role([UserRoles.ADMIN])
async def search_venues(
    ctx: Context,
    query: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Search venues by name, location, or manager (natural language).

    Use when the admin describes what they want in free text (e.g. "venues in
    Athens managed by john@example.com"). Delegates to list_venues with parsed
    filters. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        query: Search query—natural language (e.g. "Athens", "kids party venue")

    Returns:
        List of matching venues

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # Parse search query
        search_params = parse_search_query(query)

        # Use list_venues with parsed parameters
        # Words such as "venues" describe what is searched, not a venue name.
        keywords = " ".join(
            word
            for word in (search_params.get("keywords") or "").split()
            if word.lower() not in ("venue", "venues")
        )
        location = search_params.get("location")
        if not keywords and not location:
            keywords = query

        # The decorator of list_venues provides its own API client and profile.
        return await list_venues(
            ctx=ctx,
            search=keywords or None,
            location=location,
        )
    except Exception as e:
        logger.error(f"Unexpected error in search_venues: {e}")
        return f"An error occurred while searching venues: {str(e)}"
