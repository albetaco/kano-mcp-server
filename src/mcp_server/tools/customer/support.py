"""Customer support and information tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_faq_answers(
    ctx: Context,
    question: Optional[str] = None,
    category: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get answers to frequently asked questions (booking, payment, cancellation, etc.).

    Use when the user has a support question (e.g. "How do I cancel?",
    "What's the refund policy?"). Requires authentication. question:
    free-text search; category: booking, payment, cancellation, venues, etc.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        question: Search for specific question or topic (optional)
        category: Filter by category (booking, payment, cancellation, venues, etc.) (optional)

    Returns:
        Relevant FAQ answers

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params = {}
        if question:
            params["search"] = question
        if category:
            params["category"] = category

        response = await api_client.get("/faq/", params=params)
        faqs = response.data.get("results", response.data.get("faqs", []))

        if not faqs:
            # Return built-in FAQs if endpoint doesn't return results
            return format_builtin_faqs(question, category)

        return format_faq_list(faqs, question, category)
    except APIError as e:
        # If FAQ endpoint doesn't exist, return built-in FAQs
        if "404" in str(e):
            return format_builtin_faqs(question, category)
        return handle_api_error(e, "FAQ retrieval", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_faq_answers: {e}")
        return format_builtin_faqs(question, category)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_contact_information(
    ctx: Context,
    topic: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get contact information for support (email, phone, how to get help).

    Use when the user wants to reach support or ask "How do I contact
    you?" Requires authentication. topic: booking, payment, technical,
    etc., to get topic-specific contact details.

    Args:
        ctx: FastMCP context (injected by FastMCP)
        topic: Specific topic for assistance (booking, payment, technical, etc.) (optional)

    Returns:
        Relevant contact information

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        params = {}
        if topic:
            params["topic"] = topic

        response = await api_client.get("/contact/", params=params)
        contact_info = response.data

        return format_contact_info(contact_info, topic)
    except APIError as e:
        # If endpoint doesn't exist, return built-in contact info
        if "404" in str(e):
            return format_builtin_contact_info(topic)
        return handle_api_error(e, "contact information", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_contact_information: {e}")
        return format_builtin_contact_info(topic)


@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def get_platform_information(
    ctx: Context,
    section: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Get platform information and policies (about, terms, privacy, cancellation, refund).

    Use when the user asks about the platform, terms of use, privacy
    policy, or cancellation/refund rules. Requires authentication.
    section: about, terms, privacy, cancellation, refund (optional).

    Args:
        ctx: FastMCP context (injected by FastMCP)
        section: Specific section (about, terms, privacy, cancellation, refund) (optional)

    Returns:
        Requested platform information

    Raises:
        PermissionError: If user is not authenticated
    """
    try:
        if section:
            response = await api_client.get(f"/info/{section}/")
        else:
            response = await api_client.get("/info/")

        info = response.data

        return format_platform_info(info, section)
    except APIError as e:
        # If endpoint doesn't exist, return built-in info
        if "404" in str(e):
            return format_builtin_platform_info(section)
        return handle_api_error(e, "platform information", logger)
    except Exception as e:
        logger.error(f"Unexpected error in get_platform_information: {e}")
        return format_builtin_platform_info(section)


# Helper formatters


def format_faq_list(
    faqs: List[Dict[str, Any]], question: Optional[str], category: Optional[str]
) -> str:
    """Format FAQ list for display."""
    lines = ["**Frequently Asked Questions**"]

    if question:
        lines.append(f"*Search: {question}*")
    if category:
        lines.append(f"*Category: {category}*")

    lines.append("")

    for i, faq in enumerate(faqs, 1):
        q = faq.get("question", "")
        a = faq.get("answer", "")

        lines.append(f"**{i}. {q}**")
        lines.append(f"{a}\n")

    return "\n".join(lines)


