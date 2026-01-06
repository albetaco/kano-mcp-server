"""Response formatting utilities."""

from datetime import datetime
from typing import Any, Dict, List, Optional

# Default limits for truncation
DEFAULT_MAX_ITEMS = 10
DEFAULT_MAX_CHARS = 2000


def truncate_text(text: str, max_chars: int = DEFAULT_MAX_CHARS, suffix: str = "...") -> str:
    """
    Truncate text to maximum character length.

    Args:
        text: Text to truncate
        max_chars: Maximum characters allowed
        suffix: Suffix to add when truncated

    Returns:
        Truncated text
    """
    # If the text already fits, return it unchanged.
    if len(text) <= max_chars:
        return text

    # If no characters are allowed, return an empty string.
    if max_chars <= 0:
        return ""

    # If the suffix is longer than or equal to the limit, return a truncated suffix.
    if len(suffix) >= max_chars:
        return suffix[:max_chars]

    visible_len = max_chars - len(suffix)
    return text[:visible_len] + suffix


def format_datetime(dt: Optional[datetime], format_str: str = "%B %d, %Y at %H:%M") -> str:
    """
    Format datetime object to human-readable string.

    Args:
        dt: datetime object, ISO format string, or None
        format_str: strftime format string

    Returns:
        Formatted date string or "N/A"
    """
    if dt is None:
        return "N/A"
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except ValueError:
            return dt
    return dt.strftime(format_str)


def format_date(dt: Optional[datetime], format_str: str = "%B %d, %Y") -> str:
    """
    Format datetime object to date-only string.

    Args:
        dt: datetime object, ISO format string, or None
        format_str: strftime format string

    Returns:
        Formatted date string or "N/A"
    """
    return format_datetime(dt, format_str)


def format_currency(amount: Optional[float], currency: str = "€") -> str:
    """
    Format amount as currency.

    Args:
        amount: Amount to format
        currency: Currency symbol

    Returns:
        Formatted currency string
    """
    if amount is None:
        return "N/A"
    return f"{currency}{amount:,.2f}"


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

    if "phone" in user_data and user_data["phone"]:
        lines.append(f"**Phone:** {user_data['phone']}")

    if "roles" in user_data:
        roles = user_data["roles"]
        role_list = []
        if roles.get("is_staff") or roles.get("is_superuser") or roles.get("is_admin"):
            role_list.append("Admin")
        if roles.get("is_manager"):
            role_list.append("Manager")
        if roles.get("is_partner"):
            role_list.append("Partner")
        if role_list:
            lines.append(f"**Roles:** {', '.join(role_list)}")

    if "date_joined" in user_data:
        lines.append(f"**Joined:** {user_data['date_joined']}")

    return "\n".join(lines)


def format_user_list(
    users: List[Dict[str, Any]],
    max_items: int = DEFAULT_MAX_ITEMS,
    show_pagination: bool = True,
    total_count: Optional[int] = None,
) -> str:
    """
    Format list of users for display with pagination hints.

    Args:
        users: List of user dictionaries
        max_items: Maximum items to display
        show_pagination: Whether to show pagination info
        total_count: Total number of items (for pagination)

    Returns:
        Formatted users string
    """
    if not users:
        return "No users found."

    total = total_count or len(users)
    displayed = users[:max_items]

    lines = []
    for i, user in enumerate(displayed, 1):
        email = user.get("email", "N/A")
        name_parts = []
        if user.get("first_name"):
            name_parts.append(user["first_name"])
        if user.get("last_name"):
            name_parts.append(user["last_name"])
        name = " ".join(name_parts) if name_parts else None

        if name:
            lines.append(f"{i}. **{email}** ({name})")
        else:
            lines.append(f"{i}. **{email}**")

    if show_pagination and total > len(displayed):
        lines.append("")
        lines.append(f"*Showing {len(displayed)} of {total} users*")
        lines.append("_Use pagination parameters to see more results_")

    return "\n".join(lines)


