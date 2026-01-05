"""Admin venue management tools."""

import logging
from typing import Any, Dict, Optional

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.formatters import format_error_message, format_venue, format_venue_list
from mcp_server.utils.parsers import parse_search_query

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def list_venues(
    context: Dict[str, Any],
    search: Optional[str] = None,
    location: Optional[str] = None,
    manager_email: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List all venues with filtering options.

    Args:
        context: MCP context (contains authentication token)
        search: Search term (venue name)
        location: Filter by location
        manager_email: Filter by manager email
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of venues with basic information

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

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/venues/", params=params)
        venues = response.data.get("results", response.data.get("venues", []))

        if not venues:
            return "No venues found matching the criteria."

        return format_venue_list(venues)
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return "Venue listing endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error listing venues: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in list_venues: {e}")
        return f"An error occurred while listing venues: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_venue_details(
    context: Dict[str, Any],
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed venue information.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Venue slug identifier

    Returns:
        Detailed venue information including spaces, services, bookings, revenue

    Raises:
        NotFoundError: If venue is not found
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(f"/admin/venues/{venue_slug}/")
        venue_data = response.data

        return format_venue(venue_data)
    except NotFoundError:
        return f"Venue with slug '{venue_slug}' not found."
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return f"Venue with slug '{venue_slug}' not found."
        logger.error(f"Error fetching venue details: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_details: {e}")
        return f"An error occurred while fetching venue details: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_venue_statistics(
    context: Dict[str, Any],
    venue_slug: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get venue performance metrics.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Optional venue slug (if not provided, returns platform-wide stats)

    Returns:
        Venue performance metrics

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        endpoint = "/admin/venues/statistics/"
        if venue_slug:
            endpoint = f"/admin/venues/{venue_slug}/statistics/"

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(endpoint)
        stats = response.data

        from mcp_server.utils.formatters import format_statistics

        return format_statistics(stats)
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return "Venue statistics endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error fetching venue statistics: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_statistics: {e}")
        return f"An error occurred while fetching venue statistics: {str(e)}"


@require_role([UserRoles.ADMIN])
async def search_venues(
    context: Dict[str, Any],
    query: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Search venues by name, location, or manager.

    Args:
        context: MCP context (contains authentication token)
        query: Search query (natural language supported)

    Returns:
        List of matching venues

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # Parse search query
        search_params = parse_search_query(query)

        # Use list_venues with parsed parameters
        return await list_venues(
            context,
            search=search_params.get("keywords", query),
            location=search_params.get("location"),
            api_client=api_client,
            user_profile=user_profile,
        )
    except Exception as e:
        logger.error(f"Unexpected error in search_venues: {e}")
        return f"An error occurred while searching venues: {str(e)}"
