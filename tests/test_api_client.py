"""Tests for API client."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from mcp_server.api.client import (
    APIError,
    AuthenticationError,
    BaseAPIClient,
    NotFoundError,
    PermissionError,
)


@pytest.mark.asyncio
async def test_base_api_client_initialization():
    """Test API client initialization."""
    client = BaseAPIClient(
        base_url="https://api.example.com",
        access_token="test-token",
        timeout=30,
    )
    assert client.base_url == "https://api.example.com"
    assert client.access_token == "test-token"
    assert client.timeout == 30
    await client.close()


@pytest.mark.asyncio
async def test_get_headers_with_token():
    """Test header generation with token."""
    client = BaseAPIClient(access_token="test-token")
    headers = client._get_headers()
    assert headers["Authorization"] == "Bearer test-token"
    assert headers["Content-Type"] == "application/json"
    await client.close()


@pytest.mark.asyncio
async def test_get_headers_without_token():
    """Test header generation without token."""
    client = BaseAPIClient()
    headers = client._get_headers()
    assert "Authorization" not in headers
    assert headers["Content-Type"] == "application/json"
    await client.close()


@pytest.mark.asyncio
async def test_handle_error_401():
    """Test error handling for 401."""
    client = BaseAPIClient()
    response = MagicMock()
    response.status_code = 401
    response.url = "https://api.example.com/test"

    with pytest.raises(AuthenticationError):
        client._handle_error(response)
    await client.close()


@pytest.mark.asyncio
async def test_handle_error_403():
    """Test error handling for 403."""
    client = BaseAPIClient()
    response = MagicMock()
    response.status_code = 403
    response.url = "https://api.example.com/test"

    with pytest.raises(PermissionError):
        client._handle_error(response)
    await client.close()


@pytest.mark.asyncio
async def test_handle_error_404():
    """Test error handling for 404."""
    client = BaseAPIClient()
    response = MagicMock()
    response.status_code = 404
    response.url = "https://api.example.com/test"

    with pytest.raises(NotFoundError):
        client._handle_error(response)
    await client.close()

