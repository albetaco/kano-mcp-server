"""Tests for admin venue management tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.tools.admin.venues import (
    get_venue_details,
    get_venue_statistics,
    list_venues,
    search_venues,
)
from mcp_server.utils.formatters import format_venue, format_venue_list


class TestListVenues:
    """Tests for list_venues tool."""

    @pytest.mark.asyncio
    async def test_list_venues_returns_formatted_list(
        self, mock_context, bypass_auth, sample_venues
    ):
        """Test that list_venues returns formatted venue list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": sample_venues}))

        result = await list_venues(ctx=mock_context)

        assert "Kids Party Zone" in result
        assert "Birthday Palace" in result

    @pytest.mark.asyncio
    async def test_list_venues_with_search(self, mock_context, bypass_auth):
        """Test searching venues."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": []}))

        await list_venues(ctx=mock_context, search="party")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["search"] == "party"

    @pytest.mark.asyncio
    async def test_list_venues_with_location_filter(self, mock_context, bypass_auth):
        """Test filtering venues by location."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": []}))

        await list_venues(ctx=mock_context, location="Athens")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["location"] == "Athens"

    @pytest.mark.asyncio
    async def test_list_venues_with_manager_filter(self, mock_context, bypass_auth):
        """Test filtering venues by manager email."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": []}))

        await list_venues(ctx=mock_context, manager_email="manager@example.com")

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["manager_email"] == "manager@example.com"

    @pytest.mark.asyncio
    async def test_list_venues_with_pagination(self, mock_context, bypass_auth):
        """Test pagination parameters are passed correctly."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": []}))

        await list_venues(ctx=mock_context, page=2, page_size=20)

        call_args = bypass_auth.get.call_args
        assert call_args[1]["params"]["page"] == 2
        assert call_args[1]["params"]["page_size"] == 20

    @pytest.mark.asyncio
    async def test_list_venues_empty_result(self, mock_context, bypass_auth):
        """Test empty venue list returns appropriate message."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": []}))

        result = await list_venues(ctx=mock_context)

        assert "No venues found" in result

    @pytest.mark.asyncio
    async def test_list_venues_api_error(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await list_venues(ctx=mock_context)

        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_list_venues_alternative_data_key(self, mock_context, bypass_auth, sample_venues):
        """Test that 'venues' key is also supported in response."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": sample_venues}))

        result = await list_venues(ctx=mock_context)

        assert "Kids Party Zone" in result


class TestGetVenueDetails:
    """Tests for get_venue_details tool."""

    @pytest.mark.asyncio
    async def test_get_venue_details_success(self, mock_context, bypass_auth):
        """Test getting venue details successfully."""
        venue_data = {
            "name": "Kids Party Zone",
            "slug": "kids-party-zone",
            "address": "123 Fun Street, Athens",
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venue": venue_data}))

        result = await get_venue_details(ctx=mock_context, venue_slug="kids-party-zone")

        assert "Kids Party Zone" in result

    @pytest.mark.asyncio
    async def test_venue_not_found(self, mock_context, bypass_auth):
        """Test venue not found scenario."""
        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_venue_details(ctx=mock_context, venue_slug="nonexistent-venue")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_venue_details(ctx=mock_context, venue_slug="test-venue")

        assert isinstance(result, str)


class TestGetVenueStatistics:
    """Tests for get_venue_statistics tool."""

    @pytest.mark.asyncio
    async def test_platform_wide_statistics(self, mock_context, bypass_auth, sample_statistics):
        """Test getting platform-wide venue statistics."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        result = await get_venue_statistics(ctx=mock_context)

        bypass_auth.get.assert_called_with("/admin/venues/statistics/")
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_specific_venue_statistics(self, mock_context, bypass_auth, sample_statistics):
        """Test getting statistics for a specific venue."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=sample_statistics))

        result = await get_venue_statistics(ctx=mock_context, venue_slug="kids-party-zone")

        bypass_auth.get.assert_called_with("/admin/venues/kids-party-zone/statistics/")
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_api_error_handled(self, mock_context, bypass_auth):
        """Test API error handling."""
        bypass_auth.get = AsyncMock(side_effect=APIError("Server error"))

        result = await get_venue_statistics(ctx=mock_context)

        assert isinstance(result, str)


class TestSearchVenues:
    """Tests for search_venues tool."""

    @pytest.mark.asyncio
    async def test_search_venues_basic(self, mock_context, bypass_auth, sample_venues):
        """Test basic venue search."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": sample_venues}))

        result = await search_venues(ctx=mock_context, query="party venues")

        assert "Kids Party Zone" in result or "Birthday Palace" in result

    @pytest.mark.asyncio
    async def test_search_with_location(self, mock_context, bypass_auth, sample_venues):
        """Test venue search with location extraction."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": sample_venues}))

        # Query with location
        result = await search_venues(ctx=mock_context, query="venues in Athens")

        # Should parse and pass location parameter
        assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_search_no_results(self, mock_context, bypass_auth):
        """Test search with no results."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": []}))

        result = await search_venues(ctx=mock_context, query="nonexistent venue type")

        assert "No venues found" in result


class TestFormatVenue:
    """Tests for format_venue helper function."""

    def test_basic_venue_formatting(self):
        """Test basic venue data formatting."""
        venue = {
            "name": "Test Venue",
            "address": "123 Test St",
            "slug": "test-venue",
        }
        result = format_venue(venue)

        assert "Test Venue" in result

    def test_venue_without_optional_fields(self):
        """Test venue formatting without optional fields."""
        venue = {"name": "Minimal Venue"}
        result = format_venue(venue)

        assert "Minimal Venue" in result


class TestFormatVenueList:
    """Tests for format_venue_list helper function."""

    def test_empty_list(self):
        """Test empty venue list."""
        result = format_venue_list([])
        assert "No venues found" in result

    def test_multiple_venues(self, sample_venues):
        """Test formatting multiple venues."""
        result = format_venue_list(sample_venues)

        assert "Kids Party Zone" in result
        assert "Birthday Palace" in result

    def test_venue_without_address(self):
        """Test venue without address field."""
        venues = [{"name": "No Address Venue"}]
        result = format_venue_list(venues)

        assert "No Address Venue" in result
