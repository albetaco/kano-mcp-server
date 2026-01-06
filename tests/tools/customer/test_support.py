"""Tests for customer support tools."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from mcp_server.tools.customer.support import (
    format_builtin_contact_info,
    format_builtin_faqs,
    format_builtin_platform_info,
    format_contact_info,
    format_faq_list,
    format_platform_info,
    get_contact_information,
    get_faq_answers,
    get_platform_information,
)


class TestGetFaqAnswers:
    """Tests for get_faq_answers tool."""

    @pytest.mark.asyncio
    async def test_returns_faqs_from_api(self, bypass_auth):
        """Test get_faq_answers returns FAQs from API."""
        faqs = [
            {"question": "How do I book?", "answer": "Use the booking tool."},
            {"question": "How do I cancel?", "answer": "Use cancel_booking."},
        ]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": faqs}))

        result = await get_faq_answers(ctx=MagicMock())

        assert "How do I book?" in result
        bypass_auth.get.assert_called_once_with("/faq/", params={})

    @pytest.mark.asyncio
    async def test_with_question_search(self, bypass_auth):
        """Test get_faq_answers with question search."""
        faqs = [{"question": "How do I book?", "answer": "Use the booking tool."}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": faqs}))

        result = await get_faq_answers(ctx=MagicMock(), question="booking")

        bypass_auth.get.assert_called_once_with("/faq/", params={"search": "booking"})

    @pytest.mark.asyncio
    async def test_with_category_filter(self, bypass_auth):
        """Test get_faq_answers with category filter."""
        faqs = [{"question": "Payment FAQ", "answer": "Payment answer."}]
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": faqs}))

        result = await get_faq_answers(ctx=MagicMock(), category="payment")

        bypass_auth.get.assert_called_once_with("/faq/", params={"category": "payment"})

    @pytest.mark.asyncio
    async def test_falls_back_to_builtin_faqs_empty(self, bypass_auth):
        """Test falls back to built-in FAQs when API returns empty."""
        bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

        result = await get_faq_answers(ctx=MagicMock())

        # Should return built-in FAQs
        assert "Frequently Asked Questions" in result

    @pytest.mark.asyncio
    async def test_falls_back_to_builtin_faqs_on_404(self, bypass_auth):
        """Test falls back to built-in FAQs on 404."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Not found", 404))

        result = await get_faq_answers(ctx=MagicMock())

        assert "Frequently Asked Questions" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_faq_answers handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Server error", 500))

        result = await get_faq_answers(ctx=MagicMock())

        # Should return error message or fall back to built-in FAQs
        assert "FAQ" in result or "error" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_unexpected_exception(self, bypass_auth):
        """Test get_faq_answers handles unexpected exceptions."""
        bypass_auth.get = AsyncMock(side_effect=Exception("Unexpected error"))

        result = await get_faq_answers(ctx=MagicMock())

        # Should fall back to built-in FAQs
        assert "Frequently Asked Questions" in result


