"""Natural language parsing utilities."""

import re
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from dateutil.relativedelta import relativedelta


def parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """
    Parse date string to datetime object.

    Supports:
    - Relative dates: "tomorrow", "next week", "last month"
    - Absolute dates: "January 25th", "2025-01-25", "2025-01-25T14:30:00"
    - Date ranges: "this month", "last 30 days"

    Args:
        date_str: Date string to parse

    Returns:
        datetime object or None if parsing fails
    """
    if not date_str:
        return None

    date_str = date_str.strip().lower()

    # Relative dates
    now = datetime.now()
    if date_str == "today":
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif date_str == "tomorrow":
        return (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif date_str == "yesterday":
        return (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif date_str == "next week":
        return (now + timedelta(weeks=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif date_str == "last week":
        return (now - timedelta(weeks=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif date_str == "next month":
        return (now + relativedelta(months=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif date_str == "last month":
        return (now - relativedelta(months=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    # Try ISO format
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except ValueError:
        pass

    # Try common date formats
    formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%B %d, %Y",
        "%d %B %Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    return None


def parse_date_range(date_range_str: Optional[str]) -> Optional[Dict[str, datetime]]:
    """
    Parse date range string.

    Args:
        date_range_str: Date range string (e.g., "last 30 days", "this month")

    Returns:
        Dict with 'start' and 'end' datetime objects or None
    """
    if not date_range_str:
        return None

    date_range_str = date_range_str.strip().lower()
    now = datetime.now()

    if date_range_str == "this month":
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = now
        return {"start": start, "end": end}
    elif date_range_str == "last month":
        # First day of last month
        if now.month == 1:
            start = now.replace(
                year=now.year - 1, month=12, day=1, hour=0, minute=0, second=0, microsecond=0
            )
        else:
            start = now.replace(
                month=now.month - 1, day=1, hour=0, minute=0, second=0, microsecond=0
            )
        # Last day of last month
        end = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
        return {"start": start, "end": end}
    elif "last" in date_range_str and "days" in date_range_str:
        # Extract number of days
        match = re.search(r"(\d+)", date_range_str)
        if match:
            days = int(match.group(1))
            start = (now - timedelta(days=days)).replace(hour=0, minute=0, second=0, microsecond=0)
            end = now
            return {"start": start, "end": end}

    return None


def parse_date_param(date_str: Optional[str]) -> Optional[str]:
    """
    Parse date string and return ISO format string for API parameters.

    This utility function reduces code duplication across admin tools.

    Args:
        date_str: Date string to parse (ISO format or natural language)

    Returns:
        ISO format date string or None if parsing fails
    """
    if not date_str:
        return None

    parsed_date = parse_date(date_str)
    if parsed_date:
        return parsed_date.isoformat()
    return date_str  # Return original if parsing fails


def parse_search_query(query: Optional[str]) -> Dict[str, Any]:
    """
    Parse search query string into structured filters.

    Args:
        query: Search query string

    Returns:
        Dict with parsed search parameters
    """
    if not query:
        return {}

    result = {}
    query_lower = query.lower()

    # Extract location
    location_patterns = ["in ", "at ", "near "]
    for pattern in location_patterns:
        if pattern in query_lower:
            parts = query.split(pattern, 1)
            if len(parts) > 1:
                result["location"] = parts[1].strip()
                break

    # Extract other keywords
    result["keywords"] = query

    return result
