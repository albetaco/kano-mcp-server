"""Tests for customer venue discovery tools."""

import pytest

from mcp_server.tools.customer.venues import (
    format_venue_details,
    format_venue_filter_results,
    format_venue_recommendations,
    format_venue_search_results,
)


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
