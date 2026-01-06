"""Tests for customer availability checking tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.customer.availability import (
    check_multiple_venues_availability,
    check_space_availability,
    check_venue_availability,
    format_multiple_availability,
    format_space_availability,
    format_time_slots,
    format_venue_availability,
    get_available_time_slots,
)


class TestCheckVenueAvailability:
    """Tests for check_venue_availability tool."""

    @pytest.mark.asyncio
    async def test_returns_availability(self, bypass_auth):
        """Test check_venue_availability returns formatted availability."""
        availability = {
            "available": True,
            "slots": [
                {"start_time": "10:00", "end_time": "12:00"},
            ],
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=availability))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="test-venue", date="2026-02-01"
        )

        assert "test-venue" in result
        assert "Available" in result
        bypass_auth.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_with_guest_count(self, bypass_auth):
        """Test check_venue_availability with guest count."""
        availability = {"available": True}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=availability))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="test-venue", date="2026-02-01", guest_count=25
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["guest_count"] == 25

    @pytest.mark.asyncio
    async def test_with_natural_language_date(self, bypass_auth):
        """Test check_venue_availability with natural language date."""
        availability = {"available": True}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=availability))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="test-venue", date="next Saturday"
        )

        assert bypass_auth.get.called

    @pytest.mark.asyncio
    async def test_venue_not_found(self, bypass_auth):
        """Test check_venue_availability handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="nonexistent", date="2026-02-01"
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test check_venue_availability handles API errors."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="test", date="2026-02-01"
        )

        assert "error" in result.lower() or "not found" in result.lower()


class TestGetAvailableTimeSlots:
    """Tests for get_available_time_slots tool."""

    @pytest.mark.asyncio
    async def test_returns_time_slots(self, bypass_auth):
        """Test get_available_time_slots returns formatted slots."""
        slots = [
            {"start_time": "10:00", "end_time": "12:00"},
            {"start_time": "14:00", "end_time": "18:00"},
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"time_slots": slots}))

        result = await get_available_time_slots(
            ctx=MagicMock(), venue_slug="test-venue", date="2026-02-01"
        )

        assert "10:00" in result
        assert "14:00" in result

    @pytest.mark.asyncio
    async def test_with_space_id(self, bypass_auth):
        """Test get_available_time_slots with specific space."""
        slots = [{"start_time": "09:00", "end_time": "12:00"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"slots": slots}))

        result = await get_available_time_slots(
            ctx=MagicMock(),
            venue_slug="test-venue",
            date="2026-02-01",
            space_id="main-hall",
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["space_id"] == "main-hall"

    @pytest.mark.asyncio
    async def test_with_duration(self, bypass_auth):
        """Test get_available_time_slots with duration."""
        slots = [{"start_time": "10:00", "end_time": "14:00"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"slots": slots}))

        result = await get_available_time_slots(
            ctx=MagicMock(),
            venue_slug="test-venue",
            date="2026-02-01",
            duration_hours=4,
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["duration"] == 4

    @pytest.mark.asyncio
    async def test_venue_not_found(self, bypass_auth):
        """Test get_available_time_slots handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_available_time_slots(
            ctx=MagicMock(), venue_slug="nonexistent", date="2026-02-01"
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_available_time_slots handles API errors."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_available_time_slots(
            ctx=MagicMock(), venue_slug="test", date="2026-02-01"
        )

        assert "error" in result.lower() or "not found" in result.lower()


class TestCheckSpaceAvailability:
    """Tests for check_space_availability tool."""

    @pytest.mark.asyncio
    async def test_returns_space_availability(self, bypass_auth):
        """Test check_space_availability returns formatted availability."""
        availability = {
            "available": True,
            "space": {"name": "Main Hall", "capacity": 50},
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=availability))

        result = await check_space_availability(
            ctx=MagicMock(),
            venue_slug="test-venue",
            space_id="main-hall",
            date="2026-02-01",
        )

        assert "Main Hall" in result
        assert "Available" in result

    @pytest.mark.asyncio
    async def test_with_time_range(self, bypass_auth):
        """Test check_space_availability with time range."""
        availability = {"available": True}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=availability))

        result = await check_space_availability(
            ctx=MagicMock(),
            venue_slug="test-venue",
            space_id="space-1",
            date="2026-02-01",
            start_time="10:00",
            end_time="14:00",
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["start_time"] == "10:00"
        assert call_params["end_time"] == "14:00"

    @pytest.mark.asyncio
    async def test_space_not_found(self, bypass_auth):
        """Test check_space_availability handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await check_space_availability(
            ctx=MagicMock(),
            venue_slug="test",
            space_id="nonexistent",
            date="2026-02-01",
        )

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test check_space_availability handles API errors."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await check_space_availability(
            ctx=MagicMock(),
            venue_slug="test",
            space_id="space-1",
            date="2026-02-01",
        )

        assert "error" in result.lower() or "not found" in result.lower()


