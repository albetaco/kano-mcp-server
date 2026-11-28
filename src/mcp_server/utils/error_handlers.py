"""Error handling utilities for MCP tools."""

import logging
import time
import traceback
from dataclasses import dataclass
from enum import Enum
from functools import wraps
from typing import Any, Callable, Dict, List, Optional, TypeVar

from mcp_server.api.client import (
    PERMISSION_DENIED_MESSAGE,
    APIError,
    AuthenticationError,
    InvalidRequestError,
    NotFoundError,
    PermissionError,
)
from mcp_server.utils.validators import ValidationError, ValidationResult

logger = logging.getLogger(__name__)

# Type variable for async function return types
T = TypeVar("T")


class ErrorCode(Enum):
    """Standard error codes for MCP responses."""

    # Authentication/Authorization
    AUTH_REQUIRED = "auth_required"
    AUTH_INVALID = "auth_invalid"
    AUTH_EXPIRED = "auth_expired"
    PERMISSION_DENIED = "permission_denied"

    # Resource errors
    NOT_FOUND = "not_found"
    ALREADY_EXISTS = "already_exists"
    CONFLICT = "conflict"

    # Validation errors
    VALIDATION_FAILED = "validation_failed"
    INVALID_INPUT = "invalid_input"

    # API errors
    API_ERROR = "api_error"
    RATE_LIMITED = "rate_limited"
    TIMEOUT = "timeout"
    NETWORK_ERROR = "network_error"
    SERVICE_UNAVAILABLE = "service_unavailable"

    # Server errors
    INTERNAL_ERROR = "internal_error"
    NOT_IMPLEMENTED = "not_implemented"


