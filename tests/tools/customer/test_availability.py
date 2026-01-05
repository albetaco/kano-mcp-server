"""Tests for customer availability checking tools."""

import pytest

from mcp_server.tools.customer.availability import (
    format_multiple_availability,
    format_space_availability,
    format_time_slots,
    format_venue_availability,
)


class TestFormatVenueAvailability:
    """Tests for format_venue_availability function."""

    def test_available_venue(self):
        """Test formatting available venue."""
        availability = {
            "available": True,
            "slots": [
                {"start_time": "10:00", "end_time": "12:00"},
                {"start_time": "14:00", "end_time": "18:00"},
            ],
        }
        result = format_venue_availability("test-venue", "2026-02-01", availability)
        assert "test-venue" in result
        assert "2026-02-01" in result
        assert "Available" in result
        assert "10:00" in result
        assert "14:00" in result

    def test_unavailable_venue(self):
        """Test formatting unavailable venue."""
        availability = {
            "available": False,
            "reason": "Fully booked for this date",
        }
        result = format_venue_availability("test-venue", "2026-02-01", availability)
        assert "Not Available" in result
        assert "Fully booked" in result

    def test_with_spaces_info(self):
        """Test availability with spaces information."""
        availability = {
            "available": True,
            "spaces": [
                {"name": "Main Hall", "capacity": 50, "price": "100"},
                {"name": "Garden", "capacity": 30, "price": "75"},
            ],
        }
        result = format_venue_availability("test-venue", "2026-02-01", availability)
        assert "Main Hall" in result
        assert "Garden" in result

    def test_with_pricing_info(self):
        """Test availability with pricing information."""
        availability = {
            "available": True,
            "pricing": {
                "base_price": "150",
                "total_estimate": "200",
            },
        }
        result = format_venue_availability("test-venue", "2026-02-01", availability)
        assert "150" in result
        assert "200" in result

    def test_with_notes(self):
        """Test availability with special notes."""
        availability = {
            "available": True,
            "notes": "Early booking discount available",
        }
        result = format_venue_availability("test-venue", "2026-02-01", availability)
        assert "Early booking discount" in result


class TestFormatTimeSlots:
    """Tests for format_time_slots function."""

    def test_empty_slots(self):
        """Test formatting empty time slots."""
        result = format_time_slots("test-venue", "2026-02-01", [], space_id=None)
        assert "No available time slots" in result

    def test_single_slot(self):
        """Test formatting single time slot."""
        slots = [
            {
                "start_time": "10:00",
                "end_time": "14:00",
                "price": "150",
                "duration": "4 hours",
            }
        ]
        result = format_time_slots("test-venue", "2026-02-01", slots, space_id=None)
        assert "10:00" in result
        assert "14:00" in result
        assert "150" in result
        assert "4 hours" in result

    def test_with_space_id(self):
        """Test formatting with specific space."""
        slots = [{"start_time": "09:00", "end_time": "12:00"}]
        result = format_time_slots("test-venue", "2026-02-01", slots, space_id="main-hall")
        assert "main-hall" in result

    def test_multiple_slots(self):
        """Test formatting multiple time slots."""
        slots = [
            {"start_time": "09:00", "end_time": "12:00"},
            {"start_time": "12:00", "end_time": "15:00"},
            {"start_time": "15:00", "end_time": "18:00"},
        ]
        result = format_time_slots("test-venue", "2026-02-01", slots, space_id=None)
        assert "3 available slot(s)" in result


class TestFormatSpaceAvailability:
    """Tests for format_space_availability function."""

    def test_available_space(self):
        """Test formatting available space."""
        availability = {
            "available": True,
            "space": {
                "name": "Garden Area",
                "capacity": 40,
                "description": "Beautiful outdoor space",
            },
        }
        result = format_space_availability("test-venue", "garden-area", "2026-02-01", availability)
        assert "Garden Area" in result
        assert "40" in result
        assert "Available" in result

    def test_unavailable_space(self):
        """Test formatting unavailable space."""
        availability = {
            "available": False,
            "reason": "Already booked",
            "space": {"name": "Main Hall"},
        }
        result = format_space_availability("test-venue", "main-hall", "2026-02-01", availability)
        assert "Not Available" in result
        assert "Already booked" in result

    def test_with_slots(self):
        """Test space availability with time slots."""
        availability = {
            "available": True,
            "slots": [
                {"start_time": "10:00", "end_time": "14:00", "price": "100"},
                {"start_time": "15:00", "end_time": "19:00", "price": "120"},
            ],
        }
        result = format_space_availability("test-venue", "space-1", "2026-02-01", availability)
        assert "10:00" in result
        assert "15:00" in result
        assert "100" in result

    def test_with_pricing(self):
        """Test space availability with pricing."""
        availability = {
            "available": True,
            "pricing": {
                "hourly_rate": "50",
                "base_price": "150",
            },
        }
        result = format_space_availability("test-venue", "space-1", "2026-02-01", availability)
        assert "Hourly" in result
        assert "50" in result


class TestFormatMultipleAvailability:
    """Tests for format_multiple_availability function."""

    def test_all_available(self):
        """Test formatting when all venues available."""
        results = [
            {"venue_slug": "venue-a", "available": True, "data": {"slots": [{}]}},
            {"venue_slug": "venue-b", "available": True, "data": {"slots": [{}, {}]}},
        ]
        result = format_multiple_availability(results, "2026-02-01")
        assert "2 available" in result
        assert "0 unavailable" in result
        assert "venue-a" in result
        assert "venue-b" in result

    def test_all_unavailable(self):
        """Test formatting when all venues unavailable."""
        results = [
            {"venue_slug": "venue-a", "available": False, "error": "Fully booked"},
            {"venue_slug": "venue-b", "available": False, "error": "Not found"},
        ]
        result = format_multiple_availability(results, "2026-02-01")
        assert "0 available" in result
        assert "2 unavailable" in result

    def test_mixed_availability(self):
        """Test formatting with mixed availability."""
        results = [
            {"venue_slug": "venue-a", "available": True, "data": {"time_slots": [{}]}},
            {"venue_slug": "venue-b", "available": False, "error": "Closed"},
            {"venue_slug": "venue-c", "available": True, "data": {"slots": [{}, {}, {}]}},
        ]
        result = format_multiple_availability(results, "2026-02-01")
        assert "2 available" in result
        assert "1 unavailable" in result
        assert "3 time slots" in result

    def test_shows_slot_counts(self):
        """Test slot counts are shown."""
        results = [
            {"venue_slug": "venue-a", "available": True, "data": {"slots": [{}, {}, {}]}},
        ]
        result = format_multiple_availability(results, "2026-02-01")
        assert "3 time slots available" in result
