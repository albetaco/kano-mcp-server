"""Permission checking and role-based access control."""

import logging
from functools import wraps
from typing import Any, Callable, Dict, List, Optional

from fastmcp import Context
from fastmcp.server.dependencies import get_access_token

from mcp_server.api.client import APIError, BaseAPIClient
from mcp_server.config import settings

logger = logging.getLogger(__name__)


class UserRoles:
    """User role constants."""

    ADMIN = "admin"
    MANAGER = "manager"
    PARTNER = "partner"
    CUSTOMER = "customer"


async def get_user_profile(api_client: BaseAPIClient) -> Dict[str, Any]:
    """
    Get user profile from Mobile API.

    Args:
        api_client: Authenticated API client

    Returns:
        User profile data with roles

    Raises:
        APIError: If API request fails
    """
    try:
        response = await api_client.get("/auth/user-profile/")
        return response.data
    except APIError as e:
        logger.error(f"Failed to get user profile: {e}")
        raise


def extract_user_roles(profile: Dict[str, Any]) -> List[str]:
    """
    Extract user roles from profile.

    Args:
        profile: User profile data

    Returns:
        List of user roles
    """
    roles = []
    roles_data = profile.get("roles", {})

    # Check for admin role (may be in roles.is_staff, roles.is_superuser, or roles.is_admin)
    if roles_data.get("is_staff") or roles_data.get("is_superuser") or roles_data.get("is_admin"):
        roles.append(UserRoles.ADMIN)
    if roles_data.get("is_manager"):
        roles.append(UserRoles.MANAGER)
    if roles_data.get("is_partner"):
        roles.append(UserRoles.PARTNER)

    # If no specific roles, assume customer
    if not roles:
        roles.append(UserRoles.CUSTOMER)

    return roles


def _extract_token_from_context(ctx: Optional[Context]) -> Optional[str]:
    """
    Extract authentication token from FastMCP context.

    FastMCP injects Context via dependency injection. The token can be obtained:
    1. From FastMCP's get_access_token() function (OAuth/Bearer auth)
    2. From context state (set by middleware or client)
    3. From environment variable fallback

    Args:
        ctx: FastMCP Context object (may be None)

    Returns:
        JWT token string or None
    """
    import os

    # Try to get token from FastMCP's auth system
    try:
        access_token = get_access_token()
        if access_token:
            return access_token.token
    except Exception:
        # get_access_token may fail outside of request context
        pass

    # Try to get token from context state
    if ctx:
        token = ctx.get_state("access_token") or ctx.get_state("token")
        if token:
            return token

    # Fallback to environment variable (for testing/CLI usage)
    return os.getenv("KANOPARTY_ACCESS_TOKEN")


def require_role(allowed_roles: List[str]):
    """
    Decorator to require specific user roles.

    This decorator works with FastMCP's dependency injection. The decorated function
    should have a `ctx: Context` parameter to receive the FastMCP context.

    Args:
        allowed_roles: List of allowed roles

    Example:
        @require_role([UserRoles.ADMIN, UserRoles.MANAGER])
        async def admin_or_manager_tool(ctx: Context, ...):
            ...
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract Context from kwargs (FastMCP injects it based on type hint)
            ctx: Optional[Context] = kwargs.get("ctx")

            # Also check args for Context (backup)
            if not ctx:
                for arg in args:
                    if isinstance(arg, Context):
                        ctx = arg
                        break

            # Extract token
            token = _extract_token_from_context(ctx)
            if not token:
                raise PermissionError(
                    "No authentication token provided. "
                    "Please ensure you are authenticated with a valid token."
                )

            # Create API client with token
            api_client = BaseAPIClient(access_token=token)

            try:
                # Get user profile
                profile = await get_user_profile(api_client)
                user_roles = extract_user_roles(profile)

                # Check if user has required role
                if not any(role in allowed_roles for role in user_roles):
                    raise PermissionError(
                        f"Access denied. Required roles: {allowed_roles}, "
                        f"User roles: {user_roles}"
                    )

                # Add profile and api_client to kwargs for use in function
                kwargs["user_profile"] = profile
                kwargs["api_client"] = api_client

                return await func(*args, **kwargs)

            finally:
                await api_client.close()

        return wrapper

    return decorator


def require_venue_access(venue_slug_param: str = "venue_slug"):
    """
    Decorator to require venue access (for managers).

    This decorator works with FastMCP's dependency injection. The decorated function
    should have a `ctx: Context` parameter to receive the FastMCP context.

    Args:
        venue_slug_param: Name of parameter containing venue slug

    Example:
        @require_venue_access("venue_slug")
        async def manager_venue_tool(ctx: Context, venue_slug: str, ...):
            ...
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract Context from kwargs (FastMCP injects it based on type hint)
            ctx: Optional[Context] = kwargs.get("ctx")

            # Also check args for Context (backup)
            if not ctx:
                for arg in args:
                    if isinstance(arg, Context):
                        ctx = arg
                        break

            # Extract token
            token = _extract_token_from_context(ctx)
            if not token:
                raise PermissionError(
                    "No authentication token provided. "
                    "Please ensure you are authenticated with a valid token."
                )

            # Get venue slug from kwargs
            venue_slug = kwargs.get(venue_slug_param)
            if not venue_slug:
                raise ValueError(f"Venue slug parameter '{venue_slug_param}' is required")

            # Create API client
            api_client = BaseAPIClient(access_token=token)

            try:
                # Get user profile
                profile = await get_user_profile(api_client)
                user_roles = extract_user_roles(profile)

                # Check if user is manager
                if UserRoles.MANAGER not in user_roles:
                    raise PermissionError("Access denied. Manager role required.")

                # Check if user has access to this venue
                manager_venues = profile.get("roles", {}).get("manager_venues", [])
                if venue_slug not in manager_venues:
                    raise PermissionError(
                        f"Access denied. You don't have permission to access venue '{venue_slug}'"
                    )

                # Add profile and api_client to kwargs
                kwargs["user_profile"] = profile
                kwargs["api_client"] = api_client

                return await func(*args, **kwargs)

            finally:
                await api_client.close()

        return wrapper

    return decorator
