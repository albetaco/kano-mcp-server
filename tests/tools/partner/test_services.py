"""Tests for partner service management tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.partner.services import (
    create_service,
    delete_service,
    format_service_detailed,
    format_service_list,
    get_service_details,
    list_services,
    update_service,
)


@pytest.fixture
def sample_services():
    """Sample service data for testing."""
    return [
        {
            "id": "svc-1",
            "name": "DJ Services",
            "price": 200.00,
            "category": "Music",
            "duration_minutes": 180,
            "is_active": True,
            "description": "Professional DJ for parties",
        },
        {
            "id": "svc-2",
            "name": "Face Painting",
            "price": 75.00,
            "category": "Entertainment",
            "duration_minutes": 60,
            "is_active": False,
            "description": "Fun face painting for kids",
        },
    ]


class TestListServices:
    """Tests for list_services tool."""

    @pytest.mark.asyncio
    async def test_returns_service_list(self, bypass_auth, sample_services):
        """Test list_services returns formatted service list."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_services}))

        result = await list_services(ctx=MagicMock())

        assert "DJ Services" in result
        assert "Face Painting" in result
        bypass_auth.get.assert_called_once_with("/partner/services/", params={})

    @pytest.mark.asyncio
    async def test_returns_message_when_no_services(self, bypass_auth):
        """Test list_services returns message when no services found."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await list_services(ctx=MagicMock())

        assert "don't have any services" in result

    @pytest.mark.asyncio
    async def test_with_active_only_filter(self, bypass_auth, sample_services):
        """Test list_services with active_only filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_services}))

        result = await list_services(ctx=MagicMock(), active_only=True)

        bypass_auth.get.assert_called_once_with("/partner/services/", params={"active": "true"})

    @pytest.mark.asyncio
    async def test_with_category_filter(self, bypass_auth, sample_services):
        """Test list_services with category filter."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_services}))

        result = await list_services(ctx=MagicMock(), category="Music")

        bypass_auth.get.assert_called_once_with("/partner/services/", params={"category": "Music"})

    @pytest.mark.asyncio
    async def test_with_pagination(self, bypass_auth, sample_services):
        """Test list_services with pagination."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_services}))

        result = await list_services(ctx=MagicMock(), page=2, page_size=10)

        bypass_auth.get.assert_called_once_with(
            "/partner/services/", params={"page": 2, "page_size": 10}
        )

    @pytest.mark.asyncio
    async def test_handles_alternative_data_key(self, bypass_auth, sample_services):
        """Test list_services handles 'services' key instead of 'results'."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"services": sample_services}))

        result = await list_services(ctx=MagicMock())

        assert "DJ Services" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test list_services handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await list_services(ctx=MagicMock())

        assert "error" in result.lower()


class TestGetServiceDetails:
    """Tests for get_service_details tool."""

    @pytest.mark.asyncio
    async def test_returns_service_details(self, bypass_auth):
        """Test get_service_details returns formatted details."""
        service_data = {
            "id": "svc-123",
            "name": "DJ Services",
            "price": 200.00,
            "category": "Music",
            "duration_minutes": 180,
            "is_active": True,
            "description": "Professional DJ for all occasions",
            "booking_count": 25,
            "revenue": 5000,
            "rating": 4.8,
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=service_data))

        result = await get_service_details(ctx=MagicMock(), service_id="svc-123")

        assert "DJ Services" in result
        assert "200" in result
        assert "Music" in result
        bypass_auth.get.assert_called_once_with("/partner/services/svc-123/")

    @pytest.mark.asyncio
    async def test_service_not_found(self, bypass_auth):
        """Test get_service_details handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.get = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await get_service_details(ctx=MagicMock(), service_id="svc-999")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_service_details handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("API error", 500))

        result = await get_service_details(ctx=MagicMock(), service_id="svc-123")

        assert "error" in result.lower()