def format_venue(venue_data: Dict[str, Any], detailed: bool = False) -> str:
    """
    Format venue data for display.

    Args:
        venue_data: Venue data dictionary
        detailed: Whether to show detailed information

    Returns:
        Formatted venue string
    """
    lines = []
    lines.append(f"**{venue_data.get('name', 'N/A')}**")

    if "address" in venue_data:
        lines.append(f"📍 {venue_data['address']}")

    if detailed:
        if "slug" in venue_data:
            lines.append(f"Slug: `{venue_data['slug']}`")

        if "capacity" in venue_data:
            cap = venue_data["capacity"]
            if isinstance(cap, dict):
                min_cap = cap.get("min", "N/A")
                max_cap = cap.get("max", "N/A")
                lines.append(f"👥 Capacity: {min_cap}-{max_cap} guests")
            else:
                lines.append(f"👥 Capacity: {cap} guests")

        if "price_range" in venue_data:
            price = venue_data["price_range"]
            if isinstance(price, dict):
                min_price = format_currency(price.get("min"))
                max_price = format_currency(price.get("max"))
                lines.append(f"💰 Price: {min_price} - {max_price}")

        if "amenities" in venue_data and venue_data["amenities"]:
            amenities = venue_data["amenities"]
            if isinstance(amenities, list):
                lines.append(f"✨ Amenities: {', '.join(amenities)}")

        if "rating" in venue_data:
            rating = venue_data["rating"]
            stars = "⭐" * int(rating)
            lines.append(f"Rating: {stars} ({rating})")

    return "\n".join(lines)


def format_venue_list(
    venues: List[Dict[str, Any]],
    max_items: int = DEFAULT_MAX_ITEMS,
    show_pagination: bool = True,
    total_count: Optional[int] = None,
) -> str:
    """
    Format list of venues for display with pagination hints.

    Args:
        venues: List of venue dictionaries
        max_items: Maximum items to display
        show_pagination: Whether to show pagination info
        total_count: Total number of items (for pagination)

    Returns:
        Formatted venues string
    """
    if not venues:
        return "No venues found."

    total = total_count or len(venues)
    displayed = venues[:max_items]

    lines = []
    for i, venue in enumerate(displayed, 1):
        name = venue.get("name", "N/A")
        address = venue.get("address", "")
        lines.append(f"{i}. **{name}**")
        if address:
            lines.append(f"   📍 {address}")
        if venue.get("capacity"):
            lines.append(f"   👥 {venue['capacity']} guests")

    if show_pagination and total > len(displayed):
        lines.append("")
        lines.append(f"*Showing {len(displayed)} of {total} venues*")
        lines.append("_Use pagination parameters to see more results_")

    return "\n".join(lines)


def format_booking(booking_data: Dict[str, Any], detailed: bool = False) -> str:
    """
    Format booking data for display.

    Args:
        booking_data: Booking data dictionary
        detailed: Whether to show detailed information

    Returns:
        Formatted booking string
    """
    lines = []

    booking_id = booking_data.get("id", booking_data.get("uuid", "N/A"))
    status = booking_data.get("status", "unknown")
    status_emoji = {
        "confirmed": "✅",
        "pending": "⏳",
        "cancelled": "❌",
        "completed": "✔️",
    }.get(status.lower(), "📋")

    lines.append(f"**Booking #{booking_id}** {status_emoji} {status.title()}")

    if "venue" in booking_data:
        venue = booking_data["venue"]
        if isinstance(venue, dict):
            lines.append(f"🏢 **Venue:** {venue.get('name', 'N/A')}")
        else:
            lines.append(f"🏢 **Venue:** {venue}")

    if "event_date" in booking_data:
        lines.append(f"📅 **Date:** {booking_data['event_date']}")
    elif "start_time" in booking_data:
        lines.append(f"📅 **Start:** {booking_data['start_time']}")

    if "end_time" in booking_data:
        lines.append(f"⏰ **End:** {booking_data['end_time']}")

    if detailed:
        if "guest_count" in booking_data:
            lines.append(f"👥 **Guests:** {booking_data['guest_count']}")

        if "total_price" in booking_data:
            price = booking_data["total_price"]
            lines.append(f"💰 **Total:** {format_currency(price)}")

        if "customer" in booking_data:
            customer = booking_data["customer"]
            if isinstance(customer, dict):
                customer_name = (
                    f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip()
                )
                if customer_name:
                    lines.append(f"👤 **Customer:** {customer_name}")
                if customer.get("email"):
                    lines.append(f"📧 **Email:** {customer['email']}")

        if "notes" in booking_data and booking_data["notes"]:
            lines.append(f"📝 **Notes:** {truncate_text(booking_data['notes'], 200)}")

    return "\n".join(lines)


