"""Manager venue management tools."""

import logging
from typing import Any, Dict, List, Optional

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role, require_venue_access
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics, format_venue, format_venue_list

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def list_my_venues(
    context: Dict[str, Any],
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List venues managed by the current user.

    Args:
        context: MCP context (contains authentication token)

    Returns:
        List of venues managed by the user

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        response = await api_client.get("/manager/venues/")
        venues = response.data.get("results", response.data.get("venues", []))

        if not venues:
            return "You don't have any venues assigned to manage."

        return format_venue_list(venues)
    except APIError as e:
        return handle_api_error(e, "venue listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_my_venues: {e}")
        return f"An error occurred while listing venues: {str(e)}"


@require_venue_access("venue_slug")
async def get_venue_details(
    context: Dict[str, Any],
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a venue you manage.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Venue slug identifier

    Returns:
        Detailed venue information

    Raises:
        PermissionError: If user doesn't have access to the venue
        NotFoundError: If venue is not found
    """
    try:
        response = await api_client.get(f"/manager/venues/{venue_slug}/")
        venue_data = response.data

        return format_venue_detailed(venue_data)
    except NotFoundError:
        return f"Venue '{venue_slug}' not found."
    except APIError as e:
        return handle_api_error(e, "venue details", logger, f"Venue '{venue_slug}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_details: {e}")
        return f"An error occurred while fetching venue details: {str(e)}"


@require_venue_access("venue_slug")
async def update_venue(
    context: Dict[str, Any],
    venue_slug: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Update venue information.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Venue slug identifier
        name: New venue name (optional)
        description: New venue description (optional)
        phone: New phone number (optional)
        email: New email address (optional)

    Returns:
        Updated venue information

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        update_data = {}
        if name:
            update_data["name"] = name
        if description:
            update_data["description"] = description
        if phone:
            update_data["phone"] = phone
        if email:
            update_data["email"] = email

        if not update_data:
            return "No updates provided. Please specify at least one field to update."

        response = await api_client.patch(f"/manager/venues/{venue_slug}/", data=update_data)
        venue_data = response.data

        return f"Venue updated successfully.\n\n{format_venue_detailed(venue_data)}"
    except APIError as e:
        return handle_api_error(e, "venue update", logger)
    except Exception as e:
        logger.error(f"Unexpected error in update_venue: {e}")
        return f"An error occurred while updating venue: {str(e)}"


@require_venue_access("venue_slug")
async def get_venue_statistics(
    context: Dict[str, Any],
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get performance metrics for a venue.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Venue slug identifier

    Returns:
        Venue performance metrics (bookings, revenue, ratings)

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        response = await api_client.get(f"/manager/venues/{venue_slug}/statistics/")
        stats = response.data

        return format_statistics(stats)
    except APIError as e:
        return handle_api_error(e, "venue statistics", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_statistics: {e}")
        return f"An error occurred while fetching venue statistics: {str(e)}"


@require_venue_access("venue_slug")
async def list_venue_spaces(
    context: Dict[str, Any],
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List all spaces for a venue.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Venue slug identifier

    Returns:
        List of spaces with their details

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        response = await api_client.get(f"/manager/venues/{venue_slug}/spaces/")
        spaces = response.data.get("results", response.data.get("spaces", []))

        if not spaces:
            return f"No spaces found for venue '{venue_slug}'."

        return format_space_list(spaces)
    except APIError as e:
        return handle_api_error(e, "space listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_venue_spaces: {e}")
        return f"An error occurred while listing spaces: {str(e)}"


@require_venue_access("venue_slug")
async def list_venue_services(
    context: Dict[str, Any],
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List all services for a venue.

    Args:
        context: MCP context (contains authentication token)
        venue_slug: Venue slug identifier

    Returns:
        List of services with their details

    Raises:
        PermissionError: If user doesn't have access to the venue
    """
    try:
        response = await api_client.get(f"/manager/venues/{venue_slug}/services/")
        services = response.data.get("results", response.data.get("services", []))

        if not services:
            return f"No services found for venue '{venue_slug}'."

        return format_service_list(services)
    except APIError as e:
        return handle_api_error(e, "service listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_venue_services: {e}")
        return f"An error occurred while listing services: {str(e)}"


# Helper formatters specific to manager tools


def format_venue_detailed(venue_data: Dict[str, Any]) -> str:
    """Format detailed venue data for display."""
    lines = []
    lines.append(f"**Venue:** {venue_data.get('name', 'N/A')}")

    if "slug" in venue_data:
        lines.append(f"**Slug:** {venue_data['slug']}")

    if "address" in venue_data:
        lines.append(f"**Address:** {venue_data['address']}")

    if "phone" in venue_data:
        lines.append(f"**Phone:** {venue_data['phone']}")

    if "email" in venue_data:
        lines.append(f"**Email:** {venue_data['email']}")

    if "description" in venue_data:
        desc = venue_data["description"]
        if len(desc) > 200:
            desc = desc[:200] + "..."
        lines.append(f"**Description:** {desc}")

    if "status" in venue_data:
        lines.append(f"**Status:** {venue_data['status']}")

    # Add spaces count if available
    if "spaces" in venue_data:
        spaces = venue_data["spaces"]
        if isinstance(spaces, list):
            lines.append(f"**Spaces:** {len(spaces)}")

    # Add services count if available
    if "services" in venue_data:
        services = venue_data["services"]
        if isinstance(services, list):
            lines.append(f"**Services:** {len(services)}")

    return "\n".join(lines)


def format_space_list(spaces: List[Dict[str, Any]]) -> str:
    """Format list of spaces for display."""
    if not spaces:
        return "No spaces found."

    lines = ["**Spaces:**"]
    for i, space in enumerate(spaces, 1):
        lines.append(f"\n{i}. **{space.get('name', 'N/A')}**")
        if "capacity" in space:
            lines.append(f"   Capacity: {space['capacity']}")
        if "price" in space:
            lines.append(f"   Price: €{space['price']}")
        if "description" in space:
            desc = space["description"]
            if len(desc) > 100:
                desc = desc[:100] + "..."
            lines.append(f"   Description: {desc}")

    return "\n".join(lines)


def format_service_list(services: List[Dict[str, Any]]) -> str:
    """Format list of services for display."""
    if not services:
        return "No services found."

    lines = ["**Services:**"]
    for i, service in enumerate(services, 1):
        lines.append(f"\n{i}. **{service.get('name', 'N/A')}**")
        if "price" in service:
            lines.append(f"   Price: €{service['price']}")
        if "description" in service:
            desc = service["description"]
            if len(desc) > 100:
                desc = desc[:100] + "..."
            lines.append(f"   Description: {desc}")

    return "\n".join(lines)
