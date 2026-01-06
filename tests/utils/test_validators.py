"""Tests for input validation utilities."""

import pytest

from mcp_server.utils.validators import (
    validate_date_range,
    validate_email,
    validate_pagination_params,
)


class TestValidateEmail:
    """Tests for validate_email function."""

    def test_valid_simple_email(self):
        """Test valid simple email."""
        assert validate_email("test@example.com") is True

    def test_valid_email_with_subdomain(self):
        """Test valid email with subdomain."""
        assert validate_email("user@mail.example.com") is True

    def test_valid_email_with_plus(self):
        """Test valid email with plus sign."""
        assert validate_email("user+tag@example.com") is True

    def test_valid_email_with_dots_in_local(self):
        """Test valid email with dots in local part."""
        assert validate_email("first.last@example.com") is True

    def test_valid_email_with_numbers(self):
        """Test valid email with numbers."""
        assert validate_email("user123@example.com") is True

    def test_invalid_email_no_at(self):
        """Test invalid email without @."""
        assert validate_email("testexample.com") is False

    def test_invalid_email_no_domain(self):
        """Test invalid email without domain."""
        assert validate_email("test@") is False

    def test_invalid_email_no_tld(self):
        """Test invalid email without TLD."""
        assert validate_email("test@example") is False

    def test_invalid_email_short_tld(self):
        """Test invalid email with short TLD."""
        assert validate_email("test@example.c") is False

    def test_invalid_email_spaces(self):
        """Test invalid email with spaces."""
        assert validate_email("test @example.com") is False

    def test_none_email(self):
        """Test None email."""
        assert validate_email(None) is False

    def test_empty_email(self):
        """Test empty email."""
        assert validate_email("") is False


class TestValidateDateRange:
    """Tests for validate_date_range function."""

    def test_valid_date_range_iso(self):
        """Test valid date range with ISO dates."""
        assert validate_date_range("2024-01-01", "2024-01-31") is True

    def test_valid_date_range_same_day(self):
        """Test valid date range with same day."""
        assert validate_date_range("2024-01-15", "2024-01-15") is True

    def test_invalid_date_range_reversed(self):
        """Test invalid date range with end before start."""
        assert validate_date_range("2024-01-31", "2024-01-01") is False

    def test_valid_range_with_relative_dates(self):
        """Test valid range with relative dates."""
        assert validate_date_range("last month", "today") is True

    def test_none_start_date(self):
        """Test None start date returns True (deferred validation)."""
        assert validate_date_range(None, "2024-01-31") is True

    def test_none_end_date(self):
        """Test None end date returns True (deferred validation)."""
        assert validate_date_range("2024-01-01", None) is True

    def test_both_none(self):
        """Test both None returns True."""
        assert validate_date_range(None, None) is True

    def test_invalid_date_format(self):
        """Test invalid date format returns True (deferred to API)."""
        assert validate_date_range("not a date", "also not") is True


class TestValidatePaginationParams:
    """Tests for validate_pagination_params function."""

    def test_valid_page(self):
        """Test valid page number."""
        result = validate_pagination_params(1, None)
        assert result == {"page": 1}

    def test_valid_page_size(self):
        """Test valid page size."""
        result = validate_pagination_params(None, 25)
        assert result == {"page_size": 25}

    def test_valid_both_params(self):
        """Test valid page and page_size."""
        result = validate_pagination_params(2, 50)
        assert result == {"page": 2, "page_size": 50}

    def test_none_params(self):
        """Test None params."""
        result = validate_pagination_params(None, None)
        assert result == {}

    def test_invalid_page_zero(self):
        """Test invalid page zero."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(0, None)
        assert "Page number must be >= 1" in str(exc_info.value)

    def test_invalid_page_negative(self):
        """Test invalid negative page."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(-1, None)
        assert "Page number must be >= 1" in str(exc_info.value)

    def test_invalid_page_size_zero(self):
        """Test invalid page_size zero."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(None, 0)
        assert "Page size must be between 1 and 100" in str(exc_info.value)

    def test_invalid_page_size_negative(self):
        """Test invalid negative page_size."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(None, -5)
        assert "Page size must be between 1 and 100" in str(exc_info.value)

    def test_invalid_page_size_too_large(self):
        """Test invalid page_size too large."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(None, 101)
        assert "Page size must be between 1 and 100" in str(exc_info.value)

    def test_boundary_page_size_1(self):
        """Test boundary page_size 1."""
        result = validate_pagination_params(None, 1)
        assert result == {"page_size": 1}

    def test_boundary_page_size_100(self):
        """Test boundary page_size 100."""
        result = validate_pagination_params(None, 100)
        assert result == {"page_size": 100}