class TestCreateService:
    """Tests for create_service tool."""

    @pytest.mark.asyncio
    async def test_creates_service_successfully(self, bypass_auth):
        """Test create_service creates service successfully."""
        created_service = {
            "id": "svc-new",
            "name": "Magic Show",
            "description": "Amazing magic tricks",
            "price": 150.00,
            "is_active": True,
        }
        bypass_auth.post = AsyncMock(return_value=MagicMock(data=created_service))

        result = await create_service(
            ctx=MagicMock(),
            name="Magic Show",
            description="Amazing magic tricks",
            price=150.00,
        )

        assert "created successfully" in result.lower() or "✅" in result
        assert "Magic Show" in result
        bypass_auth.post.assert_called_once()
        call_data = bypass_auth.post.call_args[1]["data"]
        assert call_data["name"] == "Magic Show"
        assert call_data["description"] == "Amazing magic tricks"
        assert call_data["price"] == 150.00

    @pytest.mark.asyncio
    async def test_creates_with_all_fields(self, bypass_auth):
        """Test create_service with all optional fields."""
        created_service = {"id": "svc-new", "name": "Magic Show"}
        bypass_auth.post = AsyncMock(return_value=MagicMock(data=created_service))

        result = await create_service(
            ctx=MagicMock(),
            name="Magic Show",
            description="Amazing magic",
            price=150.00,
            category="Entertainment",
            duration_minutes=60,
            is_active=False,
        )

        call_data = bypass_auth.post.call_args[1]["data"]
        assert call_data["category"] == "Entertainment"
        assert call_data["duration_minutes"] == 60
        assert call_data["is_active"] is False

    @pytest.mark.asyncio
    async def test_rejects_empty_name(self, bypass_auth):
        """Test create_service rejects empty name."""
        result = await create_service(
            ctx=MagicMock(),
            name="",
            description="Some description",
            price=100.00,
        )

        assert "name is required" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_whitespace_name(self, bypass_auth):
        """Test create_service rejects whitespace-only name."""
        result = await create_service(
            ctx=MagicMock(),
            name="   ",
            description="Some description",
            price=100.00,
        )

        assert "name is required" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_empty_description(self, bypass_auth):
        """Test create_service rejects empty description."""
        result = await create_service(
            ctx=MagicMock(),
            name="Test Service",
            description="",
            price=100.00,
        )

        assert "description is required" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_negative_price(self, bypass_auth):
        """Test create_service rejects negative price."""
        result = await create_service(
            ctx=MagicMock(),
            name="Test Service",
            description="Test description",
            price=-50.00,
        )

        assert "cannot be negative" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_allows_zero_price(self, bypass_auth):
        """Test create_service allows zero price (free services)."""
        created_service = {"id": "svc-new", "name": "Free Consultation"}
        bypass_auth.post = AsyncMock(return_value=MagicMock(data=created_service))

        result = await create_service(
            ctx=MagicMock(),
            name="Free Consultation",
            description="Free initial consultation",
            price=0.00,
        )

        assert "created successfully" in result.lower() or "✅" in result

    @pytest.mark.asyncio
    async def test_rejects_invalid_duration(self, bypass_auth):
        """Test create_service rejects zero or negative duration."""
        result = await create_service(
            ctx=MagicMock(),
            name="Test Service",
            description="Test description",
            price=100.00,
            duration_minutes=0,
        )

        assert "positive number" in result.lower()
        bypass_auth.post.assert_not_called()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test create_service handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.post = AsyncMock(side_effect=APIError("API error", 500))

        result = await create_service(
            ctx=MagicMock(),
            name="Test Service",
            description="Test description",
            price=100.00,
        )

        assert "error" in result.lower()


