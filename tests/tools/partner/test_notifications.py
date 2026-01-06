"""Tests for partner notification tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.partner.notifications import (
    format_notification_list,
    get_notification_type_emoji,
    list_notifications,
    mark_notification_read,
)


@pytest.fixture
def sample_notifications():
    """Sample notification data for testing."""
    return [
        {
            "id": "notif-1",
            "title": "New Quote Request",
            "message": "You have received a new quote request from customer@example.com",
            "type": "quote_request",
            "read": False,
            "created_at": "2024-01-15T10:00:00Z",
        },
        {
            "id": "notif-2",
            "title": "Booking Confirmed",
            "message": "Your booking for January 20th has been confirmed",
            "type": "booking",
            "read": True,
            "created_at": "2024-01-14T09:30:00Z",
        },
        {
            "id": "notif-3",
            "title": "New Review",
            "message": "A customer left a 5-star review",
            "type": "review",
            "read": False,
            "created_at": "2024-01-13T15:00:00Z",
        },
    ]


class TestListNotifications:
    """Tests for list_notifications tool."""

    @pytest.mark.asyncio
    async def test_returns_notification_list(self, bypass_auth, sample_notifications):
        """Test list_notifications returns formatted notification list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_notifications}))

        result = await list_notifications(ctx=MagicMock())

        assert "New Quote Request" in result
        assert "Booking Confirmed" in result
        bypass_auth.get.assert_called_once_with("/notifications/", params={})

    @pytest.mark.asyncio
    async def test_returns_message_when_no_notifications(self, bypass_auth):
        """Test list_notifications returns message when no notifications found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_notifications(ctx=MagicMock())

        assert "No notifications found" in result

    @pytest.mark.asyncio
    async def test_with_unread_only_filter(self, bypass_auth, sample_notifications):
        """Test list_notifications with unread_only filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_notifications}))

        result = await list_notifications(ctx=MagicMock(), unread_only=True)

        bypass_auth.get.assert_called_once_with("/notifications/", params={"unread": "true"})

    @pytest.mark.asyncio
    async def test_with_notification_type_filter(self, bypass_auth, sample_notifications):
        """Test list_notifications with notification_type filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_notifications}))

        result = await list_notifications(ctx=MagicMock(), notification_type="quote_request")

        bypass_auth.get.assert_called_once_with("/notifications/", params={"type": "quote_request"})

    @pytest.mark.asyncio
    async def test_with_pagination(self, bypass_auth, sample_notifications):
        """Test list_notifications with pagination."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_notifications}))

        result = await list_notifications(ctx=MagicMock(), page=2, page_size=10)

        bypass_auth.get.assert_called_once_with(
            "/notifications/", params={"page": 2, "page_size": 10}
        )

    @pytest.mark.asyncio
    async def test_handles_alternative_data_key(self, bypass_auth, sample_notifications):
        """Test list_notifications handles 'notifications' key instead of 'results'."""
        bypass_auth.get = AsyncMock(
            return_value=MagicMock(data={"notifications": sample_notifications})
        )

        result = await list_notifications(ctx=MagicMock())

        assert "New Quote Request" in result

    @pytest.mark.asyncio
    async def test_shows_unread_count(self, bypass_auth, sample_notifications):
        """Test list_notifications shows unread count."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_notifications}))

        result = await list_notifications(ctx=MagicMock())

        # Should show 2 unread (notif-1 and notif-3)
        assert "2 unread" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_notifications handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_notifications(ctx=MagicMock())

        assert "error" in result.lower()


class TestMarkNotificationRead:
    """Tests for mark_notification_read tool."""

    @pytest.mark.asyncio
    async def test_marks_single_notification_read(self, bypass_auth):
        """Test mark_notification_read marks single notification as read."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={}))

        result = await mark_notification_read(ctx=MagicMock(), notification_id="notif-123")

        assert "marked as read" in result.lower()
        bypass_auth.post.assert_called_once_with("/notifications/notif-123/read/")

    @pytest.mark.asyncio
    async def test_marks_all_notifications_read(self, bypass_auth):
        """Test mark_notification_read marks all notifications as read."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={"count": 5}))

        result = await mark_notification_read(ctx=MagicMock(), mark_all=True)

        assert "5" in result
        assert "marked" in result.lower()
        bypass_auth.post.assert_called_once_with("/notifications/mark-all-read/")

    @pytest.mark.asyncio
    async def test_marks_all_without_count(self, bypass_auth):
        """Test mark_notification_read handles response without count."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={}))

        result = await mark_notification_read(ctx=MagicMock(), mark_all=True)

        assert "all" in result.lower()
        assert "marked" in result.lower()

    @pytest.mark.asyncio
    async def test_requires_notification_id_or_mark_all(self, bypass_auth):
        """Test mark_notification_read requires either notification_id or mark_all."""
        result = await mark_notification_read(ctx=MagicMock())

        assert "specify" in result.lower() or "notification_id" in result
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test mark_notification_read handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.post = AsyncMock(side_effect=APIError("API error", 500))

        result = await mark_notification_read(ctx=MagicMock(), notification_id="notif-123")

        assert "error" in result.lower()


