"""Tests for admin booking management tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.tools.admin.bookings import (
    get_booking_details,
    get_booking_statistics,
    get_payment_transactions,
    list_bookings,
)
from mcp_server.utils.formatters import format_booking, format_booking_list


class TestListBookings:
    """Tests for list_bookings tool."""

    @pytest.mark.asyncio
    async def test_list_bookings_returns_formatted_list(
        self, mock_context, bypass_auth, sample_bookings
    ):
        """Test that list_bookings returns formatted booking list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_bookings}))

        result = await list_bookings(ctx=mock_context)

        assert "booking-1" in result or "Kids Party Zone" in result
        assert "booking-2" in result or "Birthday Palace" in result

    @pytest.mark.asyncio
    async def test_list_bookings_with_date_filter(self, mock_context, bypass_auth):
        """Test filtering bookings by date range."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_bookings(ctx=mock_context, start_date="2024-01-01", end_date="2024-01-31")

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_list_bookings_with_natural_language_date(self, mock_context, bypass_auth):
        """Test filtering with natural language date."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_bookings(ctx=mock_context, start_date="last month")

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_list_bookings_with_status_filter(self, mock_context, bypass_auth):
        """Test filtering bookings by status."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_bookings(ctx=mock_context, status="confirmed")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["status"] == "confirmed"

    @pytest.mark.asyncio
    async def test_list_bookings_with_venue_filter(self, mock_context, bypass_auth):
        """Test filtering bookings by venue."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_bookings(ctx=mock_context, venue_slug="kids-party-zone")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["venue_slug"] == "kids-party-zone"

    @pytest.mark.asyncio
    async def test_list_bookings_with_customer_filter(self, mock_context, bypass_auth):
        """Test filtering bookings by customer email."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_bookings(ctx=mock_context, customer_email="customer@example.com")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["customer_email"] == "customer@example.com"

    @pytest.mark.asyncio
    async def test_list_bookings_with_pagination(self, mock_context, bypass_auth):
        """Test pagination parameters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_bookings(ctx=mock_context, page=3, page_size=25)

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["page"] == 3
        assert call_args[1]["params"]["page_size"] == 25

    @pytest.mark.asyncio
    async def test_list_bookings_empty_result(self, mock_context, bypass_auth):
        """Test empty booking list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_bookings(ctx=mock_context)

        assert "No bookings found" in result

    @pytest.mark.asyncio
    async def test_list_bookings_api_error(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await list_bookings(ctx=mock_context)

        assert isinstance(result, str)


class TestGetBookingDetails:
    """Tests for get_booking_details tool."""

    @pytest.mark.asyncio
    async def test_get_booking_details_success(self, mock_context, bypass_auth):
        """Test getting booking details successfully."""
        booking_data = {
            "id": "booking-123",
            "venue": {"name": "Kids Party Zone"},
            "start_time": "2024-01-20T14:00:00Z",
            "end_time": "2024-01-20T17:00:00Z",
            "status": "confirmed",
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=booking_data))

        result = await get_booking_details(ctx=mock_context, booking_id="booking-123")

        assert "booking-123" in result

    @pytest.mark.asyncio
    async def test_booking_not_found(self, mock_context, bypass_auth):
        """Test booking not found scenario."""
        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_booking_details(ctx=mock_context, booking_id="nonexistent-booking")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_booking_details(ctx=mock_context, booking_id="booking-123")

        assert isinstance(result, str)


class TestGetBookingStatistics:
    """Tests for get_booking_statistics tool."""

    @pytest.mark.asyncio
    async def test_get_statistics_success(self, mock_context, bypass_auth, sample_statistics):
        """Test getting booking statistics successfully."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        result = await get_booking_statistics(ctx=mock_context)

        bypass_auth.get.assert_called_with("/admin/bookings/statistics/", params={})
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_get_statistics_with_date_range(
        self, mock_context, bypass_auth, sample_statistics
    ):
        """Test getting statistics with date range."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        await get_booking_statistics(
            ctx=mock_context, start_date="2024-01-01", end_date="2024-01-31"
        )

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_booking_statistics(ctx=mock_context)

        assert isinstance(result, str)


class TestGetPaymentTransactions:
    """Tests for get_payment_transactions tool."""

    @pytest.mark.asyncio
    async def test_get_transactions_success(self, mock_context, bypass_auth, sample_transactions):
        """Test getting payment transactions successfully."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_transactions}))

        result = await get_payment_transactions(ctx=mock_context)

        assert "txn-1" in result
        assert "150.00" in result

    @pytest.mark.asyncio
    async def test_get_transactions_with_filters(self, mock_context, bypass_auth):
        """Test filtering transactions."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await get_payment_transactions(
            ctx=mock_context,
            start_date="2024-01-01",
            end_date="2024-01-31",
            status="successful",
        )

        call_args = bypass_auth.get.call_args
        assert "start_date" in call_args[1]["params"]
        assert "end_date" in call_args[1]["params"]
        assert call_args[1]["params"]["status"] == "successful"

    @pytest.mark.asyncio
    async def test_get_transactions_with_pagination(self, mock_context, bypass_auth):
        """Test pagination parameters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await get_payment_transactions(ctx=mock_context, page=2, page_size=50)

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["page"] == 2
        assert call_args[1]["params"]["page_size"] == 50

    @pytest.mark.asyncio
    async def test_empty_transactions(self, mock_context, bypass_auth):
        """Test empty transaction list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await get_payment_transactions(ctx=mock_context)

        assert "No payment transactions found" in result

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_payment_transactions(ctx=mock_context)

        assert isinstance(result, str)


class TestFormatBooking:
    """Tests for format_booking helper function."""

    def test_basic_booking_formatting(self):
        """Test basic booking data formatting."""
        booking = {
            "id": "booking-123",
            "venue": {"name": "Test Venue"},
            "start_time": "2024-01-20T14:00:00Z",
            "end_time": "2024-01-20T17:00:00Z",
            "status": "confirmed",
        }
        result = format_booking(booking)

        assert "booking-123" in result

    def test_booking_with_string_venue(self):
        """Test booking with venue as string."""
        booking = {
            "id": "booking-123",
            "venue": "Test Venue Name",
            "status": "pending",
        }
        result = format_booking(booking)

        assert "Test Venue Name" in result


class TestFormatBookingList:
    """Tests for format_booking_list helper function."""

    def test_empty_list(self):
        """Test empty booking list."""
        result = format_booking_list([])
        assert "No bookings found" in result

    def test_multiple_bookings(self, sample_bookings):
        """Test formatting multiple bookings."""
        result = format_booking_list(sample_bookings)

        assert "booking-1" in result
        assert "booking-2" in result

    def test_booking_with_dict_venue(self):
        """Test booking with venue as dictionary."""
        bookings = [
            {
                "id": "test-booking",
                "venue": {"name": "Dict Venue"},
                "status": "confirmed",
            }
        ]
        result = format_booking_list(bookings)

        assert "Dict Venue" in result

    def test_booking_with_string_venue(self):
        """Test booking with venue as string."""
        bookings = [
            {
                "id": "test-booking",
                "venue": "String Venue",
                "status": "pending",
            }
        ]
        result = format_booking_list(bookings)

        assert "String Venue" in result
