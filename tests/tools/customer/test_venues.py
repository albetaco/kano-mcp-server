"""Tests for the customer venue tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.api.client import APIError, InvalidRequestError, NotFoundError
from mcp_server.tools.customer.venues import get_venue_details, list_venue_filters, search_venues
from tests.tools.customer.samples import (
    answers,
    venue_detail,
    venue_filters,
    venue_search,
    venue_summary,
)


class TestSearchVenues:
    """customer_search_venues finds venues by text and by area."""

    @pytest.mark.asyncio
    async def test_text_goes_to_the_api_as_q(self, as_customer):
        as_customer.get = answers(venue_search())

        await search_venues(ctx=MagicMock(), query="party")

        as_customer.get.assert_called_once_with("/venues/", params={"q": "party"})

    @pytest.mark.asyncio
    async def test_every_filter_reaches_the_api_under_its_own_name(self, as_customer):
        as_customer.get = answers(venue_search())

        await search_venues(
            ctx=MagicMock(),
            query="party",
            area="Kifisia",
            guests=20,
            audience="adults",
            venue_types=["Bar", "Playground"],
            amenities=["Pool", "Parking"],
            space_type="Garden",
        )

        as_customer.get.assert_called_once_with(
            "/venues/",
            params={
                "q": "party",
                "area": "Kifisia",
                "guests": 20,
                "audience": "adults",
                "venue_types": "Bar,Playground",
                "amenities": "Pool,Parking",
                "space_type": "Garden",
            },
        )

    @pytest.mark.asyncio
    async def test_search_for_nothing_is_not_sent(self, as_customer):
        """The API needs a text or an area. The tool says so without a call."""
        result = await search_venues(ctx=MagicMock(), guests=20)

        as_customer.get.assert_not_called()
        assert "query" in result and "area" in result

    @pytest.mark.asyncio
    async def test_result_shows_what_a_person_picks_a_venue_by(self, as_customer):
        as_customer.get = answers(venue_search())

        result = await search_venues(ctx=MagicMock(), query="party")

        assert "Party Palace" in result
        assert "party-palace" in result
        assert "Playground" in result
        assert "€100.00" in result
        assert "€12.00" in result
        assert "takes bookings on the site" in result
        assert "https://www.kanoparty.gr/venues/party-palace/" in result

    @pytest.mark.asyncio
    async def test_venue_that_is_no_partner_takes_quote_requests_only(self, as_customer):
        as_customer.get = answers(venue_search(venues=[venue_summary(is_registered=False)]))

        result = await search_venues(ctx=MagicMock(), query="party")

        assert "takes quote requests only" in result
        assert "takes bookings on the site" not in result

    @pytest.mark.asyncio
    async def test_phone_only_venue_shows_its_booking_number(self, as_customer):
        venue = venue_summary(
            is_registered=False, phone_contact_only=True, phone_contact_number="+302105550001"
        )
        as_customer.get = answers(venue_search(venues=[venue]))

        result = await search_venues(ctx=MagicMock(), query="party")

        assert "by phone only" in result
        assert "+302105550001" in result

    @pytest.mark.asyncio
    async def test_price_that_is_zero_is_left_out(self, as_customer):
        """A venue without a price on record shows no price, not a price of zero."""
        venue = venue_summary(base_fee="0", child_menu_price="0", price_label="")
        as_customer.get = answers(venue_search(venues=[venue]))

        result = await search_venues(ctx=MagicMock(), query="party")

        assert "€0" not in result

    @pytest.mark.asyncio
    async def test_matched_area_and_nearby_venues_are_told_apart(self, as_customer):
        nearby = venue_summary(name="Near Farm", slug="near-farm")
        as_customer.get = answers(
            venue_search(
                matched_area={"name": "Kifisia", "slug": "kifisia", "kind": "area"},
                adjacent_venues=[nearby],
            )
        )

        result = await search_venues(ctx=MagicMock(), area="Kifisia")

        assert "Kifisia" in result
        assert result.index("Party Palace") < result.index("Near") < result.index("Near Farm")

    @pytest.mark.asyncio
    async def test_no_venue_says_so_and_still_lists_nearby_ones(self, as_customer):
        nearby = venue_summary(name="Near Farm", slug="near-farm")
        as_customer.get = answers(
            venue_search(
                venues=[],
                count=0,
                matched_area={"name": "Kifisia", "slug": "kifisia", "kind": "area"},
                adjacent_venues=[nearby],
            )
        )

        result = await search_venues(ctx=MagicMock(), area="Kifisia")

        assert "No venues found" in result
        assert "Near Farm" in result

    @pytest.mark.asyncio
    async def test_result_says_what_it_leaves_out(self, as_customer):
        """The model must not look for an address or a phone that is not there."""
        as_customer.get = answers(venue_search())

        result = await search_venues(ctx=MagicMock(), query="party")

        assert "address" in result.lower()
        assert "not shown" in result.lower()

    @pytest.mark.asyncio
    async def test_refusal_of_the_api_reaches_the_model(self, as_customer):
        """The API says which values a parameter takes. That is the answer."""
        as_customer.get = AsyncMock(
            side_effect=InvalidRequestError("Invalid guests. Use a whole number from 1 to 500.")
        )

        result = await search_venues(ctx=MagicMock(), query="party", guests=900)

        assert "Use a whole number from 1 to 500" in result


class TestListVenueFilters:
    """list_venue_filters lists the names the search filters by."""

    @pytest.mark.asyncio
    async def test_reads_the_filters_endpoint(self, as_customer):
        as_customer.get = answers(venue_filters())

        await list_venue_filters(ctx=MagicMock())

        as_customer.get.assert_called_once_with("/venues/filters/")

    @pytest.mark.asyncio
    async def test_lists_every_kind_of_name(self, as_customer):
        as_customer.get = answers(venue_filters())

        result = await list_venue_filters(ctx=MagicMock())

        for name in ("Bar", "Playground", "Garden", "Hall", "Parking", "Pool", "Kifisia", "Athens"):
            assert name in result
        for heading in ("Venue types", "Space types", "Amenities", "Areas", "Municipalities"):
            assert heading in result

    @pytest.mark.asyncio
    async def test_empty_list_says_none(self, as_customer):
        filters = venue_filters()
        filters["amenities"] = []
        as_customer.get = answers(filters)

        result = await list_venue_filters(ctx=MagicMock())

        assert "Amenities: none" in result

    @pytest.mark.asyncio
    async def test_failure_of_the_api_is_reported(self, as_customer):
        as_customer.get = AsyncMock(side_effect=APIError("API request failed: 500"))

        result = await list_venue_filters(ctx=MagicMock())

        assert "error" in result.lower()
        assert "Venue types" not in result


class TestGetVenueDetails:
    """customer_get_venue_details describes one venue."""

    @pytest.mark.asyncio
    async def test_reads_the_venue_by_slug(self, as_customer):
        as_customer.get = answers(venue_detail())

        await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        as_customer.get.assert_called_once_with("/venues/party-palace/")

    @pytest.mark.asyncio
    async def test_describes_the_venue(self, as_customer):
        as_customer.get = answers(venue_detail())

        result = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        assert "Party Palace" in result
        assert "A big hall with a garden." in result
        assert "3 to 10" in result
        assert "Main Hall" in result and "20 children" in result and "30 adults" in result
        assert "€100.00" in result
        assert "Garden" in result and "€80.00" in result
        assert "Clown" in result and "€50.00" in result
        assert "Cleaning" in result and "required" in result
        assert "12" in result

    @pytest.mark.asyncio
    async def test_menus_are_listed_once(self, as_customer):
        """The API repeats the venue's menus under each space."""
        as_customer.get = answers(venue_detail())

        result = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        assert result.count("Kids menu") == 1
        assert result.count("Buffet") == 1
        assert "€12.00" in result and "€18.00" in result

    @pytest.mark.asyncio
    async def test_venue_that_books_online_points_to_its_page(self, as_customer):
        as_customer.get = answers(venue_detail())

        result = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        assert "can be booked on the site" in result
        assert "https://www.kanoparty.gr/venues/party-palace/" in result

    @pytest.mark.asyncio
    async def test_venue_that_does_not_book_online_takes_quote_requests(self, as_customer):
        as_customer.get = answers(venue_detail(books_online=False))

        result = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        assert "quote requests" in result
        assert "can be booked on the site" not in result

    @pytest.mark.asyncio
    async def test_phone_only_venue_says_how_to_reach_it(self, as_customer):
        as_customer.get = answers(
            venue_detail(
                books_online=False,
                phone_contact_only=True,
                phone_contact_number="+302105550001",
                phone_contact_hours="Mon to Fri, 10:00 to 18:00",
                phone_contact_instructions="Ask for Maria.",
            )
        )

        result = await get_venue_details(ctx=MagicMock(), venue_slug="phone-house")

        assert "by phone only" in result
        assert "+302105550001" in result
        assert "Mon to Fri, 10:00 to 18:00" in result
        assert "Ask for Maria." in result

    @pytest.mark.asyncio
    async def test_venue_without_ages_or_extras_still_renders(self, as_customer):
        as_customer.get = answers(
            venue_detail(minimum_age=None, maximum_age=None, services=[], spaces=[], photo_count=0)
        )

        result = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        assert "Party Palace" in result
        assert "None" not in result

    @pytest.mark.asyncio
    async def test_age_of_zero_means_no_limit_was_set(self, as_customer):
        """The API sends 0 for a venue that set no age limit. That is not an age range."""
        as_customer.get = answers(venue_detail(minimum_age=0, maximum_age=0))
        unset = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")
        as_customer.get = answers(venue_detail(minimum_age=0, maximum_age=12))
        up_to_twelve = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        assert "Ages" not in unset
        assert "Ages: up to 12" in up_to_twelve

    @pytest.mark.asyncio
    async def test_age_range_with_one_end(self, as_customer):
        as_customer.get = answers(venue_detail(minimum_age=4, maximum_age=None))
        from_four = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")
        as_customer.get = answers(venue_detail(minimum_age=None, maximum_age=12))
        up_to_twelve = await get_venue_details(ctx=MagicMock(), venue_slug="party-palace")

        assert "Ages: from 4" in from_four
        assert "Ages: up to 12" in up_to_twelve

    @pytest.mark.asyncio
    async def test_unknown_venue_is_not_found(self, as_customer):
        as_customer.get = AsyncMock(
            side_effect=NotFoundError("Resource not found: https://api/venues/nope/")
        )

        result = await get_venue_details(ctx=MagicMock(), venue_slug="nope")

        assert "Venue 'nope' not found" in result
        assert "Mobile API endpoints" not in result