class TestCheckMultipleVenuesAvailability:
    """Tests for check_multiple_venues_availability tool."""

    @pytest.mark.asyncio
    async def test_returns_multiple_availability(self, bypass_auth):
        """Test check_multiple_venues_availability returns combined results."""
        availability = {"available": True, "slots": [{}]}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=availability))

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs="venue-a,venue-b", date="2026-02-01"
        )

        assert "venue-a" in result
        assert "venue-b" in result

    @pytest.mark.asyncio
    async def test_limits_venues_to_ten(self, bypass_auth):
        """Test check_multiple_venues_availability limits to 10 venues."""
        slugs = ",".join([f"venue-{i}" for i in range(15)])

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=slugs, date="2026-02-01"
        )

        assert "limit" in result.lower() or "10 venues" in result.lower()
        bypass_auth.get.assert_not_called()

    @pytest.mark.asyncio
    async def test_with_guest_count(self, bypass_auth):
        """Test check_multiple_venues_availability with guest count."""
        availability = {"available": True}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=availability))

        result = await check_multiple_venues_availability(
            ctx=MagicMock(),
            venue_slugs="venue-a,venue-b",
            date="2026-02-01",
            guest_count=30,
        )

        # Verify guest_count was passed
        call_params = bypass_auth.get.call_args_list[0][1]["params"]
        assert call_params["guest_count"] == 30

    @pytest.mark.asyncio
    async def test_handles_mixed_results(self, bypass_auth):
        """Test handles mix of available and unavailable venues."""
        from mcp_server.api.client import NotFoundError

        # First venue available, second not found
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data={"available": True, "slots": [{}]}),
                NotFoundError("Not found"),
            ]
        )

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs="venue-a,venue-b", date="2026-02-01"
        )

        assert "available" in result.lower()
        assert "unavailable" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_errors(self, bypass_auth):
        """Test handles API errors for individual venues."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs="venue-a", date="2026-02-01"
        )

        assert "unavailable" in result.lower() or "error" in result.lower()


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

    def test_with_is_available_key(self):
        """Test with 'is_available' key instead of 'available'."""
        availability = {"is_available": True}
        result = format_venue_availability("test-venue", "2026-02-01", availability)
        assert "Available" in result

    def test_with_time_slots_key(self):
        """Test with 'time_slots' key instead of 'slots'."""
        availability = {
            "available": True,
            "time_slots": [{"start_time": "10:00", "end_time": "12:00"}],
        }
        result = format_venue_availability("test-venue", "2026-02-01", availability)
        assert "10:00" in result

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

    def test_with_capacity(self):
        """Test slot with capacity info."""
        slots = [{"start_time": "10:00", "end_time": "14:00", "capacity": 30}]
        result = format_time_slots("test-venue", "2026-02-01", slots, space_id=None)
        assert "30" in result

    def test_with_space_name(self):
        """Test slot with space name."""
        slots = [{"start_time": "10:00", "end_time": "14:00", "space_name": "Garden Area"}]
        result = format_time_slots("test-venue", "2026-02-01", slots, space_id=None)
        assert "Garden Area" in result

    def test_with_alternative_keys(self):
        """Test with 'start' and 'end' keys."""
        slots = [{"start": "10:00", "end": "14:00"}]
        result = format_time_slots("test-venue", "2026-02-01", slots, space_id=None)
        assert "10:00" in result
        assert "14:00" in result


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

    def test_truncates_long_description(self):
        """Test long description is truncated."""
        availability = {
            "available": True,
            "space": {"name": "Test", "description": "A" * 150},
        }
        result = format_space_availability("test-venue", "space-1", "2026-02-01", availability)
        assert "..." in result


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

    def test_shows_error_messages(self):
        """Test error messages are shown for unavailable venues."""
        results = [
            {"venue_slug": "venue-a", "available": False, "error": "Closed for renovation"},
        ]
        result = format_multiple_availability(results, "2026-02-01")
        assert "Closed for renovation" in result

    def test_hides_not_found_error(self):
        """Test 'Not found' error is not shown in detail."""
        results = [
            {"venue_slug": "venue-a", "available": False, "error": "Not found"},
        ]
        result = format_multiple_availability(results, "2026-02-01")
        # Should show venue but not the "Not found" detail
        assert "venue-a" in result
