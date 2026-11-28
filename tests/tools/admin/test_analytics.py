"""Tests for admin analytics tools."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import APIError
from mcp_server.tools.admin.analytics import (
    check_system_health,
    generate_platform_report,
    get_api_errors,
    get_platform_statistics,
)
from mcp_server.utils.formatters import format_statistics


class TestCheckSystemHealth:
    """Tests for check_system_health tool."""

    @pytest.mark.asyncio
    async def test_returns_health_status(self, mock_context, bypass_auth):
        """Test that system health check returns status."""
        # Mock the generated client's health_retrieve call
        mock_response = MagicMock()
        mock_response.parsed = MagicMock()
        mock_response.parsed.status = "healthy"

        with patch(
            "mcp_server.tools.admin.analytics.health_retrieve.asyncio_detailed",
            new_callable=AsyncMock,
            return_value=mock_response,
        ):
            result = await check_system_health(ctx=mock_context)

        assert "healthy" in result.lower() or "operational" in result.lower()

    @pytest.mark.asyncio
    async def test_returns_operational_without_status(self, mock_context, bypass_auth):
        """Test that health check returns operational even without parsed status."""
        mock_response = MagicMock()
        mock_response.parsed = None

        with patch(
            "mcp_server.tools.admin.analytics.health_retrieve.asyncio_detailed",
            new_callable=AsyncMock,
            return_value=mock_response,
        ):
            result = await check_system_health(ctx=mock_context)

        assert "operational" in result.lower()

    @pytest.mark.asyncio
    async def test_error_handled_gracefully(self, mock_context, bypass_auth):
        """Test that errors are handled gracefully."""
        with patch(
            "mcp_server.tools.admin.analytics.health_retrieve.asyncio_detailed",
            new_callable=AsyncMock,
            side_effect=Exception("Connection error"),
        ):
            result = await check_system_health(ctx=mock_context)

        assert "failed" in result.lower()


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


class TestGetApiErrors:
    """Tests for get_api_errors tool."""

    @pytest.mark.asyncio
    async def test_returns_errors(self, mock_context, bypass_auth):
        """Test that API errors are returned."""
        errors_data = {
            "results": [
                {
                    "message": "Database error",
                    "severity": "error",
                    "timestamp": "2024-01-20T10:00:00Z",
                },
                {
                    "message": "Timeout error",
                    "severity": "warning",
                    "timestamp": "2024-01-20T11:00:00Z",
                },
            ]
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=errors_data))

        result = await get_api_errors(ctx=mock_context)

        assert "Database error" in result
        assert "Timeout error" in result

    @pytest.mark.asyncio
    async def test_no_errors_found(self, mock_context, bypass_auth):
        """Test when no errors are found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await get_api_errors(ctx=mock_context)

        assert "No API errors found" in result

    @pytest.mark.asyncio
    async def test_with_hours_filter(self, mock_context, bypass_auth):
        """Test filtering errors by hours."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await get_api_errors(ctx=mock_context, hours=24)

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["hours"] == 24

    @pytest.mark.asyncio
    async def test_with_severity_filter(self, mock_context, bypass_auth):
        """Test filtering errors by severity."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await get_api_errors(ctx=mock_context, severity="critical")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["severity"] == "critical"

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_api_errors(ctx=mock_context)

        assert isinstance(result, str)


class TestGeneratePlatformReport:
    """Tests for generate_platform_report tool."""

    @pytest.mark.asyncio
    async def test_returns_report(self, mock_context, bypass_auth):
        """Test getting platform report."""
        report_data = {
            "period": "2024-01",
            "summary": "Monthly activity summary",
            "data": {"total_bookings": 100, "total_revenue": 5000},
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=report_data))

        result = await generate_platform_report(ctx=mock_context)

        assert "Platform Report" in result

    @pytest.mark.asyncio
    async def test_with_report_type(self, mock_context, bypass_auth):
        """Test getting report with specific type."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={}))

        await generate_platform_report(ctx=mock_context, report_type="revenue")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["report_type"] == "revenue"

    @pytest.mark.asyncio
    async def test_with_date_filters(self, mock_context, bypass_auth):
        """Test getting report with date filters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={}))

        await generate_platform_report(
            ctx=mock_context, start_date="2024-01-01", end_date="2024-03-31"
        )

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await generate_platform_report(ctx=mock_context)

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
