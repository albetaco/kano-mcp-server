"""Admin user management tools."""

import hashlib
import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.audit import audit_log
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics, format_user, format_user_list
from mcp_server.utils.validators import validate_email

logger = logging.getLogger(__name__)


@require_role([UserRoles.ADMIN])
async def get_user_by_email(
    ctx: Context,
    email: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Find a user by email address.

    Use when the user (admin) needs to look up someone by email—e.g. to check
    roles, get user ID, or before assigning a venue. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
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

        # Use user id for correlation when available; otherwise hashed email (no PII)
        raw_id = user_data.get("id") or user_data.get("user_id")
        resource_id = (
            str(raw_id)
            if raw_id is not None
            else f"email:{hashlib.sha256(email.encode()).hexdigest()[:12]}"
        )

        audit_log(
            action="user.get_by_email",
            resource_type="user",
            resource_id=resource_id,
            outcome="success",
            user_profile=user_profile,
        )

        return format_user(user_data)
    except NotFoundError:
        return f"User with email '{email}' not found."
    except APIError as e:
        return handle_api_error(
            e,
            "user by email",
            logger,
            f"User with email '{email}' not found.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_user_by_email: {e}")
        return f"An error occurred while fetching user: {str(e)}"


@require_role([UserRoles.ADMIN])
async def list_users(
    ctx: Context,
    role: Optional[str] = None,
    search: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List users with optional filters by role or search term.

    Use when the admin wants to see all users, filter by role (manager, partner,
    customer), or search by email/name. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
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

        audit_log(
            action="user.list",
            resource_type="user",
            outcome="success",
            user_profile=user_profile,
        )

        if not users:
            return "No users found matching the criteria."

        return format_user_list(users)
    except APIError as e:
        return handle_api_error(
            e,
            "user listing",
            logger,
            "User listing endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in list_users: {e}")
        return f"An error occurred while listing users: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_user_details(
    ctx: Context,
    user_id: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get detailed information about a specific user by ID or email.

    Use when the admin needs full profile, roles, or activity for one user.
    Accepts either user_id or email. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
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
            return await get_user_by_email(ctx, user_id, api_client, user_profile)

        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get(f"/admin/users/{user_id}/")
        user_data = response.data

        return format_user(user_data)
    except NotFoundError:
        return f"User with ID '{user_id}' not found."
    except APIError as e:
        return handle_api_error(
            e,
            "user details",
            logger,
            f"User with ID '{user_id}' not found.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_user_details: {e}")
        return f"An error occurred while fetching user details: {str(e)}"


@require_role([UserRoles.ADMIN])
async def get_user_statistics(
    ctx: Context,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get platform-wide user statistics (totals, active users, new registrations).

    Use when the admin wants a high-level overview of user counts or growth.
    Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        User statistics summary

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/users/statistics/")
        stats = response.data

        return format_statistics(stats)
    except APIError as e:
        return handle_api_error(
            e,
            "user statistics",
            logger,
            "User statistics endpoint is not available. "
            "This feature may require new Mobile API endpoints.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in get_user_statistics: {e}")
        return f"An error occurred while fetching user statistics: {str(e)}"
