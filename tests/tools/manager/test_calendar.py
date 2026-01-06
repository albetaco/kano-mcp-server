"""Tests for manager calendar tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.manager.calendar import (
    add_closure,
    check_availability,
    format_availability,
    format_calendar_events,
    format_closure_created,
    format_discount_list,
    get_calendar_events,
    list_discounts,
)


class TestGetCalendarEvents:
    """Tests for get_calendar_events tool."""

    @pytest.mark.asyncio
    async def test_returns_calendar_events(self, bypass_auth):
        """Test get_calendar_events returns formatted events."""
        events = [
            {
                "type": "booking",
                "date": "2026-01-15",
                "customer_name": "John Doe",
                "start_time": "10:00",
                "end_time": "12:00",
            },
            {
                "type": "closure",
                "date": "2026-01-16",
                "reason": "Maintenance",
            },
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": events}))

        result = await get_calendar_events(ctx=MagicMock())

        assert "John Doe" in result or "Booking" in result
        assert "Maintenance" in result or "Closure" in result
        bypass_auth.get.assert_called_once_with("/manager/calendar/events/", params={})

    @pytest.mark.asyncio
    async def test_with_filters(self, bypass_auth):
        """Test get_calendar_events with filters."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await get_calendar_events(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            start_date="2026-01-01",
            end_date="2026-01-31",
            event_type="booking",
        )

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["venue_slug"] == "kids-party-zone"
        assert call_params["type"] == "booking"

    @pytest.mark.asyncio
    async def test_no_events_found(self, bypass_auth):
        """Test get_calendar_events returns message when no events found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await get_calendar_events(ctx=MagicMock())

        assert "No calendar events found" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_calendar_events handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_calendar_events(ctx=MagicMock())

        assert "error" in result.lower()


class TestCheckAvailability:
    """Tests for check_availability tool."""

    @pytest.mark.asyncio
    async def test_returns_availability(self, bypass_auth):
        """Test check_availability returns availability info."""
        events = [
            {
                "type": "booking",
                "start_time": "10:00",
                "end_time": "12:00",
                "space_name": "Main Hall",
            }
        ]
        closures = []
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data={"results": events}),  # calendar events
                MagicMock(data={"results": closures}),  # closures
            ]
        )

        result = await check_availability(
            ctx=MagicMock(), venue_slug="kids-party-zone", date="2026-01-15"
        )

        assert "Availability" in result
        assert "Main Hall" in result or "Booking" in result

    @pytest.mark.asyncio
    async def test_shows_closure_warning(self, bypass_auth):
        """Test check_availability shows warning when venue is closed."""
        events = []
        closures = [
            {
                "start_date": "2026-01-15",
                "end_date": "2026-01-20",
                "reason": "Holiday closure",
            }
        ]
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data={"results": events}),
                MagicMock(data={"results": closures}),
            ]
        )

        result = await check_availability(
            ctx=MagicMock(), venue_slug="kids-party-zone", date="2026-01-15"
        )

        assert "closed" in result.lower()

    @pytest.mark.asyncio
    async def test_with_space_filter(self, bypass_auth):
        """Test check_availability with specific space."""
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data={"results": []}),
                MagicMock(data={"results": []}),
            ]
        )

        await check_availability(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            date="2026-01-15",
            space_id="space-123",
        )

        first_call_params = bypass_auth.get.call_args_list[0][1]["params"]
        assert first_call_params.get("space_id") == "space-123"

    @pytest.mark.asyncio
    async def test_shows_no_bookings_message(self, bypass_auth):
        """Test check_availability shows availability when no bookings."""
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data={"results": []}),
                MagicMock(data={"results": []}),
            ]
        )

        result = await check_availability(
            ctx=MagicMock(), venue_slug="kids-party-zone", date="2026-01-15"
        )

        assert "available" in result.lower() or "No bookings" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test check_availability handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await check_availability(
            ctx=MagicMock(), venue_slug="kids-party-zone", date="2026-01-15"
        )

        assert "error" in result.lower()


class TestAddClosure:
    """Tests for add_closure tool."""

    @pytest.mark.asyncio
    async def test_creates_closure_successfully(self, bypass_auth):
        """Test add_closure creates closure successfully."""
        closure_data = {
            "id": "CLO001",
            "start_date": "2026-01-20",
            "end_date": "2026-01-25",
            "reason": "Renovation",
        }
        bypass_auth.post = AsyncMock(return_value=MagicMock(data=closure_data))

        result = await add_closure(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            start_date="2026-01-20",
            end_date="2026-01-25",
            reason="Renovation",
        )

        assert "created successfully" in result.lower()
        assert "2026-01-20" in result
        bypass_auth.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_with_space_specific_closure(self, bypass_auth):
        """Test add_closure for a specific space."""
        bypass_auth.post = AsyncMock(
            return_value=MagicMock(
                data={
                    "start_date": "2026-01-20",
                    "end_date": "2026-01-22",
                    "space": {"name": "Main Hall"},
                }
            )
        )

        result = await add_closure(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            start_date="2026-01-20",
            end_date="2026-01-22",
            space_id="space-123",
        )

        assert "Main Hall" in result
        call_data = bypass_auth.post.call_args[1]["data"]
        assert call_data["space_id"] == "space-123"

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test add_closure handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.post = AsyncMock(side_effect=APIError("Overlapping closure", 400))

        result = await add_closure(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            start_date="2026-01-20",
            end_date="2026-01-25",
        )

        assert "error" in result.lower()


class TestListDiscounts:
    """Tests for list_discounts tool."""

    @pytest.mark.asyncio
    async def test_returns_discount_list(self, bypass_auth):
        """Test list_discounts returns formatted discount list."""
        discounts = [
            {
                "name": "Early Bird",
                "percentage": 10,
                "start_date": "2026-01-01",
                "end_date": "2026-03-31",
                "active": True,
            },
            {
                "name": "Summer Sale",
                "amount": 20,
                "start_date": "2026-06-01",
                "end_date": "2026-08-31",
                "active": False,
            },
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": discounts}))

        result = await list_discounts(ctx=MagicMock())

        assert "Early Bird" in result
        assert "10%" in result
        assert "Summer Sale" in result

    @pytest.mark.asyncio
    async def test_with_venue_filter(self, bypass_auth):
        """Test list_discounts with venue filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_discounts(ctx=MagicMock(), venue_slug="kids-party-zone")

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["venue_slug"] == "kids-party-zone"

    @pytest.mark.asyncio
    async def test_active_only_filter(self, bypass_auth):
        """Test list_discounts with active_only filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        await list_discounts(ctx=MagicMock(), active_only=True)

        call_params = bypass_auth.get.call_args[1]["params"]
        assert call_params["active"] == "true"

    @pytest.mark.asyncio
    async def test_no_discounts_found(self, bypass_auth):
        """Test list_discounts returns message when no discounts found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_discounts(ctx=MagicMock())

        assert "No discounts found" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_discounts handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_discounts(ctx=MagicMock())

        assert "error" in result.lower()


