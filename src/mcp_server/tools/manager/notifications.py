"""Manager notification tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def list_notifications(
    ctx: Context,
    unread_only: bool = False,
    page: Optional[int] = None,
    page_size: Optional[int] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List notifications for the current manager (bookings, quote requests, etc.).

    Use when the manager wants to see alerts, new booking requests, or
    quote activity. Requires manager role. Set unread_only=True to show
    only unread. Use notification id from results with mark_notification_read.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        unread_only: Only show unread notifications (default: False)
        page: Page number for pagination (optional)
        page_size: Number of results per page (optional)

    Returns:
        List of notifications

    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {}
        if unread_only:
            params["unread"] = "true"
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


@require_role([UserRoles.MANAGER])
async def mark_notification_read(
    ctx: Context,
    notification_id: Optional[str] = None,
    mark_all: bool = False,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Mark one or all notifications as read.

    Use when the manager has seen notifications and wants to clear the
    unread state. Requires manager role. Provide either notification_id
    (from manager_list_notifications) or set mark_all=True.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        notification_id: Specific notification ID to mark as read (from list)
        mark_all: Mark all notifications as read (default: False)

    Returns:
        Confirmation message

    Raises:
        PermissionError: If user doesn't have manager role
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
        return f"An error occurred while updating notification: {str(e)}"


# Helper formatters


def format_notification_list(notifications: List[Dict[str, Any]], unread_count: int) -> str:
    """Format list of notifications for display."""
    if not notifications:
        return "No notifications found."

    lines = [f"**Notifications** ({unread_count} unread)"]

    for notification in notifications:
        read_indicator = "📬" if not notification.get("read", True) else "📭"
        title = notification.get("title", notification.get("message", "Notification"))

        lines.append(f"\n{read_indicator} **{title}**")

        if "message" in notification and notification["message"] != title:
            message = notification["message"]
            if len(message) > 150:
                message = message[:150] + "..."
            lines.append(f"   {message}")

        if "created_at" in notification:
            lines.append(f"   📅 {notification['created_at']}")

        if "type" in notification:
            lines.append(f"   🏷️ Type: {notification['type']}")

    return "\n".join(lines)
