"""Tests for error handling utilities."""

import logging
from unittest.mock import MagicMock

import pytest

from mcp_server.api.client import APIError
from mcp_server.utils.error_handlers import handle_api_error


class TestHandleApiError:
    """Tests for handle_api_error function."""

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return MagicMock(spec=logging.Logger)

    def test_404_error_with_custom_message(self, mock_logger):
        """Test 404 error returns custom not found message."""
        error = APIError("404 Not Found")
        result = handle_api_error(
            error, "user lookup", mock_logger, "User with email 'test@example.com' not found."
        )
        assert result == "User with email 'test@example.com' not found."
        mock_logger.error.assert_not_called()

    def test_404_error_without_custom_message(self, mock_logger):
        """Test 404 error returns default not found message."""
        error = APIError("404 Not Found")
        result = handle_api_error(error, "user lookup", mock_logger)
        assert "not available" in result
        assert "Mobile API" in result
        mock_logger.error.assert_not_called()

    def test_not_found_in_message(self, mock_logger):
        """Test 'not found' in error message triggers not found handling."""
        error = APIError("Resource not found in database")
        result = handle_api_error(
            error, "resource retrieval", mock_logger, "Custom not found message"
        )
        assert result == "Custom not found message"

    def test_generic_error_logs_and_formats(self, mock_logger):
        """Test generic error is logged and formatted."""
        error = APIError("Server error: connection refused")
        result = handle_api_error(error, "data retrieval", mock_logger)

        mock_logger.error.assert_called_once()
        assert "Error in data retrieval" in mock_logger.error.call_args[0][0]
        assert isinstance(result, str)

    def test_empty_endpoint_name(self, mock_logger):
        """Test with empty endpoint name."""
        error = APIError("Server error")
        result = handle_api_error(error, "", mock_logger)

        mock_logger.error.assert_called_once()
        assert isinstance(result, str)

    def test_case_insensitive_not_found(self, mock_logger):
        """Test 'NOT FOUND' detection is case insensitive."""
        error = APIError("Resource NOT FOUND in system")
        result = handle_api_error(error, "resource lookup", mock_logger, "Resource unavailable")
        assert result == "Resource unavailable"

    def test_500_error(self, mock_logger):
        """Test 500 error is logged and formatted."""
        error = APIError("500 Internal Server Error")
        result = handle_api_error(error, "api call", mock_logger)

        mock_logger.error.assert_called_once()
        assert isinstance(result, str)

    def test_connection_error(self, mock_logger):
        """Test connection error handling."""
        error = APIError("Connection timeout after 30 seconds")
        result = handle_api_error(error, "api request", mock_logger)

        mock_logger.error.assert_called_once()
        assert isinstance(result, str)

    def test_authentication_error(self, mock_logger):
        """Test authentication error handling."""
        error = APIError("401 Unauthorized: Invalid token")
        result = handle_api_error(error, "protected endpoint", mock_logger)

        mock_logger.error.assert_called_once()
        # Should return formatted error message
        assert isinstance(result, str)

    def test_permission_error(self, mock_logger):
        """Test permission error handling."""
        error = APIError("403 Forbidden: Insufficient permissions")
        result = handle_api_error(error, "admin action", mock_logger)

        mock_logger.error.assert_called_once()
        assert isinstance(result, str)