class TestFormatCalendarEvents:
    """Tests for format_calendar_events helper."""

    def test_empty_events(self):
        """Test formatting empty event list."""
        result = format_calendar_events([])
        assert "No events found" in result

    def test_booking_events(self):
        """Test formatting booking events."""
        events = [
            {
                "type": "booking",
                "date": "2026-01-15",
                "customer_name": "John Doe",
                "start_time": "10:00",
                "end_time": "12:00",
            }
        ]
        result = format_calendar_events(events)

        assert "John Doe" in result
        assert "Booking" in result

    def test_closure_events(self):
        """Test formatting closure events."""
        events = [
            {
                "type": "closure",
                "date": "2026-01-15",
                "reason": "Holiday",
            }
        ]
        result = format_calendar_events(events)

        assert "Closure" in result
        assert "Holiday" in result

    def test_discount_events(self):
        """Test formatting discount events."""
        events = [
            {
                "type": "discount",
                "date": "2026-01-15",
                "name": "Early Bird",
                "percentage": 10,
            }
        ]
        result = format_calendar_events(events)

        assert "Discount" in result
        assert "Early Bird" in result

    def test_groups_by_date(self):
        """Test events are grouped by date."""
        events = [
            {"type": "booking", "date": "2026-01-15", "customer_name": "John"},
            {"type": "booking", "date": "2026-01-15", "customer_name": "Jane"},
            {"type": "booking", "date": "2026-01-16", "customer_name": "Bob"},
        ]
        result = format_calendar_events(events)

        assert "2026-01-15" in result
        assert "2026-01-16" in result

    def test_generic_event_type(self):
        """Test formatting unknown event type."""
        events = [{"type": "other", "date": "2026-01-15", "name": "Custom Event"}]
        result = format_calendar_events(events)

        assert "Custom Event" in result


