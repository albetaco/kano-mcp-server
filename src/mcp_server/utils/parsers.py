"""Natural language parsing utilities."""

import calendar
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from dateutil.relativedelta import relativedelta

# Day name to weekday number mapping (Monday=0, Sunday=6)
DAY_NAMES = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}

# Month name to number mapping
MONTH_NAMES = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
    # Short forms
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "sept": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def _normalize_date_start(dt: datetime) -> datetime:
    """Normalize datetime to start of day."""
    return dt.replace(hour=0, minute=0, second=0, microsecond=0)


def _get_next_weekday(target_weekday: int, from_date: Optional[datetime] = None) -> datetime:
    """
    Get the next occurrence of a specific weekday.

    Args:
        target_weekday: Target weekday (0=Monday, 6=Sunday)
        from_date: Starting date (defaults to today)

    Returns:
        datetime of next occurrence
    """
    if from_date is None:
        from_date = datetime.now()

    days_ahead = target_weekday - from_date.weekday()
    if days_ahead <= 0:  # Target day already happened this week
        days_ahead += 7
    return _normalize_date_start(from_date + timedelta(days=days_ahead))


def _get_this_weekday(target_weekday: int, from_date: Optional[datetime] = None) -> datetime:
    """
    Get this week's occurrence of a specific weekday.

    Args:
        target_weekday: Target weekday (0=Monday, 6=Sunday)
        from_date: Starting date (defaults to today)

    Returns:
        datetime of this week's occurrence (may be in the past)
    """
    if from_date is None:
        from_date = datetime.now()

    days_diff = target_weekday - from_date.weekday()
    return _normalize_date_start(from_date + timedelta(days=days_diff))


def _get_last_weekday(target_weekday: int, from_date: Optional[datetime] = None) -> datetime:
    """
    Get the last (previous) occurrence of a specific weekday.

    Args:
        target_weekday: Target weekday (0=Monday, 6=Sunday)
        from_date: Starting date (defaults to today)

    Returns:
        datetime of last occurrence
    """
    if from_date is None:
        from_date = datetime.now()

    days_behind = from_date.weekday() - target_weekday
    if days_behind <= 0:  # Target day is ahead this week
        days_behind += 7
    return _normalize_date_start(from_date - timedelta(days=days_behind))


def _parse_ordinal_day(text: str) -> Optional[int]:
    """
    Parse ordinal day number from text.

    Args:
        text: Text containing ordinal (e.g., "15th", "1st", "23rd")

    Returns:
        Day number or None
    """
    # Remove ordinal suffixes
    match = re.search(r"(\d{1,2})(?:st|nd|rd|th)?", text)
    if match:
        day = int(match.group(1))
        if 1 <= day <= 31:
            return day
    return None


def _parse_month_day(text: str) -> Optional[Tuple[int, int]]:
    """
    Parse month and day from natural language.

    Supports:
    - "January 15th"
    - "15th January"
    - "Jan 15"
    - "15 Jan"

    Args:
        text: Text to parse

    Returns:
        Tuple of (month, day) or None
    """
    text_lower = text.lower().strip()

    # Try "Month Day" format (January 15th, Jan 15)
    # Use word boundaries to avoid matching substrings (e.g., "may" in "maybe")
    for month_name, month_num in MONTH_NAMES.items():
        pattern = r"\b" + re.escape(month_name) + r"\b"
        month_match = re.search(pattern, text_lower)
        if month_match:
            # Extract day from the remaining text (before and after the matched month)
            before = text_lower[: month_match.start()].strip()
            after = text_lower[month_match.end() :].strip()
            remaining = (before + " " + after).strip()
            day = _parse_ordinal_day(remaining)
            if day:
                return (month_num, day)

    return None


def parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """
    Parse date string to datetime object.

    Supports:
    - Relative dates: "today", "tomorrow", "yesterday", "next week", "last month"
    - Day names: "next Saturday", "this Friday", "last Monday"
    - Natural dates: "January 15th", "15th January", "Jan 15"
    - Absolute dates: "2025-01-25", "25/01/2025", "01/25/2025"
    - ISO format: "2025-01-25T14:30:00"

    Args:
        date_str: Date string to parse

    Returns:
        datetime object or None if parsing fails
    """
    if not date_str:
        return None

    date_str = date_str.strip()
    date_lower = date_str.lower()
    now = datetime.now()

    # Simple relative dates
    if date_lower == "today":
        return _normalize_date_start(now)
    elif date_lower == "tomorrow":
        return _normalize_date_start(now + timedelta(days=1))
    elif date_lower == "yesterday":
        return _normalize_date_start(now - timedelta(days=1))
    elif date_lower == "next week":
        return _normalize_date_start(now + timedelta(weeks=1))
    elif date_lower == "last week":
        return _normalize_date_start(now - timedelta(weeks=1))
    elif date_lower == "next month":
        return _normalize_date_start(now + relativedelta(months=1))
    elif date_lower == "last month":
        return _normalize_date_start(now - relativedelta(months=1))
    elif date_lower == "next year":
        return _normalize_date_start(now + relativedelta(years=1))
    elif date_lower == "last year":
        return _normalize_date_start(now - relativedelta(years=1))

    # Day names with modifiers (next Saturday, this Friday, last Monday)
    # Use word boundary matching to avoid false positives
    for day_name, weekday_num in DAY_NAMES.items():
        # Ensure we only match whole day name words
        day_pattern = rf"\b{day_name}\b"
        if not re.search(day_pattern, date_lower):
            continue

        # Look for temporal modifiers immediately adjacent to the day name,
        # e.g. "next thursday", "this friday", "monday next", "tuesday last".
        modifier_pattern_before = rf"\b(?P<modifier>next|this|last)\s+{day_name}\b"
        modifier_pattern_after = rf"\b{day_name}\s+(?P<modifier>next|this|last)\b"

        match = re.search(modifier_pattern_before, date_lower)
        if not match:
            match = re.search(modifier_pattern_after, date_lower)

        if match:
            modifier = match.group("modifier")
            if modifier == "next":
                return _get_next_weekday(weekday_num, now)
            if modifier == "this":
                return _get_this_weekday(weekday_num, now)
            if modifier == "last":
                return _get_last_weekday(weekday_num, now)

        # Just the day name (no nearby modifier) - assume next occurrence
        return _get_next_weekday(weekday_num, now)

    # Natural dates (January 15th, 15th January)
    month_day = _parse_month_day(date_str)
    if month_day:
        month, day = month_day
        # Assume current year, but if date has passed, use next year
        year = now.year
        try:
            result = datetime(year, month, day)
            # If the date is more than a month in the past, assume next year
            if result < now - timedelta(days=30):
                result = datetime(year + 1, month, day)
            return _normalize_date_start(result)
        except ValueError:
            pass  # Invalid date (e.g., Feb 30)

    # Try ISO format
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except ValueError:
        pass

    # Try common date formats
    formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%m/%d/%Y",
        "%m-%d-%Y",
        "%B %d, %Y",
        "%d %B %Y",
        "%b %d, %Y",
        "%d %b %Y",
        "%B %d %Y",
        "%d %B, %Y",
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

    Supports:
    - "this week", "last week", "next week"
    - "this month", "last month", "next month"
    - "this year", "last year"
    - "last N days" (e.g., "last 30 days")
    - "next N days" (e.g., "next 7 days")

    Args:
        date_range_str: Date range string

    Returns:
        Dict with 'start' and 'end' datetime objects or None
    """
    if not date_range_str:
        return None

    date_range_str = date_range_str.strip().lower()
    now = datetime.now()

    # This week (Monday to Sunday)
    if date_range_str == "this week":
        start = _normalize_date_start(now - timedelta(days=now.weekday()))
        end = _normalize_date_start(start + timedelta(days=6))
        return {"start": start, "end": end}

    # Last week
    elif date_range_str == "last week":
        this_week_start = _normalize_date_start(now - timedelta(days=now.weekday()))
        start = _normalize_date_start(this_week_start - timedelta(weeks=1))
        end = _normalize_date_start(start + timedelta(days=6))
        return {"start": start, "end": end}

    # Next week
    elif date_range_str == "next week":
        this_week_start = _normalize_date_start(now - timedelta(days=now.weekday()))
        start = _normalize_date_start(this_week_start + timedelta(weeks=1))
        end = _normalize_date_start(start + timedelta(days=6))
        return {"start": start, "end": end}

    # This month
    elif date_range_str == "this month":
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_day = calendar.monthrange(now.year, now.month)[1]
        end = now.replace(day=last_day, hour=23, minute=59, second=59, microsecond=999999)
        return {"start": start, "end": end}

    # Last month
    elif date_range_str == "last month":
        first_of_this_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = first_of_this_month - timedelta(days=1)
        start = end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return {"start": start, "end": end}

    # Next month
    elif date_range_str == "next month":
        if now.month == 12:
            start = datetime(now.year + 1, 1, 1)
        else:
            start = datetime(now.year, now.month + 1, 1)
        last_day = calendar.monthrange(start.year, start.month)[1]
        end = start.replace(day=last_day, hour=23, minute=59, second=59, microsecond=999999)
        return {"start": start, "end": end}

    # This year
    elif date_range_str == "this year":
        start = datetime(now.year, 1, 1)
        end = datetime(now.year, 12, 31, 23, 59, 59, 999999)
        return {"start": start, "end": end}

    # Last year
    elif date_range_str == "last year":
        start = datetime(now.year - 1, 1, 1)
        end = datetime(now.year - 1, 12, 31, 23, 59, 59, 999999)
        return {"start": start, "end": end}

    # Last N days
    elif "last" in date_range_str and "day" in date_range_str:
        match = re.search(r"(\d+)", date_range_str)
        if match:
            days = int(match.group(1))
            start = _normalize_date_start(now - timedelta(days=days))
            end = now
            return {"start": start, "end": end}

    # Next N days
    elif "next" in date_range_str and "day" in date_range_str:
        match = re.search(r"(\d+)", date_range_str)
        if match:
            days = int(match.group(1))
            start = _normalize_date_start(now)
            end = _normalize_date_start(now + timedelta(days=days))
            return {"start": start, "end": end}

    return None


def parse_date_param(date_str: Optional[str]) -> Optional[str]:
    """
    Parse date string and return a YYYY-MM-DD string for API parameters.

    The Mobile API reads date parameters as YYYY-MM-DD. It rejects a value
    with a time part, such as 2026-11-28T00:00:00.

    This utility function reduces code duplication across admin tools.

    Args:
        date_str: Date string to parse (ISO format or natural language)

    Returns:
        YYYY-MM-DD date string, or None for an empty value

    Raises:
        ValueError: If the text cannot be read as a date. The message tells
            the user which forms work, so a tool can return it as its answer.
    """
    if not date_str:
        return None

    parsed_date = parse_date(date_str)
    if parsed_date:
        return parsed_date.date().isoformat()
    raise ValueError(
        f"Could not read the date '{date_str}'. Use YYYY-MM-DD, "
        "or a phrase such as 'today', 'yesterday' or 'last month'."
    )


def parse_price_range(text: str) -> Optional[Dict[str, Optional[float]]]:
    """
    Parse price range from natural language.

    Supports:
    - "under €100", "under 100 euros"
    - "over €50", "above 50€"
    - "€50-100", "50-100 euros", "between 50 and 100"
    - "around €75", "about 75 euros"

    Args:
        text: Text containing price information

    Returns:
        Dict with 'min' and 'max' price or None
    """
    if not text:
        return None

    text_lower = text.lower()

    # Remove currency symbols and normalize
    text_clean = re.sub(r"[€$£]", "", text_lower)
    text_clean = re.sub(r"\s*(euros?|eur)\s*", " ", text_clean)

    # Under/below/less than
    under_match = re.search(r"(?:under|below|less than|max|maximum)\s*(\d+(?:\.\d+)?)", text_clean)
    if under_match:
        return {"min": None, "max": float(under_match.group(1))}

    # Over/above/more than
    over_match = re.search(r"(?:over|above|more than|min|minimum)\s*(\d+(?:\.\d+)?)", text_clean)
    if over_match:
        return {"min": float(over_match.group(1)), "max": None}

    # Range: N-M, between N and M
    range_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:-|to|and)\s*(\d+(?:\.\d+)?)", text_clean)
    if range_match:
        min_val = float(range_match.group(1))
        max_val = float(range_match.group(2))
        return {"min": min(min_val, max_val), "max": max(min_val, max_val)}

    # Around/about (±20%)
    around_match = re.search(
        r"(?:around|about|approximately|roughly)\s*(\d+(?:\.\d+)?)", text_clean
    )
    if around_match:
        value = float(around_match.group(1))
        return {"min": value * 0.8, "max": value * 1.2}

    # Fallback: number with explicit currency context only (treat as max)
    # Require currency symbol or keyword to avoid matching unrelated numbers
    currency_number_match = re.search(
        r"(?:[€$£]\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:euros?|eur|dollars?|usd|pounds?|gbp))",
        text_lower,
    )
    if currency_number_match:
        number_str = currency_number_match.group(1) or currency_number_match.group(2)
        return {"min": None, "max": float(number_str)}

    return None


def parse_capacity(text: str) -> Optional[Dict[str, Optional[int]]]:
    """
    Parse capacity/guest count from natural language.

    Supports:
    - "for 20 guests", "20 people", "20 kids"
    - "up to 50", "at least 30"
    - "10-20 people", "between 10 and 20"
    - "small group" (5-15), "large group" (30+)

    Args:
        text: Text containing capacity information

    Returns:
        Dict with 'min' and 'max' capacity or None
    """
    if not text:
        return None

    text_lower = text.lower()

    # Named sizes (match as whole words to avoid false positives like "largely" or "smallest")
    if re.search(r"\bsmall\b", text_lower):
        return {"min": 5, "max": 15}
    elif re.search(r"\bmedium\b", text_lower):
        return {"min": 15, "max": 30}
    elif re.search(r"\blarge\b", text_lower):
        return {"min": 30, "max": None}

    # Remove common words
    text_clean = re.sub(
        r"\b(guests?|people|persons?|kids?|children|attendees?|participants?)\b", "", text_lower
    )

    # Up to / maximum
    up_to_match = re.search(r"(?:up to|max|maximum|at most)\s*(\d+)", text_clean)
    if up_to_match:
        return {"min": None, "max": int(up_to_match.group(1))}

    # At least / minimum
    at_least_match = re.search(r"(?:at least|min|minimum|more than|over)\s*(\d+)", text_clean)
    if at_least_match:
        return {"min": int(at_least_match.group(1)), "max": None}

    # Range: N-M, between N and M
    range_match = re.search(r"(\d+)\s*(?:-|to|and)\s*(\d+)", text_clean)
    if range_match:
        min_val = int(range_match.group(1))
        max_val = int(range_match.group(2))
        return {"min": min(min_val, max_val), "max": max(min_val, max_val)}

    # Just a number (exact capacity)
    number_match = re.search(r"(\d+)", text_clean)
    if number_match:
        value = int(number_match.group(1))
        return {"min": value, "max": value}

    return None


def parse_search_query(query: Optional[str]) -> Dict[str, Any]:
    """
    Parse search query string into structured filters.

    Extracts:
    - Location: "in Athens", "near Kolonaki"
    - Capacity: "for 20 guests", "up to 50 people"
    - Price: "under €100", "50-100 euros"
    - Amenities: "with pool", "has parking"
    - Date: "on Saturday", "next week"

    Args:
        query: Search query string

    Returns:
        Dict with parsed search parameters
    """
    if not query:
        return {}

    result: Dict[str, Any] = {}
    query_lower = query.lower()
    remaining_query = query

    # Extract location
    # First try specific pattern with ending keywords
    location_match = re.search(
        r"(?:in|at|near|around)\s+([A-Za-zΑ-Ωα-ω\s]+?)(?:\s+(?:with|for|under|over|on|next))",
        query,
        re.IGNORECASE,
    )
    if not location_match:
        # Try pattern that captures until end of string (allow multiple words)
        location_match = re.search(
            r"(?:in|at|near|around)\s+([A-Za-zΑ-Ωα-ω]+(?:\s+[A-Za-zΑ-Ωα-ω]+)*)\s*$",
            query,
            re.IGNORECASE,
        )
    if location_match:
        location = location_match.group(1).strip()
        if location and len(location) > 1:
            result["location"] = location
            remaining_query = remaining_query.replace(location_match.group(0), " ")

    # Extract capacity
    capacity_patterns = [
        r"(?:for|with)\s+(\d+(?:\s*-\s*\d+)?)\s*(?:guests?|people|persons?|kids?|children)?",
        r"(?:up to|at least|max|min)\s+(\d+)\s*(?:guests?|people|persons?)?",
        r"(\d+)\s*(?:guests?|people|persons?|kids?)",
        r"(small|medium|large)\s*(?:group|party|event)?",
    ]
    for pattern in capacity_patterns:
        match = re.search(pattern, query_lower)
        if match:
            capacity = parse_capacity(match.group(0))
            if capacity:
                result["capacity"] = capacity
                remaining_query = re.sub(pattern, " ", remaining_query, flags=re.IGNORECASE)
                break

    # Extract price range
    price_patterns = [
        r"(?:under|below|less than|over|above|more than)\s*[€$£]?\s*\d+(?:\.\d+)?\s*(?:euros?|eur)?",
        r"[€$£]?\s*\d+(?:\.\d+)?\s*(?:-|to)\s*[€$£]?\s*\d+(?:\.\d+)?\s*(?:euros?|eur)?",
        r"(?:around|about)\s*[€$£]?\s*\d+(?:\.\d+)?\s*(?:euros?|eur)?",
        r"budget\s+(?:of\s+)?[€$£]?\s*\d+(?:\.\d+)?",
    ]
    for pattern in price_patterns:
        match = re.search(pattern, query_lower)
        if match:
            price = parse_price_range(match.group(0))
            if price:
                result["price_range"] = price
                remaining_query = re.sub(pattern, " ", remaining_query, flags=re.IGNORECASE)
                break

    # Extract amenities (use word boundaries to avoid false positives like "pool" in "Liverpool")
    amenity_keywords = {
        "pool": ["pool", "swimming"],
        "parking": ["parking", "car park"],
        "outdoor": ["outdoor", "garden", "terrace", "balcony"],
        "indoor": ["indoor", "inside"],
        "catering": ["catering", "food", "buffet"],
        "music": ["music", "dj", "sound system"],
        "playground": ["playground", "play area", "kids area"],
        "wifi": ["wifi", "wi-fi", "internet"],
        "ac": ["air conditioning", "a/c", "ac", "climate control"],
        "accessible": ["wheelchair", "accessible", "disability"],
    }
    amenities = []
    for amenity, keywords in amenity_keywords.items():
        for keyword in keywords:
            pattern = r"\b" + re.escape(keyword.lower()) + r"\b"
            if re.search(pattern, query_lower):
                amenities.append(amenity)
                break
    if amenities:
        result["amenities"] = list(set(amenities))

    # Extract date
    date_patterns = [
        r"(?:on|for|next|this|last)\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
        r"(?:on|for)\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d+(?:st|nd|rd|th)?",
        r"(?:next|this|last)\s+(?:week|month|year)",
        r"(?:today|tomorrow|yesterday)",
    ]
    for pattern in date_patterns:
        match = re.search(pattern, query_lower)
        if match:
            parsed_date = parse_date(match.group(0))
            if parsed_date:
                result["date"] = parsed_date
                remaining_query = re.sub(pattern, " ", remaining_query, flags=re.IGNORECASE)
                break

    # Clean up remaining query as keywords
    remaining_query = re.sub(r"\s+", " ", remaining_query).strip()
    # Remove common words
    stop_words = {"with", "for", "in", "at", "near", "and", "or", "the", "a", "an"}
    keywords = [w for w in remaining_query.split() if w.lower() not in stop_words and len(w) > 1]
    if keywords:
        result["keywords"] = " ".join(keywords)

    # Store original query
    result["original_query"] = query

    return result


def detect_query_ambiguity(query: str) -> List[str]:
    """
    Detect potential ambiguities in a search query.

    Returns a list of clarification questions if the query is ambiguous.

    Args:
        query: Search query to analyze

    Returns:
        List of clarification questions (empty if query is clear)
    """
    if not query:
        return []

    clarifications = []
    query_lower = query.lower()
    parsed = parse_search_query(query)

    # No location specified
    if "location" not in parsed and "venue" not in query_lower:
        clarifications.append("Which area or neighborhood are you looking for?")

    # No date specified for availability queries
    if "date" not in parsed and any(
        word in query_lower for word in ["available", "book", "reserve", "availability"]
    ):
        clarifications.append("What date are you looking to book?")

    # No capacity for booking queries
    if "capacity" not in parsed and any(
        word in query_lower for word in ["party", "event", "celebration", "book"]
    ):
        clarifications.append("How many guests are you expecting?")

    # Ambiguous date reference (use word boundaries to avoid false positives)
    ambiguous_dates_pattern = re.compile(r"\b(weekend|sometime|soon|later)\b")
    if ambiguous_dates_pattern.search(query_lower):
        clarifications.append("Could you specify a more exact date or date range?")

    return clarifications


def suggest_alternatives(query: str, results_count: int) -> List[str]:
    """
    Suggest alternative searches based on query and results.

    Args:
        query: Original search query
        results_count: Number of results found

    Returns:
        List of alternative search suggestions
    """
    suggestions = []
    parsed = parse_search_query(query)

    if results_count == 0:
        # No results - suggest relaxing filters
        if "price_range" in parsed:
            suggestions.append("Try searching without a price filter")
        if "capacity" in parsed:
            capacity = parsed["capacity"]
            if capacity.get("min"):
                suggestions.append(
                    f"Try searching for smaller capacity (under {capacity['min']} guests)"
                )
            if capacity.get("max"):
                suggestions.append(
                    f"Try searching for larger capacity (over {capacity['max']} guests)"
                )
        if "location" in parsed:
            suggestions.append("Try searching in nearby areas")
        if "amenities" in parsed:
            suggestions.append("Try searching without specific amenity requirements")

    elif results_count > 50:
        # Too many results - suggest adding filters
        if "location" not in parsed:
            suggestions.append("Add a location to narrow down results")
        if "date" not in parsed:
            suggestions.append("Specify a date to see availability")
        if "capacity" not in parsed:
            suggestions.append("Add guest count to filter by capacity")
        if "price_range" not in parsed:
            suggestions.append("Add a budget range to filter results")

    return suggestions