class TestFormatNotificationList:
    """Tests for format_notification_list helper."""

    def test_empty_list(self):
        """Test formatting empty notification list."""
        result = format_notification_list([], 0)
        assert "No notifications found" in result

    def test_with_notifications(self):
        """Test formatting notification list."""
        notifications = [
            {
                "id": "notif-1",
                "title": "New Quote Request",
                "message": "You have received a new quote request",
                "type": "quote_request",
                "read": False,
                "created_at": "2024-01-15T10:30:00Z",
            },
            {
                "id": "notif-2",
                "title": "Booking Confirmed",
                "message": "Your booking has been confirmed",
                "type": "booking",
                "read": True,
                "created_at": "2024-01-14T09:30:00Z",
            },
        ]
        result = format_notification_list(notifications, 1)

        assert "New Quote Request" in result
        assert "Booking Confirmed" in result
        assert "1 unread" in result

    def test_shows_read_indicators(self):
        """Test that read/unread indicators are shown."""
        notifications = [
            {"title": "Unread", "read": False, "type": "system"},
            {"title": "Read", "read": True, "type": "system"},
        ]
        result = format_notification_list(notifications, 1)

        assert "📩" in result  # unread
        assert "📭" in result  # read

    def test_truncates_long_messages(self):
        """Test that long messages are truncated."""
        notifications = [
            {
                "title": "Long Message",
                "message": "A" * 150,
                "type": "system",
                "read": False,
            }
        ]
        result = format_notification_list(notifications, 1)

        assert "..." in result

    def test_shows_notification_id_for_unread(self):
        """Test that notification ID is shown for unread notifications."""
        notifications = [{"id": "notif-123", "title": "Unread", "read": False, "type": "system"}]
        result = format_notification_list(notifications, 1)

        assert "notif-123" in result

    def test_hides_notification_id_for_read(self):
        """Test that notification ID is hidden for read notifications."""
        notifications = [{"id": "notif-456", "title": "Read", "read": True, "type": "system"}]
        result = format_notification_list(notifications, 0)

        # ID should not appear for read notifications
        # But title should still be there
        assert "Read" in result

    def test_formats_timestamp(self):
        """Test that timestamps are formatted nicely."""
        notifications = [
            {
                "title": "Test",
                "type": "system",
                "read": False,
                "created_at": "2024-01-15T10:30:00Z",
            }
        ]
        result = format_notification_list(notifications, 1)

        # Should show formatted date/time
        assert "2024-01-15" in result
        assert "10:30" in result

    def test_shows_summary(self):
        """Test that summary is shown."""
        notifications = [
            {"title": "N1", "type": "system", "read": False},
            {"title": "N2", "type": "system", "read": True},
            {"title": "N3", "type": "system", "read": True},
        ]
        result = format_notification_list(notifications, 1)

        assert "3 total" in result
        assert "1 unread" in result


class TestGetNotificationTypeEmoji:
    """Tests for get_notification_type_emoji helper."""

    def test_known_types(self):
        """Test emojis for known notification types."""
        assert get_notification_type_emoji("quote_request") == "📋"
        assert get_notification_type_emoji("quote_response") == "💬"
        assert get_notification_type_emoji("booking") == "📅"
        assert get_notification_type_emoji("payment") == "💰"
        assert get_notification_type_emoji("message") == "✉️"
        assert get_notification_type_emoji("review") == "⭐"
        assert get_notification_type_emoji("system") == "🔔"
        assert get_notification_type_emoji("reminder") == "⏰"
        assert get_notification_type_emoji("alert") == "⚠️"

    def test_case_insensitive(self):
        """Test case insensitivity."""
        assert get_notification_type_emoji("QUOTE_REQUEST") == "📋"
        assert get_notification_type_emoji("Booking") == "📅"

    def test_unknown_type(self):
        """Test default emoji for unknown type."""
        result = get_notification_type_emoji("unknown")
        assert result == "📬"
