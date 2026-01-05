"""Admin user management tools."""

import logging
from typing import Any, Dict, Optional

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.formatters import format_error_message, format_user, format_user_list
from mcp_server.utils.validators import validate_email

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def get_user_by_email(
    context: Dict[str, Any],
    email: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Find a user by email address.

    Args:
        context: MCP context (contains authentication token)
        email: User's email address

    Returns:
        User information including account details, roles, and activity

    Raises:
        ValueError: If email format is invalid
        NotFoundError: If user is not found
        PermissionError: If user doesn't have admin role
    """
    if not validate_email(email):
        raise ValueError(f"Invalid email format: {email}")

    try:
        # Note: This endpoint may need to be added to Mobile API
        # For now, we'll try to use the account retrieve endpoint if available
        # or return a message indicating the endpoint is not available
        response = await api_client.get(f"/account/{email}/")
        user_data = response.data

        return format_user(user_data)
    except NotFoundError:
        return f"User with email '{email}' not found."
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return f"User with email '{email}' not found."
        logger.error(f"Error fetching user by email: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_user_by_email: {e}")
        return f"An error occurred while fetching user: {str(e)}"


@require_role([UserRoles.ADMIN])
async def list_users(
    context: Dict[str, Any],
    role: Optional[str] = None,
    search: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List users with filtering options.

    Args:
        context: MCP context (contains authentication token)
        role: Filter by role (manager, partner, customer)
        search: Search term (email, name)
        page: Page number for pagination
        page_size: Number of results per page

    Returns:
        List of users with basic information

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        params = {}
        if role:
            params["role"] = role
        if search:
            params["search"] = search
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/users/", params=params)
        users = response.data.get("results", response.data.get("users", []))

        if not users:
            return "No users found matching the criteria."

        return format_user_list(users)
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return "User listing endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error listing users: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in list_users: {e}")
        return f"An error occurred while listing users: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_user_details(
    context: Dict[str, Any],
    user_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed user information.

    Args:
        context: MCP context (contains authentication token)
        user_id: User ID or email

    Returns:
        Detailed user information including account details, roles, and activity

    Raises:
        NotFoundError: If user is not found
        PermissionError: If user doesn't have admin role
    """
    try:
        # Try to get user by ID or email
        if validate_email(user_id):
            return await get_user_by_email(context, user_id, api_client, user_profile)

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(f"/admin/users/{user_id}/")
        user_data = response.data

        return format_user(user_data)
    except NotFoundError:
        return f"User with ID '{user_id}' not found."
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return f"User with ID '{user_id}' not found."
        logger.error(f"Error fetching user details: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_user_details: {e}")
        return f"An error occurred while fetching user details: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_user_statistics(
    context: Dict[str, Any],
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get user statistics (total users, active users, new registrations).

    Args:
        context: MCP context (contains authentication token)

    Returns:
        User statistics summary

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/users/statistics/")
        stats = response.data

        from mcp_server.utils.formatters import format_statistics

        return format_statistics(stats)
    except APIError as e:
        if "404" in str(e) or "not found" in str(e).lower():
            return "User statistics endpoint is not available. This feature may require new Mobile API endpoints."
        logger.error(f"Error fetching user statistics: {e}")
        return format_error_message(e)
    except Exception as e:
        logger.error(f"Unexpected error in get_user_statistics: {e}")
        return f"An error occurred while fetching user statistics: {str(e)}"
