"""Pytest configuration and fixtures."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.utils import cache


@pytest.fixture(autouse=True)
def fresh_caches(monkeypatch):
    """Give every test empty profile and venue caches.

    The caches are module-wide. A profile cached by one test must not answer
    for a different caller in the next test.
    """
    monkeypatch.setattr(cache, "_profile_cache", None)
    monkeypatch.setattr(cache, "_venue_cache", None)


@pytest.fixture
def mock_api_response():
    """Mock API response."""
    return {
        "data": {"test": "data"},
        "meta": {},
        "errors": [],
    }


@pytest.fixture
def mock_user_profile():
    """Mock user profile response."""
    return {
        "data": {
            "user": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "test@example.com",
                "first_name": "Test",
                "last_name": "User",
            },
            "roles": {
                "is_manager": True,
                "is_partner": False,
                "manager_venues": ["venue-1", "venue-2"],
                "partner_slug": None,
            },
        },
        "meta": {},
        "errors": [],
    }


@pytest.fixture
def mock_admin_profile():
    """Mock admin user profile with all roles for testing."""
    return {
        "id": "admin-123",
        "email": "admin@example.com",
        "first_name": "Admin",
        "last_name": "User",
        "roles": {
            "is_staff": True,
            "is_superuser": True,
            "is_admin": True,
            "is_manager": True,  # Allow testing manager tools
            "is_partner": True,  # Allow testing partner tools
            "manager_venues": ["kids-party-zone", "birthday-palace"],  # For venue access checks
            "partner_slug": "test-partner",  # For partner tools
        },
    }


@pytest.fixture
def mock_manager_profile():
    """Mock manager user profile."""
    return {
        "id": "manager-123",
        "email": "manager@example.com",
        "first_name": "Manager",
        "last_name": "User",
        "roles": {
            "is_staff": False,
            "is_superuser": False,
            "is_admin": False,
            "is_manager": True,
            "is_partner": False,
            "manager_venues": ["kids-party-zone", "birthday-palace"],
        },
    }


@pytest.fixture
def mock_context():
    """Mock FastMCP context with authentication token."""
    ctx = MagicMock()

    # Return a test token when get_state is called with token keys
    def get_state_side_effect(key):
        if key in ["access_token", "token", "auth_token", "bearer_token"]:
            return "test-jwt-token"
        return None

    ctx.get_state = MagicMock(side_effect=get_state_side_effect)
    return ctx


@pytest.fixture
def mock_api_client():
    """Mock API client with async methods."""
    client = MagicMock()
    client.get = AsyncMock()
    client.post = AsyncMock()
    client.patch = AsyncMock()
    client.delete = AsyncMock()
    client.close = AsyncMock()
    return client


@pytest.fixture
def bypass_auth(mock_api_client, mock_admin_profile):
    """
    Fixture that bypasses authentication by patching permission decorators.

    This patches:
    - _extract_token_from_context to return a valid token
    - get_user_profile to return an admin profile
    - BaseAPIClient to use the mock client
    """
    with (
        patch(
            "mcp_server.auth.permissions._extract_token_from_context",
            return_value="test-jwt-token",
        ),
        patch(
            "mcp_server.auth.permissions.get_user_profile",
            new_callable=AsyncMock,
            return_value=mock_admin_profile,
        ),
        patch(
            "mcp_server.auth.permissions.BaseAPIClient",
            return_value=mock_api_client,
        ),
    ):
        yield mock_api_client


@pytest.fixture
def sample_users():
    """Sample user data for testing."""
    return [
        {
            "id": "user-1",
            "email": "john@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "roles": {"is_manager": True},
            "date_joined": "2024-01-15T10:00:00Z",
        },
        {
            "id": "user-2",
            "email": "jane@example.com",
            "first_name": "Jane",
            "last_name": "Smith",
            "roles": {"is_partner": True},
            "date_joined": "2024-02-20T14:30:00Z",
        },
    ]


@pytest.fixture
def sample_venues():
    """Sample venue data for testing."""
    return [
        {
            "id": "venue-1",
            "name": "Kids Party Zone",
            "slug": "kids-party-zone",
            "address": "123 Fun Street, Athens",
            "status": "active",
        },
        {
            "id": "venue-2",
            "name": "Birthday Palace",
            "slug": "birthday-palace",
            "address": "456 Party Ave, Piraeus",
            "status": "active",
        },
    ]


@pytest.fixture
def sample_bookings():
    """Sample booking data for testing."""
    return [
        {
            "id": "booking-1",
            "venue": {"name": "Kids Party Zone", "slug": "kids-party-zone"},
            "start_time": "2024-01-20T14:00:00Z",
            "end_time": "2024-01-20T17:00:00Z",
            "status": "confirmed",
            "total_price": "150.00",
        },
        {
            "id": "booking-2",
            "venue": {"name": "Birthday Palace", "slug": "birthday-palace"},
            "start_time": "2024-01-21T10:00:00Z",
            "end_time": "2024-01-21T13:00:00Z",
            "status": "pending",
            "total_price": "200.00",
        },
    ]


@pytest.fixture
def sample_quote_requests():
    """Sample quote request data for testing."""
    return [
        {
            "id": "qr-1",
            "status": "pending",
            "created_at": "2024-01-15T10:00:00Z",
            "customer": {"email": "customer@example.com"},
        },
        {
            "id": "qr-2",
            "status": "accepted",
            "created_at": "2024-01-16T11:00:00Z",
            "customer": {"email": "another@example.com"},
        },
    ]


@pytest.fixture
def sample_statistics():
    """Sample statistics data for testing."""
    return {
        "total_users": 1000,
        "active_users": 750,
        "new_registrations": 50,
        "total_bookings": 500,
        "completed_bookings": 450,
        "total_revenue": 25000.00,
    }


@pytest.fixture
def sample_transactions():
    """Sample payment transaction data for testing."""
    return [
        {
            "id": "txn-1",
            "amount": "150.00",
            "status": "successful",
            "created_at": "2024-01-20T15:00:00Z",
        },
        {
            "id": "txn-2",
            "amount": "200.00",
            "status": "pending",
            "created_at": "2024-01-21T11:00:00Z",
        },
    ]