def format_builtin_faqs(question: Optional[str], category: Optional[str]) -> str:
    """Format built-in FAQs when API endpoint is not available."""
    builtin_faqs = {
        "booking": [
            {
                "q": "How do I make a booking?",
                "a": "Use search_venues to find a venue, check_venue_availability to see available dates, "
                "then visit the venue's website or contact them directly to complete your booking.",
            },
            {
                "q": "Can I modify my booking?",
                "a": "Contact the venue directly to request modifications. Some changes may be possible "
                "depending on availability and the venue's policies.",
            },
            {
                "q": "How far in advance should I book?",
                "a": "We recommend booking at least 2-4 weeks in advance, especially for weekends and holidays. "
                "Popular venues may require even earlier booking.",
            },
        ],
        "cancellation": [
            {
                "q": "How do I cancel my booking?",
                "a": "Use cancel_booking with your booking ID to cancel. Note that cancellation policies vary by venue, "
                "and fees may apply depending on how close to the event date you cancel.",
            },
            {
                "q": "Will I get a refund if I cancel?",
                "a": "Refund policies vary by venue. Check your booking details for the specific cancellation policy. "
                "Generally, earlier cancellations receive larger refunds.",
            },
        ],
        "payment": [
            {
                "q": "What payment methods are accepted?",
                "a": "Most venues accept credit/debit cards (Visa, Mastercard) and some accept PayPal. "
                "Check the specific venue for their accepted payment methods.",
            },
            {
                "q": "When do I pay?",
                "a": "Payment terms vary by venue. Some require full payment at booking, others accept deposits "
                "with the balance due before or at the event.",
            },
        ],
        "venues": [
            {
                "q": "How do I find the right venue?",
                "a": "Use search_venues with keywords, location, or filter_venues with specific criteria like "
                "capacity, age range, and amenities to find venues that match your needs.",
            },
            {
                "q": "Can I visit a venue before booking?",
                "a": "Most venues offer tours or viewings. Contact the venue directly through get_venue_details "
                "to arrange a visit.",
            },
        ],
    }

    lines = ["**Frequently Asked Questions**"]

    # Filter by category if specified
    categories_to_show = (
        [category] if category and category in builtin_faqs else builtin_faqs.keys()
    )

    # Filter by question if specified
    if question:
        lines.append(f"*Search: {question}*")
        question_lower = question.lower()
    else:
        question_lower = None

    lines.append("")
    count = 0

    for cat in categories_to_show:
        cat_faqs = builtin_faqs.get(cat, [])
        matching_faqs = []

        for faq in cat_faqs:
            if question_lower:
                if question_lower in faq["q"].lower() or question_lower in faq["a"].lower():
                    matching_faqs.append(faq)
            else:
                matching_faqs.append(faq)

        if matching_faqs:
            lines.append(f"**{cat.title()}**\n")
            for faq in matching_faqs:
                count += 1
                lines.append(f"**Q: {faq['q']}**")
                lines.append(f"A: {faq['a']}\n")

    if count == 0:
        lines.append("No matching FAQs found.")
        lines.append("\n💡 Try searching with different keywords or contact support for help.")

    lines.append("\n📞 Need more help? Use get_contact_information() for support options.")

    return "\n".join(lines)


def format_contact_info(contact_info: Dict[str, Any], topic: Optional[str]) -> str:
    """Format contact information for display."""
    lines = ["**Contact Information**"]

    if topic:
        lines.append(f"*Topic: {topic}*")

    lines.append("")

    if "email" in contact_info:
        lines.append(f"📧 **Email:** {contact_info['email']}")

    if "phone" in contact_info:
        lines.append(f"📞 **Phone:** {contact_info['phone']}")

    if "hours" in contact_info:
        lines.append(f"🕐 **Hours:** {contact_info['hours']}")

    if "address" in contact_info:
        lines.append(f"📍 **Address:** {contact_info['address']}")

    if "social" in contact_info:
        social = contact_info["social"]
        lines.append("\n**Social Media:**")
        for platform, link in social.items():
            lines.append(f"  • {platform.title()}: {link}")

    return "\n".join(lines)


