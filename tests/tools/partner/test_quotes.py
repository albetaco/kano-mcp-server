"""Tests for partner quote request tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.partner.quotes import (
    accept_quote_request,
    format_quote_acceptance,
    format_quote_request_detailed,
    format_quote_request_list,
    format_quote_statistics,
    get_quote_request_details,
    get_quote_request_statistics,
    get_status_emoji,
    list_quote_requests,
    reject_quote_request,
)


class TestListQuoteRequests:
    """Tests for list_quote_requests tool."""

    @pytest.mark.asyncio
    async def test_returns_quote_request_list(self, bypass_auth, sample_quote_requests):
        """Test list_quote_requests returns formatted quote request list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_quote_requests}))

        result = await list_quote_requests(ctx=MagicMock())

        assert "qr-1" in result
        assert "qr-2" in result
        bypass_auth.get.assert_called_once_with("/partner/quote-requests/", params={})

    @pytest.mark.asyncio
    async def test_returns_message_when_no_quote_requests(self, bypass_auth):
        """Test list_quote_requests returns message when no quote requests found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_quote_requests(ctx=MagicMock())

        assert "No quote requests found" in result

    @pytest.mark.asyncio
    async def test_with_status_filter(self, bypass_auth, sample_quote_requests):
        """Test list_quote_requests with status filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_quote_requests}))

        result = await list_quote_requests(ctx=MagicMock(), status="pending")

        bypass_auth.get.assert_called_once_with(
            "/partner/quote-requests/", params={"status": "pending"}
        )

    @pytest.mark.asyncio
    async def test_with_date_filters(self, bypass_auth, sample_quote_requests):
        """Test list_quote_requests with date filters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_quote_requests}))

        result = await list_quote_requests(
            ctx=MagicMock(), start_date="2024-01-01", end_date="2024-01-31"
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert "start_date" in call_params
        assert "end_date" in call_params

    @pytest.mark.asyncio
    async def test_with_customer_email_filter(self, bypass_auth, sample_quote_requests):
        """Test list_quote_requests with customer email filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_quote_requests}))

        result = await list_quote_requests(ctx=MagicMock(), customer_email="customer@example.com")

        bypass_auth.get.assert_called_once_with(
            "/partner/quote-requests/",
            params={"customer_email": "customer@example.com"},
        )

    @pytest.mark.asyncio
    async def test_with_pagination(self, bypass_auth, sample_quote_requests):
        """Test list_quote_requests with pagination."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_quote_requests}))

        result = await list_quote_requests(ctx=MagicMock(), page=2, page_size=10)

        bypass_auth.get.assert_called_once_with(
            "/partner/quote-requests/", params={"page": 2, "page_size": 10}
        )

    @pytest.mark.asyncio
    async def test_handles_alternative_data_key(self, bypass_auth, sample_quote_requests):
        """Test list_quote_requests handles 'quote_requests' key."""
        bypass_auth.get = AsyncMock(
            return_value=MagicMock(data={"quote_requests": sample_quote_requests})
        )

        result = await list_quote_requests(ctx=MagicMock())

        assert "qr-1" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_quote_requests handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_quote_requests(ctx=MagicMock())

        assert "error" in result.lower()


class TestGetQuoteRequestDetails:
    """Tests for get_quote_request_details tool."""

    @pytest.mark.asyncio
    async def test_returns_quote_request_details(self, bypass_auth):
        """Test get_quote_request_details returns formatted details."""
        quote_request_data = {
            "id": "qr-123",
            "status": "pending",
            "customer": {
                "full_name": "John Doe",
                "email": "john@example.com",
                "phone": "+30 123 456 789",
            },
            "event_date": "2024-02-15",
            "event_type": "Birthday Party",
            "guest_count": 25,
            "description": "A special birthday celebration",
            "created_at": "2024-01-10T10:00:00Z",
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=quote_request_data))

        result = await get_quote_request_details(ctx=MagicMock(), quote_request_id="qr-123")

        assert "qr-123" in result
        assert "John Doe" in result
        assert "john@example.com" in result
        bypass_auth.get.assert_called_once_with("/partner/quote-requests/qr-123/")

    @pytest.mark.asyncio
    async def test_quote_request_not_found(self, bypass_auth):
        """Test get_quote_request_details handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_quote_request_details(ctx=MagicMock(), quote_request_id="qr-999")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_quote_request_details handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_quote_request_details(ctx=MagicMock(), quote_request_id="qr-123")

        assert "error" in result.lower()


