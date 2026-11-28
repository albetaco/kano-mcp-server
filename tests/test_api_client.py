"""Comprehensive tests for API client module."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from mcp_server.api.client import (
    APIError,
    APIResponse,
    AuthenticationError,
    BaseAPIClient,
    InvalidRequestError,
    NotFoundError,
    PermissionError,
)


class TestAPIResponse:
    """Tests for APIResponse model."""

    def test_default_values(self):
        """Test APIResponse with default values."""
        response = APIResponse()
        assert response.data == {}
        assert response.meta == {}
        assert response.errors == []

    def test_with_data(self):
        """Test APIResponse with data."""
        response = APIResponse(
            data={"id": "123", "name": "Test"},
            meta={"page": 1, "total": 10},
            errors=[],
        )
        assert response.data["id"] == "123"
        assert response.meta["page"] == 1
        assert response.errors == []

    def test_with_errors(self):
        """Test APIResponse with errors."""
        response = APIResponse(
            data={},
            meta={},
            errors=[{"code": "error", "message": "Something went wrong"}],
        )
        assert len(response.errors) == 1
        assert response.errors[0]["code"] == "error"

    def test_partial_data(self):
        """Test APIResponse with partial data."""
        response = APIResponse(data={"test": "value"})
        assert response.data == {"test": "value"}
        assert response.meta == {}
        assert response.errors == []

    def test_model_validation(self):
        """Test that APIResponse model validates correctly."""
        # Should not raise
        response = APIResponse(
            data={"nested": {"key": "value"}},
            meta={"pagination": {"page": 1}},
            errors=[{"message": "warning"}],
        )
        assert "nested" in response.data


class TestAPIErrors:
    """Tests for API error classes."""

    def test_api_error_is_exception(self):
        """Test APIError is an exception."""
        error = APIError("Test error")
        assert isinstance(error, Exception)
        assert str(error) == "Test error"

    def test_authentication_error_inheritance(self):
        """Test AuthenticationError inherits from APIError."""
        error = AuthenticationError("Auth failed")
        assert isinstance(error, APIError)
        assert isinstance(error, Exception)

    def test_permission_error_inheritance(self):
        """Test PermissionError inherits from APIError."""
        error = PermissionError("Access denied")
        assert isinstance(error, APIError)
        assert isinstance(error, Exception)

    def test_not_found_error_inheritance(self):
        """Test NotFoundError inherits from APIError."""
        error = NotFoundError("Resource not found")
        assert isinstance(error, APIError)
        assert isinstance(error, Exception)


class TestBaseAPIClientInitialization:
    """Tests for BaseAPIClient initialization."""

    @pytest.mark.asyncio
    async def test_initialization_with_all_params(self):
        """Test API client initialization with all parameters."""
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
    async def test_initialization_strips_trailing_slash(self):
        """Test base URL trailing slash is stripped."""
        client = BaseAPIClient(base_url="https://api.example.com/")
        assert client.base_url == "https://api.example.com"
        await client.close()

    @pytest.mark.asyncio
    async def test_initialization_with_defaults(self):
        """Test API client initialization with default values."""
        with patch("mcp_server.api.client.settings") as mock_settings:
            mock_settings.api_url = "https://default.api.com"
            mock_settings.api_timeout = 60
            client = BaseAPIClient()
            assert "default.api.com" in client.base_url
            assert client.timeout == 60
            assert client.access_token is None
            await client.close()

    @pytest.mark.asyncio
    async def test_session_created(self):
        """Test HTTP session is created on init."""
        client = BaseAPIClient()
        assert client.session is not None
        assert isinstance(client.session, httpx.AsyncClient)
        await client.close()


class TestBaseAPIClientHeaders:
    """Tests for header generation."""

    @pytest.mark.asyncio
    async def test_headers_with_token(self):
        """Test header generation with token."""
        client = BaseAPIClient(access_token="test-token")
        headers = client._get_headers()
        assert headers["Authorization"] == "Bearer test-token"
        assert headers["Content-Type"] == "application/json"
        await client.close()

    @pytest.mark.asyncio
    async def test_headers_without_token(self):
        """Test header generation without token."""
        client = BaseAPIClient()
        headers = client._get_headers()
        assert "Authorization" not in headers
        assert headers["Content-Type"] == "application/json"
        await client.close()


class TestBaseAPIClientErrorHandling:
    """Tests for error handling."""

    @pytest.mark.asyncio
    async def test_handle_error_401(self):
        """Test error handling for 401."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 401
        response.url = "https://api.example.com/test"

        with pytest.raises(AuthenticationError) as exc_info:
            client._handle_error(response)
        assert "Authentication failed" in str(exc_info.value)
        await client.close()

    @pytest.mark.asyncio
    async def test_handle_error_403(self):
        """Test error handling for 403."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 403
        response.url = "https://api.example.com/test"

        with pytest.raises(PermissionError) as exc_info:
            client._handle_error(response)
        assert "Permission denied" in str(exc_info.value)
        await client.close()

    @pytest.mark.asyncio
    async def test_handle_error_404(self):
        """Test error handling for 404."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 404
        response.url = "https://api.example.com/test"

        with pytest.raises(NotFoundError) as exc_info:
            client._handle_error(response)
        assert "not found" in str(exc_info.value).lower()
        await client.close()

    @pytest.mark.asyncio
    async def test_handle_error_500_with_json_errors(self):
        """Test error handling for 500 with JSON errors."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 500
        response.url = "https://api.example.com/test"
        response.json.return_value = {"errors": [{"message": "Server error"}]}

        with pytest.raises(APIError) as exc_info:
            client._handle_error(response)
        assert "500" in str(exc_info.value)
        await client.close()

    @pytest.mark.asyncio
    async def test_handle_error_500_with_text_fallback(self):
        """Test error handling for 500 with text fallback."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 500
        response.url = "https://api.example.com/test"
        response.json.side_effect = Exception("Invalid JSON")
        response.text = "Internal Server Error"

        with pytest.raises(APIError) as exc_info:
            client._handle_error(response)
        assert "500" in str(exc_info.value)
        await client.close()

    @pytest.mark.asyncio
    async def test_handle_error_400_keeps_the_api_message(self):
        """A 400 with a message raises that message, which says what to change."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 400
        response.url = "https://api.example.com/test"
        response.json.return_value = {"errors": [{"message": "Invalid status."}]}

        with pytest.raises(InvalidRequestError) as exc_info:
            client._handle_error(response)
        assert str(exc_info.value) == "Invalid status."
        await client.close()

    @pytest.mark.asyncio
    async def test_handle_error_400_reads_a_list_of_messages(self):
        """A message that is a list of sentences is read as sentences, not as a list."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 400
        response.url = "https://api.example.com/test"
        response.json.return_value = {
            "errors": [{"message": ["Phone number must be 10 digits.", "Try again."]}]
        }

        with pytest.raises(InvalidRequestError) as exc_info:
            client._handle_error(response)
        assert str(exc_info.value) == "Phone number must be 10 digits. Try again."
        await client.close()

    @pytest.mark.asyncio
    async def test_handle_error_400_reads_errors_keyed_by_field(self):
        """Form endpoints answer with one list of sentences per field."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 400
        response.url = "https://api.example.com/test"
        response.json.return_value = {
            "errors": [{"phone": ["Phone number must be 10 digits."], "first_name": ["Too long."]}]
        }

        with pytest.raises(InvalidRequestError) as exc_info:
            client._handle_error(response)
        assert str(exc_info.value) == (
            "phone: Phone number must be 10 digits. first_name: Too long."
        )
        await client.close()

    async def test_handle_error_400_without_a_message_names_the_status(self):
        """A 400 in another shape still tells the caller which status came back."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 400
        response.url = "https://api.example.com/test"
        response.json.return_value = {"detail": "Bad request"}
        response.text = '{"detail": "Bad request"}'

        with pytest.raises(APIError) as exc_info:
            client._handle_error(response)
        assert "400" in str(exc_info.value)
        await client.close()

    async def test_handle_error_403_keeps_the_api_reason(self):
        """A 403 with a reason raises that reason instead of a fixed sentence."""
        client = BaseAPIClient()
        response = MagicMock()
        response.status_code = 403
        response.url = "https://api.example.com/test"
        response.json.return_value = {
            "errors": [{"message": "Filtering by email needs the admin:pii scope."}]
        }

        with pytest.raises(PermissionError) as exc_info:
            client._handle_error(response)
        assert "admin:pii" in str(exc_info.value)
        await client.close()


