"""Tests for admin quote request management tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.tools.admin.quotes import (
    get_quote_request_details,
    get_quote_request_statistics,
    list_quote_requests,
)


class TestListQuoteRequests:
    """Tests for list_quote_requests tool."""

    @pytest.mark.asyncio
    async def test_list_quotes_returns_formatted_list(
        self, mock_context, bypass_auth, sample_quote_requests
    ):
        """Test that list_quote_requests returns formatted list."""
        bypass_auth.get = AsyncMock(
            return_value=MagicMock(data={"quote_requests": sample_quote_requests})
        )

        result = await list_quote_requests(ctx=mock_context)

        assert "qr-1" in result or "pending" in result
        assert "qr-2" in result or "accepted" in result

    @pytest.mark.asyncio
    async def test_list_quotes_with_status_filter(self, mock_context, bypass_auth):
        """Test filtering quotes by status."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"quote_requests": []}))

        await list_quote_requests(ctx=mock_context, status="pending")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["status"] == "pending"

    @pytest.mark.asyncio
    async def test_list_quotes_with_date_filter(self, mock_context, bypass_auth):
        """Test filtering quotes by date range."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"quote_requests": []}))

        await list_quote_requests(ctx=mock_context, start_date="2024-01-01", end_date="2024-01-31")

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_list_quotes_with_natural_language_dates(self, mock_context, bypass_auth):
        """Test filtering with natural language dates."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"quote_requests": []}))

        await list_quote_requests(ctx=mock_context, start_date="last week")

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_list_quotes_with_partner_email_filter(self, mock_context, bypass_auth):
        """Test filtering quotes by partner email."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"quote_requests": []}))

        await list_quote_requests(ctx=mock_context, partner_email="partner@example.com")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["partner_email"] == "partner@example.com"

    @pytest.mark.asyncio
    async def test_list_quotes_with_pagination(self, mock_context, bypass_auth):
        """Test pagination parameters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"quote_requests": []}))

        await list_quote_requests(ctx=mock_context, page=2, page_size=15)

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["page"] == 2
        assert call_args[1]["params"]["page_size"] == 15

    @pytest.mark.asyncio
    async def test_list_quotes_empty_result(self, mock_context, bypass_auth):
        """Test empty quote list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"quote_requests": []}))

        result = await list_quote_requests(ctx=mock_context)

        assert "No quote requests found" in result

    @pytest.mark.asyncio
    async def test_list_quotes_api_error(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await list_quote_requests(ctx=mock_context)

        assert isinstance(result, str)


class TestGetQuoteRequestDetails:
    """Tests for get_quote_request_details tool."""

    @pytest.mark.asyncio
    async def test_get_quote_details_success(self, mock_context, bypass_auth):
        """Test getting quote details successfully."""
        quote_data = {
            "id": "quote-123",
            "event_name": "Birthday Party",
            "event_date": "2024-02-15",
            "status": "pending",
            "customer": {"email": "customer@example.com"},
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"quote_request": quote_data}))

        result = await get_quote_request_details(ctx=mock_context, quote_request_id="quote-123")

        assert "quote-123" in result
        bypass_auth.get.assert_called_with("/admin/quote-requests/quote-123/")

    @pytest.mark.asyncio
    async def test_quote_not_found(self, mock_context, bypass_auth):
        """Test quote not found scenario."""
        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_quote_request_details(
            ctx=mock_context, quote_request_id="nonexistent-quote"
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_quote_request_details(ctx=mock_context, quote_request_id="quote-123")

        assert isinstance(result, str)


class TestGetQuoteRequestStatistics:
    """Tests for get_quote_request_statistics tool."""

    @pytest.mark.asyncio
    async def test_returns_statistics(self, mock_context, bypass_auth, sample_statistics):
        """Test getting quote statistics successfully."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        result = await get_quote_request_statistics(ctx=mock_context)

        bypass_auth.get.assert_called_with("/admin/quote-requests/statistics/", params={})
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_with_date_filters(self, mock_context, bypass_auth, sample_statistics):
        """Test getting statistics with date filters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        await get_quote_request_statistics(
            ctx=mock_context, start_date="2024-01-01", end_date="2024-01-31"
        )

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_quote_request_statistics(ctx=mock_context)

        assert isinstance(result, str)
