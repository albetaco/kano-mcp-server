"""Customer tools for the user's own profile."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, invalidate_profile_cache, require_role
from mcp_server.tools.customer.rendering import render_profile
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


def _roles(user_profile: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    return (user_profile or {}).get("roles") or {}


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_profile(
    ctx: Context,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Show the signed-in user's own profile.

    Use when the user asks "what is my profile?" or before a change with
    update_profile. Returns the name, email, phone, how complete the profile
    is and the user's roles. No parameters.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        Name, email, phone, profile completion and roles

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        response = await api_client.get("/auth/account/")
        return render_profile(response.data.get("account") or {}, _roles(user_profile))
    except APIError as e:
        return handle_api_error(e, "profile retrieval", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_profile: {e}")
        return f"An error occurred while fetching profile: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def update_profile(
    ctx: Context,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    phone: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Change the signed-in user's first name, last name or phone.

    Use when the user wants to correct their name or phone number. Pass
    only the fields to change, at least one. The email cannot be changed
    here: the user changes it in their account on the site.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        first_name: New first name. Cannot be empty
        last_name: New last name. Cannot be empty
        phone: New phone number, e.g. "+306912345678". An empty string
            clears it

    Returns:
        The profile after the change

    Raises:
        PermissionError: If user is not authenticated
    """
    data: Dict[str, Any] = {}
    if first_name is not None:
        if not first_name.strip():
            return "First name cannot be empty."
        data["first_name"] = first_name.strip()
    if last_name is not None:
        if not last_name.strip():
            return "Last name cannot be empty."
        data["last_name"] = last_name.strip()
    if phone is not None:
        data["phone"] = phone.strip()
    if not data:
        return "Nothing to change. Give at least one of first_name, last_name and phone."

    try:
        response = await api_client.patch("/auth/account/", data=data)

        # Other tools read the name from the cached profile. Drop it, so the
        # next call reads the new one.
        token = getattr(api_client, "access_token", None)
        if token:
            await invalidate_profile_cache(token)

        profile = render_profile(response.data.get("account") or {}, _roles(user_profile))
        return f"Profile updated.\n\n{profile}"
    except APIError as e:
        return handle_api_error(e, "profile update", logger)
    except Exception as e:
        logger.error(f"Unexpected error in update_profile: {e}")
        return f"An error occurred while updating profile: {str(e)}"
