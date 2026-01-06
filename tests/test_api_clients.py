"""Tests for role-specific API clients."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import APIResponse, BaseAPIClient
from mcp_server.api.clients import (
    AdminAPIClient,
    CustomerAPIClient,
    ManagerAPIClient,
    PartnerAPIClient,
)


class TestManagerAPIClient:
    """Tests for ManagerAPIClient."""

    @pytest.fixture
    def mock_client(self):
        """Create mock client with mocked methods."""
        client = ManagerAPIClient(
            base_url="https://api.example.com",
            access_token="test-token",
        )
        client.get = AsyncMock()
        client.post = AsyncMock()
        client.patch = AsyncMock()
        client.delete = AsyncMock()
        client.close = AsyncMock()
        return client

    def test_inherits_from_base_client(self):
        """Test ManagerAPIClient inherits from BaseAPIClient."""
        assert issubclass(ManagerAPIClient, BaseAPIClient)

    @pytest.mark.asyncio
    async def test_get_venues(self, mock_client):
        """Test get_venues method."""
        mock_client.get.return_value = APIResponse(
            data={"results": [{"id": "venue-1", "name": "Test Venue"}], "count": 1}
        )

        result = await mock_client.get_venues(page=1, status="active")

        mock_client.get.assert_called_once_with(
            "/manager/venues/", params={"page": 1, "status": "active"}
        )
        assert result["count"] == 1
        assert result["results"][0]["id"] == "venue-1"

    @pytest.mark.asyncio
    async def test_get_venue(self, mock_client):
        """Test get_venue method."""
        mock_client.get.return_value = APIResponse(
            data={"id": "venue-1", "name": "Test Venue", "slug": "test-venue"}
        )

        result = await mock_client.get_venue("test-venue")

        mock_client.get.assert_called_once_with("/manager/venues/test-venue/")
        assert result["id"] == "venue-1"

    @pytest.mark.asyncio
    async def test_get_bookings(self, mock_client):
        """Test get_bookings method."""
        mock_client.get.return_value = APIResponse(
            data={"results": [{"id": "booking-1", "status": "confirmed"}], "count": 1}
        )

        result = await mock_client.get_bookings(status="confirmed")

        mock_client.get.assert_called_once_with(
            "/manager/bookings/", params={"status": "confirmed"}
        )
        assert result["count"] == 1

    @pytest.mark.asyncio
    async def test_get_booking(self, mock_client):
        """Test get_booking method."""
        mock_client.get.return_value = APIResponse(data={"id": "booking-1", "status": "confirmed"})

        result = await mock_client.get_booking("booking-1")

        mock_client.get.assert_called_once_with("/manager/bookings/booking-1/")
        assert result["id"] == "booking-1"

    @pytest.mark.asyncio
    async def test_update_booking_status(self, mock_client):
        """Test update_booking_status method."""
        mock_client.patch.return_value = APIResponse(data={"id": "booking-1", "status": "approved"})

        result = await mock_client.update_booking_status("booking-1", "approve")

        mock_client.patch.assert_called_once_with(
            "/manager/bookings/booking-1/", data={"action": "approve"}
        )
        assert result["status"] == "approved"

    @pytest.mark.asyncio
    async def test_get_calendar_events(self, mock_client):
        """Test get_calendar_events method."""
        mock_client.get.return_value = APIResponse(
            data={"events": [{"id": "event-1", "date": "2024-01-15"}], "count": 1}
        )

        result = await mock_client.get_calendar_events(start_date="2024-01-01")

        mock_client.get.assert_called_once_with(
            "/manager/calendar/events/", params={"start_date": "2024-01-01"}
        )
        assert result["count"] == 1

    @pytest.mark.asyncio
    async def test_get_statistics(self, mock_client):
        """Test get_statistics method."""
        mock_client.get.return_value = APIResponse(data={"total_bookings": 100, "revenue": 5000})

        result = await mock_client.get_statistics(venue_slug="test-venue")

        mock_client.get.assert_called_once_with(
            "/manager/statistics/", params={"venue_slug": "test-venue"}
        )
        assert result["total_bookings"] == 100

    @pytest.mark.asyncio
    async def test_get_revenue(self, mock_client):
        """Test get_revenue method."""
        mock_client.get.return_value = APIResponse(data={"total": 10000, "period": "monthly"})

        result = await mock_client.get_revenue(period="monthly")

        mock_client.get.assert_called_once_with("/manager/revenue/", params={"period": "monthly"})
        assert result["total"] == 10000


class TestPartnerAPIClient:
    """Tests for PartnerAPIClient."""

    @pytest.fixture
    def mock_client(self):
        """Create mock client with mocked methods."""
        client = PartnerAPIClient(
            base_url="https://api.example.com",
            access_token="test-token",
        )
        client.get = AsyncMock()
        client.post = AsyncMock()
        client.patch = AsyncMock()
        client.delete = AsyncMock()
        client.close = AsyncMock()
        return client

    def test_inherits_from_base_client(self):
        """Test PartnerAPIClient inherits from BaseAPIClient."""
        assert issubclass(PartnerAPIClient, BaseAPIClient)

    @pytest.mark.asyncio
    async def test_get_quote_requests(self, mock_client):
        """Test get_quote_requests method."""
        mock_client.get.return_value = APIResponse(
            data={"results": [{"id": "qr-1", "status": "pending"}], "count": 1}
        )

        result = await mock_client.get_quote_requests(status="pending")

        mock_client.get.assert_called_once_with(
            "/partner/quote-requests/", params={"status": "pending"}
        )
        assert result["count"] == 1

    @pytest.mark.asyncio
    async def test_get_quote_request(self, mock_client):
        """Test get_quote_request method."""
        mock_client.get.return_value = APIResponse(data={"id": "qr-1", "status": "pending"})

        result = await mock_client.get_quote_request("qr-1")

        mock_client.get.assert_called_once_with("/partner/quote-requests/qr-1/")
        assert result["id"] == "qr-1"

    @pytest.mark.asyncio
    async def test_accept_quote_request(self, mock_client):
        """Test accept_quote_request method."""
        mock_client.post.return_value = APIResponse(data={"id": "qr-1", "status": "accepted"})

        quotes = [{"price": 100, "description": "Test quote"}]
        result = await mock_client.accept_quote_request("qr-1", quotes)

        mock_client.post.assert_called_once_with(
            "/partner/quote-requests/qr-1/accept/",
            data={"quotes": quotes},
        )
        assert result["status"] == "accepted"

    @pytest.mark.asyncio
    async def test_reject_quote_request(self, mock_client):
        """Test reject_quote_request method."""
        mock_client.post.return_value = APIResponse(data={"id": "qr-1", "status": "rejected"})

        result = await mock_client.reject_quote_request("qr-1", "Not available")

        mock_client.post.assert_called_once_with(
            "/partner/quote-requests/qr-1/reject/",
            data={"reason": "Not available"},
        )
        assert result["status"] == "rejected"

    @pytest.mark.asyncio
    async def test_get_services(self, mock_client):
        """Test get_services method."""
        mock_client.get.return_value = APIResponse(
            data={"results": [{"id": "service-1", "name": "Test Service"}], "count": 1}
        )

        result = await mock_client.get_services()

        mock_client.get.assert_called_once_with("/partner/services/")
        assert result["count"] == 1

    @pytest.mark.asyncio
    async def test_get_service(self, mock_client):
        """Test get_service method."""
        mock_client.get.return_value = APIResponse(data={"id": "service-1", "name": "Test Service"})

        result = await mock_client.get_service("service-1")

        mock_client.get.assert_called_once_with("/partner/services/service-1/")
        assert result["id"] == "service-1"

    @pytest.mark.asyncio
    async def test_create_service(self, mock_client):
        """Test create_service method."""
        mock_client.post.return_value = APIResponse(
            data={"id": "service-new", "name": "New Service"}
        )

        service_data = {"name": "New Service", "price": 50}
        result = await mock_client.create_service(service_data)

        mock_client.post.assert_called_once_with("/partner/services/", data=service_data)
        assert result["name"] == "New Service"

    @pytest.mark.asyncio
    async def test_update_service(self, mock_client):
        """Test update_service method."""
        mock_client.patch.return_value = APIResponse(
            data={"id": "service-1", "name": "Updated Service"}
        )

        service_data = {"name": "Updated Service"}
        result = await mock_client.update_service("service-1", service_data)

        mock_client.patch.assert_called_once_with("/partner/services/service-1/", data=service_data)
        assert result["name"] == "Updated Service"

    @pytest.mark.asyncio
    async def test_delete_service(self, mock_client):
        """Test delete_service method."""
        mock_client.delete.return_value = APIResponse(data={})

        await mock_client.delete_service("service-1")

        mock_client.delete.assert_called_once_with("/partner/services/service-1/")


class TestAdminAPIClient:
    """Tests for AdminAPIClient."""

    def test_inherits_from_base_client(self):
        """Test AdminAPIClient inherits from BaseAPIClient."""
        assert issubclass(AdminAPIClient, BaseAPIClient)

    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test AdminAPIClient can be initialized."""
        client = AdminAPIClient(
            base_url="https://api.example.com",
            access_token="admin-token",
        )
        assert client.access_token == "admin-token"
        await client.close()


