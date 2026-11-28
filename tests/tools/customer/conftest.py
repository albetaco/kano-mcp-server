"""Fixtures for customer tool tests."""

from unittest.mock import AsyncMock, patch

import pytest


@pytest.fixture
def customer_profile():
    """The profile endpoint's answer for a user with no special role."""
    return {
        "user": {
            "id": "5a000000-0000-4000-8000-000000000001",
            "email": "parent@example.com",
            "first_name": "Anna",
            "last_name": "Parent",
        },
        "roles": {
            "is_manager": False,
            "is_partner": False,
            "is_admin": False,
            "manager_venues": [],
            "partner_slug": None,
        },
        "auth": {"kind": "user", "scopes": []},
    }


@pytest.fixture
def as_customer(mock_api_client, customer_profile):
    """
    Call tools as a signed-in customer.

    The token check and the profile lookup are replaced, and the tool gets a
    mock API client whose calls the test sets up and inspects.
    """
    mock_api_client.access_token = "customer-jwt"
    with (
        patch(
            "mcp_server.auth.permissions._extract_token_from_context",
            return_value="customer-jwt",
        ),
        patch(
            "mcp_server.auth.permissions.get_user_profile",
            new_callable=AsyncMock,
            return_value=customer_profile,
        ),
        patch(
            "mcp_server.auth.permissions.BaseAPIClient",
            return_value=mock_api_client,
        ),
    ):
        yield mock_api_client
