"""Tests for response formatting utilities."""

from datetime import datetime

import pytest

from mcp_server.utils.formatters import (
    format_availability_slots,
    format_booking,
    format_booking_list,
    format_calendar_event,
    format_currency,
    format_date,
    format_datetime,
    format_error_message,
    format_notification,
    format_quote_request,
    format_response_with_actions,
    format_service,
    format_statistics,
    format_user,
    format_user_list,
    format_venue,
    format_venue_list,
    truncate_text,
)


class TestTruncateText:
    """Tests for truncate_text function."""

    def test_short_text(self):
        """Test short text is not truncated."""
        result = truncate_text("Short text", max_chars=100)
        assert result == "Short text"

    def test_long_text(self):
        """Test long text is truncated."""
        long_text = "A" * 100
        result = truncate_text(long_text, max_chars=50)
        assert len(result) == 50
        assert result.endswith("...")

    def test_exact_length(self):
        """Test text at exact max length is not truncated."""
        text = "A" * 50
        result = truncate_text(text, max_chars=50)
        assert result == text

    def test_custom_suffix(self):
        """Test custom suffix."""
        result = truncate_text("A" * 100, max_chars=50, suffix=" [more]")
        assert result.endswith(" [more]")


class TestFormatDateTime:
    """Tests for format_datetime function."""

    def test_datetime_object(self):
        """Test formatting datetime object."""
        dt = datetime(2024, 1, 15, 14, 30)
        result = format_datetime(dt)
        assert "January" in result
        assert "15" in result
        assert "14:30" in result

    def test_string_datetime(self):
        """Test formatting datetime string."""
        result = format_datetime("2024-01-15T14:30:00")
        assert "January" in result
        assert "15" in result

    def test_none_datetime(self):
        """Test formatting None datetime."""
        result = format_datetime(None)
        assert result == "N/A"

    def test_invalid_string(self):
        """Test formatting invalid string."""
        result = format_datetime("invalid")
        assert result == "invalid"


class TestFormatCurrency:
    """Tests for format_currency function."""

    def test_basic_amount(self):
        """Test formatting basic amount."""
        result = format_currency(100.00)
        assert result == "€100.00"

    def test_decimal_amount(self):
        """Test formatting decimal amount."""
        result = format_currency(99.99)
        assert result == "€99.99"

    def test_large_amount(self):
        """Test formatting large amount with commas."""
        result = format_currency(1000000.00)
        assert "1,000,000" in result

    def test_custom_currency(self):
        """Test formatting with custom currency."""
        result = format_currency(50.00, currency="$")
        assert result == "$50.00"

    def test_none_amount(self):
        """Test formatting None amount."""
        result = format_currency(None)
        assert result == "N/A"


class TestFormatUser:
    """Tests for format_user function."""

    def test_basic_user(self):
        """Test formatting basic user data."""
        user = {"email": "test@example.com"}
        result = format_user(user)
        assert "test@example.com" in result
        assert "**User:**" in result

    def test_user_with_name(self):
        """Test formatting user with first and last name."""
        user = {
            "email": "test@example.com",
            "first_name": "John",
            "last_name": "Doe",
        }
        result = format_user(user)
        assert "John Doe" in result
        assert "**Name:**" in result

    def test_user_with_phone(self):
        """Test formatting user with phone."""
        user = {
            "email": "test@example.com",
            "phone": "+30 123 456 7890",
        }
        result = format_user(user)
        assert "+30 123 456 7890" in result
        assert "**Phone:**" in result

    def test_user_with_admin_role(self):
        """Test formatting user with admin role."""
        user = {
            "email": "admin@example.com",
            "roles": {"is_staff": True},
        }
        result = format_user(user)
        assert "Admin" in result

    def test_user_with_manager_role(self):
        """Test formatting user with manager role."""
        user = {
            "email": "manager@example.com",
            "roles": {"is_manager": True},
        }
        result = format_user(user)
        assert "Manager" in result
        assert "**Roles:**" in result

    def test_user_with_partner_role(self):
        """Test formatting user with partner role."""
        user = {
            "email": "partner@example.com",
            "roles": {"is_partner": True},
        }
        result = format_user(user)
        assert "Partner" in result

    def test_user_with_multiple_roles(self):
        """Test formatting user with multiple roles."""
        user = {
            "email": "multi@example.com",
            "roles": {"is_manager": True, "is_partner": True},
        }
        result = format_user(user)
        assert "Manager" in result
        assert "Partner" in result