class TestFormatAvailability:
    """Tests for format_availability helper."""

    def test_venue_closed(self):
        """Test formatting when venue is closed."""
        closures = [{"start_date": "2026-01-15", "end_date": "2026-01-20", "reason": "Holiday"}]
        result = format_availability("kids-party-zone", "2026-01-16", [], closures)

        assert "closed" in result.lower()
        assert "Holiday" in result

    def test_with_bookings(self):
        """Test formatting with existing bookings."""
        events = [
            {
                "type": "booking",
                "start_time": "10:00",
                "end_time": "12:00",
                "space_name": "Main Hall",
            }
        ]
        result = format_availability("kids-party-zone", "2026-01-16", events, [])

        assert "Existing Bookings" in result
        assert "Main Hall" in result

    def test_no_bookings(self):
        """Test formatting when no bookings."""
        result = format_availability("kids-party-zone", "2026-01-16", [], [])

        assert "available" in result.lower() or "No bookings" in result

    def test_closure_date_range_check(self):
        """Test closure date range checking."""
        closures = [{"start_date": "2026-01-10", "end_date": "2026-01-20", "reason": "Renovation"}]

        # Date within closure
        result = format_availability("kids-party-zone", "2026-01-15", [], closures)
        assert "closed" in result.lower()

        # Date before closure
        result = format_availability("kids-party-zone", "2026-01-05", [], closures)
        assert "closed" not in result.lower()

        # Date after closure
        result = format_availability("kids-party-zone", "2026-01-25", [], closures)
        assert "closed" not in result.lower()


class TestFormatClosureCreated:
    """Tests for format_closure_created helper."""

    def test_basic_closure(self):
        """Test formatting basic closure."""
        closure = {"start_date": "2026-01-20", "end_date": "2026-01-25"}
        result = format_closure_created(closure)

        assert "created successfully" in result.lower()
        assert "2026-01-20" in result
        assert "2026-01-25" in result

    def test_with_reason(self):
        """Test formatting closure with reason."""
        closure = {
            "start_date": "2026-01-20",
            "end_date": "2026-01-25",
            "reason": "Renovation",
        }
        result = format_closure_created(closure)

        assert "Renovation" in result

    def test_with_space_dict(self):
        """Test formatting closure for specific space."""
        closure = {
            "start_date": "2026-01-20",
            "end_date": "2026-01-22",
            "space": {"name": "Main Hall"},
        }
        result = format_closure_created(closure)

        assert "Main Hall" in result

    def test_with_space_string(self):
        """Test formatting closure with space as string."""
        closure = {
            "start_date": "2026-01-20",
            "end_date": "2026-01-22",
            "space": "Main Hall",
        }
        result = format_closure_created(closure)

        assert "Main Hall" in result

    def test_entire_venue(self):
        """Test formatting closure for entire venue."""
        closure = {"start_date": "2026-01-20", "end_date": "2026-01-25"}
        result = format_closure_created(closure)

        assert "Entire venue" in result


class TestFormatDiscountList:
    """Tests for format_discount_list helper."""

    def test_empty_list(self):
        """Test formatting empty discount list."""
        result = format_discount_list([])
        assert "No discounts found" in result

    def test_percentage_discount(self):
        """Test formatting percentage discount."""
        discounts = [{"name": "Early Bird", "percentage": 10}]
        result = format_discount_list(discounts)

        assert "Early Bird" in result
        assert "10%" in result

    def test_amount_discount(self):
        """Test formatting amount discount."""
        discounts = [{"name": "Summer Sale", "amount": 20}]
        result = format_discount_list(discounts)

        assert "Summer Sale" in result
        assert "€20" in result

    def test_with_validity_period(self):
        """Test formatting discount with validity period."""
        discounts = [
            {
                "name": "Holiday Special",
                "percentage": 15,
                "start_date": "2026-01-01",
                "end_date": "2026-01-31",
            }
        ]
        result = format_discount_list(discounts)

        assert "2026-01-01" in result
        assert "2026-01-31" in result

    def test_with_status(self):
        """Test formatting discount with status."""
        discounts = [
            {"name": "Active Discount", "percentage": 10, "active": True},
            {"name": "Inactive Discount", "percentage": 5, "active": False},
        ]
        result = format_discount_list(discounts)

        assert "Active" in result
        assert "Inactive" in result