class TestBaseAPIClientHTTPMethods:
    """Tests for HTTP methods."""

    @pytest.fixture
    def mock_session(self):
        """Create mock session."""
        session = MagicMock()
        session.request = AsyncMock()
        session.aclose = AsyncMock()
        return session

    @pytest.mark.asyncio
    async def test_get_request(self, mock_session):
        """Test GET request."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {"id": "123"}, "meta": {}, "errors": []}
        mock_response.raise_for_status = MagicMock()
        mock_session.request.return_value = mock_response

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        result = await client.get("/test/endpoint/", params={"page": 1})

        mock_session.request.assert_called_once()
        call_args = mock_session.request.call_args
        assert call_args.kwargs["method"] == "GET"
        assert "/test/endpoint/" in call_args.kwargs["url"]
        assert call_args.kwargs["params"] == {"page": 1}
        assert result.data["id"] == "123"

    @pytest.mark.asyncio
    async def test_post_request(self, mock_session):
        """Test POST request."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {"created": True}, "meta": {}, "errors": []}
        mock_response.raise_for_status = MagicMock()
        mock_session.request.return_value = mock_response

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        result = await client.post("/test/create/", data={"name": "Test"})

        mock_session.request.assert_called_once()
        call_args = mock_session.request.call_args
        assert call_args.kwargs["method"] == "POST"
        assert call_args.kwargs["json"] == {"name": "Test"}
        assert result.data["created"] is True

    @pytest.mark.asyncio
    async def test_patch_request(self, mock_session):
        """Test PATCH request."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {"updated": True}, "meta": {}, "errors": []}
        mock_response.raise_for_status = MagicMock()
        mock_session.request.return_value = mock_response

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        result = await client.patch("/test/update/", data={"name": "Updated"})

        mock_session.request.assert_called_once()
        call_args = mock_session.request.call_args
        assert call_args.kwargs["method"] == "PATCH"
        assert call_args.kwargs["json"] == {"name": "Updated"}
        assert result.data["updated"] is True

    @pytest.mark.asyncio
    async def test_delete_request(self, mock_session):
        """Test DELETE request."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {}, "meta": {}, "errors": []}
        mock_response.raise_for_status = MagicMock()
        mock_session.request.return_value = mock_response

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        await client.delete("/test/delete/")

        mock_session.request.assert_called_once()
        call_args = mock_session.request.call_args
        assert call_args.kwargs["method"] == "DELETE"