class TestFormatUserList:
    """Tests for format_user_list function."""

    def test_empty_list(self):
        """Test formatting empty user list."""
        result = format_user_list([])
        assert result == "No users found."

    def test_single_user(self):
        """Test formatting single user in list."""
        users = [{"email": "test@example.com"}]
        result = format_user_list(users)
        assert "test@example.com" in result

    def test_pagination_hint(self):
        """Test pagination hint when more items exist."""
        users = [{"email": f"user{i}@example.com"} for i in range(5)]
        result = format_user_list(users, max_items=3, total_count=10)
        assert "Showing 3 of 10" in result
        assert "pagination" in result.lower()

    def test_no_pagination_when_all_shown(self):
        """Test no pagination hint when all items shown."""
        users = [{"email": f"user{i}@example.com"} for i in range(3)]
        result = format_user_list(users, max_items=5, total_count=3)
        assert "Showing" not in result


class TestFormatVenue:
    """Tests for format_venue function."""

    def test_basic_venue(self):
        """Test formatting basic venue data."""
        venue = {"name": "Test Venue"}
        result = format_venue(venue)
        assert "Test Venue" in result

    def test_venue_with_address(self):
        """Test formatting venue with address."""
        venue = {"name": "Test Venue", "address": "123 Main St"}
        result = format_venue(venue)
        assert "123 Main St" in result
        assert "📍" in result

    def test_detailed_venue(self):
        """Test formatting venue with detailed flag."""
        venue = {
            "name": "Test Venue",
            "address": "123 Main St",
            "slug": "test-venue",
            "capacity": {"min": 10, "max": 50},
            "amenities": ["pool", "parking"],
            "rating": 4.5,
        }
        result = format_venue(venue, detailed=True)
        assert "test-venue" in result
        assert "10-50 guests" in result
        assert "pool, parking" in result
        assert "4.5" in result


class TestFormatVenueList:
    """Tests for format_venue_list function."""

    def test_empty_list(self):
        """Test formatting empty venue list."""
        result = format_venue_list([])
        assert result == "No venues found."

    def test_venue_with_capacity(self):
        """Test formatting venue with capacity."""
        venues = [{"name": "Test Venue", "capacity": 50}]
        result = format_venue_list(venues)
        assert "50 guests" in result

    def test_pagination_hint(self):
        """Test pagination hint for venues."""
        venues = [{"name": f"Venue {i}"} for i in range(5)]
        result = format_venue_list(venues, max_items=3, total_count=20)
        assert "Showing 3 of 20" in result


class TestFormatBooking:
    """Tests for format_booking function."""

    def test_basic_booking(self):
        """Test formatting basic booking data."""
        booking = {"id": "booking-123"}
        result = format_booking(booking)
        assert "booking-123" in result

    def test_booking_with_status(self):
        """Test formatting booking with status emoji."""
        booking = {"id": "booking-123", "status": "confirmed"}
        result = format_booking(booking)
        assert "✅" in result
        assert "Confirmed" in result

    def test_booking_pending_status(self):
        """Test formatting booking with pending status."""
        booking = {"id": "booking-123", "status": "pending"}
        result = format_booking(booking)
        assert "⏳" in result

    def test_booking_cancelled_status(self):
        """Test formatting booking with cancelled status."""
        booking = {"id": "booking-123", "status": "cancelled"}
        result = format_booking(booking)
        assert "❌" in result

    def test_detailed_booking(self):
        """Test formatting booking with detailed flag."""
        booking = {
            "id": "booking-123",
            "status": "confirmed",
            "venue": {"name": "Test Venue"},
            "guest_count": 25,
            "total_price": 150.00,
            "customer": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john@example.com",
            },
            "notes": "Birthday party",
        }
        result = format_booking(booking, detailed=True)
        assert "Test Venue" in result
        assert "25" in result
        assert "€150.00" in result
        assert "John Doe" in result
        assert "john@example.com" in result
        assert "Birthday party" in result


class TestFormatBookingList:
    """Tests for format_booking_list function."""

    def test_empty_list(self):
        """Test formatting empty booking list."""
        result = format_booking_list([])
        assert result == "No bookings found."

    def test_booking_status_emojis(self):
        """Test status emojis in booking list."""
        bookings = [
            {"id": "1", "status": "confirmed", "venue": {"name": "V1"}},
            {"id": "2", "status": "pending", "venue": {"name": "V2"}},
        ]
        result = format_booking_list(bookings)
        assert "✅" in result
        assert "⏳" in result