class TestGetContactInformation:
    """Tests for get_contact_information tool."""

    @pytest.mark.asyncio
    async def test_returns_contact_info_from_api(self, bypass_auth):
        """Test get_contact_information returns info from API."""
        contact_info = {
            "email": "support@example.com",
            "phone": "+30 210 123 4567",
            "hours": "9:00 - 18:00",
        }
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=contact_info))

        result = await get_contact_information(ctx=MagicMock())

        assert "support@example.com" in result
        bypass_auth.get.assert_called_once_with("/contact/", params={})

    @pytest.mark.asyncio
    async def test_with_topic(self, bypass_auth):
        """Test get_contact_information with topic filter."""
        contact_info = {"email": "billing@example.com"}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=contact_info))

        result = await get_contact_information(ctx=MagicMock(), topic="payment")

        bypass_auth.get.assert_called_once_with("/contact/", params={"topic": "payment"})

    @pytest.mark.asyncio
    async def test_falls_back_to_builtin_on_404(self, bypass_auth):
        """Test falls back to built-in contact info on 404."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Not found", 404))

        result = await get_contact_information(ctx=MagicMock())

        assert "KanoParty" in result
        assert "support@kanoparty.gr" in result

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_contact_information handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Server error", 500))

        result = await get_contact_information(ctx=MagicMock())

        # Should return error message or built-in info
        assert "Contact" in result or "error" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_unexpected_exception(self, bypass_auth):
        """Test get_contact_information handles unexpected exceptions."""
        bypass_auth.get = AsyncMock(side_effect=Exception("Unexpected error"))

        result = await get_contact_information(ctx=MagicMock())

        # Should fall back to built-in contact info
        assert "KanoParty" in result


class TestGetPlatformInformation:
    """Tests for get_platform_information tool."""

    @pytest.mark.asyncio
    async def test_returns_platform_info_from_api(self, bypass_auth):
        """Test get_platform_information returns info from API."""
        info = {"content": "Platform information content here."}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=info))

        result = await get_platform_information(ctx=MagicMock())

        assert "Platform information content" in result
        bypass_auth.get.assert_called_once_with("/info/")

    @pytest.mark.asyncio
    async def test_with_specific_section(self, bypass_auth):
        """Test get_platform_information with specific section."""
        info = {"content": "About us content."}
        bypass_auth.get = AsyncMock(return_value=MagicMock(data=info))

        result = await get_platform_information(ctx=MagicMock(), section="about")

        bypass_auth.get.assert_called_once_with("/info/about/")

    @pytest.mark.asyncio
    async def test_falls_back_to_builtin_on_404(self, bypass_auth):
        """Test falls back to built-in info on 404."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Not found", 404))

        result = await get_platform_information(ctx=MagicMock())

        assert "KanoParty" in result

    @pytest.mark.asyncio
    async def test_builtin_about_section(self, bypass_auth):
        """Test built-in about section."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Not found", 404))

        result = await get_platform_information(ctx=MagicMock(), section="about")

        assert "KanoParty" in result
        assert "Mission" in result or "platform" in result.lower()

    @pytest.mark.asyncio
    async def test_handles_api_error(self, bypass_auth):
        """Test get_platform_information handles API errors gracefully."""
        from mcp_server.api.client import APIError

        bypass_auth.get = AsyncMock(side_effect=APIError("Server error", 500))

        result = await get_platform_information(ctx=MagicMock())

        # Should return error message or built-in info
        assert "KanoParty" in result or "error" in result.lower()


class TestFormatFaqList:
    """Tests for format_faq_list helper function."""

    def test_basic_faq_list(self):
        """Test basic FAQ list formatting."""
        faqs = [
            {"question": "Question 1?", "answer": "Answer 1."},
            {"question": "Question 2?", "answer": "Answer 2."},
        ]
        result = format_faq_list(faqs, question=None, category=None)
        assert "Frequently Asked Questions" in result
        assert "Question 1?" in result
        assert "Answer 1." in result

    def test_with_question_search(self):
        """Test FAQ list with search query shown."""
        faqs = [{"question": "Q", "answer": "A"}]
        result = format_faq_list(faqs, question="booking", category=None)
        assert "booking" in result

    def test_with_category(self):
        """Test FAQ list with category shown."""
        faqs = [{"question": "Q", "answer": "A"}]
        result = format_faq_list(faqs, question=None, category="payment")
        assert "payment" in result


class TestFormatBuiltinFaqs:
    """Tests for format_builtin_faqs helper function."""

    def test_all_categories(self):
        """Test displays all categories by default."""
        result = format_builtin_faqs(question=None, category=None)
        assert "Booking" in result
        assert "Cancellation" in result
        assert "Payment" in result
        assert "Venues" in result

    def test_specific_category(self):
        """Test displays specific category."""
        result = format_builtin_faqs(question=None, category="booking")
        assert "Booking" in result
        # Should not include other categories prominently
        # The format groups by category

    def test_question_search(self):
        """Test filters by question/answer search."""
        result = format_builtin_faqs(question="cancel", category=None)
        # Should find cancellation-related FAQs
        assert "cancel" in result.lower()

    def test_no_matching_faqs(self):
        """Test message when no FAQs match search."""
        result = format_builtin_faqs(question="xyznonexistent", category=None)
        assert "No matching FAQs" in result

    def test_includes_contact_prompt(self):
        """Test includes contact information prompt."""
        result = format_builtin_faqs(question=None, category=None)
        assert "get_contact_information" in result


class TestFormatContactInfo:
    """Tests for format_contact_info helper function."""

    def test_basic_contact_info(self):
        """Test basic contact info formatting."""
        contact_info = {
            "email": "support@example.com",
            "phone": "+30 210 123 4567",
            "hours": "9:00 - 18:00",
            "address": "123 Test Street",
        }
        result = format_contact_info(contact_info, topic=None)
        assert "support@example.com" in result
        assert "+30 210 123 4567" in result
        assert "9:00 - 18:00" in result
        assert "123 Test Street" in result

    def test_with_topic(self):
        """Test contact info with topic shown."""
        contact_info = {"email": "support@example.com"}
        result = format_contact_info(contact_info, topic="billing")
        assert "billing" in result

    def test_with_social_media(self):
        """Test contact info with social media links."""
        contact_info = {
            "email": "support@example.com",
            "social": {
                "facebook": "https://facebook.com/example",
                "twitter": "https://twitter.com/example",
            },
        }
        result = format_contact_info(contact_info, topic=None)
        assert "Social Media" in result
        assert "Facebook" in result
        assert "Twitter" in result


class TestFormatBuiltinContactInfo:
    """Tests for format_builtin_contact_info helper function."""

    def test_default_contact_info(self):
        """Test default built-in contact info."""
        result = format_builtin_contact_info(topic=None)
        assert "KanoParty" in result
        assert "support@kanoparty.gr" in result
        assert "Phone" in result
        assert "Hours" in result

    def test_with_topic(self):
        """Test built-in contact with topic shown."""
        result = format_builtin_contact_info(topic="technical")
        assert "technical" in result.lower()
        assert "Technical Issues" in result

    def test_payment_topic_hint(self):
        """Test payment topic shows specific hints."""
        result = format_builtin_contact_info(topic="payment")
        assert "Payment" in result
        assert "booking id" in result.lower()

    def test_refund_topic_hint(self):
        """Test refund topic shows specific hints."""
        result = format_builtin_contact_info(topic="refund")
        assert "Payment" in result

    def test_includes_response_times(self):
        """Test includes response times."""
        result = format_builtin_contact_info(topic=None)
        assert "24 hours" in result
        assert "business hours" in result.lower()


class TestFormatPlatformInfo:
    """Tests for format_platform_info helper function."""

    def test_with_content(self):
        """Test platform info with content key."""
        info = {"content": "This is the platform information."}
        result = format_platform_info(info, section=None)
        assert "This is the platform information." in result

    def test_with_section(self):
        """Test platform info with section shown."""
        info = {"content": "About content"}
        result = format_platform_info(info, section="about")
        assert "about" in result

    def test_with_key_value_pairs(self):
        """Test platform info with key-value pairs."""
        info = {
            "terms_of_service": "Terms content here.",
            "privacy_policy": "Privacy content here.",
        }
        result = format_platform_info(info, section=None)
        assert "Terms Of Service" in result
        assert "Privacy Policy" in result


class TestFormatBuiltinPlatformInfo:
    """Tests for format_builtin_platform_info helper function."""

    def test_default_overview(self):
        """Test default overview when no section specified."""
        result = format_builtin_platform_info(section=None)
        assert "KanoParty" in result
        assert "about" in result.lower()
        assert "terms" in result.lower()
        assert "privacy" in result.lower()

    def test_about_section(self):
        """Test about section content."""
        result = format_builtin_platform_info(section="about")
        assert "KanoParty" in result
        assert "Mission" in result

    def test_terms_section(self):
        """Test terms section content."""
        result = format_builtin_platform_info(section="terms")
        assert "Terms" in result
        assert "Accurate Information" in result or "booking" in result.lower()

    def test_privacy_section(self):
        """Test privacy section content."""
        result = format_builtin_platform_info(section="privacy")
        assert "Privacy" in result
        assert "collect" in result.lower() or "data" in result.lower()

    def test_cancellation_section(self):
        """Test cancellation section content."""
        result = format_builtin_platform_info(section="cancellation")
        assert "Cancellation" in result
        assert "refund" in result.lower()

    def test_refund_section(self):
        """Test refund section content."""
        result = format_builtin_platform_info(section="refund")
        assert "Refund" in result
        assert "Process" in result or "apply" in result.lower()

    def test_case_insensitive_sections(self):
        """Test sections are case insensitive."""
        result = format_builtin_platform_info(section="ABOUT")
        assert "KanoParty" in result

    def test_unknown_section_shows_overview(self):
        """Test unknown section shows overview."""
        result = format_builtin_platform_info(section="unknown")
        assert "Available sections" in result
