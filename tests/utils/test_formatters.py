"""Tests for response formatting utilities."""

import pytest

from mcp_server.utils.formatters import (
    format_booking,
    format_booking_list,
    format_error_message,
    format_statistics,
    format_user,
    format_user_list,
    format_venue,
    format_venue_list,
)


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

    def test_user_with_first_name_only(self):
        """Test formatting user with only first name."""
        user = {"email": "test@example.com", "first_name": "John"}
        result = format_user(user)
        assert "John" in result
        assert "**Name:**" in result

    def test_user_with_last_name_only(self):
        """Test formatting user with only last name."""
        user = {"email": "test@example.com", "last_name": "Doe"}
        result = format_user(user)
        assert "Doe" in result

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

    def test_user_with_no_roles(self):
        """Test formatting user with empty roles."""
        user = {
            "email": "user@example.com",
            "roles": {"is_manager": False, "is_partner": False},
        }
        result = format_user(user)
        assert "**Roles:**" not in result

    def test_user_with_date_joined(self):
        """Test formatting user with join date."""
        user = {
            "email": "test@example.com",
            "date_joined": "2024-01-15T10:00:00Z",
        }
        result = format_user(user)
        assert "2024-01-15T10:00:00Z" in result
        assert "**Joined:**" in result

    def test_user_missing_email(self):
        """Test formatting user with missing email."""
        user = {"first_name": "Test"}
        result = format_user(user)
        assert "N/A" in result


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
        assert "1. test@example.com" in result

    def test_multiple_users(self):
        """Test formatting multiple users."""
        users = [
            {"email": "user1@example.com", "first_name": "User", "last_name": "One"},
            {"email": "user2@example.com", "first_name": "User", "last_name": "Two"},
        ]
        result = format_user_list(users)
        assert "1. user1@example.com" in result
        assert "User One" in result
        assert "2. user2@example.com" in result
        assert "User Two" in result

    def test_user_without_name(self):
        """Test formatting user without name fields."""
        users = [{"email": "noname@example.com"}]
        result = format_user_list(users)
        assert "noname@example.com" in result
        assert "Name:" not in result


class TestFormatVenue:
    """Tests for format_venue function."""

    def test_basic_venue(self):
        """Test formatting basic venue data."""
        venue = {"name": "Test Venue"}
        result = format_venue(venue)
        assert "Test Venue" in result
        assert "**Venue:**" in result

    def test_venue_with_address(self):
        """Test formatting venue with address."""
        venue = {"name": "Test Venue", "address": "123 Main St"}
        result = format_venue(venue)
        assert "123 Main St" in result
        assert "**Address:**" in result

    def test_venue_with_slug(self):
        """Test formatting venue with slug."""
        venue = {"name": "Test Venue", "slug": "test-venue"}
        result = format_venue(venue)
        assert "test-venue" in result
        assert "**Slug:**" in result

    def test_venue_missing_name(self):
        """Test formatting venue with missing name."""
        venue = {"address": "123 Main St"}
        result = format_venue(venue)
        assert "N/A" in result


class TestFormatVenueList:
    """Tests for format_venue_list function."""

    def test_empty_list(self):
        """Test formatting empty venue list."""
        result = format_venue_list([])
        assert result == "No venues found."

    def test_single_venue(self):
        """Test formatting single venue in list."""
        venues = [{"name": "Test Venue", "address": "123 Main St"}]
        result = format_venue_list(venues)
        assert "1. Test Venue" in result
        assert "123 Main St" in result

    def test_multiple_venues(self):
        """Test formatting multiple venues."""
        venues = [
            {"name": "Venue One", "address": "Address 1"},
            {"name": "Venue Two", "address": "Address 2"},
        ]
        result = format_venue_list(venues)
        assert "1. Venue One" in result
        assert "2. Venue Two" in result

    def test_venue_without_address(self):
        """Test formatting venue without address."""
        venues = [{"name": "No Address Venue"}]
        result = format_venue_list(venues)
        assert "No Address Venue" in result
        assert "Address:" not in result


class TestFormatBooking:
    """Tests for format_booking function."""

    def test_basic_booking(self):
        """Test formatting basic booking data."""
        booking = {"id": "booking-123"}
        result = format_booking(booking)
        assert "booking-123" in result
        assert "**Booking ID:**" in result

    def test_booking_with_dict_venue(self):
        """Test formatting booking with venue as dict."""
        booking = {
            "id": "booking-123",
            "venue": {"name": "Test Venue"},
        }
        result = format_booking(booking)
        assert "Test Venue" in result
        assert "**Venue:**" in result

    def test_booking_with_string_venue(self):
        """Test formatting booking with venue as string."""
        booking = {
            "id": "booking-123",
            "venue": "String Venue",
        }
        result = format_booking(booking)
        assert "String Venue" in result

    def test_booking_with_times(self):
        """Test formatting booking with start and end times."""
        booking = {
            "id": "booking-123",
            "start_time": "2024-01-20T14:00:00Z",
            "end_time": "2024-01-20T17:00:00Z",
        }
        result = format_booking(booking)
        assert "2024-01-20T14:00:00Z" in result
        assert "2024-01-20T17:00:00Z" in result

    def test_booking_with_status(self):
        """Test formatting booking with status."""
        booking = {
            "id": "booking-123",
            "status": "confirmed",
        }
        result = format_booking(booking)
        assert "confirmed" in result
        assert "**Status:**" in result


class TestFormatBookingList:
    """Tests for format_booking_list function."""

    def test_empty_list(self):
        """Test formatting empty booking list."""
        result = format_booking_list([])
        assert result == "No bookings found."

    def test_single_booking(self):
        """Test formatting single booking in list."""
        bookings = [{"id": "booking-1", "venue": {"name": "Venue"}, "status": "confirmed"}]
        result = format_booking_list(bookings)
        assert "booking-1" in result
        assert "Venue" in result

    def test_booking_with_string_venue(self):
        """Test formatting booking with string venue."""
        bookings = [{"id": "booking-1", "venue": "String Venue"}]
        result = format_booking_list(bookings)
        assert "String Venue" in result

    def test_booking_without_venue(self):
        """Test formatting booking without venue."""
        bookings = [{"id": "booking-1"}]
        result = format_booking_list(bookings)
        assert "N/A" in result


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

    def test_snake_case_conversion(self):
        """Test snake_case to Title Case conversion."""
        stats = {"new_user_registrations": 50}
        result = format_statistics(stats)
        assert "New User Registrations" in result
        assert "50" in result


class TestFormatErrorMessage:
    """Tests for format_error_message function."""

    def test_permission_error(self):
        """Test formatting permission error."""

        class PermissionError(Exception):
            pass

        error = PermissionError("Not allowed")
        result = format_error_message(error)
        assert "Access denied" in result

    def test_not_found_error(self):
        """Test formatting not found error."""

        class NotFoundError(Exception):
            pass

        error = NotFoundError("Resource not found")
        result = format_error_message(error)
        assert "not found" in result

    def test_authentication_error(self):
        """Test formatting authentication error."""

        class AuthenticationError(Exception):
            pass

        error = AuthenticationError("Invalid token")
        result = format_error_message(error)
        assert "Authentication failed" in result

    def test_generic_error(self):
        """Test formatting generic error."""
        error = ValueError("Some error occurred")
        result = format_error_message(error)
        assert "An error occurred" in result
        assert "Some error occurred" in result

    def test_permission_in_message(self):
        """Test error with 'permission' in message."""
        error = Exception("User permission denied")
        result = format_error_message(error)
        assert "Access denied" in result
