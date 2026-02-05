"""Customer profile management tools."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.validators import is_valid_email

logger = logging.getLogger(__name__)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_profile(
    ctx: Context,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get the current user's profile (name, email, phone, roles).

    Use when the user asks "What's my profile?" or before updating
    details. Requires authentication. No parameters; returns the
    logged-in user's account info.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        Your profile information (name, email, phone, roles)

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        # user_profile is already injected by the decorator
        if user_profile:
            return format_profile(user_profile)

        # Fallback to API call
        response = await api_client.get("/auth/account/")
        profile = response.data

        return format_profile(profile)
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
    email: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Update the current user's profile (name, phone, email).

    Use when the user wants to change their name, phone, or email.
    Requires authentication. Pass only the fields to update; at least
    one optional field required. Email change may trigger verification.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        first_name: New first name (optional)
        last_name: New last name (optional)
        phone: New phone number (optional)
        email: New email address (optional; may require verification)

    Returns:
        Updated profile information

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        data = {}

        if first_name is not None:
            if not first_name.strip():
                return "First name cannot be empty."
            data["first_name"] = first_name.strip()

        if last_name is not None:
            if not last_name.strip():
                return "Last name cannot be empty."
            data["last_name"] = last_name.strip()

        if phone is not None:
            data["phone"] = phone.strip() if phone else ""

        if email is not None:
            if not email.strip():
                return "Email cannot be empty."
            # Use proper email validation
            if not is_valid_email(email.strip()):
                return "Please provide a valid email address."
            data["email"] = email.strip().lower()

        if not data:
            return "No updates provided. Please specify at least one field to update."

        response = await api_client.patch("/auth/account/", data=data)
        profile = response.data

        # Check if email verification is needed
        email_msg = ""
        if email and profile.get("email_verification_required"):
            email_msg = "\n\n📧 A verification email has been sent to your new email address."

        return f"✅ Profile updated successfully!\n\n{format_profile(profile)}{email_msg}"
    except APIError as e:
        return handle_api_error(e, "profile update", logger)
    except Exception as e:
        logger.error(f"Unexpected error in update_profile: {e}")
        return f"An error occurred while updating profile: {str(e)}"


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_account_settings(
    ctx: Context,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get the current user's account settings (notifications, preferences, privacy).

    Use when the user asks about notification preferences or account
    settings. Requires authentication. No parameters.

    Args:
        ctx: FastMCP context (injected by FastMCP)

    Returns:
        Account settings including notifications, preferences, and privacy settings

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        response = await api_client.get("/auth/account/settings/")
        settings = response.data

        return format_account_settings(settings, user_profile)
    except APIError as e:
        # If settings endpoint doesn't exist, return basic info from profile
        if "404" in str(e):
            return format_basic_settings(user_profile)
        return handle_api_error(e, "account settings", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_account_settings: {e}")
        return f"An error occurred while fetching settings: {str(e)}"


# Helper formatters


def format_profile(profile: Dict[str, Any]) -> str:
    """Format user profile for display."""
    lines = ["**Your Profile**"]

    # Name
    first_name = profile.get("first_name", "")
    last_name = profile.get("last_name", "")
    full_name = f"{first_name} {last_name}".strip()
    if full_name:
        lines.append(f"\n👤 **Name:** {full_name}")

    # Email
    if "email" in profile:
        lines.append(f"📧 **Email:** {profile['email']}")

    # Phone
    if "phone" in profile and profile["phone"]:
        lines.append(f"📞 **Phone:** {profile['phone']}")

    # Account type / Roles
    roles = profile.get("roles", {})
    role_list = []
    if roles.get("is_manager"):
        role_list.append("Venue Manager")
    if roles.get("is_partner"):
        role_list.append("Partner")
    if not role_list:
        role_list.append("Customer")
    lines.append(f"🏷️ **Account Type:** {', '.join(role_list)}")

    # Family info (for kids party bookings)
    if "family" in profile or "kids" in profile:
        family = profile.get("family", profile.get("kids", []))
        if family:
            lines.append(f"\n👨‍👩‍👧‍👦 **Family:**")
            for kid in family:
                if isinstance(kid, dict):
                    name = kid.get("name", "Child")
                    age = kid.get("age", "")
                    age_str = f" ({age} years)" if age else ""
                    lines.append(f"  • {name}{age_str}")

    # Membership / Loyalty
    if "loyalty_points" in profile or "membership" in profile:
        lines.append("\n🎁 **Rewards:**")
        if "loyalty_points" in profile:
            lines.append(f"  Points: {profile['loyalty_points']}")
        if "membership" in profile:
            lines.append(f"  Membership: {profile['membership']}")

    # Account dates
    if "date_joined" in profile:
        date_joined = str(profile["date_joined"])
        # Safely extract date portion (YYYY-MM-DD)
        date_str = date_joined[:10] if len(date_joined) >= 10 else date_joined
        lines.append(f"\n📅 **Member since:** {date_str}")

    # Verification status
    if "email_verified" in profile:
        verified = "✅ Verified" if profile["email_verified"] else "⚠️ Not verified"
        lines.append(f"📧 **Email Status:** {verified}")

    return "\n".join(lines)


def format_account_settings(settings: Dict[str, Any], profile: Optional[Dict[str, Any]]) -> str:
    """Format account settings for display."""
    lines = ["**Account Settings**"]

    # Notification preferences
    if "notifications" in settings:
        notifications = settings["notifications"]
        lines.append("\n📬 **Notification Preferences:**")
        if isinstance(notifications, dict):
            for key, enabled in notifications.items():
                status = "✅" if enabled else "❌"
                setting_name = key.replace("_", " ").title()
                lines.append(f"  {status} {setting_name}")
        else:
            lines.append(f"  {notifications}")

    # Email preferences
    if "email_preferences" in settings:
        email_prefs = settings["email_preferences"]
        lines.append("\n📧 **Email Preferences:**")
        if isinstance(email_prefs, dict):
            for key, enabled in email_prefs.items():
                status = "✅" if enabled else "❌"
                setting_name = key.replace("_", " ").title()
                lines.append(f"  {status} {setting_name}")

    # Privacy settings
    if "privacy" in settings:
        privacy = settings["privacy"]
        lines.append("\n🔒 **Privacy:**")
        if isinstance(privacy, dict):
            for key, value in privacy.items():
                setting_name = key.replace("_", " ").title()
                lines.append(f"  {setting_name}: {value}")

    # Language preference
    if "language" in settings:
        lines.append(f"\n🌐 **Language:** {settings['language']}")

    # Timezone
    if "timezone" in settings:
        lines.append(f"🕐 **Timezone:** {settings['timezone']}")

    # Currency preference
    if "currency" in settings:
        lines.append(f"💱 **Currency:** {settings['currency']}")

    # Add profile info if available
    if profile:
        lines.append("\n" + "-" * 30)
        lines.append("\n**Profile Summary:**")
        if profile.get("email"):
            lines.append(f"  Email: {profile['email']}")
        roles = profile.get("roles", {})
        if roles.get("is_manager"):
            lines.append("  Role: Venue Manager")
        elif roles.get("is_partner"):
            lines.append("  Role: Partner")

    return "\n".join(lines)


def format_basic_settings(profile: Optional[Dict[str, Any]]) -> str:
    """Format basic settings when full settings aren't available."""
    lines = ["**Account Settings**"]
    lines.append("\n*Basic settings from your profile:*")

    if profile:
        if "email" in profile:
            lines.append(f"\n📧 **Email:** {profile['email']}")

        roles = profile.get("roles", {})
        role_list = []
        if roles.get("is_staff") or roles.get("is_superuser"):
            role_list.append("Admin")
        if roles.get("is_manager"):
            role_list.append("Manager")
        if roles.get("is_partner"):
            role_list.append("Partner")
        if not role_list:
            role_list.append("Customer")

        lines.append(f"🏷️ **Account Type:** {', '.join(role_list)}")

        if "email_verified" in profile:
            verified = "✅ Verified" if profile["email_verified"] else "⚠️ Not verified"
            lines.append(f"📧 **Email Status:** {verified}")

    lines.append("\n💡 Contact support to manage advanced settings.")

    return "\n".join(lines)