class TestAcceptQuoteRequest:
    """Tests for accept_quote_request tool."""

    @pytest.mark.asyncio
    async def test_accepts_quote_request_successfully(self, bypass_auth):
        """Test accept_quote_request submits quote successfully."""
        response_data = {"quote_id": "q-123", "valid_until": "2024-02-28"}
        bypass_auth.post = AsyncMock(return_value=MagicMock(data=response_data))

        result = await accept_quote_request(
            ctx=MagicMock(),
            quote_request_id="qr-123",
            quoted_price=150.00,
            message="Looking forward to serving you!",
        )

        assert "Successfully" in result or "✅" in result
        assert "150" in result
        bypass_auth.post.assert_called_once()
        call_data = bypass_auth.post.call_args[1]["data"]
        assert call_data["action"] == "accept"
        assert call_data["quoted_price"] == 150.00
        assert call_data["message"] == "Looking forward to serving you!"

    @pytest.mark.asyncio
    async def test_accepts_with_valid_until_date(self, bypass_auth):
        """Test accept_quote_request with valid_until date."""
        response_data = {"quote_id": "q-123"}
        bypass_auth.post = AsyncMock(return_value=MagicMock(data=response_data))

        result = await accept_quote_request(
            ctx=MagicMock(),
            quote_request_id="qr-123",
            quoted_price=200.00,
            valid_until="2024-02-28",
        )

        call_data = bypass_auth.post.call_args[1]["data"]
        assert "valid_until" in call_data

    @pytest.mark.asyncio
    async def test_rejects_invalid_quoted_price(self, bypass_auth):
        """Test accept_quote_request rejects zero or negative price."""
        result = await accept_quote_request(
            ctx=MagicMock(), quote_request_id="qr-123", quoted_price=0
        )

        assert "positive number" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_negative_quoted_price(self, bypass_auth):
        """Test accept_quote_request rejects negative price."""
        result = await accept_quote_request(
            ctx=MagicMock(), quote_request_id="qr-123", quoted_price=-50
        )

        assert "positive number" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_quote_request_not_found(self, bypass_auth):
        """Test accept_quote_request handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.post = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await accept_quote_request(
            ctx=MagicMock(), quote_request_id="qr-999", quoted_price=100
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test accept_quote_request handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.post = AsyncMock(side_effect=APIError("API error", 500))

        result = await accept_quote_request(
            ctx=MagicMock(), quote_request_id="qr-123", quoted_price=100
        )

        assert "error" in result.lower()


class TestRejectQuoteRequest:
    """Tests for reject_quote_request tool."""

    @pytest.mark.asyncio
    async def test_rejects_quote_request_successfully(self, bypass_auth):
        """Test reject_quote_request rejects successfully."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={}))

        result = await reject_quote_request(ctx=MagicMock(), quote_request_id="qr-123")

        assert "rejected" in result.lower()
        assert "qr-123" in result
        bypass_auth.post.assert_called_once_with(
            "/partner/quote-requests/qr-123/respond/", data={"action": "reject"}
        )

    @pytest.mark.asyncio
    async def test_rejects_with_reason(self, bypass_auth):
        """Test reject_quote_request with reason."""
        bypass_auth.post = AsyncMock(return_value=MagicMock(data={}))

        result = await reject_quote_request(
            ctx=MagicMock(),
            quote_request_id="qr-123",
            reason="Fully booked for that date",
        )

        assert "rejected" in result.lower()
        assert "Fully booked" in result
        call_data = bypass_auth.post.call_args[1]["data"]
        assert call_data["reason"] == "Fully booked for that date"

    @pytest.mark.asyncio
    async def test_quote_request_not_found(self, bypass_auth):
        """Test reject_quote_request handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.post = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await reject_quote_request(ctx=MagicMock(), quote_request_id="qr-999")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test reject_quote_request handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.post = AsyncMock(side_effect=APIError("API error", 500))

        result = await reject_quote_request(ctx=MagicMock(), quote_request_id="qr-123")

        assert "error" in result.lower()


class TestGetQuoteRequestStatistics:
    """Tests for get_quote_request_statistics tool."""

    @pytest.mark.asyncio
    async def test_returns_statistics(self, bypass_auth):
        """Test get_quote_request_statistics returns formatted statistics."""
        stats_data = {
            "total": 100,
            "by_status": {"pending": 20, "accepted": 60, "rejected": 20},
            "conversion_rate": 60,
            "avg_response_time": "2 hours",
            "total_revenue": 15000,
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=stats_data))

        result = await get_quote_request_statistics(ctx=MagicMock())

        assert "100" in result
        assert "60" in result
        bypass_auth.get.assert_called_once_with("/partner/quote-requests/statistics/", params={})

    @pytest.mark.asyncio
    async def test_with_date_filters(self, bypass_auth):
        """Test get_quote_request_statistics with date filters."""
        stats_data = {"total": 50}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=stats_data))

        result = await get_quote_request_statistics(
            ctx=MagicMock(), start_date="2024-01-01", end_date="2024-01-31"
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert "start_date" in call_params
        assert "end_date" in call_params

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_quote_request_statistics handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_quote_request_statistics(ctx=MagicMock())

        assert "error" in result.lower()


class TestFormatQuoteRequestList:
    """Tests for format_quote_request_list helper."""

    def test_empty_list(self):
        """Test formatting empty quote request list."""
        result = format_quote_request_list([])
        assert "No quote requests found" in result

    def test_with_quote_requests(self):
        """Test formatting quote request list."""
        quote_requests = [
            {
                "id": "qr-1",
                "status": "pending",
                "customer": {"email": "customer@example.com"},
                "event_date": "2024-02-15",
                "service_type": "DJ Services",
                "created_at": "2024-01-10T10:00:00Z",
            },
            {
                "id": "qr-2",
                "status": "accepted",
                "customer": "simple@example.com",  # Simple string format
                "created_at": "2024-01-11T11:00:00Z",
            },
        ]
        result = format_quote_request_list(quote_requests)

        assert "qr-1" in result
        assert "qr-2" in result
        assert "customer@example.com" in result
        assert "DJ Services" in result
        assert "Pending" in result
        assert "Accepted" in result

    def test_status_emoji_display(self):
        """Test that status emojis are displayed."""
        quote_requests = [
            {"id": "qr-1", "status": "pending"},
            {"id": "qr-2", "status": "accepted"},
            {"id": "qr-3", "status": "rejected"},
        ]
        result = format_quote_request_list(quote_requests)

        assert "⏳" in result  # pending
        assert "✅" in result  # accepted
        assert "❌" in result  # rejected


class TestFormatQuoteRequestDetailed:
    """Tests for format_quote_request_detailed helper."""

    def test_basic_formatting(self):
        """Test basic quote request formatting."""
        quote_request = {"id": "qr-123", "status": "pending"}
        result = format_quote_request_detailed(quote_request)

        assert "qr-123" in result
        assert "Pending" in result

    def test_with_customer_info(self):
        """Test formatting with customer information."""
        quote_request = {
            "id": "qr-123",
            "status": "pending",
            "customer": {
                "full_name": "John Doe",
                "email": "john@example.com",
                "phone": "+30 123 456",
            },
        }
        result = format_quote_request_detailed(quote_request)

        assert "John Doe" in result
        assert "john@example.com" in result
        assert "+30 123 456" in result

    def test_with_event_details(self):
        """Test formatting with event details."""
        quote_request = {
            "id": "qr-123",
            "status": "pending",
            "event_date": "2024-02-15",
            "event_type": "Birthday Party",
            "guest_count": 25,
            "service_type": "Catering",
        }
        result = format_quote_request_detailed(quote_request)

        assert "2024-02-15" in result
        assert "Birthday Party" in result
        assert "25" in result
        assert "Catering" in result

    def test_truncates_long_description(self):
        """Test that long descriptions are truncated."""
        quote_request = {
            "id": "qr-123",
            "status": "pending",
            "description": "A" * 350,
        }
        result = format_quote_request_detailed(quote_request)

        assert "..." in result

    def test_with_budget_and_special_requests(self):
        """Test formatting with budget and special requests."""
        quote_request = {
            "id": "qr-123",
            "status": "pending",
            "budget": 500,
            "special_requests": "Vegetarian options only",
        }
        result = format_quote_request_detailed(quote_request)

        assert "€500" in result
        assert "Vegetarian options only" in result

    def test_with_quote_response(self):
        """Test formatting with existing quote response."""
        quote_request = {
            "id": "qr-123",
            "status": "accepted",
            "quote": {
                "quoted_price": 350,
                "valid_until": "2024-02-28",
                "message": "Happy to serve you!",
            },
        }
        result = format_quote_request_detailed(quote_request)

        assert "Your Quote" in result
        assert "350" in result
        assert "2024-02-28" in result
        assert "Happy to serve you!" in result

    def test_with_timestamps(self):
        """Test formatting with timestamps."""
        quote_request = {
            "id": "qr-123",
            "status": "pending",
            "created_at": "2024-01-10T10:00:00Z",
            "updated_at": "2024-01-11T11:00:00Z",
            "expires_at": "2024-01-20T10:00:00Z",
        }
        result = format_quote_request_detailed(quote_request)

        assert "Timeline" in result
        assert "Received" in result
        assert "Last Updated" in result
        assert "Expires" in result


class TestFormatQuoteAcceptance:
    """Tests for format_quote_acceptance helper."""

    def test_basic_formatting(self):
        """Test basic quote acceptance formatting."""
        result = format_quote_acceptance({}, 150.00)

        assert "Successfully" in result or "✅" in result
        assert "150" in result

    def test_with_valid_until(self):
        """Test formatting with valid_until date."""
        result = format_quote_acceptance({"valid_until": "2024-02-28"}, 200.00)

        assert "2024-02-28" in result

    def test_with_quote_id(self):
        """Test formatting with quote ID."""
        result = format_quote_acceptance({"quote_id": "q-123"}, 100.00)

        assert "q-123" in result


class TestFormatQuoteStatistics:
    """Tests for format_quote_statistics helper."""

    def test_with_complete_stats(self):
        """Test formatting with complete statistics."""
        stats = {
            "total": 100,
            "by_status": {"pending": 20, "accepted": 60, "rejected": 20},
            "conversion_rate": 60,
            "avg_response_time": "2 hours",
            "total_revenue": 15000,
            "average_quote_value": 250,
        }
        result = format_quote_statistics(stats)

        assert "100" in result
        assert "60" in result
        assert "2 hours" in result
        assert "15000" in result
        assert "250" in result

    def test_with_period_comparison(self):
        """Test formatting with period comparison."""
        stats = {
            "total": 100,
            "previous_period": 80,
            "current_period": 100,
        }
        result = format_quote_statistics(stats)

        assert "📈" in result or "%" in result

    def test_with_period_decrease(self):
        """Test formatting with period decrease."""
        stats = {
            "total": 60,
            "previous_period": 80,
            "current_period": 60,
        }
        result = format_quote_statistics(stats)

        # Should show downward trend
        assert "📉" in result or "%" in result

    def test_falls_back_to_generic_formatter(self):
        """Test fallback to generic formatter for flat stats."""
        stats = {"custom_stat": 42, "another_stat": "value"}
        result = format_quote_statistics(stats)

        # Should still produce output
        assert len(result) > 0


class TestGetStatusEmoji:
    """Tests for get_status_emoji helper."""

    def test_known_statuses(self):
        """Test emojis for known statuses."""
        assert get_status_emoji("pending") == "⏳"
        assert get_status_emoji("accepted") == "✅"
        assert get_status_emoji("rejected") == "❌"
        assert get_status_emoji("expired") == "⏰"
        assert get_status_emoji("completed") == "🎉"
        assert get_status_emoji("cancelled") == "🚫"

    def test_case_insensitive(self):
        """Test case insensitivity."""
        assert get_status_emoji("PENDING") == "⏳"
        assert get_status_emoji("Accepted") == "✅"

    def test_unknown_status(self):
        """Test default emoji for unknown status."""
        result = get_status_emoji("unknown")
        assert result == "📋"
