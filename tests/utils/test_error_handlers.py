"""Tests for error handling utilities."""

import logging
from unittest.mock import MagicMock, patch

import pytest

from mcp_server.api.client import APIError, AuthenticationError, NotFoundError, PermissionError
from mcp_server.utils.error_handlers import (
    ErrorCode,
    MCPError,
    RequestLogger,
    create_error,
    create_not_found_error,
    create_validation_error,
    format_error_message,
    handle_api_error,
    handle_empty_results,
    handle_validation_result,
    with_error_handling,
)
from mcp_server.utils.validators import ValidationError, ValidationErrorCode, ValidationResult


class TestMCPError:
    """Tests for MCPError dataclass."""

    def test_mcp_error_creation(self):
        """Test creating an MCP error."""
        error = MCPError(
            code=ErrorCode.VALIDATION_FAILED,
            message="Invalid input",
            suggestion="Check your data",
            recoverable=True,
        )
        assert error.code == ErrorCode.VALIDATION_FAILED
        assert error.message == "Invalid input"
        assert error.suggestion == "Check your data"
        assert error.recoverable is True

    def test_mcp_error_format(self):
        """Test formatting MCP error for display."""
        error = MCPError(
            code=ErrorCode.NOT_FOUND,
            message="Resource not found",
            suggestion="Check the ID",
        )
        result = error.format()
        assert "Error" in result
        assert "Resource not found" in result
        assert "Suggestion" in result
        assert "Check the ID" in result

    def test_mcp_error_format_with_details(self):
        """Test formatting MCP error with details."""
        error = MCPError(
            code=ErrorCode.VALIDATION_FAILED,
            message="Invalid status",
            suggestion="Use valid status",
            details={"field": "status", "allowed_values": ["pending", "confirmed"]},
        )
        result = error.format()
        assert "Field" in result
        assert "status" in result
        assert "Valid options" in result

    def test_mcp_error_to_dict(self):
        """Test converting MCP error to dict."""
        error = MCPError(
            code=ErrorCode.NOT_FOUND,
            message="Resource not found",
            suggestion="Check ID",
            recoverable=True,
        )
        result = error.to_dict()
        assert result["code"] == "not_found"
        assert result["message"] == "Resource not found"
        assert result["suggestion"] == "Check ID"
        assert result["recoverable"] is True


class TestCreateError:
    """Tests for create_error function."""

    def test_create_error_with_defaults(self):
        """Test creating error with default messages."""
        error = create_error(ErrorCode.NOT_FOUND)
        assert error.code == ErrorCode.NOT_FOUND
        assert error.message is not None
        assert error.suggestion is not None

    def test_create_error_with_custom_message(self):
        """Test creating error with custom message."""
        error = create_error(ErrorCode.NOT_FOUND, message="Custom not found message")
        assert error.message == "Custom not found message"

    def test_create_error_with_all_params(self):
        """Test creating error with all parameters."""
        error = create_error(
            ErrorCode.VALIDATION_FAILED,
            message="Custom message",
            suggestion="Custom suggestion",
            details={"field": "email"},
            recoverable=False,
        )
        assert error.message == "Custom message"
        assert error.suggestion == "Custom suggestion"
        assert error.details == {"field": "email"}
        assert error.recoverable is False


class TestCreateNotFoundError:
    """Tests for create_not_found_error function."""

    def test_create_not_found_error(self):
        """Test creating not found error."""
        error = create_not_found_error("Booking", "123")
        assert error.code == ErrorCode.NOT_FOUND
        assert "Booking" in error.message
        assert "'123'" in error.message
        assert error.details["resource_type"] == "Booking"
        assert error.details["identifier"] == "123"

    def test_not_found_error_suggestion(self):
        """Test not found error has helpful suggestion."""
        error = create_not_found_error("Venue", "my-venue")
        assert "correct" in error.suggestion.lower()


class TestCreateValidationError:
    """Tests for create_validation_error function."""

    def test_single_validation_error(self):
        """Test creating error from single validation error."""
        validation_error = ValidationError(
            field="email",
            code=ValidationErrorCode.INVALID_EMAIL,
            message="Invalid email format",
            suggestion="Use user@example.com",
        )
        mcp_error = create_validation_error([validation_error])
        assert mcp_error.code == ErrorCode.VALIDATION_FAILED
        assert "Invalid email" in mcp_error.message
        assert mcp_error.details["field"] == "email"

    def test_multiple_validation_errors(self):
        """Test creating error from multiple validation errors."""
        errors = [
            ValidationError(
                field="email",
                code=ValidationErrorCode.INVALID_EMAIL,
                message="Invalid email",
            ),
            ValidationError(
                field="phone",
                code=ValidationErrorCode.INVALID_PHONE,
                message="Invalid phone",
            ),
        ]
        mcp_error = create_validation_error(errors)
        assert "Multiple validation errors" in mcp_error.message
        assert "email" in mcp_error.message
        assert "phone" in mcp_error.message


