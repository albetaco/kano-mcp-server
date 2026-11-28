"""Permission checking and role-based access control."""

import hashlib
import logging
import os
from functools import wraps
from typing import Any, Callable, Dict, List, Optional

from fastmcp import Context
from fastmcp.server.dependencies import get_access_token

from mcp_server.api.client import APIError, BaseAPIClient
from mcp_server.config import settings
from mcp_server.utils.cache import cache_key, cached, get_profile_cache

logger = logging.getLogger(__name__)


class UserRoles:
    """User role constants."""

    ADMIN = "admin"
    MANAGER = "manager"
    PARTNER = "partner"
    CUSTOMER = "customer"


def profile_cache_key(token: str) -> str:
    """
    Build the profile cache key for a token.

    The key is a hash of the whole token. A token prefix is not unique: every
    HS256 JWT starts with the same encoded header.

    Args:
        token: Access token

    Returns:
        Cache key string
    """
    return cache_key("profile", hashlib.sha256(str(token).encode()).hexdigest())


async def get_user_profile(
    api_client: BaseAPIClient,
    use_cache: bool = True,
) -> Dict[str, Any]:
    """
    Get user profile from Mobile API with optional caching.

    Args:
        api_client: Authenticated API client
        use_cache: Whether to use caching (default True)

    Returns:
        User profile data with roles

    Raises:
        APIError: If API request fails
    """

    async def fetch_profile() -> Dict[str, Any]:
        response = await api_client.get("/auth/user-profile/")
        return response.data

    try:
        if use_cache and api_client.access_token:
            return await cached(
                get_profile_cache(),
                profile_cache_key(api_client.access_token),
                fetch_profile,
                ttl=settings.cache_profile_ttl,
            )
        else:
            return await fetch_profile()
    except APIError as e:
        logger.error(f"Failed to get user profile: {e}")
        raise


async def invalidate_profile_cache(token: str) -> None:
    """
    Invalidate cached profile for a token.

    Args:
        token: Access token
    """
    await get_profile_cache().delete(profile_cache_key(token))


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

    # A person without a special role is a customer. A service token is a
    # program: it has the roles its scopes give it and no others.
    is_service_token = (profile.get("auth") or {}).get("kind") == "service_token"
    if not roles and not is_service_token:
        roles.append(UserRoles.CUSTOMER)

    return roles


def _extract_token_from_context(ctx: Optional[Context]) -> Optional[str]:
    """
    Find the token to use for the current tool call.

    The token that came with the request wins: FastMCP verifies the bearer
    token of an HTTP request and exposes it through get_access_token().

    A hosted server stops there. It serves many callers, so it must never act
    with a token of its own.

    A stdio server serves one local user and falls back to:
    1. Context state (set by middleware, client, or auth handler)
    2. The KANOPARTY_ACCESS_TOKEN environment variable
    3. The access_token setting (loaded from .env)

    Args:
        ctx: FastMCP Context object (may be None)

    Returns:
        Token string or None
    """
    verified = get_access_token()
    if verified is not None and verified.token:
        return verified.token

    if settings.is_hosted:
        return None

    if ctx:
        # Check multiple possible state keys where token might be stored
        for key in ("access_token", "token", "auth_token", "bearer_token"):
            token = ctx.get_state(key)
            if token:
                return token

        # Try to extract from request info if available in context
        request_state = ctx.get_state("request")
        if request_state and isinstance(request_state, dict):
            auth_header = request_state.get("headers", {}).get("authorization", "")
            if auth_header.lower().startswith("bearer "):
                return auth_header[7:]

    token = os.getenv("KANOPARTY_ACCESS_TOKEN")
    if token:
        return token
    return settings.access_token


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
