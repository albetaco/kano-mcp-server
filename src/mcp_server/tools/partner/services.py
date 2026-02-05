"""Partner service management tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.PARTNER])
async def list_services(
    ctx: Context,
    active_only: bool = False,
    category: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List all services offered by your partner account.

    Use when the partner wants to see their catalog (catering, entertainment,
    etc.). Requires partner role. Filter by category or active_only; use
    service_id from results with get_service_details or update_service.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        active_only: Only show active services (default: False)
        category: Filter by service category (optional)
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        List of your services (id, name, price, category)

    Raises:
        PermissionError: If user doesn't have partner role
    """
    try:
        params = {}
        if active_only:
            params["active"] = "true"
        if category:
            params["category"] = category
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/partner/services/", params=params)
        services = response.data.get("results", response.data.get("services", []))

        if not services:
            return "You don't have any services yet. Use create_service to add one."

        return format_service_list(services)
    except APIError as e:
        return handle_api_error(e, "service listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_services: {e}")
        return f"An error occurred while listing services: {str(e)}"


@require_role([UserRoles.PARTNER])
async def get_service_details(
    ctx: Context,
    service_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about one of your services by ID.

    Use when the partner needs full service details before editing or
    answering a quote. Requires partner role. Context: service_id from
    list_services.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        service_id: The service ID (from list_services)

    Returns:
        Detailed service information (name, description, price, category, etc.)

    Raises:
        PermissionError: If user doesn't have partner role
        NotFoundError: If service is not found
    """
    try:
        response = await api_client.get(f"/partner/services/{service_id}/")
        service = response.data

        return format_service_detailed(service)
    except NotFoundError:
        return f"Service '{service_id}' not found."
    except APIError as e:
        return handle_api_error(e, "service details", logger, f"Service '{service_id}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in get_service_details: {e}")
        return f"An error occurred while fetching service details: {str(e)}"


@require_role([UserRoles.PARTNER])
async def create_service(
    ctx: Context,
    name: str,
    description: str,
    price: float,
    category: Optional[str] = None,
    duration_minutes: Optional[int] = None,
    is_active: bool = True,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Create a new service for your partner catalog (e.g. catering, DJ).

    Use when the partner wants to add an offer. Requires partner role.
    name and description are required; price in euros (non-negative).
    is_active=True (default) makes it visible immediately.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        name: Service name (required)
        description: Service description (required)
        price: Service price in euros (required; must be >= 0)
        category: Service category (optional)
        duration_minutes: Service duration in minutes (optional)
        is_active: Whether service is immediately active (default: True)

    Returns:
        Created service information

    Raises:
        PermissionError: If user doesn't have partner role
        ValueError: If required fields are invalid
    """
    if not name or not name.strip():
        return "Service name is required."

    if not description or not description.strip():
        return "Service description is required."

    if price < 0:
        return "Price cannot be negative."

    if duration_minutes is not None and duration_minutes <= 0:
        return "Duration must be a positive number."

    try:
        data = {
            "name": name.strip(),
            "description": description.strip(),
            "price": price,
            "is_active": is_active,
        }

        if category:
            data["category"] = category
        if duration_minutes:
            data["duration_minutes"] = duration_minutes

        response = await api_client.post("/partner/services/", data=data)
        service = response.data

        return f"✅ Service created successfully!\n\n{format_service_detailed(service)}"
    except APIError as e:
        return handle_api_error(e, "service creation", logger)
    except Exception as e:
        logger.error(f"Unexpected error in create_service: {e}")
        return f"An error occurred while creating service: {str(e)}"


@require_role([UserRoles.PARTNER])
async def update_service(
    ctx: Context,
    service_id: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    price: Optional[float] = None,
    category: Optional[str] = None,
    duration_minutes: Optional[int] = None,
    is_active: Optional[bool] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Update an existing service (name, description, price, category, etc.).

    Use when the partner wants to change service details. Requires partner
    role. Context: service_id from list_services. Pass only the fields to
    update; at least one optional field is required.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        service_id: The service ID to update (from list_services)
        name: New service name (optional)
        description: New service description (optional)
        price: New price in euros (optional; must be >= 0)
        category: New category (optional)
        duration_minutes: New duration in minutes (optional)
        is_active: New active status (optional)

    Returns:
        Updated service information

    Raises:
        PermissionError: If user doesn't have partner role
        NotFoundError: If service is not found
    """
    try:
        data = {}

        if name is not None:
            if not name.strip():
                return "Service name cannot be empty."
            data["name"] = name.strip()

        if description is not None:
            if not description.strip():
                return "Service description cannot be empty."
            data["description"] = description.strip()

        if price is not None:
            if price < 0:
                return "Price cannot be negative."
            data["price"] = price

        if category is not None:
            data["category"] = category

        if duration_minutes is not None:
            if duration_minutes <= 0:
                return "Duration must be a positive number."
            data["duration_minutes"] = duration_minutes

        if is_active is not None:
            data["is_active"] = is_active

        if not data:
            return "No updates provided. Please specify at least one field to update."

        response = await api_client.patch(f"/partner/services/{service_id}/", data=data)
        service = response.data

        return f"✅ Service updated successfully!\n\n{format_service_detailed(service)}"
    except NotFoundError:
        return f"Service '{service_id}' not found."
    except APIError as e:
        return handle_api_error(e, "service update", logger, f"Service '{service_id}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in update_service: {e}")
        return f"An error occurred while updating service: {str(e)}"


@require_role([UserRoles.PARTNER])
async def delete_service(
    ctx: Context,
    service_id: str,
    confirm: bool = False,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Delete a service from your partner catalog.

    Use when the partner wants to remove an offer. Requires partner role.
    Must call with confirm=True to execute; first call may return a
    confirmation prompt. service_id from list_services.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        service_id: The service ID to delete (from list_services)
        confirm: Must be True to confirm deletion

    Returns:
        Deletion confirmation

    Raises:
        PermissionError: If user doesn't have partner role
        NotFoundError: If service is not found
    """
    if not confirm:
        return (
            "⚠️ **Deletion requires confirmation.**\n\n"
            "To delete this service, call delete_service again with confirm=True.\n"
            "This action cannot be undone."
        )

    try:
        await api_client.delete(f"/partner/services/{service_id}/")
        return f"✅ Service '{service_id}' has been deleted successfully."
    except NotFoundError:
        return f"Service '{service_id}' not found."
    except APIError as e:
        return handle_api_error(e, "service deletion", logger, f"Service '{service_id}' not found.")
    except Exception as e:
        logger.error(f"Unexpected error in delete_service: {e}")
        return f"An error occurred while deleting service: {str(e)}"


# Helper formatters


def format_service_list(services: List[Dict[str, Any]]) -> str:
    """Format list of services for display."""
    if not services:
        return "No services found."

    lines = ["**Your Services:**"]

    for i, service in enumerate(services, 1):
        status = "🟢" if service.get("is_active", True) else "🔴"
        lines.append(f"\n{i}. {status} **{service.get('name', 'N/A')}**")

        if "id" in service:
            lines.append(f"   ID: {service['id']}")

        if "price" in service:
            lines.append(f"   Price: €{service['price']}")

        if "category" in service:
            lines.append(f"   Category: {service['category']}")

        if "duration_minutes" in service:
            duration = service["duration_minutes"]
            hours = duration // 60
            mins = duration % 60
            if hours > 0:
                duration_str = f"{hours}h {mins}m" if mins > 0 else f"{hours}h"
            else:
                duration_str = f"{mins}m"
            lines.append(f"   Duration: {duration_str}")

        if "description" in service:
            desc = service["description"]
            if len(desc) > 80:
                desc = desc[:80] + "..."
            lines.append(f"   Description: {desc}")

    # Summary
    active_count = sum(1 for s in services if s.get("is_active", True))
    inactive_count = len(services) - active_count
    lines.append(f"\n**Summary:** {active_count} active, {inactive_count} inactive")

    return "\n".join(lines)


def format_service_detailed(service: Dict[str, Any]) -> str:
    """Format detailed service for display."""
    lines = []

    status = "🟢 Active" if service.get("is_active", True) else "🔴 Inactive"
    lines.append(f"**Service:** {service.get('name', 'N/A')}")
    lines.append(f"**Status:** {status}")

    if "id" in service:
        lines.append(f"**ID:** {service['id']}")

    if "price" in service:
        lines.append(f"**Price:** €{service['price']}")

    if "category" in service:
        lines.append(f"**Category:** {service['category']}")

    if "duration_minutes" in service:
        duration = service["duration_minutes"]
        hours = duration // 60
        mins = duration % 60
        if hours > 0:
            duration_str = f"{hours} hour(s)"
            if mins > 0:
                duration_str += f" {mins} minute(s)"
        else:
            duration_str = f"{mins} minute(s)"
        lines.append(f"**Duration:** {duration_str}")

    if "description" in service:
        lines.append(f"\n**Description:**\n{service['description']}")

    # Availability info
    if "availability" in service:
        lines.append(f"\n**Availability:**")
        availability = service["availability"]
        if isinstance(availability, dict):
            for day, hours in availability.items():
                lines.append(f"  {day}: {hours}")
        else:
            lines.append(f"  {availability}")

    # Stats if available
    if "booking_count" in service:
        lines.append(f"\n**Statistics:**")
        lines.append(f"  Total Bookings: {service['booking_count']}")
        if "revenue" in service:
            lines.append(f"  Total Revenue: €{service['revenue']}")
        if "rating" in service:
            lines.append(f"  Rating: {service['rating']}⭐")

    # Timestamps
    if "created_at" in service:
        lines.append(f"\n**Created:** {service['created_at']}")
    if "updated_at" in service:
        lines.append(f"**Last Updated:** {service['updated_at']}")

    return "\n".join(lines)