class TestFormatErrorMessage:
    """Tests for format_error_message function."""

    def test_format_authentication_error(self):
        """Test formatting authentication error."""
        error = AuthenticationError("Token expired")
        result = format_error_message(error)
        assert "Error" in result

    def test_format_permission_error(self):
        """Test formatting permission error."""
        error = PermissionError("Access denied")
        result = format_error_message(error)
        assert "Error" in result

    def test_format_not_found_error(self):
        """Test formatting not found error."""
        error = NotFoundError("Resource not found")
        result = format_error_message(error)
        assert "Error" in result

    def test_format_api_error_rate_limit(self):
        """Test formatting rate limit error."""
        error = APIError("429 Too Many Requests")
        result = format_error_message(error)
        assert "Error" in result

    def test_format_api_error_timeout(self):
        """Test formatting timeout error."""
        error = APIError("Request timeout")
        result = format_error_message(error)
        assert "Error" in result

    def test_format_generic_error(self):
        """Test formatting generic error."""
        error = Exception("Something went wrong")
        result = format_error_message(error)
        assert "Error" in result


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
            error,
            "user lookup",
            mock_logger,
            "User with email 'test@example.com' not found.",
        )
        assert "test@example.com" in result

    def test_404_error_without_custom_message(self, mock_logger):
        """Test 404 error returns default not found message."""
        error = APIError("404 Not Found")
        result = handle_api_error(error, "user lookup", mock_logger)
        assert "Error" in result
        assert "not found" in result.lower()

    def test_not_found_in_message(self, mock_logger):
        """Test 'not found' in error message triggers not found handling."""
        error = APIError("Resource not found in database")
        result = handle_api_error(
            error, "resource retrieval", mock_logger, "Custom not found message"
        )
        assert "Custom not found message" in result

    def test_authentication_error(self, mock_logger):
        """Test 401 authentication error."""
        error = APIError("401 Unauthorized")
        result = handle_api_error(error, "protected endpoint", mock_logger)
        mock_logger.warning.assert_called_once()
        assert "Error" in result

    def test_permission_error(self, mock_logger):
        """Test 403 permission error."""
        error = APIError("403 Forbidden")
        result = handle_api_error(error, "admin action", mock_logger)
        mock_logger.warning.assert_called_once()
        assert "Error" in result

    def test_rate_limit_error(self, mock_logger):
        """Test 429 rate limit error."""
        error = APIError("429 Too Many Requests")
        result = handle_api_error(error, "api call", mock_logger)
        mock_logger.warning.assert_called_once()
        assert "Error" in result

    def test_timeout_error(self, mock_logger):
        """Test timeout error."""
        error = APIError("Connection timeout")
        result = handle_api_error(error, "api call", mock_logger)
        mock_logger.warning.assert_called_once()
        assert "Error" in result

    def test_generic_error_logs_and_formats(self, mock_logger):
        """Test generic error is logged and formatted."""
        error = APIError("Server error: connection refused")
        result = handle_api_error(error, "data retrieval", mock_logger)
        mock_logger.error.assert_called_once()
        assert isinstance(result, str)

    def test_case_insensitive_not_found(self, mock_logger):
        """Test 'NOT FOUND' detection is case insensitive."""
        error = APIError("Resource NOT FOUND in system")
        result = handle_api_error(error, "resource lookup", mock_logger, "Resource unavailable")
        assert "Resource unavailable" in result


class TestHandleValidationResult:
    """Tests for handle_validation_result function."""

    def test_valid_result_returns_none(self):
        """Test valid result returns None."""
        result = ValidationResult.success({"email": "test@example.com"})
        output = handle_validation_result(result)
        assert output is None

    def test_invalid_result_returns_error(self):
        """Test invalid result returns formatted error."""
        error = ValidationError(
            field="email",
            code=ValidationErrorCode.INVALID_EMAIL,
            message="Invalid email",
        )
        result = ValidationResult.failure([error])
        output = handle_validation_result(result)
        assert output is not None
        assert "Error" in output


