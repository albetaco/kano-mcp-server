"""Role-specific API client classes."""

from typing import Optional

from mcp_server.api.client import BaseAPIClient


class ManagerAPIClient(BaseAPIClient):
    """API client for Manager endpoints."""

    async def get_venues(self, **params) -> dict:
        """List venues managed by the user."""
        response = await self.get("/manager/venues/", params=params)
        return response.data

    async def get_venue(self, venue_slug: str) -> dict:
        """Get venue details."""
        response = await self.get(f"/manager/venues/{venue_slug}/")
        return response.data

    async def get_bookings(self, **params) -> dict:
        """List bookings."""
        response = await self.get("/manager/bookings/", params=params)
        return response.data

    async def get_booking(self, booking_id: str) -> dict:
        """Get booking details."""
        response = await self.get(f"/manager/bookings/{booking_id}/")
        return response.data

    async def update_booking_status(
        self, booking_id: str, action: str
    ) -> dict:
        """Update booking status (approve, reject, cancel, confirm)."""
        response = await self.patch(
            f"/manager/bookings/{booking_id}/", data={"action": action}
        )
        return response.data

    async def get_calendar_events(self, **params) -> dict:
        """Get calendar events."""
        response = await self.get("/manager/calendar/events/", params=params)
        return response.data

    async def get_statistics(self, **params) -> dict:
        """Get venue statistics."""
        response = await self.get("/manager/statistics/", params=params)
        return response.data

    async def get_revenue(self, **params) -> dict:
        """Get revenue reports."""
        response = await self.get("/manager/revenue/", params=params)
        return response.data


class PartnerAPIClient(BaseAPIClient):
    """API client for Partner endpoints."""

    async def get_quote_requests(self, **params) -> dict:
        """List quote requests."""
        response = await self.get("/partner/quote-requests/", params=params)
        return response.data

    async def get_quote_request(self, quote_request_id: str) -> dict:
        """Get quote request details."""
        response = await self.get(
            f"/partner/quote-requests/{quote_request_id}/"
        )
        return response.data

    async def accept_quote_request(
        self, quote_request_id: str, quotes: list
    ) -> dict:
        """Accept quote request and submit quotes."""
        response = await self.post(
            f"/partner/quote-requests/{quote_request_id}/accept/",
            data={"quotes": quotes},
        )
        return response.data

    async def reject_quote_request(
        self, quote_request_id: str, reason: str
    ) -> dict:
        """Reject quote request."""
        response = await self.post(
            f"/partner/quote-requests/{quote_request_id}/reject/",
            data={"reason": reason},
        )
        return response.data

    async def get_services(self) -> dict:
        """List partner services."""
        response = await self.get("/partner/services/")
        return response.data

    async def get_service(self, service_id: str) -> dict:
        """Get service details."""
        response = await self.get(f"/partner/services/{service_id}/")
        return response.data

    async def create_service(self, service_data: dict) -> dict:
        """Create new service."""
        response = await self.post("/partner/services/", data=service_data)
        return response.data

    async def update_service(self, service_id: str, service_data: dict) -> dict:
        """Update service."""
        response = await self.patch(
            f"/partner/services/{service_id}/", data=service_data
        )
        return response.data

    async def delete_service(self, service_id: str) -> None:
        """Delete service."""
        await self.delete(f"/partner/services/{service_id}/")


class AdminAPIClient(BaseAPIClient):
    """API client for Admin endpoints.

    Note: Admin endpoints may not be available in Mobile API.
    This client is prepared for future admin endpoint additions.
    """

    pass


class CustomerAPIClient(BaseAPIClient):
    """API client for Customer endpoints.

    Note: Customer endpoints may need to be added to Mobile API
    or use web API endpoints.
    """

    async def get_bookings(self, **params) -> dict:
        """List user's bookings."""
        # This endpoint may need to be added to Mobile API
        response = await self.get("/bookings/", params=params)
        return response.data

    async def get_booking(self, booking_id: str) -> dict:
        """Get booking details."""
        response = await self.get(f"/bookings/{booking_id}/")
        return response.data