class TestBaseAPIClientRetryLogic:
    """Tests for retry logic."""

    @pytest.fixture
    def mock_session(self):
        """Create mock session."""
        session = MagicMock()
        session.request = AsyncMock()
        session.aclose = AsyncMock()
        return session

    @pytest.mark.asyncio
    async def test_retry_on_timeout(self, mock_session):
        """Test retry on timeout."""
        # First call raises timeout, second succeeds
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {"success": True}, "meta": {}, "errors": []}
        mock_response.raise_for_status = MagicMock()

        mock_session.request.side_effect = [
            httpx.TimeoutException("Timeout"),
            mock_response,
        ]

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        result = await client._request("GET", "/test/", max_retries=1, retry_delay=0.01)

        assert mock_session.request.call_count == 2
        assert result.data["success"] is True

    @pytest.mark.asyncio
    async def test_request_uses_retry_count_from_settings(self, mock_session):
        """A plain get() retries as often as KANOPARTY_API_MAX_RETRIES allows."""
        mock_session.request.side_effect = httpx.TimeoutException("Timeout")
        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        with patch("mcp_server.api.client.settings") as mock_settings:
            mock_settings.api_max_retries = 0
            mock_settings.api_retry_delay = 0.1
            with pytest.raises(APIError):
                await client.get("/test/")

        assert mock_session.request.call_count == 1

    @pytest.mark.asyncio
    async def test_retry_on_request_error(self, mock_session):
        """Test retry on network error."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {"success": True}, "meta": {}, "errors": []}
        mock_response.raise_for_status = MagicMock()

        mock_session.request.side_effect = [
            httpx.RequestError("Network error"),
            mock_response,
        ]

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        result = await client._request("GET", "/test/", max_retries=1, retry_delay=0.01)

        assert mock_session.request.call_count == 2
        assert result.data["success"] is True

    @pytest.mark.asyncio
    async def test_max_retries_exceeded(self, mock_session):
        """Test failure after max retries exceeded."""
        mock_session.request.side_effect = httpx.TimeoutException("Timeout")

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        with pytest.raises(APIError) as exc_info:
            await client._request("GET", "/test/", max_retries=2, retry_delay=0.01)

        assert mock_session.request.call_count == 3  # Initial + 2 retries
        assert "3 attempts" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_retry_on_rate_limit(self, mock_session):
        """Test retry on 429 rate limit."""
        mock_rate_limit_response = MagicMock()
        mock_rate_limit_response.status_code = 429
        mock_rate_limit_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Rate limited",
            request=MagicMock(),
            response=mock_rate_limit_response,
        )

        mock_success_response = MagicMock()
        mock_success_response.json.return_value = {
            "data": {"success": True},
            "meta": {},
            "errors": [],
        }
        mock_success_response.raise_for_status = MagicMock()

        mock_session.request.side_effect = [
            mock_rate_limit_response,
            mock_success_response,
        ]

        # Patch raise_for_status to simulate httpx behavior
        with patch.object(
            mock_rate_limit_response,
            "raise_for_status",
            side_effect=httpx.HTTPStatusError(
                "Rate limited",
                request=MagicMock(),
                response=mock_rate_limit_response,
            ),
        ):
            client = BaseAPIClient(base_url="https://api.example.com")
            client.session = mock_session

            result = await client._request("GET", "/test/", max_retries=1, retry_delay=0.01)

            assert mock_session.request.call_count == 2
            assert result.data["success"] is True

    @pytest.mark.asyncio
    async def test_no_retry_on_4xx_errors(self, mock_session):
        """Test no retry on 4xx errors (except 429)."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.url = "https://api.example.com/test"
        mock_response.json.return_value = {"errors": [{"message": "Bad request"}]}
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Bad request",
            request=MagicMock(),
            response=mock_response,
        )
        mock_session.request.return_value = mock_response

        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        with pytest.raises(APIError):
            await client._request("GET", "/test/", max_retries=2, retry_delay=0.01)

        # Should only be called once (no retries)
        assert mock_session.request.call_count == 1