class TestHandleEmptyResults:
    """Tests for handle_empty_results function."""

    def test_non_empty_results_returns_none(self):
        """Test non-empty results returns None."""
        result = handle_empty_results([{"id": 1}], "bookings")
        assert result is None

    def test_empty_results_with_filters(self):
        """Test empty results with filters applied."""
        result = handle_empty_results([], "bookings", filters_applied=True)
        assert result is not None
        assert "No bookings found" in result
        assert "Suggestions" in result

    def test_empty_results_without_filters(self):
        """Test empty results without filters."""
        result = handle_empty_results([], "venues", filters_applied=False)
        assert result is not None
        assert "No venues found" in result


class TestRequestLogger:
    """Tests for RequestLogger context manager."""

    def test_successful_request(self):
        """Test logging successful request."""
        mock_logger = MagicMock(spec=logging.Logger)
        with RequestLogger("test operation", mock_logger) as rl:
            pass
        assert rl.success is True
        assert mock_logger.log.call_count >= 2  # Start and complete

    def test_failed_request(self):
        """Test logging failed request."""
        mock_logger = MagicMock(spec=logging.Logger)
        with pytest.raises(ValueError):
            with RequestLogger("test operation", mock_logger):
                raise ValueError("Test error")
        mock_logger.error.assert_called()


class TestWithErrorHandling:
    """Tests for with_error_handling decorator."""

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return MagicMock(spec=logging.Logger)

    @pytest.mark.asyncio
    async def test_successful_function(self, mock_logger):
        """Test successful function execution."""

        @with_error_handling("test operation", mock_logger)
        async def test_func():
            return "success"

        result = await test_func()
        assert result == "success"
        mock_logger.debug.assert_called()

    @pytest.mark.asyncio
    async def test_not_found_error(self, mock_logger):
        """Test NotFoundError handling."""

        @with_error_handling("test operation", mock_logger)
        async def test_func():
            raise NotFoundError("Resource not found")

        result = await test_func()
        assert "Error" in result
        mock_logger.warning.assert_called()

    @pytest.mark.asyncio
    async def test_authentication_error(self, mock_logger):
        """Test AuthenticationError handling."""

        @with_error_handling("test operation", mock_logger)
        async def test_func():
            raise AuthenticationError("Invalid token")

        result = await test_func()
        assert "Error" in result
        mock_logger.warning.assert_called()

    @pytest.mark.asyncio
    async def test_permission_error(self, mock_logger):
        """Test PermissionError handling."""

        @with_error_handling("test operation", mock_logger)
        async def test_func():
            raise PermissionError("Access denied")

        result = await test_func()
        assert "Error" in result
        mock_logger.warning.assert_called()

    @pytest.mark.asyncio
    async def test_api_error(self, mock_logger):
        """Test APIError handling."""

        @with_error_handling("test operation", mock_logger)
        async def test_func():
            raise APIError("API error")

        result = await test_func()
        assert "Error" in result

    @pytest.mark.asyncio
    async def test_unexpected_error(self, mock_logger):
        """Test unexpected error handling."""

        @with_error_handling("test operation", mock_logger)
        async def test_func():
            raise ValueError("Unexpected error")

        result = await test_func()
        assert "Error" in result
        mock_logger.error.assert_called()

    @pytest.mark.asyncio
    async def test_custom_not_found_handler(self, mock_logger):
        """Test custom not found handler."""

        def custom_handler(error_str):
            return f"Custom: {error_str}"

        @with_error_handling("test operation", mock_logger, not_found_handler=custom_handler)
        async def test_func():
            raise NotFoundError("Booking not found")

        result = await test_func()
        assert "Custom" in result


class TestErrorCodes:
    """Tests for ErrorCode enum."""

    def test_all_error_codes_have_values(self):
        """Test all error codes have string values."""
        for code in ErrorCode:
            assert isinstance(code.value, str)
            assert len(code.value) > 0

    def test_common_error_codes_exist(self):
        """Test common error codes exist."""
        assert hasattr(ErrorCode, "NOT_FOUND")
        assert hasattr(ErrorCode, "VALIDATION_FAILED")
        assert hasattr(ErrorCode, "AUTH_REQUIRED")
        assert hasattr(ErrorCode, "PERMISSION_DENIED")
        assert hasattr(ErrorCode, "RATE_LIMITED")
