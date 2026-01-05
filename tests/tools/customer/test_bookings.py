"""Tests for customer booking tools."""

import pytest

from mcp_server.tools.customer.bookings import (
    format_booking_details,
    format_booking_history,
    format_booking_list,
    format_booking_reminders,
    format_cancellation_result,
    get_status_emoji,
    safe_float,
)


class TestSafeFloat:
    """Tests for safe_float utility function."""

    def test_valid_float(self):
        """Test conversion of valid float."""
        assert safe_float(10.5) == 10.5

    def test_valid_int(self):
        """Test conversion of valid integer."""
        assert safe_float(10) == 10.0

    def test_valid_string(self):
        """Test conversion of valid numeric string."""
        assert safe_float("25.50") == 25.50

    def test_none_returns_default(self):
        """Test None returns default value."""
        assert safe_float(None) == 0.0
        assert safe_float(None, default=100.0) == 100.0

    def test_empty_string_returns_default(self):
        """Test empty string returns default value."""
        assert safe_float("") == 0.0

    def test_invalid_string_returns_default(self):
        """Test invalid string returns default value."""
        assert safe_float("not_a_number") == 0.0
        assert safe_float("abc", default=50.0) == 50.0

    def test_whitespace_string_returns_default(self):
        """Test whitespace string returns default value."""
        assert safe_float("   ") == 0.0

    def test_special_values(self):
        """Test special numeric values."""
        assert safe_float("inf") == float("inf")
        assert safe_float("-inf") == float("-inf")

    def test_decimal_with_currency_symbol_returns_default(self):
        """Test currency symbols are not parsed."""
        assert safe_float("€25.50") == 0.0
        assert safe_float("$100") == 0.0


class TestGetStatusEmoji:
    """Tests for get_status_emoji function."""

    def test_pending_status(self):
        """Test pending status emoji."""
        assert get_status_emoji("pending") == "⏳"

    def test_confirmed_status(self):
        """Test confirmed status emoji."""
        assert get_status_emoji("confirmed") == "✅"

    def test_completed_status(self):
        """Test completed status emoji."""
        assert get_status_emoji("completed") == "🎉"

    def test_cancelled_status(self):
        """Test cancelled status emoji."""
        assert get_status_emoji("cancelled") == "❌"

    def test_unknown_status(self):
        """Test unknown status returns default emoji."""
        assert get_status_emoji("unknown_status") == "📋"

    def test_case_insensitive(self):
        """Test status matching is case insensitive."""
        assert get_status_emoji("PENDING") == "⏳"
        assert get_status_emoji("Confirmed") == "✅"


class TestFormatBookingList:
    """Tests for format_booking_list function."""

    def test_empty_bookings_upcoming(self):
        """Test formatting empty booking list."""
        result = format_booking_list([], upcoming_only=True, past_only=False)
        assert "Upcoming Bookings" in result
        assert "Total: 0" in result

    def test_empty_bookings_past(self):
        """Test formatting past bookings list."""
        result = format_booking_list([], upcoming_only=False, past_only=True)
        assert "Past Bookings" in result

    def test_single_booking(self):
        """Test formatting single booking."""
        bookings = [
            {
                "id": "123",
                "venue": {"name": "Test Venue"},
                "date": "2026-02-01",
                "status": "confirmed",
                "total_price": "150.00",
            }
        ]
        result = format_booking_list(bookings, upcoming_only=True, past_only=False)
        assert "123" in result
        assert "Test Venue" in result
        assert "2026-02-01" in result
        assert "150.00" in result

    def test_booking_with_string_venue(self):
        """Test booking with venue as string instead of dict."""
        bookings = [
            {
                "id": "456",
                "venue": "Simple Venue Name",
                "status": "pending",
            }
        ]
        result = format_booking_list(bookings, upcoming_only=False, past_only=False)
        assert "Simple Venue Name" in result

    def test_booking_with_time_range(self):
        """Test booking with start and end time."""
        bookings = [
            {
                "id": "789",
                "venue": {"name": "Test"},
                "start_time": "14:00",
                "end_time": "16:00",
                "status": "confirmed",
            }
        ]
        result = format_booking_list(bookings, upcoming_only=False, past_only=False)
        assert "14:00 - 16:00" in result


class TestFormatBookingDetails:
    """Tests for format_booking_details function."""

    def test_basic_booking_details(self):
        """Test basic booking details formatting."""
        booking = {
            "id": "B123",
            "status": "confirmed",
            "venue": {"name": "Party Palace", "address": "123 Main St"},
            "date": "2026-02-15",
            "total_price": "200.00",
        }
        result = format_booking_details(booking)
        assert "B123" in result
        assert "Confirmed" in result
        assert "Party Palace" in result
        assert "123 Main St" in result
        assert "200.00" in result

    def test_booking_with_services(self):
        """Test booking with services."""
        booking = {
            "id": "B456",
            "status": "pending",
            "venue": {"name": "Test"},
            "services": [
                {"name": "Catering", "price": "50.00"},
                {"name": "Photography", "price": "100.00"},
            ],
        }
        result = format_booking_details(booking)
        assert "Catering" in result
        assert "Photography" in result

    def test_booking_with_guest_count(self):
        """Test booking with guest count."""
        booking = {
            "id": "B789",
            "status": "confirmed",
            "venue": {"name": "Test"},
            "guest_count": 25,
        }
        result = format_booking_details(booking)
        assert "25" in result


