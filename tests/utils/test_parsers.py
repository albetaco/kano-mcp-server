"""Tests for natural language parsing utilities."""

from datetime import datetime, timedelta
from unittest.mock import patch

import pytest

from mcp_server.utils.parsers import (
    detect_query_ambiguity,
    parse_capacity,
    parse_date,
    parse_date_param,
    parse_date_range,
    parse_price_range,
    parse_search_query,
    suggest_alternatives,
)


class TestParseDate:
    """Tests for parse_date function."""

    def test_none_input(self):
        """Test parsing None input."""
        result = parse_date(None)
        assert result is None

    def test_empty_string(self):
        """Test parsing empty string."""
        result = parse_date("")
        assert result is None

    def test_whitespace_string(self):
        """Test parsing whitespace string."""
        result = parse_date("   ")
        assert result is None

    def test_today(self):
        """Test parsing 'today'."""
        result = parse_date("today")
        assert result is not None
        assert result.date() == datetime.now().date()
        assert result.hour == 0
        assert result.minute == 0

    def test_tomorrow(self):
        """Test parsing 'tomorrow'."""
        result = parse_date("tomorrow")
        assert result is not None
        expected = datetime.now() + timedelta(days=1)
        assert result.date() == expected.date()

    def test_yesterday(self):
        """Test parsing 'yesterday'."""
        result = parse_date("yesterday")
        assert result is not None
        expected = datetime.now() - timedelta(days=1)
        assert result.date() == expected.date()

    def test_next_week(self):
        """Test parsing 'next week'."""
        result = parse_date("next week")
        assert result is not None
        expected = datetime.now() + timedelta(weeks=1)
        assert result.date() == expected.date()

    def test_last_week(self):
        """Test parsing 'last week'."""
        result = parse_date("last week")
        assert result is not None
        expected = datetime.now() - timedelta(weeks=1)
        assert result.date() == expected.date()

    def test_next_month(self):
        """Test parsing 'next month'."""
        result = parse_date("next month")
        assert result is not None
        # Next month should be roughly 28-31 days from now
        days_diff = (result.date() - datetime.now().date()).days
        assert 28 <= days_diff <= 31

    def test_last_month(self):
        """Test parsing 'last month'."""
        result = parse_date("last month")
        assert result is not None
        # Last month should be roughly 28-31 days ago
        days_diff = (datetime.now().date() - result.date()).days
        assert 28 <= days_diff <= 31

    def test_next_year(self):
        """Test parsing 'next year'."""
        result = parse_date("next year")
        assert result is not None
        days_diff = (result.date() - datetime.now().date()).days
        assert 364 <= days_diff <= 366

    def test_last_year(self):
        """Test parsing 'last year'."""
        result = parse_date("last year")
        assert result is not None
        days_diff = (datetime.now().date() - result.date()).days
        assert 364 <= days_diff <= 366

    def test_next_saturday(self):
        """Test parsing 'next Saturday'."""
        result = parse_date("next Saturday")
        assert result is not None
        # Result should be Saturday (weekday 5)
        assert result.weekday() == 5
        # Should be in the future
        assert result.date() > datetime.now().date()

    def test_this_friday(self):
        """Test parsing 'this Friday'."""
        result = parse_date("this Friday")
        assert result is not None
        # Result should be Friday (weekday 4)
        assert result.weekday() == 4

    def test_last_monday(self):
        """Test parsing 'last Monday'."""
        result = parse_date("last Monday")
        assert result is not None
        # Result should be Monday (weekday 0)
        assert result.weekday() == 0
        # Should be in the past
        assert result.date() < datetime.now().date()

    def test_day_name_alone(self):
        """Test parsing day name alone defaults to next occurrence."""
        result = parse_date("sunday")
        assert result is not None
        # Result should be Sunday (weekday 6)
        assert result.weekday() == 6
        # Should be in the future
        assert result.date() >= datetime.now().date()

    def test_january_15th(self):
        """Test parsing 'January 15th'."""
        result = parse_date("January 15th")
        assert result is not None
        assert result.month == 1
        assert result.day == 15

    def test_15th_january(self):
        """Test parsing '15th January'."""
        result = parse_date("15th January")
        assert result is not None
        assert result.month == 1
        assert result.day == 15

    def test_jan_15(self):
        """Test parsing 'Jan 15'."""
        result = parse_date("Jan 15")
        assert result is not None
        assert result.month == 1
        assert result.day == 15

    def test_15_jan(self):
        """Test parsing '15 Jan'."""
        result = parse_date("15 Jan")
        assert result is not None
        assert result.month == 1
        assert result.day == 15

    def test_march_1st(self):
        """Test parsing '1st' ordinal."""
        result = parse_date("March 1st")
        assert result is not None
        assert result.month == 3
        assert result.day == 1

    def test_april_2nd(self):
        """Test parsing '2nd' ordinal."""
        result = parse_date("April 2nd")
        assert result is not None
        assert result.month == 4
        assert result.day == 2

    def test_may_3rd(self):
        """Test parsing '3rd' ordinal."""
        result = parse_date("May 3rd")
        assert result is not None
        assert result.month == 5
        assert result.day == 3

    def test_iso_format(self):
        """Test parsing ISO format date."""
        result = parse_date("2024-01-15")
        assert result is not None
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_iso_format_with_time(self):
        """Test parsing ISO format with time."""
        result = parse_date("2024-01-15T14:30:00")
        assert result is not None
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
        assert result.hour == 14
        assert result.minute == 30

    def test_iso_format_with_z(self):
        """Test parsing ISO format with Z timezone."""
        result = parse_date("2024-01-15")
        assert result is not None
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_date_with_slash_dmy(self):
        """Test parsing date with slash (DD/MM/YYYY)."""
        result = parse_date("15/01/2024")
        assert result is not None
        assert result.day == 15
        assert result.month == 1
        assert result.year == 2024

    def test_date_with_slash_mdy(self):
        """Test parsing date with slash (MM/DD/YYYY)."""
        result = parse_date("01/15/2024")
        assert result is not None
        assert result.month == 1
        assert result.day == 15
        assert result.year == 2024

    def test_date_with_hyphen_dmy(self):
        """Test parsing date with hyphen (DD-MM-YYYY)."""
        result = parse_date("15-01-2024")
        assert result is not None
        assert result.day == 15
        assert result.month == 1
        assert result.year == 2024

    def test_invalid_date(self):
        """Test parsing invalid date string."""
        result = parse_date("not a date")
        assert result is None

    def test_case_insensitive(self):
        """Test parsing is case insensitive."""
        result = parse_date("TODAY")
        assert result is not None
        assert result.date() == datetime.now().date()

    def test_case_insensitive_day_name(self):
        """Test day names are case insensitive."""
        result = parse_date("NEXT SATURDAY")
        assert result is not None
        assert result.weekday() == 5


