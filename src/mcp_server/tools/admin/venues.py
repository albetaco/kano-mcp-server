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
    List venues by name, with optional filters.

    Use when the admin wants to browse venues or find them by name, address
    or manager. Deleted venues are not listed; inactive ones are. Each line
    shows the slug that get_venue_details takes. Requires admin role. A
    service token needs the admin:pii scope to use manager_email.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        search: Part of a venue name or address
        location: Part of an address, for example a city
        manager_email: Email of a user; lists the venues that user manages
        page: Page number, starting at 1
        page_size: Results per page (30 by default, 100 at most)

    Returns:
        Venues with name, slug, address and state, and the total count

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
    Get one venue by slug.

    Use when the admin needs a venue's address, state (active, registered),
    contact phone, website, spaces and number of bookings. Take the slug
    from list_venues or search_venues. For booking figures use
    get_venue_statistics. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug, for example "party-palace"

    Returns:
        Venue details. The phone reads "***" when the caller may not see
        personal data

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
    Get booking figures for one venue, or venue counts for the platform.

    With a venue_slug: bookings, booking value, commission, fees and quote
    requests of that venue for this year so far. Booking value is what
    customers pay; commission and fees are the platform's share.

    Without a venue_slug: how many venues exist, are active, are registered,
    are new this year and had a booking this year.

    Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Optional venue slug (from list_venues)

    Returns:
        Figures for the venue, or venue counts for the platform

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
    Search venues with a free-text query.

    Use when the admin describes venues in words, for example "venues in
    Athens" or "Party Palace". The query is split into a location and name
    words, and list_venues does the search. To filter by manager, call
    list_venues with manager_email instead. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        query: Free text, for example "venues in Athens"

    Returns:
        Matching venues with name, slug, address and state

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
