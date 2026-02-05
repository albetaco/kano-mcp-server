"""Partner notification tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.PARTNER])
async def list_notifications(
    ctx: Context,
    unread_only: bool = False,
    notification_type: Optional[str] = None,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List notifications for the current partner (quote requests, bookings, etc.).

    Use when the partner wants to see new quote requests, booking updates,
    or messages. Requires partner role. Filter by notification_type (e.g.
    quote_request, booking). Use notification id with partner_mark_notification_read.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        unread_only: Only show unread notifications (default: False)
        notification_type: Filter by type (quote_request, booking, message, system)
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        List of notifications

    Raises:
        PermissionError: If user doesn't have partner role
    """
    try:
        params = {}
        if unread_only:
            params["unread"] = "true"
        if notification_type:
            params["type"] = notification_type
        if page:
            params["page"] = page
        if page_size:
            params["page_size"] = page_size

        response = await api_client.get("/notifications/", params=params)
        notifications = response.data.get("results", response.data.get("notifications", []))

        if not notifications:
            return "No notifications found."

        # Count unread
        unread_count = sum(1 for n in notifications if not n.get("read", True))

        return format_notification_list(notifications, unread_count)
    except APIError as e:
        return handle_api_error(e, "notification listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_notifications: {e}")
        return f"An error occurred while listing notifications: {str(e)}"


@require_role([UserRoles.PARTNER])
async def mark_notification_read(
    ctx: Context,
    notification_id: Optional[str] = None,
    mark_all: bool = False,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Mark one or all partner notifications as read.

    Use when the partner has seen notifications. Requires partner role.
    Provide either notification_id (from partner_list_notifications) or
    set mark_all=True.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        notification_id: Specific notification ID to mark as read (from list)
        mark_all: Mark all notifications as read (default: False)

    Returns:
        Confirmation message

    Raises:
        PermissionError: If user doesn't have partner role
        ValueError: If neither notification_id nor mark_all is provided
    """
    if not notification_id and not mark_all:
        return "Please specify a notification_id or set mark_all=True."

    try:
        if mark_all:
            response = await api_client.post("/notifications/mark-all-read/")
            count = response.data.get("count", "all")
            return f"✅ Marked {count} notification(s) as read."
        else:
            await api_client.post(f"/notifications/{notification_id}/read/")
            return "✅ Notification marked as read."
    except APIError as e:
        return handle_api_error(e, "notification update", logger)
    except Exception as e:
        logger.error(f"Unexpected error in mark_notification_read: {e}")
        return f"An error occurred while marking notification as read: {str(e)}"


# Helper formatters


def format_notification_list(notifications: List[Dict[str, Any]], unread_count: int) -> str:
    """Format list of notifications for display."""
    if not notifications:
        return "No notifications found."

    lines = [f"**Notifications** ({unread_count} unread)"]

    for notification in notifications:
        is_read = notification.get("read", True)
        read_indicator = "📩" if not is_read else "📭"
        notification_type = notification.get("type", "notification")
        type_emoji = get_notification_type_emoji(notification_type)

        lines.append(
            f"\n{read_indicator} {type_emoji} **{notification.get('title', 'Notification')}**"
        )

        if "message" in notification:
            msg = notification["message"]
            if len(msg) > 100:
                msg = msg[:100] + "..."
            lines.append(f"   {msg}")

        if "created_at" in notification:
            lines.append(f"   📅 {notification['created_at'][:16].replace('T', ' ')}")

        if "id" in notification and not is_read:
            lines.append(f"   ID: {notification['id']}")

    # Summary
    total = len(notifications)
    lines.append(f"\n**Summary:** {total} total, {unread_count} unread")

    return "\n".join(lines)


def get_notification_type_emoji(notification_type: str) -> str:
    """Get emoji for notification type."""
    type_emojis = {
        "quote_request": "📋",
        "quote_response": "💬",
        "booking": "📅",
        "payment": "💰",
        "message": "✉️",
        "review": "⭐",
        "system": "🔔",
        "reminder": "⏰",
        "alert": "⚠️",
    }
    return type_emojis.get(notification_type.lower(), "📬")
