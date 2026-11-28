"""Tests for admin analytics tools."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import APIError
from mcp_server.tools.admin.analytics import get_platform_statistics
from mcp_server.utils.formatters import format_statistics


class TestGetPlatformStatistics:
    """Tests for get_platform_statistics tool."""

    @pytest.mark.asyncio
    async def test_returns_statistics(self, mock_context, bypass_auth, sample_statistics):
        """Test that platform statistics are returned."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        result = await get_platform_statistics(ctx=mock_context)

        bypass_auth.get.assert_called_with("/admin/statistics/", params={})
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_reads_the_mobile_api_response_shape(self, mock_context, bypass_auth):
        """The Mobile API wraps the figures in data.statistics, and each figure gets a line."""
        mobile_api_data = {
            "statistics": {
                "total_users": 1200,
                "new_users": 40,
                "total_venues": 95,
                "total_bookings": 85,
                "confirmed_bookings": 70,
                "cancelled_bookings": 6,
                "total_revenue": "15300.00",
                "average_booking_value": "180.00",
                "quote_requests_count": 31,
                "start_date": "2026-11-01",
                "end_date": "2026-11-28",
            }
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=mobile_api_data))

        result = await get_platform_statistics(ctx=mock_context)

        assert "**Total Bookings:** 85" in result
        assert "**Total Revenue:** 15300.00" in result
        assert "**Quote Requests Count:** 31" in result
        assert "{" not in result

    @pytest.mark.asyncio
    async def test_dates_are_sent_as_iso_dates(self, mock_context, bypass_auth, sample_statistics):
        """The Mobile API accepts YYYY-MM-DD and nothing else."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        await get_platform_statistics(
            ctx=mock_context, start_date="2026-11-01", end_date="2026-11-28"
        )

        params = bypass_auth.get.call_args[1]["params"]
        assert params == {"start_date": "2026-11-01", "end_date": "2026-11-28"}

    @pytest.mark.asyncio
    async def test_with_date_range(self, mock_context, bypass_auth, sample_statistics):
        """Test getting statistics with date range."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        await get_platform_statistics(
            ctx=mock_context, start_date="2024-01-01", end_date="2024-01-31"
        )

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_with_natural_language_dates(self, mock_context, bypass_auth, sample_statistics):
        """Test getting statistics with natural language dates."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        await get_platform_statistics(ctx=mock_context, start_date="last month", end_date="today")

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_platform_statistics(ctx=mock_context)

        assert isinstance(result, str)


class TestFormatStatistics:
    """Tests for format_statistics helper function."""

    def test_basic_statistics_formatting(self, sample_statistics):
        """Test basic statistics formatting."""
        result = format_statistics(sample_statistics)

        # Numbers are formatted with comma separators
        assert "1,000" in result or "1000" in result
        assert "500" in result

    def test_empty_statistics(self):
        """Test empty statistics formatting."""
        result = format_statistics({})

        # Should handle gracefully
        assert isinstance(result, str)

    def test_nested_statistics(self):
        """Test nested statistics formatting."""
        stats = {
            "revenue": {"total": 10000, "average": 500},
            "bookings": {"total": 200, "confirmed": 180},
        }
        result = format_statistics(stats)

        assert isinstance(result, str)
