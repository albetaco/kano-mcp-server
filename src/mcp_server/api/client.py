"""Base API client for KanoParty Mobile API."""

import asyncio
import logging
from typing import Any, Dict, Optional

import httpx
from pydantic import BaseModel, Field

from mcp_server.config import settings

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Base API error."""

    pass


class AuthenticationError(APIError):
    """Authentication failed."""

    pass


class PermissionError(APIError):
    """Permission denied."""

    pass


class NotFoundError(APIError):
    """Resource not found."""

    pass


class InvalidRequestError(APIError):
    """The API refused a parameter. The message says what to send instead."""

    pass


# Message of a 403 when the API gives no reason.
PERMISSION_DENIED_MESSAGE = "Permission denied. Insufficient permissions."


class APIResponse(BaseModel):
    """Standard API response format."""

    data: Dict[str, Any] = Field(default_factory=dict)
    meta: Dict[str, Any] = Field(default_factory=dict)
    errors: list = Field(default_factory=list)


class BaseAPIClient:
    """Base HTTP client for Mobile API communication."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        access_token: Optional[str] = None,
        timeout: Optional[int] = None,
    ):
        """
        Initialize API client.

        Args:
            base_url: API base URL (defaults to settings.api_url)
            access_token: JWT access token
            timeout: Request timeout in seconds (defaults to settings.api_timeout)
        """
        self.base_url = (base_url or settings.api_url).rstrip("/")
        self.access_token = access_token
        self.timeout = timeout or settings.api_timeout
        self.session = httpx.AsyncClient(
            timeout=self.timeout,
            headers={
                "Content-Type": "application/json",
            },
        )

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication."""
        headers = {"Content-Type": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    @staticmethod
    def _api_messages(response: httpx.Response) -> str:
        """
        Read the messages of an error response.

        The Mobile API puts its errors in a list of objects. Most are
        {"message": "..."}. An endpoint that checks a form answers with one
        list of sentences per field instead, such as {"phone": ["..."]}.
        Returns an empty string for a body in any other shape.
        """
        try:
            body = response.json()
        except Exception:
            return ""
        errors = body.get("errors") if isinstance(body, dict) else None
        if not isinstance(errors, list):
            return ""

        def sentences(value: Any) -> str:
            if isinstance(value, (list, tuple)):
                return " ".join(str(item) for item in value if item)
            return str(value)

        messages = []
        for error in errors:
            if not isinstance(error, dict):
                continue
            if error.get("message"):
                messages.append(sentences(error["message"]))
                continue
            messages.extend(
                f"{field}: {sentences(value)}"
                for field, value in error.items()
                if isinstance(value, (list, tuple)) and value
            )
        return " ".join(messages)

    def _handle_error(self, response: httpx.Response) -> None:
        """
        Handle HTTP errors and raise appropriate exceptions.

        The API's own message is kept where there is one. It tells the caller
        what to change: which values a filter takes, or which scope a token
        lacks.
        """
        messages = self._api_messages(response)
        if response.status_code == 401:
            raise AuthenticationError("Authentication failed. Invalid or expired token.")
        elif response.status_code == 403:
            raise PermissionError(messages or PERMISSION_DENIED_MESSAGE)
        elif response.status_code == 404:
            raise NotFoundError(f"Resource not found: {response.url}")
        elif response.status_code == 400 and messages:
            raise InvalidRequestError(messages)
        else:
            error_msg = f"API request failed: {response.status_code}"
            if messages:
                error_msg = f"{error_msg} - {messages}"
            else:
                try:
                    error_data = response.json()
                    if "errors" in error_data:
                        error_msg = f"{error_msg} - {error_data['errors']}"
                except Exception:
                    error_msg = f"{error_msg} - {response.text[:200]}"
            raise APIError(error_msg)

    async def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        max_retries: Optional[int] = None,
        retry_delay: Optional[float] = None,
    ) -> APIResponse:
        """
        Make HTTP request to API with retry logic.

        Args:
            method: HTTP method (GET, POST, PATCH, DELETE)
            endpoint: API endpoint (relative to base_url)
            data: Request body data
            params: Query parameters
            max_retries: Maximum number of retry attempts
                (defaults to settings.api_max_retries)
            retry_delay: Initial delay between retries in seconds, doubled after
                each attempt (defaults to settings.api_retry_delay)

        Returns:
            APIResponse object

        Raises:
            APIError: For API errors
            AuthenticationError: For authentication failures
            PermissionError: For permission denials
            NotFoundError: For 404 errors
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = self._get_headers()

        if max_retries is None:
            max_retries = settings.api_max_retries
        if retry_delay is None:
            retry_delay = settings.api_retry_delay

        last_exception = None
        delay = retry_delay

        for attempt in range(max_retries + 1):
            try:
                logger.debug(
                    f"Making {method} request to {url} (attempt {attempt + 1}/{max_retries + 1})"
                )

                response = await self.session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=data,
                    params=params,
                )
                response.raise_for_status()

                response_data = response.json()
                return APIResponse(**response_data)

            except httpx.HTTPStatusError as e:
                # Don't retry on client errors (4xx) except 429 (rate limit)
                if e.response.status_code == 429 and attempt < max_retries:
                    # Rate limited - retry with exponential backoff
                    logger.warning(
                        f"Rate limited. Retrying in {delay}s (attempt {attempt + 1}/{max_retries + 1})"
                    )
                    await asyncio.sleep(delay)
                    delay *= 2  # Exponential backoff
                    continue
                else:
                    self._handle_error(e.response)
            except (httpx.RequestError, httpx.TimeoutException) as e:
                # Retry on network errors and timeouts
                if attempt < max_retries:
                    logger.warning(
                        f"Request error: {e}. Retrying in {delay}s (attempt {attempt + 1}/{max_retries + 1})"
                    )
                    last_exception = e
                    await asyncio.sleep(delay)
                    delay *= 2  # Exponential backoff
                    continue
                else:
                    logger.error(f"Request failed after {max_retries + 1} attempts: {e}")
                    raise APIError(f"Network error after {max_retries + 1} attempts: {str(e)}")
            except Exception as e:
                # Don't retry on unexpected errors
                logger.error(f"Unexpected error: {e}")
                raise APIError(f"Unexpected error: {str(e)}")

        # Should not reach here, but just in case
        if last_exception:
            raise APIError(
                f"Request failed after {max_retries + 1} attempts: {str(last_exception)}"
            )
        raise APIError("Request failed for unknown reason")

    async def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> APIResponse:
        """Make GET request."""
        return await self._request("GET", endpoint, params=params)

    async def post(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> APIResponse:
        """Make POST request."""
        return await self._request("POST", endpoint, data=data, params=params)

    async def patch(
        self,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> APIResponse:
        """Make PATCH request."""
        return await self._request("PATCH", endpoint, data=data, params=params)

    async def delete(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> APIResponse:
        """Make DELETE request."""
        return await self._request("DELETE", endpoint, params=params)

    async def close(self) -> None:
        """Close the HTTP session."""
        await self.session.aclose()

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
