"""Utility functions module."""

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
from mcp_server.utils.formatters import (
    format_booking,
    format_booking_list,
    format_statistics,
    format_user,
    format_user_list,
    format_venue,
    format_venue_list,
)
from mcp_server.utils.parsers import parse_date, parse_date_param, parse_date_range
from mcp_server.utils.validators import (
    InputValidator,
    ValidationError,
    ValidationErrorCode,
    ValidationResult,
    is_valid_email,
    is_valid_uuid,
    validate_date_range,
    validate_email,
    validate_pagination_params,
    validate_uuid,
)

__all__ = [
    # Error handlers
    "ErrorCode",
    "MCPError",
    "RequestLogger",
    "create_error",
    "create_not_found_error",
    "create_validation_error",
    "format_error_message",
    "handle_api_error",
    "handle_empty_results",
    "handle_validation_result",
    "with_error_handling",
    # Formatters
    "format_booking",
    "format_booking_list",
    "format_statistics",
    "format_user",
    "format_user_list",
    "format_venue",
    "format_venue_list",
    # Parsers
    "parse_date",
    "parse_date_param",
    "parse_date_range",
    # Validators
    "InputValidator",
    "ValidationError",
    "ValidationErrorCode",
    "ValidationResult",
    "is_valid_email",
    "is_valid_uuid",
    "validate_date_range",
    "validate_email",
    "validate_pagination_params",
    "validate_uuid",
]
