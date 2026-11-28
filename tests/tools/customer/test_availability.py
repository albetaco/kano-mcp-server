"""Tests for the customer availability tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.api.client import APIError, InvalidRequestError, NotFoundError
from mcp_server.tools.customer.availability import (
    check_multiple_venues_availability,
    check_venue_availability,
)
from tests.tools.customer.samples import answers, availability


def no_fit():
    """An answer where the venue is open and no time slot fits the party."""
    data = availability()
    data["spaces"] = [
        {
            "name": "Main Hall",
            "available": True,
            "reason": None,
            "time_slots": [{"start_time": "17:00", "end_time": "20:00", "fits": False}],
        }
    ]
    return data


class TestCheckVenueAvailability:
    """check_venue_availability reads one venue's spaces and time slots on a date."""

    @pytest.mark.asyncio
    async def test_date_and_party_size_go_to_the_api(self, as_customer):
        as_customer.get = answers(availability())

        await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05", kids=10, adults=15
        )

        as_customer.get.assert_called_once_with(
            "/venues/party-palace/availability/",
            params={"date": "2030-01-05", "kids": 10, "adults": 15},
        )

    @pytest.mark.asyncio
    async def test_party_size_is_left_out_when_not_given(self, as_customer):
        as_customer.get = answers(availability(kids=0, adults=0))

        await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05"
        )

        as_customer.get.assert_called_once_with(
            "/venues/party-palace/availability/", params={"date": "2030-01-05"}
        )

    @pytest.mark.asyncio
    async def test_zero_children_is_sent(self, as_customer):
        """Zero is a party size, not a missing value."""
        as_customer.get = answers(availability(kids=0))

        await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05", kids=0, adults=15
        )

        assert as_customer.get.call_args.kwargs["params"]["kids"] == 0

    @pytest.mark.asyncio
    async def test_date_that_cannot_be_read_is_not_sent(self, as_customer):
        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="the day after the fair"
        )

        as_customer.get.assert_not_called()
        assert "Could not read the date" in result

    @pytest.mark.asyncio
    async def test_each_space_says_whether_it_is_open_and_which_slots_fit(self, as_customer):
        as_customer.get = answers(availability())

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05", kids=10, adults=15
        )

        assert "Party Palace" in result
        assert "2030-01-05" in result
        assert "10 children" in result and "15 adults" in result
        assert "17:00-20:00 fits" in result
        assert "10:00-13:00 does not fit" in result
        assert "Garden: not available: closed on this date" in result
        assert "Roof: not available: no time slots on this weekday" in result
        assert "fits 1 time slot" in result

    @pytest.mark.asyncio
    async def test_open_venue_where_nothing_fits_says_so(self, as_customer):
        as_customer.get = answers(no_fit())

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05", kids=90
        )

        assert "No time slot fits" in result

    @pytest.mark.asyncio
    async def test_venue_that_books_online_points_to_its_page(self, as_customer):
        as_customer.get = answers(availability())

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05"
        )

        assert "https://www.kanoparty.gr/venues/party-palace/" in result
        assert "on the site" in result

    @pytest.mark.asyncio
    async def test_phone_only_venue_shows_its_number(self, as_customer):
        as_customer.get = answers(
            availability(books_online=False, phone_contact_number="+302105550001")
        )

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="phone-house", date="2030-01-05"
        )

        assert "+302105550001" in result
        assert "by phone" in result

    @pytest.mark.asyncio
    async def test_venue_that_does_not_book_online_says_so(self, as_customer):
        as_customer.get = answers(availability(books_online=False))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05"
        )

        assert "quote request" in result

    @pytest.mark.asyncio
    async def test_refusal_of_the_api_reaches_the_model(self, as_customer):
        as_customer.get = AsyncMock(side_effect=InvalidRequestError("date is in the past."))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2020-01-05"
        )

        assert "date is in the past." in result

    @pytest.mark.asyncio
    async def test_answer_without_a_party_size_says_what_fits_means(self, as_customer):
        """Without a size the API only checks that the slot still takes a party."""
        as_customer.get = answers(availability(kids=0, adults=0))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05"
        )

        assert "No party size was given" in result
        assert "0 children" not in result

    @pytest.mark.asyncio
    async def test_venue_without_spaces_says_so(self, as_customer):
        as_customer.get = answers(availability(spaces=[]))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="party-palace", date="2030-01-05", kids=5
        )

        assert "no spaces" in result
        assert "No time slot fits" in result

    @pytest.mark.asyncio
    async def test_unknown_venue_is_not_found(self, as_customer):
        as_customer.get = AsyncMock(side_effect=NotFoundError("Resource not found: x"))

        result = await check_venue_availability(
            ctx=MagicMock(), venue_slug="nope", date="2030-01-05"
        )

        assert "Venue 'nope' not found" in result