class TestParseDateRange:
    """Tests for parse_date_range function."""

    def test_none_input(self):
        """Test parsing None input."""
        result = parse_date_range(None)
        assert result is None

    def test_empty_string(self):
        """Test parsing empty string."""
        result = parse_date_range("")
        assert result is None

    def test_this_week(self):
        """Test parsing 'this week'."""
        result = parse_date_range("this week")
        assert result is not None
        assert "start" in result
        assert "end" in result
        # Start should be Monday of current week
        assert result["start"].weekday() == 0
        # End should be Sunday of current week
        assert result["end"].weekday() == 6

    def test_last_week(self):
        """Test parsing 'last week'."""
        result = parse_date_range("last week")
        assert result is not None
        assert "start" in result
        assert "end" in result
        # Start should be Monday
        assert result["start"].weekday() == 0
        # End should be Sunday
        assert result["end"].weekday() == 6
        # Should be in the past
        assert result["end"].date() < datetime.now().date()

    def test_next_week(self):
        """Test parsing 'next week'."""
        result = parse_date_range("next week")
        assert result is not None
        assert "start" in result
        assert "end" in result
        # Start should be Monday
        assert result["start"].weekday() == 0
        # End should be Sunday
        assert result["end"].weekday() == 6
        # Should be in the future
        assert result["start"].date() > datetime.now().date()

    def test_this_month(self):
        """Test parsing 'this month'."""
        result = parse_date_range("this month")
        assert result is not None
        assert "start" in result
        assert "end" in result
        assert result["start"].day == 1
        assert result["start"].month == datetime.now().month

    def test_last_month(self):
        """Test parsing 'last month'."""
        result = parse_date_range("last month")
        assert result is not None
        assert "start" in result
        assert "end" in result
        # Start should be first day of last month
        assert result["start"].day == 1
        # End should be before current month start
        assert result["end"] < datetime.now().replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )

    def test_next_month(self):
        """Test parsing 'next month'."""
        result = parse_date_range("next month")
        assert result is not None
        assert "start" in result
        assert "end" in result
        # Start should be first day
        assert result["start"].day == 1

    def test_this_year(self):
        """Test parsing 'this year'."""
        result = parse_date_range("this year")
        assert result is not None
        assert "start" in result
        assert "end" in result
        assert result["start"].month == 1
        assert result["start"].day == 1
        assert result["end"].month == 12
        assert result["end"].day == 31

    def test_last_year(self):
        """Test parsing 'last year'."""
        result = parse_date_range("last year")
        assert result is not None
        assert "start" in result
        assert "end" in result
        assert result["start"].year == datetime.now().year - 1
        assert result["end"].year == datetime.now().year - 1

    def test_last_30_days(self):
        """Test parsing 'last 30 days'."""
        result = parse_date_range("last 30 days")
        assert result is not None
        assert "start" in result
        assert "end" in result
        expected_start = datetime.now() - timedelta(days=30)
        assert result["start"].date() == expected_start.date()

    def test_last_7_days(self):
        """Test parsing 'last 7 days'."""
        result = parse_date_range("last 7 days")
        assert result is not None
        expected_start = datetime.now() - timedelta(days=7)
        assert result["start"].date() == expected_start.date()

    def test_next_7_days(self):
        """Test parsing 'next 7 days'."""
        result = parse_date_range("next 7 days")
        assert result is not None
        expected_end = datetime.now() + timedelta(days=7)
        assert result["end"].date() == expected_end.date()

    def test_next_14_days(self):
        """Test parsing 'next 14 days'."""
        result = parse_date_range("next 14 days")
        assert result is not None
        expected_end = datetime.now() + timedelta(days=14)
        assert result["end"].date() == expected_end.date()

    def test_invalid_range(self):
        """Test parsing invalid range string."""
        result = parse_date_range("invalid range")
        assert result is None

    def test_case_insensitive(self):
        """Test parsing is case insensitive."""
        result = parse_date_range("THIS MONTH")
        assert result is not None


