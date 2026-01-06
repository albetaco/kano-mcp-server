"""Tests for manager notification tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.manager.notifications import (
    format_notification_list,
    list_notifications,
    mark_notification_read,
)


class TestListNotifications:
    """Tests for list_notifications tool."""

    @pytest.mark.asyncio
    async def test_returns_notification_list(self, bypass_auth):
        """Test list_notifications returns formatted notification list."""
        notifications = [
            {
                "id": "N001",
                "title": "New Booking",
                "message": "You have a new booking request",
                "read": False,
                "created_at": "2026-01-15T10:00:00Z",
            },
            {
                "id": "N002",
                "title": "Payment Received",
                "message": "Payment confirmed for booking BK001",
                "read": True,
                "created_at": "2026-01-14T15:00:00Z",
            },
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": notifications}))

        result = await list_notifications(ctx=MagicMock())

        assert "New Booking" in result
        assert "1 unread" in result or "unread" in result
        bypass_auth.get.assert_called_once_with("/notifications/", params={})

    @pytest.mark.asyncio
    async def test_unread_only_filter(self, bypass_auth):
        """Test list_notifications with unread_only filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_notifications(ctx=MagicMock(), unread_only=True)

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["unread"] == "true"

    @pytest.mark.asyncio
    async def test_with_pagination(self, bypass_auth):
        """Test list_notifications with pagination."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_notifications(ctx=MagicMock(), page=2, page_size=10)

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["page"] == 2
        assert call_params["page_size"] == 10

    @pytest.mark.asyncio
    async def test_no_notifications_found(self, bypass_auth):
        """Test list_notifications returns message when no notifications."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_notifications(ctx=MagicMock())

        assert "No notifications found" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_notifications handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_notifications(ctx=MagicMock())

        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_alternative_data_key(self, bypass_auth):
        """Test list_notifications handles 'notifications' key."""
        notifications = [{"id": "N001", "title": "Test", "read": False}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"notifications": notifications}))

        result = await list_notifications(ctx=MagicMock())

        assert "Test" in result


class TestMarkNotificationRead:
    """Tests for mark_notification_read tool."""

    @pytest.mark.asyncio
    async def test_marks_single_notification(self, bypass_auth):
        """Test marking a single notification as read."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={}))

        result = await mark_notification_read(ctx=MagicMock(), notification_id="N001")

        assert "marked as read" in result.lower()
        bypass_auth.post.assert_called_once_with("/notifications/N001/read/")

    @pytest.mark.asyncio
    async def test_marks_all_notifications(self, bypass_auth):
        """Test marking all notifications as read."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={"count": 5}))

        result = await mark_notification_read(ctx=MagicMock(), mark_all=True)

        assert "5" in result
        assert "marked" in result.lower()
        bypass_auth.post.assert_called_once_with("/notifications/mark-all-read/")

    @pytest.mark.asyncio
    async def test_requires_id_or_mark_all(self, bypass_auth):
        """Test error when neither id nor mark_all is provided."""
        result = await mark_notification_read(ctx=MagicMock())

        assert "specify" in result.lower() or "notification_id" in result
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test mark_notification_read handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.post = AsyncMock(side_effect=APIError("API error", 500))

        result = await mark_notification_read(ctx=MagicMock(), notification_id="N001")

        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_mark_all_returns_default_count(self, bypass_auth):
        """Test mark_all returns 'all' when count not provided."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={}))

        result = await mark_notification_read(ctx=MagicMock(), mark_all=True)

        assert "all" in result.lower()


class TestFormatNotificationList:
    """Tests for format_notification_list helper."""

    def test_empty_list(self):
        """Test formatting empty notification list."""
        result = format_notification_list([], 0)
        assert "No notifications found" in result

    def test_unread_notification(self):
        """Test formatting unread notification."""
        notifications = [{"title": "New Booking", "message": "New booking request", "read": False}]
        result = format_notification_list(notifications, 1)

        assert "📬" in result  # unread indicator
        assert "New Booking" in result

    def test_read_notification(self):
        """Test formatting read notification."""
        notifications = [{"title": "Old Notification", "message": "Already read", "read": True}]
        result = format_notification_list(notifications, 0)

        assert "📭" in result  # read indicator
        assert "Old Notification" in result

    def test_unread_count_display(self):
        """Test unread count is displayed."""
        notifications = [
            {"title": "N1", "read": False},
            {"title": "N2", "read": False},
            {"title": "N3", "read": True},
        ]
        result = format_notification_list(notifications, 2)

        assert "2 unread" in result

    def test_message_truncation(self):
        """Test long messages are truncated."""
        long_message = "A" * 200
        notifications = [{"title": "Test", "message": long_message, "read": True}]
        result = format_notification_list(notifications, 0)

        assert "..." in result

    def test_message_not_shown_if_same_as_title(self):
        """Test message not shown if same as title."""
        notifications = [{"title": "New Booking", "message": "New Booking", "read": True}]
        result = format_notification_list(notifications, 0)

        # Message should only appear once (as title)
        assert result.count("New Booking") == 1

    def test_created_at_displayed(self):
        """Test created_at timestamp is displayed."""
        notifications = [
            {
                "title": "Test",
                "read": True,
                "created_at": "2026-01-15T10:00:00Z",
            }
        ]
        result = format_notification_list(notifications, 0)

        assert "2026-01-15" in result

    def test_type_displayed(self):
        """Test notification type is displayed."""
        notifications = [{"title": "Test", "read": True, "type": "booking_request"}]
        result = format_notification_list(notifications, 0)

        assert "booking_request" in result

    def test_uses_message_as_fallback_title(self):
        """Test message is used as title fallback."""
        notifications = [{"message": "Important message", "read": True}]
        result = format_notification_list(notifications, 0)

        assert "Important message" in result