class TestBaseAPIClientContextManager:
    """Tests for async context manager."""

    @pytest.mark.asyncio
    async def test_context_manager_entry_exit(self):
        """Test async context manager works correctly."""
        async with BaseAPIClient(base_url="https://api.example.com") as client:
            assert client is not None
            assert client.session is not None

    @pytest.mark.asyncio
    async def test_close_method(self):
        """Test close method closes session."""
        client = BaseAPIClient()
        # Mock the session's aclose method
        client.session.aclose = AsyncMock()

        await client.close()

        client.session.aclose.assert_called_once()


class TestBaseAPIClientURLConstruction:
    """Tests for URL construction."""

    @pytest.fixture
    def mock_session(self):
        """Create mock session."""
        session = MagicMock()
        mock_response = MagicMock()
        mock_response.json.return_value = {"data": {}, "meta": {}, "errors": []}
        mock_response.raise_for_status = MagicMock()
        session.request = AsyncMock(return_value=mock_response)
        session.aclose = AsyncMock()
        return session

    @pytest.mark.asyncio
    async def test_url_construction_with_leading_slash(self, mock_session):
        """Test URL construction with leading slash in endpoint."""
        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        await client.get("/test/endpoint/")

        call_args = mock_session.request.call_args
        assert call_args.kwargs["url"] == "https://api.example.com/test/endpoint/"

    @pytest.mark.asyncio
    async def test_url_construction_without_leading_slash(self, mock_session):
        """Test URL construction without leading slash in endpoint."""
        client = BaseAPIClient(base_url="https://api.example.com")
        client.session = mock_session

        await client.get("test/endpoint/")

        call_args = mock_session.request.call_args
        assert call_args.kwargs["url"] == "https://api.example.com/test/endpoint/"
