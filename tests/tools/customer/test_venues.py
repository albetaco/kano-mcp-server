"""Tests for customer venue discovery tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.customer.venues import (
    filter_venues,
    format_venue_details,
    format_venue_filter_results,
    format_venue_recommendations,
    format_venue_search_results,
    get_venue_details,
    get_venue_recommendations,
    search_venues,
)


class TestSearchVenues:
    """Tests for search_venues tool."""

    @pytest.mark.asyncio
    async def test_returns_venue_list(self, bypass_auth):
        """Test search_venues returns formatted venue list."""
        venues = [
            {"name": "Kids Party Zone", "slug": "kids-party-zone"},
            {"name": "Birthday Palace", "slug": "birthday-palace"},
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await search_venues(ctx=MagicMock())

        assert "Kids Party Zone" in result
        assert "Birthday Palace" in result
        bypass_auth.get.assert_called_once_with("/venues/", params={})

    @pytest.mark.asyncio
    async def test_returns_message_when_no_venues(self, bypass_auth):
        """Test search_venues returns message when no venues found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await search_venues(ctx=MagicMock())

        assert "No venues found" in result

    @pytest.mark.asyncio
    async def test_with_query_parameter(self, bypass_auth):
        """Test search_venues with search query."""
        venues = [{"name": "Kids Party Zone", "slug": "kids"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await search_venues(ctx=MagicMock(), query="kids")

        bypass_auth.get.assert_called_once_with("/venues/", params={"search": "kids"})

    @pytest.mark.asyncio
    async def test_with_location_parameter(self, bypass_auth):
        """Test search_venues with location filter."""
        venues = [{"name": "Athens Venue", "slug": "athens"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await search_venues(ctx=MagicMock(), location="Athens")

        bypass_auth.get.assert_called_once_with("/venues/", params={"location": "Athens"})

    @pytest.mark.asyncio
    async def test_with_venue_type_parameter(self, bypass_auth):
        """Test search_venues with venue type filter."""
        venues = [{"name": "Corporate Event Hall", "slug": "corporate"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await search_venues(ctx=MagicMock(), venue_type="corporate")

        bypass_auth.get.assert_called_once_with("/venues/", params={"venue_type": "corporate"})

    @pytest.mark.asyncio
    async def test_with_pagination(self, bypass_auth):
        """Test search_venues with pagination."""
        venues = [{"name": "Test Venue", "slug": "test"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await search_venues(ctx=MagicMock(), page=2, page_size=10)

        bypass_auth.get.assert_called_once_with("/venues/", params={"page": 2, "page_size": 10})

    @pytest.mark.asyncio
    async def test_with_all_parameters(self, bypass_auth):
        """Test search_venues with all parameters."""
        venues = [{"name": "Test", "slug": "test"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await search_venues(
            ctx=MagicMock(),
            query="party",
            location="Athens",
            venue_type="kids_party",
            page=1,
            page_size=20,
        )

        bypass_auth.get.assert_called_once_with(
            "/venues/",
            params={
                "search": "party",
                "location": "Athens",
                "venue_type": "kids_party",
                "page": 1,
                "page_size": 20,
            },
        )

    @pytest.mark.asyncio
    async def test_handles_alternative_data_key(self, bypass_auth):
        """Test search_venues handles 'venues' key."""
        venues = [{"name": "Alt Key Venue", "slug": "alt"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"venues": venues}))

        result = await search_venues(ctx=MagicMock())

        assert "Alt Key Venue" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test search_venues handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await search_venues(ctx=MagicMock())

        assert "error" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_unexpected_exception(self, bypass_auth):
        """Test search_venues handles unexpected exceptions."""
        bypass_auth.get = AsyncMock(side_effect=Exception("Unexpected error"))

        result = await search_venues(ctx=MagicMock())

        assert "error" in result.lower()


class TestFilterVenues:
    """Tests for filter_venues tool."""

    @pytest.mark.asyncio
    async def test_returns_filtered_venues(self, bypass_auth):
        """Test filter_venues returns filtered venue list."""
        venues = [{"name": "Large Venue", "capacity": 100, "slug": "large"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await filter_venues(ctx=MagicMock(), min_capacity=50)

        assert "Large Venue" in result
        bypass_auth.get.assert_called_once_with("/venues/", params={"min_capacity": 50})

    @pytest.mark.asyncio
    async def test_with_capacity_filters(self, bypass_auth):
        """Test filter_venues with capacity filters."""
        venues = [{"name": "Medium Venue", "slug": "medium"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await filter_venues(ctx=MagicMock(), min_capacity=20, max_capacity=50)

        bypass_auth.get.assert_called_once_with(
            "/venues/", params={"min_capacity": 20, "max_capacity": 50}
        )

    @pytest.mark.asyncio
    async def test_with_age_filters(self, bypass_auth):
        """Test filter_venues with age filters."""
        venues = [{"name": "Kids Venue", "slug": "kids"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await filter_venues(ctx=MagicMock(), min_age=3, max_age=12)

        bypass_auth.get.assert_called_once_with("/venues/", params={"min_age": 3, "max_age": 12})

    @pytest.mark.asyncio
    async def test_with_amenities_filter(self, bypass_auth):
        """Test filter_venues with amenities filter."""
        venues = [{"name": "Amenities Venue", "slug": "amenities"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await filter_venues(ctx=MagicMock(), amenities="parking,wifi")

        bypass_auth.get.assert_called_once_with("/venues/", params={"amenities": "parking,wifi"})

    @pytest.mark.asyncio
    async def test_with_price_range_filter(self, bypass_auth):
        """Test filter_venues with price range filter."""
        venues = [{"name": "Budget Venue", "slug": "budget"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": venues}))

        result = await filter_venues(ctx=MagicMock(), price_range="budget")

        bypass_auth.get.assert_called_once_with("/venues/", params={"price_range": "budget"})

    @pytest.mark.asyncio
    async def test_returns_message_when_no_venues(self, bypass_auth):
        """Test filter_venues returns message when no venues match."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await filter_venues(ctx=MagicMock(), min_capacity=1000)

        assert "No venues found" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test filter_venues handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await filter_venues(ctx=MagicMock())

        assert "error" in result.lower()


class TestGetVenueDetails:
    """Tests for get_venue_details tool."""

    @pytest.mark.asyncio
    async def test_returns_venue_details(self, bypass_auth):
        """Test get_venue_details returns formatted venue details."""
        venue = {
            "name": "Paradise Party Hall",
            "slug": "paradise-party-hall",
            "address": "123 Main St",
            "rating": 4.8,
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=venue))

        result = await get_venue_details(ctx=MagicMock(), venue_slug="paradise-party-hall")

        assert "Paradise Party Hall" in result
        assert "123 Main St" in result
        bypass_auth.get.assert_called_once_with("/venues/paradise-party-hall/")

    @pytest.mark.asyncio
    async def test_venue_not_found(self, bypass_auth):
        """Test get_venue_details handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_venue_details(ctx=MagicMock(), venue_slug="nonexistent")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_venue_details handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_venue_details(ctx=MagicMock(), venue_slug="test")

        assert "error" in result.lower() or "not found" in result.lower()


class TestGetVenueRecommendations:
    """Tests for get_venue_recommendations tool."""

    @pytest.mark.asyncio
    async def test_returns_recommendations(self, bypass_auth):
        """Test get_venue_recommendations returns recommendations."""
        recommendations = [
            {"name": "Perfect Venue", "slug": "perfect", "match_reason": "Great location"},
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": recommendations}))

        result = await get_venue_recommendations(ctx=MagicMock(), event_type="birthday")

        assert "Perfect Venue" in result
        bypass_auth.get.assert_called_once_with(
            "/venues/recommendations/", params={"event_type": "birthday"}
        )

    @pytest.mark.asyncio
    async def test_with_all_parameters(self, bypass_auth):
        """Test get_venue_recommendations with all parameters."""
        recommendations = [{"name": "Test", "slug": "test"}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": recommendations}))

        result = await get_venue_recommendations(
            ctx=MagicMock(),
            event_type="birthday",
            guest_count=30,
            child_age=8,
            location="Athens",
            budget="moderate",
        )

        bypass_auth.get.assert_called_once_with(
            "/venues/recommendations/",
            params={
                "event_type": "birthday",
                "guest_count": 30,
                "child_age": 8,
                "location": "Athens",
                "budget": "moderate",
            },
        )

    @pytest.mark.asyncio
    async def test_fallback_to_regular_search(self, bypass_auth):
        """Test fallback to regular search when recommendations empty."""
        # First call returns empty, second returns venues
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data={"results": []}),
                MagicMock(data={"venues": [{"name": "Fallback", "slug": "fallback"}]}),
            ]
        )

        result = await get_venue_recommendations(ctx=MagicMock())

        assert "Fallback" in result
        assert bypass_auth.get.call_count == 2

    @pytest.mark.asyncio
    async def test_no_recommendations_message(self, bypass_auth):
        """Test message when no recommendations found."""
        bypass_auth.get = AsyncMock(
            side_effect=[
                MagicMock(data={"results": []}),
                MagicMock(data={"results": []}),
            ]
        )

        result = await get_venue_recommendations(ctx=MagicMock())

        assert "No venue recommendations found" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_venue_recommendations handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_venue_recommendations(ctx=MagicMock())

        assert "error" in result.lower()


class TestFormatVenueSearchResults:
    """Tests for format_venue_search_results function."""

    def test_empty_results(self):
        """Test formatting empty search results."""
        result = format_venue_search_results([], query="test", location=None)
        assert "Search Results" in result
        assert "Found 0 venue(s)" in result
        assert "test" in result

    def test_single_venue(self):
        """Test formatting single venue result."""
        venues = [
            {
                "name": "Kids Party Zone",
                "address": "123 Fun Street",
                "venue_type": "kids_party",
                "capacity": 50,
                "rating": 4.5,
                "slug": "kids-party-zone",
            }
        ]
        result = format_venue_search_results(venues, query=None, location="Athens")
        assert "Kids Party Zone" in result
        assert "123 Fun Street" in result
        assert "kids_party" in result
        assert "50" in result
        assert "4.5" in result
        assert "kids-party-zone" in result
        assert "Athens" in result

    def test_multiple_venues(self):
        """Test formatting multiple venue results."""
        venues = [
            {"name": "Venue A", "slug": "venue-a"},
            {"name": "Venue B", "slug": "venue-b"},
            {"name": "Venue C", "slug": "venue-c"},
        ]
        result = format_venue_search_results(venues, query=None, location=None)
        assert "Found 3 venue(s)" in result
        assert "Venue A" in result
        assert "Venue B" in result
        assert "Venue C" in result

    def test_with_price_range(self):
        """Test formatting venue with price range."""
        venues = [{"name": "Test", "slug": "test", "price_range": "moderate"}]
        result = format_venue_search_results(venues, query=None, location=None)
        assert "moderate" in result


class TestFormatVenueFilterResults:
    """Tests for format_venue_filter_results function."""

    def test_with_capacity_filter(self):
        """Test formatting with capacity filter."""
        venues = [{"name": "Test Venue", "capacity": 30}]
        filters = {"min_capacity": 20, "max_capacity": 40}
        result = format_venue_filter_results(venues, filters)
        assert "Filtered Venues" in result
        assert "20-40 guests" in result

    def test_with_venue_type_filter(self):
        """Test formatting with venue type filter."""
        venues = [{"name": "Test", "slug": "test"}]
        filters = {"venue_type": "corporate"}
        result = format_venue_filter_results(venues, filters)
        assert "corporate" in result

    def test_with_location_filter(self):
        """Test formatting with location filter."""
        venues = [{"name": "Test", "slug": "test"}]
        filters = {"location": "Athens"}
        result = format_venue_filter_results(venues, filters)
        assert "Athens" in result

    def test_with_amenities(self):
        """Test formatting venues with amenities."""
        venues = [
            {
                "name": "Deluxe Venue",
                "amenities": ["parking", "wifi", "catering", "playground", "ac"],
            }
        ]
        result = format_venue_filter_results(venues, {})
        assert "parking" in result
        assert "wifi" in result

    def test_with_address(self):
        """Test formatting venues with address."""
        venues = [{"name": "Test", "slug": "test", "address": "123 Test St"}]
        result = format_venue_filter_results(venues, {})
        assert "123 Test St" in result


class TestFormatVenueDetails:
    """Tests for format_venue_details function."""

    def test_basic_details(self):
        """Test basic venue details formatting."""
        venue = {
            "name": "Paradise Party Hall",
            "address": "456 Main Ave",
            "phone": "+30 210 1234567",
            "email": "info@paradise.gr",
            "rating": 4.8,
        }
        result = format_venue_details(venue)
        assert "Paradise Party Hall" in result
        assert "456 Main Ave" in result
        assert "+30 210 1234567" in result
        assert "info@paradise.gr" in result
        assert "4.8" in result

    def test_with_website(self):
        """Test venue details with website."""
        venue = {"name": "Test", "website": "https://example.com"}
        result = format_venue_details(venue)
        assert "https://example.com" in result

    def test_with_capacity_and_age(self):
        """Test venue details with capacity and age range."""
        venue = {
            "name": "Test",
            "capacity": 100,
            "min_age": 3,
            "max_age": 12,
        }
        result = format_venue_details(venue)
        assert "100" in result
        assert "3-12" in result

    def test_with_spaces(self):
        """Test venue details with spaces."""
        venue = {
            "name": "Multi-Space Venue",
            "spaces": [
                {"name": "Main Hall", "capacity": 50, "price": "100"},
                {"name": "Garden", "capacity": 30, "price": "75"},
            ],
        }
        result = format_venue_details(venue)
        assert "Main Hall" in result
        assert "Garden" in result
        assert "50" in result
        assert "30" in result

    def test_with_services(self):
        """Test venue details with services."""
        venue = {
            "name": "Full Service Venue",
            "services": [
                {"name": "Catering", "price": "25"},
                {"name": "Photography", "price": "100"},
            ],
        }
        result = format_venue_details(venue)
        assert "Catering" in result
        assert "Photography" in result

    def test_description_truncation(self):
        """Test long description is truncated."""
        venue = {
            "name": "Test",
            "description": "A" * 500,  # Long description
        }
        result = format_venue_details(venue)
        assert "..." in result
        # Should be truncated to ~400 chars + ...
        assert len(venue["description"]) > 400

    def test_availability_hint(self):
        """Test availability hint is included."""
        venue = {"name": "Test", "slug": "test-venue"}
        result = format_venue_details(venue)
        assert "check_venue_availability" in result
        assert "test-venue" in result

    def test_with_amenities_list(self):
        """Test venue details with amenities list."""
        venue = {"name": "Test", "amenities": ["pool", "wifi", "parking"]}
        result = format_venue_details(venue)
        assert "pool" in result
        assert "wifi" in result

    def test_with_pricing(self):
        """Test venue details with pricing info."""
        venue = {"name": "Test", "price_range": "premium", "base_price": 200}
        result = format_venue_details(venue)
        assert "premium" in result
        assert "200" in result


class TestFormatVenueRecommendations:
    """Tests for format_venue_recommendations function."""

    def test_empty_recommendations(self):
        """Test formatting empty recommendations."""
        result = format_venue_recommendations([], {})
        assert "Recommended Venues" in result
        assert "Top 0" in result

    def test_with_preferences(self):
        """Test recommendations with preferences shown."""
        venues = [{"name": "Test", "slug": "test"}]
        preferences = {
            "event_type": "birthday",
            "guest_count": 20,
            "location": "Athens",
        }
        result = format_venue_recommendations(venues, preferences)
        assert "birthday" in result
        assert "20" in result
        assert "Athens" in result

    def test_with_match_reason(self):
        """Test recommendations with match reason."""
        venues = [
            {
                "name": "Perfect Match",
                "match_reason": "Great for kids parties with playground",
                "slug": "perfect-match",
            }
        ]
        result = format_venue_recommendations(venues, {})
        assert "Perfect Match" in result
        assert "Great for kids parties" in result

    def test_with_rating(self):
        """Test recommendations with rating."""
        venues = [{"name": "Test", "slug": "test", "rating": 4.9}]
        result = format_venue_recommendations(venues, {})
        assert "4.9" in result

    def test_with_capacity(self):
        """Test recommendations with capacity."""
        venues = [{"name": "Test", "slug": "test", "capacity": 50}]
        result = format_venue_recommendations(venues, {})
        assert "50" in result

    def test_with_address(self):
        """Test recommendations with address."""
        venues = [{"name": "Test", "slug": "test", "address": "123 Test St"}]
        result = format_venue_recommendations(venues, {})
        assert "123 Test St" in result

    def test_with_price_range(self):
        """Test recommendations with price range."""
        venues = [{"name": "Test", "slug": "test", "price_range": "budget"}]
        result = format_venue_recommendations(venues, {})
        assert "budget" in result