class TestUpdateService:
    """Tests for update_service tool."""

    @pytest.mark.asyncio
    async def test_updates_service_successfully(self, bypass_auth):
        """Test update_service updates service successfully."""
        updated_service = {"id": "svc-123", "name": "Updated Name"}
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_service))

        result = await update_service(ctx=MagicMock(), service_id="svc-123", name="Updated Name")

        assert "updated successfully" in result.lower() or "✅" in result
        bypass_auth.patch.assert_called_once_with(
            "/partner/services/svc-123/", data={"name": "Updated Name"}
        )

    @pytest.mark.asyncio
    async def test_updates_multiple_fields(self, bypass_auth):
        """Test update_service can update multiple fields."""
        updated_service = {"id": "svc-123", "name": "New Name"}
        bypass_auth.patch = AsyncMock(return_value=MagicMock(data=updated_service))

        result = await update_service(
            ctx=MagicMock(),
            service_id="svc-123",
            name="New Name",
            price=200.00,
            is_active=False,
        )

        call_data = bypass_auth.patch.call_args[1]["data"]
        assert call_data["name"] == "New Name"
        assert call_data["price"] == 200.00
        assert call_data["is_active"] is False

    @pytest.mark.asyncio
    async def test_no_updates_provided(self, bypass_auth):
        """Test update_service returns message when no updates provided."""
        result = await update_service(ctx=MagicMock(), service_id="svc-123")

        assert "No updates provided" in result
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_empty_name(self, bypass_auth):
        """Test update_service rejects empty name."""
        result = await update_service(ctx=MagicMock(), service_id="svc-123", name="   ")

        assert "cannot be empty" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_empty_description(self, bypass_auth):
        """Test update_service rejects empty description."""
        result = await update_service(ctx=MagicMock(), service_id="svc-123", description="")

        assert "cannot be empty" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_negative_price(self, bypass_auth):
        """Test update_service rejects negative price."""
        result = await update_service(ctx=MagicMock(), service_id="svc-123", price=-100)

        assert "cannot be negative" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_rejects_invalid_duration(self, bypass_auth):
        """Test update_service rejects zero or negative duration."""
        result = await update_service(ctx=MagicMock(), service_id="svc-123", duration_minutes=-30)

        assert "positive number" in result.lower()
        bypass_auth.patch.assert_not_called()

    @pytest.mark.asyncio
    async def test_service_not_found(self, bypass_auth):
        """Test update_service handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.patch = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await update_service(ctx=MagicMock(), service_id="svc-999", name="New Name")

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test update_service handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.patch = AsyncMock(side_effect=APIError("API error", 500))

        result = await update_service(ctx=MagicMock(), service_id="svc-123", name="New Name")

        assert "error" in result.lower()


class TestDeleteService:
    """Tests for delete_service tool."""

    @pytest.mark.asyncio
    async def test_requires_confirmation(self, bypass_auth):
        """Test delete_service requires confirmation."""
        result = await delete_service(ctx=MagicMock(), service_id="svc-123")

        assert "confirmation" in result.lower() or "confirm=True" in result
        bypass_auth.delete.assert_not_called()

    @pytest.mark.asyncio
    async def test_deletes_with_confirmation(self, bypass_auth):
        """Test delete_service deletes with confirmation."""
        bypass_auth.delete = AsyncMock(return_value=MagicMock())

        result = await delete_service(ctx=MagicMock(), service_id="svc-123", confirm=True)

        assert "deleted" in result.lower()
        assert "svc-123" in result
        bypass_auth.delete.assert_called_once_with("/partner/services/svc-123/")

    @pytest.mark.asyncio
    async def test_service_not_found(self, bypass_auth):
        """Test delete_service handles not found."""
        from mcp_server.api.client import NotFoundError

        bypass_auth.delete = AsyncMock(side_effect=NotFoundError("Not found"))

        result = await delete_service(ctx=MagicMock(), service_id="svc-999", confirm=True)

        assert "not found" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test delete_service handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.delete = AsyncMock(side_effect=APIError("API error", 500))

        result = await delete_service(ctx=MagicMock(), service_id="svc-123", confirm=True)

        assert "error" in result.lower()


class TestFormatServiceList:
    """Tests for format_service_list helper."""

    def test_empty_list(self):
        """Test formatting empty service list."""
        result = format_service_list([])
        assert "No services found" in result

    def test_with_services(self):
        """Test formatting service list."""
        services = [
            {
                "id": "svc-1",
                "name": "DJ Services",
                "price": 200,
                "category": "Music",
                "is_active": True,
            },
            {
                "id": "svc-2",
                "name": "Face Painting",
                "price": 75,
                "category": "Entertainment",
                "is_active": False,
            },
        ]
        result = format_service_list(services)

        assert "DJ Services" in result
        assert "Face Painting" in result
        assert "200" in result
        assert "75" in result
        assert "🟢" in result  # active
        assert "🔴" in result  # inactive

    def test_duration_formatting_hours_and_minutes(self):
        """Test duration formatting with hours and minutes."""
        services = [{"name": "Long Service", "duration_minutes": 150, "is_active": True}]
        result = format_service_list(services)

        assert "2h" in result
        assert "30m" in result

    def test_duration_formatting_hours_only(self):
        """Test duration formatting with hours only."""
        services = [{"name": "Hour Service", "duration_minutes": 120, "is_active": True}]
        result = format_service_list(services)

        assert "2h" in result

    def test_duration_formatting_minutes_only(self):
        """Test duration formatting with minutes only."""
        services = [{"name": "Quick Service", "duration_minutes": 45, "is_active": True}]
        result = format_service_list(services)

        assert "45m" in result

    def test_truncates_long_description(self):
        """Test that long descriptions are truncated."""
        services = [{"name": "Test", "description": "A" * 100, "is_active": True}]
        result = format_service_list(services)

        assert "..." in result

    def test_summary_counts(self):
        """Test summary counts active/inactive services."""
        services = [
            {"name": "Active 1", "is_active": True},
            {"name": "Active 2", "is_active": True},
            {"name": "Inactive 1", "is_active": False},
        ]
        result = format_service_list(services)

        assert "2 active" in result
        assert "1 inactive" in result


class TestFormatServiceDetailed:
    """Tests for format_service_detailed helper."""

    def test_basic_formatting(self):
        """Test basic service formatting."""
        service = {"name": "Test Service", "is_active": True}
        result = format_service_detailed(service)

        assert "Test Service" in result
        assert "🟢" in result or "Active" in result

    def test_inactive_service(self):
        """Test formatting inactive service."""
        service = {"name": "Inactive Service", "is_active": False}
        result = format_service_detailed(service)

        assert "🔴" in result or "Inactive" in result

    def test_with_all_fields(self):
        """Test formatting with all fields."""
        service = {
            "id": "svc-123",
            "name": "Complete Service",
            "price": 150,
            "category": "Entertainment",
            "duration_minutes": 90,
            "description": "A complete service description",
            "is_active": True,
            "created_at": "2024-01-10T10:00:00Z",
            "updated_at": "2024-01-15T14:30:00Z",
        }
        result = format_service_detailed(service)

        assert "svc-123" in result
        assert "Complete Service" in result
        assert "150" in result
        assert "Entertainment" in result
        assert "1 hour" in result
        assert "30 minute" in result
        assert "A complete service description" in result

    def test_duration_hours_only(self):
        """Test duration formatting with exact hours."""
        service = {"name": "Test", "duration_minutes": 60, "is_active": True}
        result = format_service_detailed(service)

        assert "1 hour" in result

    def test_duration_minutes_only(self):
        """Test duration formatting with minutes only."""
        service = {"name": "Test", "duration_minutes": 30, "is_active": True}
        result = format_service_detailed(service)

        assert "30 minute" in result

    def test_with_availability(self):
        """Test formatting with availability info."""
        service = {
            "name": "Test",
            "is_active": True,
            "availability": {"Monday": "9:00-17:00", "Tuesday": "9:00-17:00"},
        }
        result = format_service_detailed(service)

        assert "Monday" in result
        assert "9:00-17:00" in result

    def test_with_string_availability(self):
        """Test formatting with string availability."""
        service = {
            "name": "Test",
            "is_active": True,
            "availability": "Weekdays only",
        }
        result = format_service_detailed(service)

        assert "Weekdays only" in result

    def test_with_statistics(self):
        """Test formatting with booking statistics."""
        service = {
            "name": "Test",
            "is_active": True,
            "booking_count": 50,
            "revenue": 7500,
            "rating": 4.8,
        }
        result = format_service_detailed(service)

        assert "50" in result
        assert "7500" in result
        assert "4.8" in result