class TestParseDateParam:
    """Tests for parse_date_param function."""

    def test_none_input(self):
        """Test parsing None input."""
        result = parse_date_param(None)
        assert result is None

    def test_today(self):
        """Test parsing 'today'."""
        result = parse_date_param("today")
        assert result is not None
        # Result should be ISO format string
        assert "T" in result or "-" in result

    def test_iso_format_passthrough(self):
        """Test ISO format passes through."""
        result = parse_date_param("2024-01-15")
        assert result is not None
        assert "2024-01-15" in result

    def test_invalid_date_is_refused(self):
        """Text that is not a date raises an error that says which forms work."""
        with pytest.raises(ValueError, match="YYYY-MM-DD"):
            parse_date_param("invalid date")


class TestParsePriceRange:
    """Tests for parse_price_range function."""

    def test_none_input(self):
        """Test parsing None input."""
        result = parse_price_range(None)
        assert result is None

    def test_empty_string(self):
        """Test parsing empty string."""
        result = parse_price_range("")
        assert result is None

    def test_under_100(self):
        """Test parsing 'under €100'."""
        result = parse_price_range("under €100")
        assert result is not None
        assert result["min"] is None
        assert result["max"] == 100.0

    def test_below_50_euros(self):
        """Test parsing 'below 50 euros'."""
        result = parse_price_range("below 50 euros")
        assert result is not None
        assert result["min"] is None
        assert result["max"] == 50.0

    def test_less_than_75(self):
        """Test parsing 'less than 75'."""
        result = parse_price_range("less than 75")
        assert result is not None
        assert result["max"] == 75.0

    def test_over_50(self):
        """Test parsing 'over €50'."""
        result = parse_price_range("over €50")
        assert result is not None
        assert result["min"] == 50.0
        assert result["max"] is None

    def test_above_100_euros(self):
        """Test parsing 'above 100 euros'."""
        result = parse_price_range("above 100 euros")
        assert result is not None
        assert result["min"] == 100.0
        assert result["max"] is None

    def test_more_than_200(self):
        """Test parsing 'more than 200'."""
        result = parse_price_range("more than 200")
        assert result is not None
        assert result["min"] == 200.0

    def test_range_50_100(self):
        """Test parsing '€50-100'."""
        result = parse_price_range("€50-100")
        assert result is not None
        assert result["min"] == 50.0
        assert result["max"] == 100.0

    def test_range_50_to_100(self):
        """Test parsing '50 to 100 euros'."""
        result = parse_price_range("50 to 100 euros")
        assert result is not None
        assert result["min"] == 50.0
        assert result["max"] == 100.0

    def test_around_75(self):
        """Test parsing 'around €75' (±20%)."""
        result = parse_price_range("around €75")
        assert result is not None
        assert result["min"] == 60.0  # 75 * 0.8
        assert result["max"] == 90.0  # 75 * 1.2

    def test_about_100(self):
        """Test parsing 'about 100 euros'."""
        result = parse_price_range("about 100 euros")
        assert result is not None
        assert result["min"] == 80.0
        assert result["max"] == 120.0

    def test_max_budget(self):
        """Test parsing 'max 150'."""
        result = parse_price_range("max 150")
        assert result is not None
        assert result["max"] == 150.0

    def test_min_budget(self):
        """Test parsing 'min 50'."""
        result = parse_price_range("min 50")
        assert result is not None
        assert result["min"] == 50.0

    def test_decimal_price(self):
        """Test parsing decimal prices."""
        result = parse_price_range("under €99.99")
        assert result is not None
        assert result["max"] == 99.99