class TestFormatBookingHistory:
    """Tests for format_booking_history function."""

    def test_empty_history(self):
        """Test empty booking history."""
        result = format_booking_history([], start_date=None, end_date=None)
        assert "Booking History" in result
        assert "No bookings found" in result

    def test_history_with_date_range(self):
        """Test history with date range specified."""
        result = format_booking_history([], start_date="2026-01-01", end_date="2026-01-31")
        assert "2026-01-01" in result
        assert "2026-01-31" in result

    def test_history_with_bookings(self):
        """Test history with multiple bookings."""
        bookings = [
            {
                "id": "1",
                "venue": {"name": "Venue A"},
                "status": "completed",
                "total_price": "100.00",
                "date": "2026-01-05",
            },
            {
                "id": "2",
                "venue": {"name": "Venue B"},
                "status": "completed",
                "total_price": "150.00",
                "date": "2026-01-10",
            },
            {
                "id": "3",
                "venue": {"name": "Venue A"},
                "status": "cancelled",
                "total_price": "200.00",
                "date": "2026-01-15",
            },
        ]
        result = format_booking_history(bookings, start_date=None, end_date=None)
        assert "Total Bookings: 3" in result
        assert "Completed: 2" in result
        assert "Cancelled: 1" in result
        # Total spent should only count non-cancelled: 100 + 150 = 250
        assert "250.00" in result

    def test_history_with_invalid_price(self):
        """Test history handles invalid price values gracefully."""
        bookings = [
            {
                "id": "1",
                "venue": {"name": "Venue A"},
                "status": "completed",
                "total_price": "",  # Empty string
                "date": "2026-01-05",
            },
            {
                "id": "2",
                "venue": {"name": "Venue B"},
                "status": "completed",
                "total_price": "invalid",  # Invalid string
                "date": "2026-01-10",
            },
            {
                "id": "3",
                "venue": {"name": "Venue C"},
                "status": "completed",
                "total_price": None,  # None value
                "date": "2026-01-15",
            },
            {
                "id": "4",
                "venue": {"name": "Venue D"},
                "status": "completed",
                "total_price": "50.00",  # Valid price
                "date": "2026-01-20",
            },
        ]
        # This should not raise an exception
        result = format_booking_history(bookings, start_date=None, end_date=None)
        # Should count all as completed
        assert "Completed: 4" in result
        # Only the valid price should be summed
        assert "50.00" in result

    def test_venues_count(self):
        """Test venue visit counting."""
        bookings = [
            {"id": "1", "venue": {"name": "Venue A"}, "status": "completed", "date": "2026-01-01"},
            {"id": "2", "venue": {"name": "Venue A"}, "status": "completed", "date": "2026-01-02"},
            {"id": "3", "venue": {"name": "Venue B"}, "status": "completed", "date": "2026-01-03"},
        ]
        result = format_booking_history(bookings, start_date=None, end_date=None)
        assert "Venue A: 2 booking(s)" in result
        assert "Venue B: 1 booking(s)" in result


class TestFormatCancellationResult:
    """Tests for format_cancellation_result function."""

    def test_basic_cancellation(self):
        """Test basic cancellation result."""
        result_data = {}
        result = format_cancellation_result("B123", result_data)
        assert "B123" in result
        assert "Cancelled" in result

    def test_cancellation_with_refund(self):
        """Test cancellation with refund information."""
        result_data = {
            "refund": {
                "amount": "75.00",
                "method": "Credit Card",
                "estimated_days": 5,
            }
        }
        result = format_cancellation_result("B456", result_data)
        assert "75.00" in result
        assert "Credit Card" in result
        assert "5 business days" in result

    def test_cancellation_with_fee(self):
        """Test cancellation with fee."""
        result_data = {"cancellation_fee": "25.00"}
        result = format_cancellation_result("B789", result_data)
        assert "25.00" in result
        assert "Fee" in result


class TestFormatBookingReminders:
    """Tests for format_booking_reminders function."""

    def test_single_reminder(self):
        """Test single booking reminder."""
        bookings = [
            {
                "id": "123",
                "venue": {"name": "Party Place"},
                "date": "2026-02-01",
                "start_time": "14:00",
                "status": "confirmed",
            }
        ]
        result = format_booking_reminders(bookings)
        assert "Party Place" in result
        assert "2026-02-01" in result
        assert "14:00" in result

    def test_reminder_today(self):
        """Test reminder for today's booking."""
        bookings = [
            {
                "id": "123",
                "venue": {"name": "Test"},
                "date": "2026-01-05",
                "days_until": 0,
                "status": "confirmed",
            }
        ]
        result = format_booking_reminders(bookings)
        assert "TODAY" in result

    def test_reminder_tomorrow(self):
        """Test reminder for tomorrow's booking."""
        bookings = [
            {
                "id": "123",
                "venue": {"name": "Test"},
                "date": "2026-01-06",
                "days_until": 1,
                "status": "confirmed",
            }
        ]
        result = format_booking_reminders(bookings)
        assert "TOMORROW" in result

    def test_pending_payment_warning(self):
        """Test warning for pending payment."""
        bookings = [
            {
                "id": "123",
                "venue": {"name": "Test"},
                "date": "2026-02-01",
                "status": "pending",
            }
        ]
        result = format_booking_reminders(bookings)
        assert "Payment pending" in result

    def test_more_bookings_message(self):
        """Test message when more than 5 bookings."""
        bookings = [
            {
                "id": str(i),
                "venue": {"name": f"Venue {i}"},
                "date": f"2026-02-{i:02d}",
                "status": "confirmed",
            }
            for i in range(1, 10)
        ]
        result = format_booking_reminders(bookings)
        assert "4 more upcoming" in result
