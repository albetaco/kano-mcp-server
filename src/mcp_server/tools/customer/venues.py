"""Customer tools for finding a venue."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.tools.customer.rendering import (
    render_venue,
    render_venue_filters,
    render_venue_search,
)
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def search_venues(
    ctx: Context,
    query: Optional[str] = None,
    area: Optional[str] = None,
    guests: Optional[int] = None,
    audience: Optional[str] = None,
    venue_types: Optional[List[str]] = None,
    amenities: Optional[List[str]] = None,
    space_type: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Search KanoParty venues by text, by area, or both.

    Use when the user looks for a place for a party ("playgrounds in
    Kifisia", "a venue with a pool for 20 kids"). Give query, area or both.
    Returns at most 10 venues, each with its slug, types, lowest prices, how
    it is booked and the link to its page on the site. With an area, venues
    near it are listed separately when few are inside it.

    A venue's address, phone and website are not shown, except the booking
    number of a venue that takes bookings by phone only. A booking or a quote
    request is made on the venue's page on the site, not through this server.
    Read the exact names for venue_types, amenities and space_type from
    list_venue_filters first.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        query: Text to look for in venue names and keywords
        area: Name of an area or municipality (e.g. "Kifisia"), as
            list_venue_filters lists them
        guests: Guests the venue must fit, 1 to 500. Checked against the
            capacity for children, or for adults when audience is "adults"
        audience: "kids" (default) or "adults". "adults" also limits the
            search to venues for adult parties
        venue_types: Venue type names from list_venue_filters
        amenities: Amenity names from list_venue_filters
        space_type: One space type name from list_venue_filters

    Returns:
        The venues that match, and venues near the area when few match

    Raises:
        PermissionError: If user is not authenticated
    """
    if not (query or "").strip() and not (area or "").strip():
        return "Give a query, an area or both. A search for nothing is not sent."

    try:
        params: Dict[str, Any] = {}
        if query:
            params["q"] = query
        if area:
            params["area"] = area
        if guests is not None:
            params["guests"] = guests
        if audience:
            params["audience"] = audience
        if venue_types:
            params["venue_types"] = ",".join(venue_types)
        if amenities:
            params["amenities"] = ",".join(amenities)
        if space_type:
            params["space_type"] = space_type

        response = await api_client.get("/venues/", params=params)
        return render_venue_search(response.data)
    except APIError as e:
        return handle_api_error(e, "venue search", logger)
    except Exception as e:
        logger.error(f"Unexpected error in search_venues: {e}")
        return f"An error occurred while searching for venues: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def list_venue_filters(
    ctx: Context,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List the names that customer_search_venues filters by.

    Use before a search that filters by venue type, space type, amenity or
    area, to read the exact names. The search matches a filter name as it is
    written here, so "pool" finds nothing when the amenity is called
    "Πισίνα". No parameters.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        Venue types, space types, amenities, areas and municipalities

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        response = await api_client.get("/venues/filters/")
        return render_venue_filters(response.data)
    except APIError as e:
        return handle_api_error(e, "venue filters", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_venue_filters: {e}")
        return f"An error occurred while listing venue filters: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_venue_details(
    ctx: Context,
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Describe one KanoParty venue.

    Use when the user wants to know more about a venue from the search:
    its description, age range, spaces with capacity and base fee, menus,
    services and how it is booked. Take the slug from
    customer_search_venues.

    The venue's address, phone and website are not shown. A venue that
    takes bookings by phone only shows its booking number. Other venues
    are booked, or asked for a quote, on their page on the site: the link
    is in the answer. For free dates use check_venue_availability.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue slug (from customer_search_venues)

    Returns:
        The venue's description, spaces, menus, services and booking link

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If the venue does not exist or is switched off
    """
    try:
        response = await api_client.get(f"/venues/{venue_slug}/")
        return render_venue(response.data)
    except NotFoundError:
        return f"Venue '{venue_slug}' not found."
    except APIError as e:
        return handle_api_error(e, "venue details", logger, f"Venue '{venue_slug}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_details: {e}")
        return f"An error occurred while fetching venue details: {str(e)}"
