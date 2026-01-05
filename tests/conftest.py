"""Pytest configuration and fixtures."""

from unittest.mock import AsyncMock, MagicMock

import pytest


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