class TestFormatStatistics:
    """Tests for format_statistics function."""

    def test_basic_statistics(self):
        """Test formatting basic statistics."""
        stats = {"total_users": 100, "active_users": 75}
        result = format_statistics(stats)
        assert "Total Users" in result
        assert "100" in result
        assert "Active Users" in result
        assert "75" in result

    def test_empty_statistics(self):
        """Test formatting empty statistics."""
        result = format_statistics({})
        assert result == "No statistics available."

    def test_percentage_formatting(self):
        """Test percentage formatting."""
        stats = {"conversion_rate": 15.5}
        result = format_statistics(stats)
        assert "15.5%" in result

    def test_revenue_formatting(self):
        """Test revenue formatting with currency."""
        stats = {"total_revenue": 10000.50}
        result = format_statistics(stats)
        assert "€10,000.50" in result

    def test_with_title(self):
        """Test statistics with title."""
        stats = {"count": 100}
        result = format_statistics(stats, title="Monthly Stats")
        assert "## Monthly Stats" in result


class TestFormatQuoteRequest:
    """Tests for format_quote_request function."""

    def test_basic_quote(self):
        """Test formatting basic quote request."""
        quote = {"id": "quote-123", "status": "pending"}
        result = format_quote_request(quote)
        assert "quote-123" in result
        assert "⏳" in result
        assert "Pending" in result

    def test_quote_with_service(self):
        """Test formatting quote with service."""
        quote = {
            "id": "quote-123",
            "status": "responded",
            "service_name": "DJ Services",
        }
        result = format_quote_request(quote)
        assert "DJ Services" in result
        assert "💬" in result

    def test_detailed_quote(self):
        """Test formatting quote with detailed flag."""
        quote = {
            "id": "quote-123",
            "status": "pending",
            "event_date": "2024-02-15",
            "guest_count": 50,
            "budget": 500.00,
            "message": "Looking for DJ for birthday party",
            "customer": {"first_name": "Jane", "last_name": "Smith"},
        }
        result = format_quote_request(quote, detailed=True)
        assert "2024-02-15" in result
        assert "50" in result
        assert "€500.00" in result
        assert "DJ" in result
        assert "Jane Smith" in result


class TestFormatService:
    """Tests for format_service function."""

    def test_basic_service(self):
        """Test formatting basic service."""
        service = {"name": "DJ Services"}
        result = format_service(service)
        assert "DJ Services" in result

    def test_service_with_price(self):
        """Test formatting service with price."""
        service = {
            "name": "DJ Services",
            "base_price": 150.00,
        }
        result = format_service(service)
        assert "€150.00" in result
        assert "Starting at" in result

    def test_detailed_service(self):
        """Test formatting service with detailed flag."""
        service = {
            "name": "DJ Services",
            "description": "Professional DJ for your party",
            "base_price": 150.00,
            "pricing_model": "per_hour",
            "is_active": True,
        }
        result = format_service(service, detailed=True)
        assert "per_hour" in result
        assert "✅ Active" in result


class TestFormatNotification:
    """Tests for format_notification function."""

    def test_unread_notification(self):
        """Test formatting unread notification."""
        notification = {
            "title": "New Booking",
            "message": "You have a new booking request",
            "is_read": False,
        }
        result = format_notification(notification)
        assert "📩" in result  # Unread emoji
        assert "New Booking" in result

    def test_read_notification(self):
        """Test formatting read notification."""
        notification = {
            "title": "New Booking",
            "message": "You have a new booking request",
            "is_read": True,
        }
        result = format_notification(notification)
        assert "📬" in result  # Read emoji


