"""Error handling utilities for admin tools."""

import logging
from typing import Optional

from mcp_server.api.client import APIError
from mcp_server.utils.formatters import format_error_message


def handle_api_error(
    error: APIError,
    endpoint_name: str,
    logger: logging.Logger,
    not_found_message: Optional[str] = None,
) -> str:
    """
    Handle API errors with consistent logic for 404/not found cases.

    This helper function reduces code duplication across admin tools.

    Args:
        error: The APIError exception
        endpoint_name: Name of the endpoint for logging (e.g., "booking listing")
        logger: Logger instance for error logging
        not_found_message: Custom message for 404 errors. If None, uses default.

    Returns:
        User-friendly error message
    """
    if "404" in str(error) or "not found" in str(error).lower():
        if not_found_message:
            return not_found_message
        return (
            f"{endpoint_name.capitalize()} endpoint is not available. "
            f"This feature may require new Mobile API endpoints."
        )
    logger.error(f"Error in {endpoint_name}: {error}")
    return format_error_message(error)