def format_booking_list(
    bookings: List[Dict[str, Any]],
    max_items: int = DEFAULT_MAX_ITEMS,
    show_pagination: bool = True,
    total_count: Optional[int] = None,
) -> str:
    """
    Format list of bookings for display with pagination hints.

    Args:
        bookings: List of booking dictionaries
        max_items: Maximum items to display
        show_pagination: Whether to show pagination info
        total_count: Total number of items (for pagination)

    Returns:
        Formatted bookings string
    """
    if not bookings:
        return "No bookings found."

    total = total_count or len(bookings)
    displayed = bookings[:max_items]

    lines = []
    for i, booking in enumerate(displayed, 1):
        booking_id = booking.get("id", booking.get("uuid", "N/A"))
        status = booking.get("status", "unknown")
        status_emoji = {
            "confirmed": "✅",
            "pending": "⏳",
            "cancelled": "❌",
            "completed": "✔️",
        }.get(status.lower(), "📋")

        venue_name = "N/A"
        if "venue" in booking:
            venue = booking["venue"]
            if isinstance(venue, dict):
                venue_name = venue.get("name", "N/A")
            else:
                venue_name = str(venue)

        lines.append(f"{i}. {status_emoji} **Booking #{booking_id}** - {venue_name}")
        if "event_date" in booking:
            lines.append(f"   📅 {booking['event_date']}")
        elif "start_time" in booking:
            lines.append(f"   📅 {booking['start_time']}")

    if show_pagination and total > len(displayed):
        lines.append("")
        lines.append(f"*Showing {len(displayed)} of {total} bookings*")
        lines.append("_Use pagination parameters to see more results_")

    return "\n".join(lines)


def format_statistics(stats: Dict[str, Any], title: Optional[str] = None) -> str:
    """
    Format statistics data for display.

    Args:
        stats: Statistics dictionary
        title: Optional title for the statistics section

    Returns:
        Formatted statistics string
    """
    if not stats:
        return "No statistics available."

    lines = []
    if title:
        lines.append(f"## {title}")
        lines.append("")

    for key, value in stats.items():
        # Format key name (convert snake_case to Title Case)
        formatted_key = key.replace("_", " ").title()

        # Format value based on type
        if isinstance(value, float):
            if "percent" in key.lower() or "rate" in key.lower():
                formatted_value = f"{value:.1f}%"
            elif "revenue" in key.lower() or "price" in key.lower() or "amount" in key.lower():
                formatted_value = format_currency(value)
            else:
                formatted_value = f"{value:,.2f}"
        elif isinstance(value, int):
            formatted_value = f"{value:,}"
        else:
            formatted_value = str(value)

        lines.append(f"• **{formatted_key}:** {formatted_value}")

    return "\n".join(lines)


def format_quote_request(quote: Dict[str, Any], detailed: bool = False) -> str:
    """
    Format quote request for display.

    Args:
        quote: Quote request dictionary
        detailed: Whether to show detailed information

    Returns:
        Formatted quote request string
    """
    lines = []

    quote_id = quote.get("id", quote.get("uuid", "N/A"))
    status = quote.get("status", "unknown")
    status_emoji = {
        "pending": "⏳",
        "responded": "💬",
        "accepted": "✅",
        "declined": "❌",
        "expired": "⌛",
    }.get(status.lower(), "📋")

    lines.append(f"**Quote #{quote_id}** {status_emoji} {status.title()}")

    if "service_name" in quote or "service" in quote:
        service = quote.get("service_name") or quote.get("service", {}).get("name", "N/A")
        lines.append(f"🎯 **Service:** {service}")

    if "event_date" in quote:
        lines.append(f"📅 **Event Date:** {quote['event_date']}")

    if detailed:
        if "guest_count" in quote:
            lines.append(f"👥 **Guests:** {quote['guest_count']}")

        if "budget" in quote:
            lines.append(f"💰 **Budget:** {format_currency(quote['budget'])}")

        if "message" in quote and quote["message"]:
            lines.append(f"📝 **Message:** {truncate_text(quote['message'], 200)}")

        if "customer" in quote:
            customer = quote["customer"]
            if isinstance(customer, dict):
                customer_name = (
                    f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip()
                )
                if customer_name:
                    lines.append(f"👤 **Customer:** {customer_name}")

    return "\n".join(lines)


