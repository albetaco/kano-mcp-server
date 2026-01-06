"""Tests for manager revenue tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.manager.revenue import (
    analyze_venue_performance,
    format_manager_statistics,
    format_revenue_report,
    format_venue_performance,
    get_revenue,
    get_statistics,
)


class TestGetRevenue:
    """Tests for get_revenue tool."""

    @pytest.mark.asyncio
    async def test_returns_revenue_report(self, bypass_auth):
        """Test get_revenue returns formatted revenue report."""
        revenue_data = {
            "total": 5000,
            "breakdown": {"January": 2000, "February": 3000},
            "by_venue": {"Kids Party Zone": 3000, "Birthday Palace": 2000},
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=revenue_data))

        result = await get_revenue(ctx=MagicMock())

        assert "5000" in result
        assert "Revenue" in result
        bypass_auth.get.assert_called_once_with("/manager/revenue/", params={})

    @pytest.mark.asyncio
    async def test_with_filters(self, bypass_auth):
        """Test get_revenue with filters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"total": 1000}))

        await get_revenue(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            start_date="2026-01-01",
            end_date="2026-01-31",
            period="daily",
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["venue_slug"] == "kids-party-zone"
        assert call_params["period"] == "daily"

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_revenue handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_revenue(ctx=MagicMock())

        assert "error" in result.lower()


class TestGetStatistics:
    """Tests for get_statistics tool."""

    @pytest.mark.asyncio
    async def test_returns_statistics(self, bypass_auth):
        """Test get_statistics returns formatted statistics."""
        stats = {
            "bookings": {"total": 100, "confirmed": 80, "cancelled": 20},
            "revenue": {"total": 15000, "average_booking": 150},
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=stats))

        result = await get_statistics(ctx=MagicMock())

        assert "100" in result or "Statistics" in result
        bypass_auth.get.assert_called_once_with("/manager/statistics/", params={})

    @pytest.mark.asyncio
    async def test_with_filters(self, bypass_auth):
        """Test get_statistics with filters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={}))

        await get_statistics(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            start_date="2026-01-01",
            end_date="2026-01-31",
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["venue_slug"] == "kids-party-zone"

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_statistics handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_statistics(ctx=MagicMock())

        assert "error" in result.lower()


class TestAnalyzeVenuePerformance:
    """Tests for analyze_venue_performance tool."""

    @pytest.mark.asyncio
    async def test_returns_performance_analysis(self, bypass_auth):
        """Test analyze_venue_performance returns performance analysis."""
        stats = {"total_bookings": 50, "occupancy_rate": 75, "trend": 10}
        revenue = {"total": 7500, "previous_period": 6000}
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data=stats),  # statistics
                MagicMock(data=revenue),  # revenue
            ]
        )

        result = await analyze_venue_performance(
            ctx=MagicMock(), venue_slug="kids-party-zone", period="last_month"
        )

        assert "Performance" in result or "kids-party-zone" in result
        assert bypass_auth.get.call_count == 2

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test analyze_venue_performance handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await analyze_venue_performance(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "error" in result.lower()


class TestFormatRevenueReport:
    """Tests for format_revenue_report helper."""

    def test_basic_revenue(self):
        """Test basic revenue formatting."""
        data = {"total": 5000}
        result = format_revenue_report(data)

        assert "5000" in result
        assert "Revenue" in result

    def test_with_breakdown(self):
        """Test revenue with breakdown."""
        data = {
            "total": 5000,
            "breakdown": {"Week 1": 1000, "Week 2": 2000, "Week 3": 2000},
        }
        result = format_revenue_report(data)

        assert "Breakdown" in result
        assert "Week 1" in result

    def test_with_venue_breakdown(self):
        """Test revenue by venue."""
        data = {
            "total": 5000,
            "by_venue": {"Venue A": 3000, "Venue B": 2000},
        }
        result = format_revenue_report(data)

        assert "By Venue" in result
        assert "Venue A" in result

    def test_with_comparison(self):
        """Test revenue with period comparison."""
        data = {"total": 6000, "previous_period": 5000}
        result = format_revenue_report(data)

        # 20% increase
        assert "20" in result or "📈" in result

    def test_with_negative_comparison(self):
        """Test revenue with negative comparison."""
        data = {"total": 4000, "previous_period": 5000}
        result = format_revenue_report(data)

        # 20% decrease
        assert "📉" in result or "-" in result

    def test_with_pending_payments(self):
        """Test revenue with pending payments."""
        data = {"total": 5000, "pending": 500}
        result = format_revenue_report(data)

        assert "Pending" in result
        assert "500" in result


class TestFormatManagerStatistics:
    """Tests for format_manager_statistics helper."""

    def test_booking_statistics(self):
        """Test formatting booking statistics."""
        stats = {
            "bookings": {
                "total": 100,
                "confirmed": 80,
                "pending": 10,
                "cancelled": 5,
                "completed": 5,
            }
        }
        result = format_manager_statistics(stats)

        assert "Booking Statistics" in result
        assert "100" in result
        assert "80" in result

    def test_revenue_statistics(self):
        """Test formatting revenue statistics."""
        stats = {"revenue": {"total": 15000, "average_booking": 150}}
        result = format_manager_statistics(stats)

        assert "Revenue" in result
        assert "15000" in result
        assert "150" in result

    def test_occupancy_statistics(self):
        """Test formatting occupancy statistics."""
        stats = {"occupancy": {"rate": 75, "peak_days": ["Saturday", "Sunday"]}}
        result = format_manager_statistics(stats)

        assert "Occupancy" in result
        assert "75" in result
        assert "Saturday" in result

    def test_customer_statistics(self):
        """Test formatting customer statistics."""
        stats = {"customers": {"total": 500, "returning": 200, "new": 300}}
        result = format_manager_statistics(stats)

        assert "Customers" in result
        assert "500" in result
        assert "200" in result

    def test_flat_statistics_fallback(self):
        """Test fallback to generic formatter for flat stats."""
        stats = {"total_users": 100, "total_bookings": 50}
        result = format_manager_statistics(stats)

        # Should use generic format_statistics
        assert result is not None


class TestFormatVenuePerformance:
    """Tests for format_venue_performance helper."""

    def test_basic_performance(self):
        """Test basic performance formatting."""
        stats = {"total_bookings": 50}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "Performance" in result
        assert "kids-party-zone" in result
        assert "50" in result
        assert "7500" in result

    def test_with_bookings_in_dict(self):
        """Test performance with nested bookings."""
        stats = {"bookings": {"total": 50}}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "50" in result

    def test_with_occupancy_rate(self):
        """Test performance with occupancy rate."""
        stats = {"total_bookings": 50, "occupancy_rate": 75}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "75" in result
        assert "Occupancy" in result

    def test_average_booking_calculation(self):
        """Test average booking value calculation."""
        stats = {"total_bookings": 50}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        # 7500 / 50 = 150
        assert "150" in result

    def test_handles_zero_bookings(self):
        """Test handling zero bookings (ZeroDivisionError)."""
        stats = {"total_bookings": 0}
        revenue = {"total": 0}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        # Should not raise exception, average booking value should be omitted
        assert "Performance" in result

    def test_handles_non_numeric_values(self):
        """Test handling non-numeric values."""
        stats = {"total_bookings": "N/A"}
        revenue = {"total": "N/A"}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        # Should handle gracefully
        assert "Performance" in result

    def test_positive_trend(self):
        """Test positive trend display."""
        stats = {"total_bookings": 50, "trend": 15}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "up" in result.lower() or "📈" in result
        assert "15" in result

    def test_negative_trend(self):
        """Test negative trend display."""
        stats = {"total_bookings": 50, "trend": -10}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "down" in result.lower() or "📉" in result

    def test_zero_trend(self):
        """Test zero trend display."""
        stats = {"total_bookings": 50, "trend": 0}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "stable" in result.lower() or "➡️" in result

    def test_no_trend_data(self):
        """Test when no trend data available."""
        stats = {"total_bookings": 50}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "No trend data" in result

    def test_low_occupancy_recommendation(self):
        """Test recommendation for low occupancy."""
        stats = {"total_bookings": 50, "occupancy_rate": 30}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "promotions" in result.lower()

    def test_peak_days_recommendation(self):
        """Test peak days recommendation."""
        stats = {"total_bookings": 50, "peak_days": ["Saturday", "Sunday"]}
        revenue = {"total": 7500}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_month")

        assert "Peak days" in result
        assert "Saturday" in result

    def test_period_formatting(self):
        """Test period formatting in display."""
        stats = {}
        revenue = {}
        result = format_venue_performance("kids-party-zone", stats, revenue, "last_quarter")

        assert "Last Quarter" in result