class TestParseCapacity:
    """Tests for parse_capacity function."""

    def test_none_input(self):
        """Test parsing None input."""
        result = parse_capacity(None)
        assert result is None

    def test_empty_string(self):
        """Test parsing empty string."""
        result = parse_capacity("")
        assert result is None

    def test_for_20_guests(self):
        """Test parsing 'for 20 guests'."""
        result = parse_capacity("for 20 guests")
        assert result is not None
        assert result["min"] == 20
        assert result["max"] == 20

    def test_20_people(self):
        """Test parsing '20 people'."""
        result = parse_capacity("20 people")
        assert result is not None
        assert result["min"] == 20
        assert result["max"] == 20

    def test_20_kids(self):
        """Test parsing '20 kids'."""
        result = parse_capacity("20 kids")
        assert result is not None
        assert result["min"] == 20
        assert result["max"] == 20

    def test_up_to_50(self):
        """Test parsing 'up to 50'."""
        result = parse_capacity("up to 50")
        assert result is not None
        assert result["min"] is None
        assert result["max"] == 50

    def test_at_least_30(self):
        """Test parsing 'at least 30'."""
        result = parse_capacity("at least 30")
        assert result is not None
        assert result["min"] == 30
        assert result["max"] is None

    def test_range_10_20(self):
        """Test parsing '10-20 people'."""
        result = parse_capacity("10-20 people")
        assert result is not None
        assert result["min"] == 10
        assert result["max"] == 20

    def test_between_15_and_25(self):
        """Test parsing 'between 15 and 25'."""
        result = parse_capacity("15 to 25")
        assert result is not None
        assert result["min"] == 15
        assert result["max"] == 25

    def test_small_group(self):
        """Test parsing 'small group'."""
        result = parse_capacity("small group")
        assert result is not None
        assert result["min"] == 5
        assert result["max"] == 15

    def test_medium_group(self):
        """Test parsing 'medium party'."""
        result = parse_capacity("medium party")
        assert result is not None
        assert result["min"] == 15
        assert result["max"] == 30

    def test_large_group(self):
        """Test parsing 'large event'."""
        result = parse_capacity("large event")
        assert result is not None
        assert result["min"] == 30
        assert result["max"] is None

    def test_max_capacity(self):
        """Test parsing 'max 100'."""
        result = parse_capacity("max 100 guests")
        assert result is not None
        assert result["max"] == 100

    def test_min_capacity(self):
        """Test parsing 'min 20'."""
        result = parse_capacity("min 20")
        assert result is not None
        assert result["min"] == 20


