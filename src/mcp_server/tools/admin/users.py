"""Admin user management tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.tools.admin.rendering import render_user, render_users
from mcp_server.utils.audit import audit_log
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.formatters import format_statistics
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
    Find a user by exact email address.

    Use when the admin wants to look someone up by email, for example to
    check their roles or to get the user id for get_user_details. Requires
    admin role. A service token also needs the admin:pii scope, because the
    lookup filters on personal data.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        email: The user's email address (exact; letter case is ignored)

    Returns:
        The user's id, name, roles, active state and join date, or a message
        that no user has this email

    Raises:
        ValueError: If email format is invalid
        NotFoundError: If user is not found
        PermissionError: If user doesn't have admin role
    """
    if not validate_email(email):
        raise ValueError(f"Invalid email format: {email}")

    try:
        # The email goes in a query parameter. In the path it would end up in
        # access logs.
        response = await api_client.get("/admin/users/", params={"email": email})
        matches = response.data.get("users", [])
        if not matches:
            return f"User with email '{email}' not found."
        user_data = matches[0]

        audit_log(
            action="user.get_by_email",
            resource_type="user",
            resource_id=str(user_data.get("id")),
            outcome="success",
            user_profile=user_profile,
        )

        return render_user(user_data)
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
    List users, newest first, with optional filters.

    Use when the admin wants to browse users or find them by role, email or
    name. Each line shows the user id that get_user_details takes. Requires
    admin role. A service token needs the admin:pii scope to use search.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        role: One of manager, partner, customer. A customer is neither
            manager, partner nor staff
        search: Part of an email or a name
        page: Page number, starting at 1
        page_size: Results per page (30 by default, 100 at most)

    Returns:
        Users with email, name, roles, join date and id, and the total count.
        Email and name read "***" when the caller may not see personal data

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

        response = await api_client.get("/admin/users/", params=params)
        users = response.data.get("users", [])

        audit_log(
            action="user.list",
            resource_type="user",
            outcome="success",
            user_profile=user_profile,
        )

        if not users:
            return "No users found matching the criteria."

        return render_users(response.data)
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
    Get one user by id or email.

    Use when the admin needs one user's details: roles, phone, last login,
    the venues they manage, their partner profile and how many bookings and
    quote requests they have. Take the id from list_users. An email also
    works and is looked up like get_user_by_email. Requires admin role.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        user_id: User id (UUID from list_users) or email address

    Returns:
        The user's details. Name, email and phone read "***" when the caller
        may not see personal data

    Raises:
        NotFoundError: If user is not found
        PermissionError: If user doesn't have admin role
    """
    try:
        # Try to get user by ID or email
        if validate_email(user_id):
            # The decorator of get_user_by_email provides its own API client
            # and profile, so only the context and the email are passed.
            return await get_user_by_email(ctx=ctx, email=user_id)

        response = await api_client.get(f"/admin/users/{user_id}/")
        return render_user(response.data.get("user", {}))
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
    Count users in total and by role.

    Use when the admin wants user totals: all users, active users, users who
    joined this year, managers, partners, customers and staff. Roles
    overlap, so the role counts do not add up to the total. Requires admin
    role.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        User counts

    Raises:
        PermissionError: If user doesn't have admin role
    """
    try:
        # Note: This endpoint may need to be added to Mobile API
        response = await api_client.get("/admin/users/statistics/")
        stats = response.data.get("statistics", response.data)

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
