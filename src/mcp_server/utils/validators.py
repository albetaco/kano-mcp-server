"""Input validation utilities."""

import re
from typing import Any, Dict, Optional


def validate_email(email: Optional[str]) -> bool:
    """
    Validate email address format.

    Args:
        email: Email address string

    Returns:
        True if valid, False otherwise
    """
    if not email:
        return False

    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_date_range(start_date: Optional[str], end_date: Optional[str]) -> bool:
    """
    Validate that start_date is before end_date.

    Args:
        start_date: Start date string
        end_date: End date string

    Returns:
        True if valid, False otherwise
    """
    if not start_date or not end_date:
        return True  # If either is missing, let the parser handle it

    from mcp_server.utils.parsers import parse_date

    start = parse_date(start_date)
    end = parse_date(end_date)

    if start and end:
        return start <= end

    return True  # If parsing fails, let the API handle validation


def validate_pagination_params(page: Optional[int], page_size: Optional[int]) -> Dict[str, Any]:
    """
    Validate and normalize pagination parameters.

    Args:
        page: Page number
        page_size: Page size

    Returns:
        Dict with validated pagination params
    """
    result = {}

    if page is not None:
        if page < 1:
            raise ValueError("Page number must be >= 1")
        result["page"] = page

    if page_size is not None:
        if page_size < 1 or page_size > 100:
            raise ValueError("Page size must be between 1 and 100")
        result["page_size"] = page_size

    return result
