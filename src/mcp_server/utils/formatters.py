"""Response formatting utilities."""

from typing import Any, Dict, List, Optional


def format_user(user_data: Dict[str, Any]) -> str:
    """
    Format user data for display.

    Args:
        user_data: User data dictionary

    Returns:
        Formatted user string
    """
    lines = []
    lines.append(f"**User:** {user_data.get('email', 'N/A')}")

    if "first_name" in user_data or "last_name" in user_data:
        name = f"{user_data.get('first_name', '')} {user_data.get('last_name', '')}".strip()
        if name:
            lines.append(f"**Name:** {name}")

    if "roles" in user_data:
        roles = user_data["roles"]
        role_list = []
        if roles.get("is_manager"):
            role_list.append("Manager")
        if roles.get("is_partner"):
            role_list.append("Partner")
        if role_list:
            lines.append(f"**Roles:** {', '.join(role_list)}")

    if "date_joined" in user_data:
        lines.append(f"**Joined:** {user_data['date_joined']}")

    return "\n".join(lines)


def format_user_list(users: List[Dict[str, Any]]) -> str:
    """
    Format list of users for display.

    Args:
        users: List of user dictionaries

    Returns:
        Formatted users string
    """
    if not users:
        return "No users found."

    lines = []
    for i, user in enumerate(users, 1):
        lines.append(f"{i}. {user.get('email', 'N/A')}")
        if "first_name" in user or "last_name" in user:
            name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
            if name:
                lines.append(f"   Name: {name}")

    return "\n".join(lines)


def format_venue(venue_data: Dict[str, Any]) -> str:
    """
    Format venue data for display.

    Args:
        venue_data: Venue data dictionary

    Returns:
        Formatted venue string
    """
    lines = []
    lines.append(f"**Venue:** {venue_data.get('name', 'N/A')}")

    if "address" in venue_data:
        lines.append(f"**Address:** {venue_data['address']}")

    if "slug" in venue_data:
        lines.append(f"**Slug:** {venue_data['slug']}")

    return "\n".join(lines)


def format_venue_list(venues: List[Dict[str, Any]]) -> str:
    """
    Format list of venues for display.

    Args:
        venues: List of venue dictionaries

    Returns:
        Formatted venues string
    """
    if not venues:
        return "No venues found."

    lines = []
    for i, venue in enumerate(venues, 1):
        lines.append(f"{i}. {venue.get('name', 'N/A')}")
        if "address" in venue:
            lines.append(f"   Address: {venue['address']}")

    return "\n".join(lines)


def format_booking(booking_data: Dict[str, Any]) -> str:
    """
    Format booking data for display.

    Args:
        booking_data: Booking data dictionary

    Returns:
        Formatted booking string
    """
    lines = []
    lines.append(f"**Booking ID:** {booking_data.get('id', 'N/A')}")

    if "venue" in booking_data:
        venue = booking_data["venue"]
        if isinstance(venue, dict):
            lines.append(f"**Venue:** {venue.get('name', 'N/A')}")
        else:
            lines.append(f"**Venue:** {venue}")

    if "start_time" in booking_data:
        lines.append(f"**Start Time:** {booking_data['start_time']}")

    if "end_time" in booking_data:
        lines.append(f"**End Time:** {booking_data['end_time']}")

    if "status" in booking_data:
        lines.append(f"**Status:** {booking_data['status']}")

    return "\n".join(lines)


def format_booking_list(bookings: List[Dict[str, Any]]) -> str:
    """
    Format list of bookings for display.

    Args:
        bookings: List of booking dictionaries

    Returns:
        Formatted bookings string
    """
    if not bookings:
        return "No bookings found."

    lines = []
    for i, booking in enumerate(bookings, 1):
        venue_name = "N/A"
        if "venue" in booking:
            venue = booking["venue"]
            if isinstance(venue, dict):
                venue_name = venue.get("name", "N/A")
            else:
                venue_name = str(venue)

        lines.append(f"{i}. Booking #{booking.get('id', 'N/A')} - {venue_name}")
        if "start_time" in booking:
            lines.append(f"   Start: {booking['start_time']}")
        if "status" in booking:
            lines.append(f"   Status: {booking['status']}")

    return "\n".join(lines)


def format_statistics(stats: Dict[str, Any]) -> str:
    """
    Format statistics data for display.

    Args:
        stats: Statistics dictionary

    Returns:
        Formatted statistics string
    """
    lines = []
    for key, value in stats.items():
        # Format key name (convert snake_case to Title Case)
        formatted_key = key.replace("_", " ").title()
        lines.append(f"**{formatted_key}:** {value}")

    return "\n".join(lines) if lines else "No statistics available."


def format_error_message(error: Exception) -> str:
    """
    Format error message for user-friendly display.

    Args:
        error: Exception object

    Returns:
        Formatted error message
    """
    error_type = type(error).__name__
    error_msg = str(error)

    if "Permission" in error_type or "permission" in error_msg.lower():
        return "Access denied. You don't have permission to perform this action."
    elif "NotFound" in error_type or "not found" in error_msg.lower():
        return "The requested resource was not found."
    elif "Authentication" in error_type or "authentication" in error_msg.lower():
        return "Authentication failed. Please check your credentials."
    else:
        return f"An error occurred: {error_msg}"
