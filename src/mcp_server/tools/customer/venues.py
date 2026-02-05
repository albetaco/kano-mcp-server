"""Customer venue discovery and search tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def search_venues(
    ctx: Context,
    query: Optional[str] = None,
    location: Optional[str] = None,
    venue_type: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Search for venues by name, location, or features.

    Use when the user wants to find venues (e.g. "party venues in Athens",
    "kids birthday places"). Prefer this over filter_venues when the user gives
    free-text search; use filter_venues when they specify capacity, price, etc.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        query: Search query (venue name, keyword, or feature)
        location: Location to search in (city, area, or address)
        venue_type: Type of venue (kids_party, corporate, wedding, etc.)
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of venues matching the search criteria

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params = {}
        if query:
            params["search"] = query
        if location:
            params["location"] = location
        if venue_type:
            params["venue_type"] = venue_type
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/venues/", params=params)
        venues = response.data.get("results", response.data.get("venues", []))

        if not venues:
            return "No venues found matching your search criteria."

        return format_venue_search_results(venues, query, location)
    except APIError as e:
        return handle_api_error(e, "venue search", logger)
    except Exception as e:
        logger.error(f"Unexpected error in search_venues: {e}")
        return f"An error occurred while searching for venues: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def filter_venues(
    ctx: Context,
    min_capacity: Optional[int] = None,
    max_capacity: Optional[int] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None,
    amenities: Optional[str] = None,
    venue_type: Optional[str] = None,
    price_range: Optional[str] = None,
    location: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Filter venues by capacity, age, amenities, price range, or location.

    Use when the user specifies concrete criteria (e.g. "for 20 people",
    "budget venues", "with pool"). For free-text search use search_venues.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        min_capacity: Minimum guest capacity
        max_capacity: Maximum guest capacity
        min_age: Minimum recommended age
        max_age: Maximum recommended age
        amenities: Comma-separated list of required amenities
        venue_type: Type of venue (kids_party, corporate, wedding)
        price_range: Price range (budget, moderate, premium)
        location: Location to filter by
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of venues matching the filter criteria

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params = {}
        if min_capacity:
            params["min_capacity"] = min_capacity
        if max_capacity:
            params["max_capacity"] = max_capacity
        if min_age:
            params["min_age"] = min_age
        if max_age:
            params["max_age"] = max_age
        if amenities:
            params["amenities"] = amenities
        if venue_type:
            params["venue_type"] = venue_type
        if price_range:
            params["price_range"] = price_range
        if location:
            params["location"] = location
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/venues/", params=params)
        venues = response.data.get("results", response.data.get("venues", []))

        if not venues:
            return "No venues found matching your filter criteria."

        return format_venue_filter_results(venues, params)
    except APIError as e:
        return handle_api_error(e, "venue filtering", logger)
    except Exception as e:
        logger.error(f"Unexpected error in filter_venues: {e}")
        return f"An error occurred while filtering venues: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_venue_details(
    ctx: Context,
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a specific venue by its slug.

    Use when the user has a venue in mind (from search or a link) and wants
    description, spaces, pricing, or photos. venue_slug is URL-friendly
    (e.g. "sunset-hall").

    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: The venue's unique slug identifier (e.g. from search results)

    Returns:
        Detailed venue information including description, photos, spaces, and pricing

    Raises:
        PermissionError: If user is not authenticated
        NotFoundError: If venue is not found
    """
    try:
        response = await api_client.get(f"/venues/{venue_slug}/")
        venue = response.data

        return format_venue_details(venue)
    except NotFoundError:
        return f"Venue '{venue_slug}' not found."
    except APIError as e:
        return handle_api_error(e, "venue details", logger, f"Venue '{venue_slug}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_details: {e}")
        return f"An error occurred while fetching venue details: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_venue_recommendations(
    ctx: Context,
    event_type: Optional[str] = None,
    guest_count: Optional[int] = None,
    child_age: Optional[int] = None,
    location: Optional[str] = None,
    budget: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get venue recommendations based on event type, guests, age, location, or budget.

    Use when the user describes what they need (e.g. "birthday for 15 kids in
    Athens", "corporate event for 50") and wants suggested venues rather than
    a raw search.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        event_type: Type of event (birthday, party, corporate)
        guest_count: Expected number of guests
        child_age: Age of child (for kids parties)
        location: Preferred location
        budget: Budget range (budget, moderate, premium)

    Returns:
        List of recommended venues with reasons

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params = {}
        if event_type:
            params["event_type"] = event_type
        if guest_count:
            params["guest_count"] = guest_count
        if child_age:
            params["child_age"] = child_age
        if location:
            params["location"] = location
        if budget:
            params["budget"] = budget

        response = await api_client.get("/venues/recommendations/", params=params)
        recommendations = response.data.get("results", response.data.get("recommendations", []))

        if not recommendations:
            # Fallback to regular search if no recommendations endpoint
            response = await api_client.get("/venues/", params=params)
            recommendations = response.data.get("results", response.data.get("venues", []))

        if not recommendations:
            return "No venue recommendations found for your preferences."

        return format_venue_recommendations(recommendations, params)
    except APIError as e:
        return handle_api_error(e, "venue recommendations", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_venue_recommendations: {e}")
        return f"An error occurred while getting recommendations: {str(e)}"


# Helper formatters


def format_venue_search_results(
    venues: List[Dict[str, Any]], query: Optional[str], location: Optional[str]
) -> str:
    """Format venue search results for display."""
    lines = ["**Venue Search Results**"]

    if query:
        lines.append(f"*Search: {query}*")
    if location:
        lines.append(f"*Location: {location}*")

    lines.append(f"\nFound {len(venues)} venue(s):\n")

    for i, venue in enumerate(venues, 1):
        lines.append(f"{i}. **{venue.get('name', 'N/A')}**")

        if "address" in venue:
            lines.append(f"   📍 {venue['address']}")

        if "venue_type" in venue:
            lines.append(f"   🏷️ Type: {venue['venue_type']}")

        if "capacity" in venue:
            lines.append(f"   👥 Capacity: up to {venue['capacity']} guests")

        if "rating" in venue:
            lines.append(f"   ⭐ Rating: {venue['rating']}")

        if "price_range" in venue:
            lines.append(f"   💰 Price: {venue['price_range']}")

        if "slug" in venue:
            lines.append(f"   🔗 Use get_venue_details('{venue['slug']}') for more info")

    return "\n".join(lines)


def format_venue_filter_results(venues: List[Dict[str, Any]], filters: Dict[str, Any]) -> str:
    """Format filtered venue results for display."""
    lines = ["**Filtered Venues**"]

    # Show active filters
    filter_desc = []
    if filters.get("min_capacity") or filters.get("max_capacity"):
        cap_str = f"{filters.get('min_capacity', 0)}-{filters.get('max_capacity', '∞')} guests"
        filter_desc.append(f"Capacity: {cap_str}")
    if filters.get("venue_type"):
        filter_desc.append(f"Type: {filters['venue_type']}")
    if filters.get("location"):
        filter_desc.append(f"Location: {filters['location']}")

    if filter_desc:
        lines.append(f"*Filters: {', '.join(filter_desc)}*")

    lines.append(f"\nFound {len(venues)} venue(s):\n")

    for i, venue in enumerate(venues, 1):
        lines.append(f"{i}. **{venue.get('name', 'N/A')}**")

        if "address" in venue:
            lines.append(f"   📍 {venue['address']}")

        if "capacity" in venue:
            lines.append(f"   👥 Capacity: {venue['capacity']}")

        if "amenities" in venue and venue["amenities"]:
            amenities_list = venue["amenities"]
            if isinstance(amenities_list, list):
                lines.append(f"   ✨ Amenities: {', '.join(amenities_list[:5])}")

        if "slug" in venue:
            lines.append(f"   🔗 Use get_venue_details('{venue['slug']}') for more info")

    return "\n".join(lines)


def format_venue_details(venue: Dict[str, Any]) -> str:
    """Format detailed venue information for display."""
    lines = []

    # Header
    lines.append(f"**{venue.get('name', 'N/A')}**")

    if "rating" in venue:
        lines.append(f"⭐ Rating: {venue['rating']}")

    # Basic info
    lines.append("\n**Basic Information:**")
    if "address" in venue:
        lines.append(f"  📍 Address: {venue['address']}")
    if "phone" in venue:
        lines.append(f"  📞 Phone: {venue['phone']}")
    if "email" in venue:
        lines.append(f"  ✉️ Email: {venue['email']}")
    if "website" in venue:
        lines.append(f"  🌐 Website: {venue['website']}")

    # Capacity and age
    if "capacity" in venue or "min_age" in venue or "max_age" in venue:
        lines.append("\n**Capacity & Age Range:**")
        if "capacity" in venue:
            lines.append(f"  👥 Maximum Capacity: {venue['capacity']} guests")
        if "min_age" in venue or "max_age" in venue:
            age_range = f"{venue.get('min_age', 0)}-{venue.get('max_age', '∞')} years"
            lines.append(f"  🎂 Age Range: {age_range}")

    # Description
    if "description" in venue:
        desc = venue["description"]
        if len(desc) > 400:
            desc = desc[:400] + "..."
        lines.append(f"\n**Description:**\n{desc}")

    # Spaces
    if "spaces" in venue and venue["spaces"]:
        lines.append("\n**Available Spaces:**")
        for space in venue["spaces"][:5]:
            space_name = space.get("name", "N/A")
            space_capacity = space.get("capacity", "N/A")
            space_price = space.get("price", "N/A")
            lines.append(f"  • {space_name} (capacity: {space_capacity}, from €{space_price})")

    # Services
    if "services" in venue and venue["services"]:
        lines.append("\n**Services:**")
        for service in venue["services"][:5]:
            service_name = service.get("name", "N/A")
            service_price = service.get("price", "N/A")
            lines.append(f"  • {service_name} - €{service_price}")

    # Amenities
    if "amenities" in venue and venue["amenities"]:
        amenities = venue["amenities"]
        if isinstance(amenities, list):
            lines.append(f"\n**Amenities:** {', '.join(amenities)}")

    # Pricing
    if "pricing" in venue or "price_range" in venue:
        lines.append("\n**Pricing:**")
        if "price_range" in venue:
            lines.append(f"  💰 Price Range: {venue['price_range']}")
        if "base_price" in venue:
            lines.append(f"  💵 Starting from: €{venue['base_price']}")

    # Availability hint
    if "slug" in venue:
        lines.append(
            f"\n💡 **Tip:** Use check_venue_availability('{venue['slug']}', 'YYYY-MM-DD') "
            f"to check availability"
        )

    return "\n".join(lines)


def format_venue_recommendations(venues: List[Dict[str, Any]], preferences: Dict[str, Any]) -> str:
    """Format venue recommendations for display."""
    lines = ["**Recommended Venues**"]

    # Show preferences
    pref_desc = []
    if preferences.get("event_type"):
        pref_desc.append(f"Event: {preferences['event_type']}")
    if preferences.get("guest_count"):
        pref_desc.append(f"Guests: {preferences['guest_count']}")
    if preferences.get("location"):
        pref_desc.append(f"Location: {preferences['location']}")

    if pref_desc:
        lines.append(f"*Based on: {', '.join(pref_desc)}*")

    lines.append(f"\nTop {len(venues)} recommendation(s):\n")

    for i, venue in enumerate(venues, 1):
        lines.append(f"**{i}. {venue.get('name', 'N/A')}**")

        # Recommendation reason if available
        if "match_reason" in venue:
            lines.append(f"   ✅ Why: {venue['match_reason']}")

        if "address" in venue:
            lines.append(f"   📍 {venue['address']}")

        if "rating" in venue:
            lines.append(f"   ⭐ Rating: {venue['rating']}")

        if "capacity" in venue:
            lines.append(f"   👥 Capacity: {venue['capacity']}")

        if "price_range" in venue:
            lines.append(f"   💰 {venue['price_range']}")

        if "slug" in venue:
            lines.append(f"   🔗 Details: get_venue_details('{venue['slug']}')")

        lines.append("")  # Empty line between venues

    return "\n".join(lines)