class TestCustomerAPIClient:
    """Tests for CustomerAPIClient."""

    @pytest.fixture
    def mock_client(self):
        """Create mock client with mocked methods."""
        client = CustomerAPIClient(
            base_url="https://api.example.com",
            access_token="test-token",
        )
        client.get = AsyncMock()
        client.post = AsyncMock()
        client.patch = AsyncMock()
        client.delete = AsyncMock()
        client.close = AsyncMock()
        return client

    def test_inherits_from_base_client(self):
        """Test CustomerAPIClient inherits from BaseAPIClient."""
        assert issubclass(CustomerAPIClient, BaseAPIClient)

    @pytest.mark.asyncio
    async def test_get_bookings(self, mock_client):
        """Test get_bookings method."""
        mock_client.get.return_value = APIResponse(
            data={"results": [{"id": "booking-1", "status": "confirmed"}], "count": 1}
        )

        result = await mock_client.get_bookings(status="confirmed")

        mock_client.get.assert_called_once_with("/bookings/", params={"status": "confirmed"})
        assert result["count"] == 1

    @pytest.mark.asyncio
    async def test_get_booking(self, mock_client):
        """Test get_booking method."""
        mock_client.get.return_value = APIResponse(data={"id": "booking-1", "status": "confirmed"})

        result = await mock_client.get_booking("booking-1")

        mock_client.get.assert_called_once_with("/bookings/booking-1/")
        assert result["id"] == "booking-1"