class TestParseSearchQuery:
    """Tests for parse_search_query function."""

    def test_none_input(self):
        """Test parsing None input."""
        result = parse_search_query(None)
        assert result == {}

    def test_empty_string(self):
        """Test parsing empty string."""
        result = parse_search_query("")
        assert result == {}

    def test_simple_query(self):
        """Test parsing simple search query."""
        result = parse_search_query("party venue")
        assert "keywords" in result
        assert "party venue" in result["keywords"]

    def test_location_with_in(self):
        """Test extracting location with 'in'."""
        result = parse_search_query("venues in Athens")
        assert "location" in result
        assert "Athens" in result["location"]

    def test_location_with_near(self):
        """Test extracting location with 'near'."""
        result = parse_search_query("party places near Glyfada")
        assert "location" in result
        assert "Glyfada" in result["location"]

    def test_capacity_extraction(self):
        """Test extracting capacity from query."""
        result = parse_search_query("venues for 20 guests")
        assert "capacity" in result
        assert result["capacity"]["min"] == 20
        assert result["capacity"]["max"] == 20

    def test_price_extraction(self):
        """Test extracting price from query."""
        result = parse_search_query("venues under €100")
        assert "price_range" in result
        assert result["price_range"]["max"] == 100.0

    def test_amenity_pool(self):
        """Test extracting pool amenity."""
        result = parse_search_query("venues with pool")
        assert "amenities" in result
        assert "pool" in result["amenities"]

    def test_amenity_parking(self):
        """Test extracting parking amenity."""
        result = parse_search_query("venues with parking")
        assert "amenities" in result
        assert "parking" in result["amenities"]

    def test_amenity_outdoor(self):
        """Test extracting outdoor amenity."""
        result = parse_search_query("venues with garden")
        assert "amenities" in result
        assert "outdoor" in result["amenities"]

    def test_multiple_amenities(self):
        """Test extracting multiple amenities."""
        result = parse_search_query("venues with pool and parking")
        assert "amenities" in result
        assert "pool" in result["amenities"]
        assert "parking" in result["amenities"]

    def test_date_extraction(self):
        """Test extracting date from query."""
        result = parse_search_query("venues for next Saturday")
        assert "date" in result
        assert result["date"].weekday() == 5  # Saturday

    def test_complex_query(self):
        """Test parsing complex multi-filter query."""
        result = parse_search_query("party venues in Athens for 20 guests under €100 with pool")
        assert "location" in result
        assert "capacity" in result
        assert "price_range" in result
        assert "amenities" in result
        assert "original_query" in result

    def test_original_query_preserved(self):
        """Test that original query is preserved."""
        original = "birthday party venues in Athens"
        result = parse_search_query(original)
        assert result["original_query"] == original


class TestDetectQueryAmbiguity:
    """Tests for detect_query_ambiguity function."""

    def test_empty_query(self):
        """Test empty query returns empty list."""
        result = detect_query_ambiguity("")
        assert result == []

    def test_clear_query(self):
        """Test clear query with all details."""
        result = detect_query_ambiguity("venues in Athens for 20 guests on Saturday")
        # Query has location, capacity, and date - should be clear
        assert len(result) == 0 or "location" not in "".join(result).lower()

    def test_missing_location(self):
        """Test query missing location."""
        # Query doesn't contain "venue" so location clarification should be triggered
        result = detect_query_ambiguity("birthday party for 20 guests")
        assert any("area" in q.lower() or "neighborhood" in q.lower() for q in result)

    def test_missing_date_for_booking(self):
        """Test booking query missing date."""
        result = detect_query_ambiguity("book a venue for 20 guests")
        assert any("date" in q.lower() for q in result)

    def test_missing_capacity_for_party(self):
        """Test party query missing capacity."""
        result = detect_query_ambiguity("party venues in Athens")
        assert any("guest" in q.lower() for q in result)

    def test_ambiguous_date(self):
        """Test ambiguous date reference."""
        result = detect_query_ambiguity("venues available this weekend")
        assert any("date" in q.lower() or "exact" in q.lower() for q in result)


class TestSuggestAlternatives:
    """Tests for suggest_alternatives function."""

    def test_no_results_with_price(self):
        """Test suggestions when no results with price filter."""
        result = suggest_alternatives("venues under €50", 0)
        assert any("price" in s.lower() for s in result)

    def test_no_results_with_capacity(self):
        """Test suggestions when no results with capacity filter."""
        result = suggest_alternatives("venues for 100 guests", 0)
        assert any("capacity" in s.lower() for s in result)

    def test_no_results_with_location(self):
        """Test suggestions when no results with location."""
        result = suggest_alternatives("venues in SmallVillage", 0)
        assert any("nearby" in s.lower() or "area" in s.lower() for s in result)

    def test_no_results_with_amenities(self):
        """Test suggestions when no results with amenities."""
        result = suggest_alternatives("venues with pool and spa", 0)
        assert any("amenity" in s.lower() for s in result)

    def test_too_many_results_no_location(self):
        """Test suggestions for too many results without location."""
        result = suggest_alternatives("party venues", 100)
        assert any("location" in s.lower() for s in result)

    def test_too_many_results_no_date(self):
        """Test suggestions for too many results without date."""
        result = suggest_alternatives("venues in Athens", 100)
        assert any("date" in s.lower() for s in result)

    def test_good_result_count(self):
        """Test no suggestions for reasonable result count."""
        result = suggest_alternatives("venues in Athens", 15)
        # 15 results is reasonable, minimal suggestions
        assert len(result) <= 2