class TestFormatErrorMessage:
    """Tests for format_error_message function."""

    def test_permission_error(self):
        """Test formatting permission error."""

        class PermissionError(Exception):
            pass

        error = PermissionError("Not allowed")
        result = format_error_message(error)
        assert "🚫" in result
        assert "Access denied" in result

    def test_not_found_error(self):
        """Test formatting not found error."""

        class NotFoundError(Exception):
            pass

        error = NotFoundError("Resource not found")
        result = format_error_message(error)
        assert "🔍" in result
        assert "not found" in result

    def test_authentication_error(self):
        """Test formatting authentication error."""

        class AuthenticationError(Exception):
            pass

        error = AuthenticationError("Invalid token")
        result = format_error_message(error)
        assert "🔐" in result
        assert "Authentication failed" in result

    def test_validation_error(self):
        """Test formatting validation error."""

        class ValidationError(Exception):
            pass

        error = ValidationError("Invalid date format")
        result = format_error_message(error)
        assert "⚠️" in result
        assert "Invalid" in result

    def test_timeout_error(self):
        """Test formatting timeout error."""
        error = TimeoutError("Request timed out")
        result = format_error_message(error)
        assert "⏰" in result
        assert "timed out" in result

    def test_generic_error(self):
        """Test formatting generic error."""
        error = ValueError("Some error occurred")
        result = format_error_message(error)
        assert "❌" in result
        assert "error occurred" in result


class TestFormatResponseWithActions:
    """Tests for format_response_with_actions function."""

    def test_main_content_only(self):
        """Test response with main content only."""
        result = format_response_with_actions("Main content here")
        assert result == "Main content here"

    def test_with_actions(self):
        """Test response with actions."""
        result = format_response_with_actions(
            "Results found",
            actions=["View details", "Book now"],
        )
        assert "Results found" in result
        assert "What would you like to do?" in result
        assert "View details" in result
        assert "Book now" in result

    def test_with_clarifications(self):
        """Test response with clarifications."""
        result = format_response_with_actions(
            "Searching venues",
            clarifications=["Which area?", "What date?"],
        )
        assert "Searching venues" in result
        assert "Need more information" in result
        assert "Which area?" in result

    def test_with_suggestions(self):
        """Test response with suggestions."""
        result = format_response_with_actions(
            "No results found",
            suggestions=["Try broader search", "Remove filters"],
        )
        assert "No results found" in result
        assert "Suggestions" in result
        assert "Try broader search" in result

    def test_full_response(self):
        """Test response with all sections."""
        result = format_response_with_actions(
            "Here are your results",
            actions=["View more"],
            clarifications=["Specify date?"],
            suggestions=["Try nearby areas"],
        )
        assert "Here are your results" in result
        assert "View more" in result
        assert "Specify date?" in result
        assert "nearby areas" in result


class TestFormatAvailabilitySlots:
    """Tests for format_availability_slots function."""

    def test_empty_slots(self):
        """Test formatting empty slots."""
        result = format_availability_slots([])
        assert "No available time slots found" in result

    def test_basic_slots(self):
        """Test formatting basic slots."""
        slots = [
            {"start_time": "10:00", "end_time": "12:00"},
            {"start_time": "14:00", "end_time": "16:00"},
        ]
        result = format_availability_slots(slots)
        assert "10:00" in result
        assert "12:00" in result
        assert "14:00" in result
        assert "16:00" in result

    def test_slots_with_price(self):
        """Test formatting slots with price."""
        slots = [
            {"start_time": "10:00", "end_time": "12:00", "price": 100.00},
        ]
        result = format_availability_slots(slots)
        assert "€100.00" in result

    def test_slots_with_venue_and_date(self):
        """Test formatting slots with venue name and date."""
        slots = [{"start_time": "10:00", "end_time": "12:00"}]
        result = format_availability_slots(slots, venue_name="Test Venue", date="January 15, 2024")
        assert "Test Venue" in result
        assert "January 15, 2024" in result


class TestFormatCalendarEvent:
    """Tests for format_calendar_event function."""

    def test_booking_event(self):
        """Test formatting booking event."""
        event = {
            "type": "booking",
            "title": "Birthday Party",
            "start": "10:00",
            "end": "14:00",
        }
        result = format_calendar_event(event)
        assert "📅" in result
        assert "Birthday Party" in result
        assert "10:00" in result
        assert "14:00" in result

    def test_closure_event(self):
        """Test formatting closure event."""
        event = {
            "type": "closure",
            "title": "Maintenance",
            "start": "All day",
        }
        result = format_calendar_event(event)
        assert "🚫" in result
        assert "Maintenance" in result

    def test_holiday_event(self):
        """Test formatting holiday event."""
        event = {
            "type": "holiday",
            "title": "Christmas",
        }
        result = format_calendar_event(event)
        assert "🎉" in result
        assert "Christmas" in result