def format_service(service: Dict[str, Any], detailed: bool = False) -> str:
    """
    Format service for display.

    Args:
        service: Service dictionary
        detailed: Whether to show detailed information

    Returns:
        Formatted service string
    """
    lines = []

    name = service.get("name", "N/A")
    lines.append(f"**{name}**")

    if "description" in service and service["description"]:
        desc = truncate_text(service["description"], 150)
        lines.append(f"_{desc}_")

    if "base_price" in service:
        lines.append(f"💰 Starting at {format_currency(service['base_price'])}")

    if detailed:
        if "pricing_model" in service:
            lines.append(f"📊 Pricing: {service['pricing_model']}")

        if "is_active" in service:
            status = "✅ Active" if service["is_active"] else "❌ Inactive"
            lines.append(f"Status: {status}")

    return "\n".join(lines)


def format_notification(notification: Dict[str, Any]) -> str:
    """
    Format notification for display.

    Args:
        notification: Notification dictionary

    Returns:
        Formatted notification string
    """
    read_status = "📬" if notification.get("is_read") else "📩"
    title = notification.get("title", "Notification")
    message = notification.get("message", "")

    lines = [
        f"{read_status} **{title}**",
    ]

    if message:
        lines.append(truncate_text(message, 200))

    if "created_at" in notification:
        lines.append(f"_Received: {notification['created_at']}_")

    return "\n".join(lines)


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
        return "🚫 Access denied. You don't have permission to perform this action."
    elif "NotFound" in error_type or "not found" in error_msg.lower():
        return "🔍 The requested resource was not found."
    elif "Authentication" in error_type or "authentication" in error_msg.lower():
        return "🔐 Authentication failed. Please check your credentials."
    elif "Validation" in error_type or "invalid" in error_msg.lower():
        return f"⚠️ Invalid input: {error_msg}"
    elif "Timeout" in error_type or "timeout" in error_msg.lower():
        return "⏰ The request timed out. Please try again later."
    else:
        return f"❌ An error occurred: {error_msg}"


def format_response_with_actions(
    main_content: str,
    actions: Optional[List[str]] = None,
    clarifications: Optional[List[str]] = None,
    suggestions: Optional[List[str]] = None,
) -> str:
    """
    Format a response with actionable follow-up suggestions.

    Args:
        main_content: The main response content
        actions: List of available actions the user can take
        clarifications: List of clarification questions (for ambiguous queries)
        suggestions: List of alternative search suggestions

    Returns:
        Formatted response with action hints
    """
    sections = [main_content]

    if clarifications:
        sections.append("")
        sections.append("---")
        sections.append("**ℹ️ Need more information:**")
        for q in clarifications:
            sections.append(f"• {q}")

    if suggestions:
        sections.append("")
        sections.append("---")
        sections.append("**💡 Suggestions:**")
        for s in suggestions:
            sections.append(f"• {s}")

    if actions:
        sections.append("")
        sections.append("---")
        sections.append("**🎯 What would you like to do?**")
        for action in actions:
            sections.append(f"• {action}")

    return "\n".join(sections)


def format_availability_slots(
    slots: List[Dict[str, Any]],
    venue_name: Optional[str] = None,
    date: Optional[str] = None,
) -> str:
    """
    Format availability slots for display.

    Args:
        slots: List of availability slot dictionaries
        venue_name: Name of the venue
        date: Date for the availability

    Returns:
        Formatted availability string
    """
    if not slots:
        return "No available time slots found."

    lines = []

    if venue_name:
        lines.append(f"**Available slots at {venue_name}**")
    else:
        lines.append("**Available Time Slots**")

    if date:
        lines.append(f"📅 {date}")

    lines.append("")

    for slot in slots:
        start = slot.get("start_time", "N/A")
        end = slot.get("end_time", "N/A")
        price = slot.get("price")

        slot_line = f"• {start} - {end}"
        if price:
            slot_line += f" ({format_currency(price)})"
        lines.append(slot_line)

    return "\n".join(lines)


def format_calendar_event(event: Dict[str, Any]) -> str:
    """
    Format calendar event for display.

    Args:
        event: Calendar event dictionary

    Returns:
        Formatted calendar event string
    """
    event_type = event.get("type", "event")
    type_emoji = {
        "booking": "📅",
        "closure": "🚫",
        "holiday": "🎉",
        "maintenance": "🔧",
    }.get(event_type.lower(), "📌")

    title = event.get("title", event.get("name", "Event"))
    start = event.get("start", event.get("start_time", ""))
    end = event.get("end", event.get("end_time", ""))

    lines = [f"{type_emoji} **{title}**"]

    if start:
        lines.append(f"   Start: {start}")
    if end:
        lines.append(f"   End: {end}")

    return "\n".join(lines)