@dataclass
class MCPError:
    """Standardized MCP error response."""

    code: ErrorCode
    message: str
    suggestion: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    recoverable: bool = True

    def format(self) -> str:
        """Format error for display to user."""
        lines = [f"❌ **Error:** {self.message}"]

        if self.suggestion:
            lines.append(f"💡 **Suggestion:** {self.suggestion}")

        if self.details:
            if "field" in self.details:
                lines.append(f"📍 **Field:** {self.details['field']}")
            if "allowed_values" in self.details:
                lines.append(f"✅ **Valid options:** {', '.join(self.details['allowed_values'])}")

        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for structured responses."""
        result = {
            "code": self.code.value,
            "message": self.message,
            "recoverable": self.recoverable,
        }
        if self.suggestion:
            result["suggestion"] = self.suggestion
        if self.details:
            result["details"] = self.details
        return result


# Pre-defined error messages for common scenarios
ERROR_MESSAGES = {
    ErrorCode.AUTH_REQUIRED: MCPError(
        code=ErrorCode.AUTH_REQUIRED,
        message="Authentication required. Please log in to continue.",
        suggestion="Ensure you have a valid access token configured.",
        recoverable=True,
    ),
    ErrorCode.AUTH_INVALID: MCPError(
        code=ErrorCode.AUTH_INVALID,
        message="Invalid authentication credentials.",
        suggestion="Your token may have expired. Try refreshing your authentication.",
        recoverable=True,
    ),
    ErrorCode.AUTH_EXPIRED: MCPError(
        code=ErrorCode.AUTH_EXPIRED,
        message="Your session has expired.",
        suggestion="Please log in again to refresh your credentials.",
        recoverable=True,
    ),
    ErrorCode.PERMISSION_DENIED: MCPError(
        code=ErrorCode.PERMISSION_DENIED,
        message="You don't have permission to perform this action.",
        suggestion="Contact your administrator if you believe you should have access.",
        recoverable=False,
    ),
    ErrorCode.NOT_FOUND: MCPError(
        code=ErrorCode.NOT_FOUND,
        message="The requested resource was not found.",
        suggestion="Check that the ID or identifier is correct.",
        recoverable=True,
    ),
    ErrorCode.RATE_LIMITED: MCPError(
        code=ErrorCode.RATE_LIMITED,
        message="Too many requests. Please wait before trying again.",
        suggestion="Wait a few seconds and retry your request.",
        recoverable=True,
    ),
    ErrorCode.TIMEOUT: MCPError(
        code=ErrorCode.TIMEOUT,
        message="The request timed out.",
        suggestion="The server may be busy. Please try again in a moment.",
        recoverable=True,
    ),
    ErrorCode.NETWORK_ERROR: MCPError(
        code=ErrorCode.NETWORK_ERROR,
        message="A network error occurred.",
        suggestion="Check your internet connection and try again.",
        recoverable=True,
    ),
    ErrorCode.SERVICE_UNAVAILABLE: MCPError(
        code=ErrorCode.SERVICE_UNAVAILABLE,
        message="The service is temporarily unavailable.",
        suggestion="Please try again later.",
        recoverable=True,
    ),
    ErrorCode.INTERNAL_ERROR: MCPError(
        code=ErrorCode.INTERNAL_ERROR,
        message="An unexpected error occurred.",
        suggestion="Please try again. If the problem persists, contact support.",
        recoverable=True,
    ),
}


def create_error(
    code: ErrorCode,
    message: Optional[str] = None,
    suggestion: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    recoverable: Optional[bool] = None,
) -> MCPError:
    """Create an error from a code, optionally overriding defaults."""
    base = ERROR_MESSAGES.get(code)
    if base:
        return MCPError(
            code=code,
            message=message or base.message,
            suggestion=suggestion or base.suggestion,
            details=details or base.details,
            recoverable=recoverable if recoverable is not None else base.recoverable,
        )
    return MCPError(
        code=code,
        message=message or "An error occurred.",
        suggestion=suggestion,
        details=details,
        recoverable=recoverable if recoverable is not None else True,
    )


def create_not_found_error(
    resource_type: str,
    identifier: str,
) -> MCPError:
    """Create a standardized not found error."""
    return MCPError(
        code=ErrorCode.NOT_FOUND,
        message=f"{resource_type} '{identifier}' not found.",
        suggestion=f"Check that the {resource_type.lower()} ID is correct and you have access to it.",
        details={"resource_type": resource_type, "identifier": identifier},
        recoverable=True,
    )


def create_validation_error(
    errors: List[ValidationError],
) -> MCPError:
    """Create an error from validation errors."""
    if len(errors) == 1:
        err = errors[0]
        return MCPError(
            code=ErrorCode.VALIDATION_FAILED,
            message=err.message,
            suggestion=err.suggestion,
            details={"field": err.field, "code": err.code.value},
            recoverable=True,
        )

    # Multiple errors
    messages = [f"• {err.field}: {err.message}" for err in errors]
    return MCPError(
        code=ErrorCode.VALIDATION_FAILED,
        message=f"Multiple validation errors:\n" + "\n".join(messages),
        suggestion="Please fix the above issues and try again.",
        details={"errors": [e.to_dict() for e in errors]},
        recoverable=True,
    )


def format_error_message(error: Exception) -> str:
    """Format an exception into a user-friendly error message."""
    error_str = str(error)

    # Handle specific API error patterns
    if isinstance(error, AuthenticationError):
        return ERROR_MESSAGES[ErrorCode.AUTH_INVALID].format()

    if isinstance(error, PermissionError):
        # The API's reason, when it gave one, tells the user what is missing.
        if error_str and error_str != PERMISSION_DENIED_MESSAGE:
            return create_error(ErrorCode.PERMISSION_DENIED, message=error_str).format()
        return ERROR_MESSAGES[ErrorCode.PERMISSION_DENIED].format()

    if isinstance(error, InvalidRequestError):
        # The API names the parameter and the values it takes.
        return create_error(
            ErrorCode.INVALID_INPUT,
            message=error_str,
            suggestion="Change the value and call the tool again.",
        ).format()

    if isinstance(error, NotFoundError):
        return create_error(
            ErrorCode.NOT_FOUND,
            message=error_str if error_str else None,
        ).format()

    if isinstance(error, APIError):
        # Check for rate limiting
        if "429" in error_str or "rate limit" in error_str.lower():
            return ERROR_MESSAGES[ErrorCode.RATE_LIMITED].format()

        # Check for timeout
        if "timeout" in error_str.lower():
            return ERROR_MESSAGES[ErrorCode.TIMEOUT].format()

        # Check for network errors
        if "network" in error_str.lower() or "connection" in error_str.lower():
            return ERROR_MESSAGES[ErrorCode.NETWORK_ERROR].format()

        # Generic API error
        return create_error(
            ErrorCode.API_ERROR,
            message=f"API error: {error_str}",
            suggestion="Please try again. If the problem persists, contact support.",
        ).format()

    # Generic error
    return create_error(
        ErrorCode.INTERNAL_ERROR,
        message=f"An error occurred: {error_str}",
    ).format()


def handle_api_error(
    error: APIError,
    endpoint_name: str,
    log: logging.Logger,
    not_found_message: Optional[str] = None,
) -> str:
    """
    Handle API errors with consistent logic for 404/not found cases.

    This helper function reduces code duplication across tools.

    Args:
        error: The APIError exception
        endpoint_name: Name of the endpoint for logging (e.g., "booking listing")
        log: Logger instance for error logging
        not_found_message: Custom message for 404 errors. If None, uses default.

    Returns:
        User-friendly error message
    """
    error_str = str(error)

    # Check for 404/not found
    if "404" in error_str or "not found" in error_str.lower():
        if not_found_message:
            return f"❌ {not_found_message}"
        return create_error(
            ErrorCode.NOT_FOUND,
            message=f"{endpoint_name.capitalize()} not found.",
            suggestion="This feature may require new Mobile API endpoints.",
        ).format()

    # Check for authentication errors
    if "401" in error_str or "unauthorized" in error_str.lower():
        log.warning(f"Authentication error in {endpoint_name}: {error}")
        return ERROR_MESSAGES[ErrorCode.AUTH_INVALID].format()

    # Check for permission errors
    if "403" in error_str or "forbidden" in error_str.lower():
        log.warning(f"Permission denied in {endpoint_name}: {error}")
        return ERROR_MESSAGES[ErrorCode.PERMISSION_DENIED].format()

    # Check for rate limiting
    if "429" in error_str or "rate limit" in error_str.lower():
        log.warning(f"Rate limited in {endpoint_name}: {error}")
        return ERROR_MESSAGES[ErrorCode.RATE_LIMITED].format()

    # Check for timeout
    if "timeout" in error_str.lower():
        log.warning(f"Timeout in {endpoint_name}: {error}")
        return ERROR_MESSAGES[ErrorCode.TIMEOUT].format()

    # A parameter the API refused is the caller's mistake, not a fault of
    # this server. Logging it as an error would raise false alarms.
    if isinstance(error, InvalidRequestError):
        log.info(f"Request refused in {endpoint_name}: {error}")
        return format_error_message(error)

    # Log and return generic error
    log.error(f"Error in {endpoint_name}: {error}")
    return format_error_message(error)


def handle_validation_result(result: ValidationResult) -> Optional[str]:
    """
    Check validation result and return formatted error if invalid.

    Args:
        result: ValidationResult from input validation

    Returns:
        Formatted error message if validation failed, None if valid
    """
    if not result.is_valid:
        return create_validation_error(result.errors).format()
    return None


class RequestLogger:
    """Context manager for logging request timing and errors."""

    def __init__(
        self,
        operation: str,
        log: logging.Logger,
        log_level: int = logging.DEBUG,
        include_traceback: bool = False,
    ):
        self.operation = operation
        self.log = log
        self.log_level = log_level
        self.include_traceback = include_traceback
        self.start_time: Optional[float] = None
        self.success = False

    def __enter__(self) -> "RequestLogger":
        self.start_time = time.time()
        self.log.log(self.log_level, f"Starting: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time if self.start_time else 0
        elapsed_ms = elapsed * 1000

        if exc_type is None:
            self.success = True
            self.log.log(
                self.log_level,
                f"Completed: {self.operation} ({elapsed_ms:.1f}ms)",
            )
        else:
            self.log.error(
                f"Failed: {self.operation} ({elapsed_ms:.1f}ms) - {exc_type.__name__}: {exc_val}",
            )
            if self.include_traceback:
                self.log.error(traceback.format_exc())

        return False  # Don't suppress exceptions


def with_error_handling(
    operation_name: str,
    log: Optional[logging.Logger] = None,
    not_found_handler: Optional[Callable[[str], str]] = None,
):
    """
    Decorator for consistent error handling in async tool functions.

    Args:
        operation_name: Human-readable name for the operation
        log: Logger instance (defaults to module logger)
        not_found_handler: Optional function to create custom not found messages

    Usage:
        @with_error_handling("list bookings")
        async def list_bookings(...):
            ...
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> str:
            _log = log or logger
            start_time = time.time()

            try:
                _log.debug(f"Starting: {operation_name}")
                result = await func(*args, **kwargs)
                elapsed_ms = (time.time() - start_time) * 1000
                _log.debug(f"Completed: {operation_name} ({elapsed_ms:.1f}ms)")
                return result

            except NotFoundError as e:
                elapsed_ms = (time.time() - start_time) * 1000
                _log.warning(f"Not found in {operation_name} ({elapsed_ms:.1f}ms): {e}")
                if not_found_handler:
                    return not_found_handler(str(e))
                return create_error(
                    ErrorCode.NOT_FOUND,
                    message=str(e) if str(e) else f"Resource not found.",
                ).format()

            except AuthenticationError as e:
                elapsed_ms = (time.time() - start_time) * 1000
                _log.warning(f"Auth error in {operation_name} ({elapsed_ms:.1f}ms): {e}")
                return ERROR_MESSAGES[ErrorCode.AUTH_INVALID].format()

            except PermissionError as e:
                elapsed_ms = (time.time() - start_time) * 1000
                _log.warning(f"Permission denied in {operation_name} ({elapsed_ms:.1f}ms): {e}")
                return ERROR_MESSAGES[ErrorCode.PERMISSION_DENIED].format()

            except APIError as e:
                elapsed_ms = (time.time() - start_time) * 1000
                return handle_api_error(e, operation_name, _log)

            except Exception as e:
                elapsed_ms = (time.time() - start_time) * 1000
                _log.error(
                    f"Unexpected error in {operation_name} ({elapsed_ms:.1f}ms): {e}",
                    exc_info=True,
                )
                return create_error(
                    ErrorCode.INTERNAL_ERROR,
                    message=f"An error occurred while {operation_name}: {str(e)}",
                ).format()

        return wrapper

    return decorator


def handle_empty_results(
    results: List[Any],
    resource_name: str,
    filters_applied: bool = False,
) -> Optional[str]:
    """
    Generate a helpful message for empty results.

    Args:
        results: The result list to check
        resource_name: Name of the resource (e.g., "bookings", "venues")
        filters_applied: Whether any filters were applied to the query

    Returns:
        Message string if results are empty, None otherwise
    """
    if results:
        return None

    if filters_applied:
        return (
            f"📭 No {resource_name} found matching your criteria.\n\n"
            f"💡 **Suggestions:**\n"
            f"• Try broadening your search filters\n"
            f"• Check the date range is correct\n"
            f"• Verify the venue or resource exists"
        )

    return (
        f"📭 No {resource_name} found.\n\n"
        f"This could mean:\n"
        f"• There are no {resource_name} yet\n"
        f"• You may not have access to view {resource_name}"
    )