def format_builtin_contact_info(topic: Optional[str]) -> str:
    """Format built-in contact information."""
    lines = ["**Contact KanoParty Support**"]

    if topic:
        lines.append(f"*Topic: {topic}*")

    lines.append("")
    lines.append("📧 **Email:** support@kanoparty.gr")
    lines.append("📞 **Phone:** +30 210 XXX XXXX")
    lines.append("🕐 **Hours:** Monday - Friday, 9:00 - 18:00 (EET)")
    lines.append("")
    lines.append("**Response Times:**")
    lines.append("  • Email: Within 24 hours")
    lines.append("  • Phone: Immediate during business hours")
    lines.append("")
    lines.append("**For Urgent Booking Issues:**")
    lines.append("  Please contact the venue directly using the contact details in your booking.")

    if topic:
        topic_lower = topic.lower()
        if "payment" in topic_lower or "refund" in topic_lower:
            lines.append("\n💳 **Payment/Refund Issues:**")
            lines.append("  Include your booking ID and payment reference in your email.")
        elif "technical" in topic_lower:
            lines.append("\n🔧 **Technical Issues:**")
            lines.append("  Describe the issue and include any error messages you see.")

    return "\n".join(lines)


def format_platform_info(info: Dict[str, Any], section: Optional[str]) -> str:
    """Format platform information for display."""
    lines = ["**Platform Information**"]

    if section:
        lines.append(f"*Section: {section}*")

    lines.append("")

    if "content" in info:
        lines.append(info["content"])
    else:
        for key, value in info.items():
            if isinstance(value, str):
                lines.append(f"**{key.replace('_', ' ').title()}:**")
                lines.append(f"{value}\n")

    return "\n".join(lines)


def format_builtin_platform_info(section: Optional[str]) -> str:
    """Format built-in platform information."""
    sections = {
        "about": """**About KanoParty**

KanoParty is Greece's leading platform for discovering and booking venues for children's parties 
and family events. We connect families with amazing venues, making party planning easy and fun.

**Our Mission:**
To help families create unforgettable celebration experiences by providing easy access to 
the best party venues in Greece.

**What We Offer:**
• Curated selection of quality venues
• Easy search and booking tools
• Verified reviews and ratings
• Secure payment processing
• Dedicated customer support""",
        "terms": """**Terms of Service Summary**

By using KanoParty, you agree to:

1. **Accurate Information:** Provide truthful information when booking
2. **Respect Policies:** Follow venue rules and cancellation policies
3. **Timely Payments:** Complete payments as required
4. **Responsible Use:** Use the platform for legitimate booking purposes

**Venue Bookings:**
• Bookings are contracts between you and the venue
• KanoParty facilitates but is not party to these contracts
• Disputes should first be addressed with the venue

For full terms, visit: www.kanoparty.gr/terms""",
        "privacy": """**Privacy Policy Summary**

**What We Collect:**
• Account information (name, email, phone)
• Booking history
• Usage data for improving our service

**How We Use It:**
• Process your bookings
• Send booking confirmations and reminders
• Improve our services
• Communicate about your account

**Your Rights:**
• Access your data
• Request corrections
• Delete your account
• Opt out of marketing

For full privacy policy, visit: www.kanoparty.gr/privacy""",
        "cancellation": """**Cancellation Policy**

Cancellation policies are set by individual venues. Common policies include:

**Standard Policy:**
• 7+ days before: Full refund
• 3-7 days before: 50% refund
• Less than 3 days: No refund

**How to Cancel:**
Use cancel_booking(booking_id, confirm=True) to cancel your booking.

**Tips:**
• Check your booking details for the specific venue's policy
• Earlier cancellations typically receive larger refunds
• Contact the venue directly for exceptional circumstances""",
        "refund": """**Refund Policy**

**When Refunds Apply:**
• Cancellation within policy terms
• Venue cancellation
• Event not as described

**Refund Process:**
1. Cancellation is confirmed
2. Refund calculated based on policy
3. Processed within 5-10 business days
4. Returns to original payment method

**Disputes:**
If you believe you're entitled to a refund not processed:
1. Contact the venue first
2. If unresolved, contact KanoParty support with:
   - Booking ID
   - Issue description
   - Any communication with venue""",
    }

    if section and section.lower() in sections:
        return sections[section.lower()]

    # Return overview if no specific section
    lines = ["**KanoParty Platform Information**"]
    lines.append("\nAvailable sections:")
    lines.append("• **about** - About KanoParty")
    lines.append("• **terms** - Terms of Service")
    lines.append("• **privacy** - Privacy Policy")
    lines.append("• **cancellation** - Cancellation Policy")
    lines.append("• **refund** - Refund Policy")
    lines.append("\nUse get_platform_information(section='about') to view a specific section.")

    return "\n".join(lines)