class TestCheckMultipleVenuesAvailability:
    """check_multiple_venues_availability compares venues on one date."""

    @pytest.mark.asyncio
    async def test_each_venue_is_asked_with_the_same_date_and_party(self, as_customer):
        as_customer.get = answers(availability())

        await check_multiple_venues_availability(
            ctx=MagicMock(),
            venue_slugs=["party-palace", "phone-house"],
            date="2030-01-05",
            kids=10,
            adults=15,
        )

        params = {"date": "2030-01-05", "kids": 10, "adults": 15}
        assert as_customer.get.call_count == 2
        as_customer.get.assert_any_call("/venues/party-palace/availability/", params=params)
        as_customer.get.assert_any_call("/venues/phone-house/availability/", params=params)

    @pytest.mark.asyncio
    async def test_venue_counts_only_when_a_time_slot_fits(self, as_customer):
        """An answer from the API is not the same as a free slot."""

        async def answer(endpoint, params=None):
            data = availability() if "party-palace" in endpoint else no_fit()
            if "full-house" in endpoint:
                data["venue"] = {"name": "Full House", "slug": "full-house"}
            return MagicMock(data=data)

        as_customer.get = AsyncMock(side_effect=answer)

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=["party-palace", "full-house"], date="2030-01-05"
        )

        assert "Party Palace (party-palace): fits" in result
        assert "Main Hall 17:00-20:00" in result
        assert "Full House (full-house): does not fit" in result
        assert "1 of 2 venues" in result

    @pytest.mark.asyncio
    async def test_phone_only_venue_says_how_to_book_it(self, as_customer):
        """A venue that takes bookings by phone has no time slots to fit. Say that, with the number."""

        async def answer(endpoint, params=None):
            if "party-palace" in endpoint:
                return MagicMock(data=availability())
            return MagicMock(
                data=availability(
                    venue={"name": "Phone House", "slug": "phone-house"},
                    books_online=False,
                    phone_contact_number="+302105550001",
                    spaces=[],
                )
            )

        as_customer.get = AsyncMock(side_effect=answer)

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=["party-palace", "phone-house"], date="2030-01-05"
        )

        assert "Phone House (phone-house): takes bookings by phone only: +302105550001" in result
        assert "Phone House (phone-house): does not fit" not in result
        assert "1 of 2 venues" in result

    @pytest.mark.asyncio
    async def test_quote_only_venue_says_so(self, as_customer):
        """A venue that is not booked on the site has no time slots to fit either."""
        as_customer.get = answers(
            availability(
                venue={"name": "Far Farm", "slug": "far-farm"}, books_online=False, spaces=[]
            )
        )

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=["far-farm"], date="2030-01-05"
        )

        assert "Far Farm (far-farm): takes quote requests on the site, not bookings" in result

    @pytest.mark.asyncio
    async def test_parameter_the_api_refuses_is_not_logged_as_a_server_error(
        self, as_customer, caplog
    ):
        """A date in the past is the caller's mistake. It must not raise an error alarm."""
        as_customer.get = AsyncMock(side_effect=InvalidRequestError("date is in the past."))

        with caplog.at_level("INFO"):
            result = await check_venue_availability(
                ctx=MagicMock(), venue_slug="party-palace", date="2020-01-01"
            )

        assert "date is in the past." in result
        assert [record for record in caplog.records if record.levelname == "ERROR"] == []

    @pytest.mark.asyncio
    async def test_venue_that_is_not_found_does_not_hide_the_others(self, as_customer):
        async def answer(endpoint, params=None):
            if "nope" in endpoint:
                raise NotFoundError("Resource not found: x")
            return MagicMock(data=availability())

        as_customer.get = AsyncMock(side_effect=answer)

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=["nope", "party-palace"], date="2030-01-05"
        )

        assert "nope: not found" in result
        assert "Party Palace (party-palace): fits" in result

    @pytest.mark.asyncio
    async def test_venue_that_could_not_be_checked_says_why(self, as_customer):
        async def answer(endpoint, params=None):
            if "broken" in endpoint:
                raise APIError("API request failed: 500")
            return MagicMock(data=availability())

        as_customer.get = AsyncMock(side_effect=answer)

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=["broken", "party-palace"], date="2030-01-05"
        )

        assert "broken: could not be checked" in result
        assert "broken: fits" not in result

    @pytest.mark.asyncio
    async def test_refusal_of_the_api_is_said_once(self, as_customer):
        """A date in the past is wrong for every venue. One line says so."""
        as_customer.get = AsyncMock(side_effect=InvalidRequestError("date is in the past."))

        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=["a", "b"], date="2020-01-05"
        )

        assert result.count("date is in the past.") == 1

    @pytest.mark.asyncio
    async def test_no_venues_is_not_sent(self, as_customer):
        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=[], date="2030-01-05"
        )

        as_customer.get.assert_not_called()
        assert "at least one venue" in result

    @pytest.mark.asyncio
    async def test_more_than_ten_venues_is_not_sent(self, as_customer):
        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=[f"venue-{n}" for n in range(11)], date="2030-01-05"
        )

        as_customer.get.assert_not_called()
        assert "10" in result

    @pytest.mark.asyncio
    async def test_date_that_cannot_be_read_is_not_sent(self, as_customer):
        result = await check_multiple_venues_availability(
            ctx=MagicMock(), venue_slugs=["party-palace"], date="the day after the fair"
        )

        as_customer.get.assert_not_called()
        assert "Could not read the date" in result
