"""Tests for manager venue tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.manager.venues import (
    format_service_list,
    format_space_list,
    format_venue_detailed,
    get_venue_details,
    get_venue_statistics,
    list_my_venues,
    list_venue_services,
    list_venue_spaces,
    update_venue,
)


class TestListMyVenues:
    """Tests for list_my_venues tool."""

    @pytest.mark.asyncio
    async def test_returns_venue_list(self, bypass_auth, sample_venues):
        """Test list_my_venues returns formatted venue list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_venues}))

        result = await list_my_venues(ctx=MagicMock())

        assert "Kids Party Zone" in result
        assert "Birthday Palace" in result
        bypass_auth.get.assert_called_once_with("/manager/venues/", params={"page_size": 100})

    @pytest.mark.asyncio
    async def test_returns_message_when_no_venues(self, bypass_auth):
        """Test list_my_venues returns message when no venues assigned."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_my_venues(ctx=MagicMock())

        assert "don't have any venues" in result
        bypass_auth.get.assert_called_once_with("/manager/venues/", params={"page_size": 100})

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_my_venues handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_my_venues(ctx=MagicMock())

        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_alternative_data_key(self, bypass_auth, sample_venues):
        """Test list_my_venues handles 'venues' key instead of 'results'."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": sample_venues}))

        result = await list_my_venues(ctx=MagicMock())

        assert "Kids Party Zone" in result

    @pytest.mark.asyncio
    async def test_passes_pagination_params(self, bypass_auth, sample_venues):
        """Test list_my_venues passes page and page_size to API."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_venues}))

        await list_my_venues(ctx=MagicMock(), page=2, page_size=50)

        bypass_auth.get.assert_called_once_with(
            "/manager/venues/", params={"page": 2, "page_size": 50}
        )

    @pytest.mark.asyncio
    async def test_uses_total_count_from_api(self, bypass_auth, sample_venues):
        """Test list_my_venues uses count from API when present for pagination display."""
        bypass_auth.get = AsyncMock(
            return_value=MagicMock(data={"results": sample_venues, "count": 25})
        )

        result = await list_my_venues(ctx=MagicMock())

        assert "Showing 2 of 25 venues" in result or "25" in result


class TestGetVenueDetails:
    """Tests for get_venue_details tool."""

    @pytest.mark.asyncio
    async def test_returns_venue_details(self, bypass_auth):
        """Test get_venue_details returns formatted venue details."""
        venue_data = {
            "name": "Kids Party Zone",
            "slug": "kids-party-zone",
            "address": "123 Fun Street",
            "phone": "+30 123 456 789",
            "email": "info@kidspartyzone.gr",
            "description": "A fun place for kids parties",
            "status": "active",
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=venue_data))

        result = await get_venue_details(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "Kids Party Zone" in result
        assert "123 Fun Street" in result
        bypass_auth.get.assert_called_once_with("/manager/venues/kids-party-zone/")

    @pytest.mark.asyncio
    async def test_venue_not_found(self, bypass_auth):
        """Test get_venue_details handles venue not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_venue_details(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_venue_details handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_venue_details(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "error" in result.lower()


class TestUpdateVenue:
    """Tests for update_venue tool."""

    @pytest.mark.asyncio
    async def test_updates_venue_successfully(self, bypass_auth):
        """Test update_venue updates venue and returns confirmation."""
        updated_data = {"name": "Updated Venue Name", "slug": "kids-party-zone"}
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_data))

        result = await update_venue(
            ctx=MagicMock(), venue_slug="kids-party-zone", name="Updated Venue Name"
        )

        assert "updated successfully" in result.lower()
        assert "Updated Venue Name" in result
        bypass_auth.patch.assert_called_once_with(
            "/manager/venues/kids-party-zone/", data={"name": "Updated Venue Name"}
        )

    @pytest.mark.asyncio
    async def test_updates_multiple_fields(self, bypass_auth):
        """Test update_venue can update multiple fields at once."""
        bypass_auth.patch = AsyncMock(
            return_value=MagicMock(
                data={"name": "New Name", "description": "New Desc", "phone": "123"}
            )
        )

        result = await update_venue(
            ctx=MagicMock(),
            venue_slug="kids-party-zone",
            name="New Name",
            description="New Desc",
            phone="123",
        )

        assert "updated successfully" in result.lower()
        bypass_auth.patch.assert_called_once()
        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["name"] == "New Name"
        assert call_data["description"] == "New Desc"
        assert call_data["phone"] == "123"

    @pytest.mark.asyncio
    async def test_no_updates_provided(self, bypass_auth):
        """Test update_venue returns message when no updates provided."""
        result = await update_venue(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "No updates provided" in result
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test update_venue handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.patch = AsyncMock(side_effect=APIError("API error", 500))

        result = await update_venue(ctx=MagicMock(), venue_slug="kids-party-zone", name="New Name")

        assert "error" in result.lower()


class TestGetVenueStatistics:
    """Tests for get_venue_statistics tool."""

    @pytest.mark.asyncio
    async def test_returns_statistics(self, bypass_auth, sample_statistics):
        """Test get_venue_statistics returns formatted statistics."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        result = await get_venue_statistics(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "1000" in result or "Total Users" in result
        bypass_auth.get.assert_called_once_with("/manager/venues/kids-party-zone/statistics/")

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_venue_statistics handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_venue_statistics(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "error" in result.lower()


class TestListVenueSpaces:
    """Tests for list_venue_spaces tool."""

    @pytest.mark.asyncio
    async def test_returns_space_list(self, bypass_auth):
        """Test list_venue_spaces returns formatted space list."""
        spaces = [
            {"name": "Main Hall", "capacity": 50, "price": "100.00"},
            {"name": "Small Room", "capacity": 20, "price": "50.00"},
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": spaces}))

        result = await list_venue_spaces(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "Main Hall" in result
        assert "Small Room" in result
        bypass_auth.get.assert_called_once_with("/manager/venues/kids-party-zone/spaces/")

    @pytest.mark.asyncio
    async def test_no_spaces_found(self, bypass_auth):
        """Test list_venue_spaces handles no spaces."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_venue_spaces(ctx=MagicMock(), venue_slug="birthday-palace")

        assert "No spaces found" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_venue_spaces handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_venue_spaces(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "error" in result.lower()


class TestListVenueServices:
    """Tests for list_venue_services tool."""

    @pytest.mark.asyncio
    async def test_returns_service_list(self, bypass_auth):
        """Test list_venue_services returns formatted service list."""
        services = [
            {"name": "Face Painting", "price": "25.00"},
            {"name": "Magic Show", "price": "75.00"},
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": services}))

        result = await list_venue_services(ctx=MagicMock(), venue_slug="kids-party-zone")

        assert "Face Painting" in result
        assert "Magic Show" in result
        bypass_auth.get.assert_called_once_with("/manager/venues/kids-party-zone/services/")

    @pytest.mark.asyncio
    async def test_no_services_found(self, bypass_auth):
        """Test list_venue_services handles no services."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_venue_services(ctx=MagicMock(), venue_slug="birthday-palace")

        assert "No services found" in result


class TestFormatVenueDetailed:
    """Tests for format_venue_detailed helper."""

    def test_basic_formatting(self):
        """Test basic venue formatting."""
        venue = {"name": "Test Venue", "slug": "test-venue"}
        result = format_venue_detailed(venue)

        assert "Test Venue" in result
        assert "test-venue" in result

    def test_with_all_fields(self):
        """Test formatting with all fields."""
        venue = {
            "name": "Full Venue",
            "slug": "full-venue",
            "address": "123 Test St",
            "phone": "+30 123",
            "email": "test@venue.com",
            "description": "A test venue",
            "status": "active",
            "spaces": [{"name": "Space 1"}, {"name": "Space 2"}],
            "services": [{"name": "Service 1"}],
        }
        result = format_venue_detailed(venue)

        assert "Full Venue" in result
        assert "123 Test St" in result
        assert "+30 123" in result
        assert "test@venue.com" in result
        assert "active" in result
        assert "2" in result  # spaces count
        assert "1" in result  # services count

    def test_truncates_long_description(self):
        """Test that long descriptions are truncated."""
        venue = {"name": "Test", "description": "A" * 250}
        result = format_venue_detailed(venue)

        assert "..." in result


class TestFormatSpaceList:
    """Tests for format_space_list helper."""

    def test_empty_list(self):
        """Test formatting empty space list."""
        result = format_space_list([])
        assert "No spaces found" in result

    def test_with_spaces(self):
        """Test formatting space list."""
        spaces = [
            {"name": "Main Hall", "capacity": 50, "price": "100"},
            {"name": "Small Room", "capacity": 20, "description": "A cozy room"},
        ]
        result = format_space_list(spaces)

        assert "Main Hall" in result
        assert "50" in result
        assert "Small Room" in result
        assert "cozy room" in result


class TestFormatServiceList:
    """Tests for format_service_list helper."""

    def test_empty_list(self):
        """Test formatting empty service list."""
        result = format_service_list([])
        assert "No services found" in result

    def test_with_services(self):
        """Test formatting service list."""
        services = [
            {"name": "Face Painting", "price": "25"},
            {"name": "Magic Show", "price": "75", "description": "Amazing magic tricks"},
        ]
        result = format_service_list(services)

        assert "Face Painting" in result
        assert "25" in result
        assert "Magic Show" in result
        assert "magic tricks" in result
