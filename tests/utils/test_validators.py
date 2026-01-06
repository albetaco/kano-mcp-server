"""Tests for input validation utilities."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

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


class TestValidationError:
    """Tests for ValidationError dataclass."""

    def test_validation_error_creation(self):
        """Test creating a validation error."""
        error = ValidationError(
            field="email",
            code=ValidationErrorCode.INVALID_EMAIL,
            message="Invalid email format",
            suggestion="Use format: user@example.com",
        )
        assert error.field == "email"
        assert error.code == ValidationErrorCode.INVALID_EMAIL
        assert error.message == "Invalid email format"
        assert error.suggestion == "Use format: user@example.com"

    def test_validation_error_to_dict(self):
        """Test converting validation error to dict."""
        error = ValidationError(
            field="email",
            code=ValidationErrorCode.INVALID_EMAIL,
            message="Invalid email",
            suggestion="Check format",
        )
        result = error.to_dict()
        assert result["field"] == "email"
        assert result["code"] == "invalid_email"
        assert result["message"] == "Invalid email"
        assert result["suggestion"] == "Check format"

    def test_validation_error_str(self):
        """Test string representation of validation error."""
        error = ValidationError(
            field="email",
            code=ValidationErrorCode.INVALID_EMAIL,
            message="Invalid email",
            suggestion="Use correct format",
        )
        result = str(error)
        assert "email" in result
        assert "Invalid email" in result
        assert "Use correct format" in result

    def test_validation_error_str_without_suggestion(self):
        """Test string representation without suggestion."""
        error = ValidationError(
            field="email",
            code=ValidationErrorCode.INVALID_EMAIL,
            message="Invalid email",
        )
        result = str(error)
        assert "email: Invalid email" == result


class TestValidationResult:
    """Tests for ValidationResult dataclass."""

    def test_success_result(self):
        """Test creating success result."""
        result = ValidationResult.success({"email": "test@example.com"})
        assert result.is_valid is True
        assert result.errors == []
        assert result.data == {"email": "test@example.com"}

    def test_failure_result(self):
        """Test creating failure result."""
        error = ValidationError(
            field="email",
            code=ValidationErrorCode.INVALID_EMAIL,
            message="Invalid email",
        )
        result = ValidationResult.failure([error])
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.data == {}

    def test_get_error_messages(self):
        """Test getting error messages from result."""
        errors = [
            ValidationError(
                field="email", code=ValidationErrorCode.INVALID_EMAIL, message="Bad email"
            ),
            ValidationError(
                field="phone", code=ValidationErrorCode.INVALID_PHONE, message="Bad phone"
            ),
        ]
        result = ValidationResult.failure(errors)
        messages = result.get_error_messages()
        assert len(messages) == 2
        assert "email: Bad email" in messages[0]
        assert "phone: Bad phone" in messages[1]


class TestInputValidatorUUID:
    """Tests for InputValidator.validate_uuid."""

    def test_valid_uuid(self):
        """Test valid UUID."""
        error = InputValidator.validate_uuid("550e8400-e29b-41d4-a716-446655440000")
        assert error is None

    def test_valid_uuid_uppercase(self):
        """Test valid UUID with uppercase."""
        error = InputValidator.validate_uuid("550E8400-E29B-41D4-A716-446655440000")
        assert error is None

    def test_invalid_uuid(self):
        """Test invalid UUID."""
        error = InputValidator.validate_uuid("not-a-uuid")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_UUID

    def test_empty_uuid_not_required(self):
        """Test empty UUID when not required."""
        error = InputValidator.validate_uuid("", required=False)
        assert error is None

    def test_empty_uuid_required(self):
        """Test empty UUID when required."""
        error = InputValidator.validate_uuid("", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED

    def test_none_uuid_required(self):
        """Test None UUID when required."""
        error = InputValidator.validate_uuid(None, required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED

    def test_error_includes_suggestion(self):
        """Test that error includes helpful suggestion."""
        error = InputValidator.validate_uuid("bad-uuid")
        assert error.suggestion is not None
        assert "format" in error.suggestion.lower()


class TestInputValidatorEmail:
    """Tests for InputValidator.validate_email."""

    def test_valid_email(self):
        """Test valid email."""
        error = InputValidator.validate_email("test@example.com")
        assert error is None

    def test_valid_email_with_plus(self):
        """Test valid email with plus tag."""
        error = InputValidator.validate_email("user+tag@example.com")
        assert error is None

    def test_valid_email_subdomain(self):
        """Test valid email with subdomain."""
        error = InputValidator.validate_email("user@mail.example.com")
        assert error is None

    def test_invalid_email_no_at(self):
        """Test invalid email without @."""
        error = InputValidator.validate_email("userexample.com")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_EMAIL

    def test_invalid_email_no_domain(self):
        """Test invalid email without domain."""
        error = InputValidator.validate_email("user@")
        assert error is not None

    def test_invalid_email_spaces(self):
        """Test invalid email with spaces."""
        error = InputValidator.validate_email("user @example.com")
        assert error is not None

    def test_email_whitespace_stripped(self):
        """Test email with surrounding whitespace."""
        error = InputValidator.validate_email("  test@example.com  ")
        assert error is None

    def test_empty_email_not_required(self):
        """Test empty email when not required."""
        error = InputValidator.validate_email("", required=False)
        assert error is None

    def test_empty_email_required(self):
        """Test empty email when required."""
        error = InputValidator.validate_email("", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED


class TestInputValidatorSlug:
    """Tests for InputValidator.validate_slug."""

    def test_valid_slug(self):
        """Test valid slug."""
        error = InputValidator.validate_slug("my-venue-name")
        assert error is None

    def test_valid_slug_numbers(self):
        """Test valid slug with numbers."""
        error = InputValidator.validate_slug("venue-123")
        assert error is None

    def test_valid_slug_single_word(self):
        """Test valid single word slug."""
        error = InputValidator.validate_slug("venue")
        assert error is None

    def test_invalid_slug_uppercase(self):
        """Test invalid slug with uppercase."""
        error = InputValidator.validate_slug("My-Venue")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_SLUG

    def test_invalid_slug_spaces(self):
        """Test invalid slug with spaces."""
        error = InputValidator.validate_slug("my venue")
        assert error is not None

    def test_invalid_slug_special_chars(self):
        """Test invalid slug with special characters."""
        error = InputValidator.validate_slug("my_venue!")
        assert error is not None

    def test_invalid_slug_starts_with_hyphen(self):
        """Test invalid slug starting with hyphen."""
        error = InputValidator.validate_slug("-my-venue")
        assert error is not None

    def test_empty_slug_required(self):
        """Test empty slug when required."""
        error = InputValidator.validate_slug("", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED


class TestInputValidatorPhone:
    """Tests for InputValidator.validate_phone."""

    def test_valid_phone_international(self):
        """Test valid international phone number."""
        error = InputValidator.validate_phone("+306912345678")
        assert error is None

    def test_valid_phone_without_plus(self):
        """Test valid phone without plus."""
        error = InputValidator.validate_phone("6912345678")
        assert error is None

    def test_valid_phone_with_formatting(self):
        """Test valid phone with formatting (gets stripped)."""
        error = InputValidator.validate_phone("+30 691 234 5678")
        assert error is None

    def test_valid_phone_with_dashes(self):
        """Test valid phone with dashes."""
        error = InputValidator.validate_phone("691-234-5678")
        assert error is None

    def test_invalid_phone_too_short(self):
        """Test invalid phone too short."""
        error = InputValidator.validate_phone("123456")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_PHONE

    def test_invalid_phone_too_long(self):
        """Test invalid phone too long."""
        error = InputValidator.validate_phone("+12345678901234567")
        assert error is not None

    def test_invalid_phone_letters(self):
        """Test invalid phone with letters."""
        error = InputValidator.validate_phone("691abc5678")
        assert error is not None

    def test_empty_phone_required(self):
        """Test empty phone when required."""
        error = InputValidator.validate_phone("", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED


class TestInputValidatorDate:
    """Tests for InputValidator.validate_date."""

    def test_valid_date_iso(self):
        """Test valid ISO date."""
        error, parsed = InputValidator.validate_date("2024-01-15")
        assert error is None
        # parsed is a datetime, compare date component
        assert parsed.date() == date(2024, 1, 15)

    def test_valid_date_natural(self):
        """Test valid natural language date."""
        error, parsed = InputValidator.validate_date("tomorrow")
        assert error is None
        assert parsed is not None

    def test_invalid_date(self):
        """Test invalid date string."""
        error, parsed = InputValidator.validate_date("not-a-date")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_DATE
        assert parsed is None

    def test_empty_date_required(self):
        """Test empty date when required."""
        error, parsed = InputValidator.validate_date("", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED

    def test_date_min_constraint(self):
        """Test date with minimum constraint."""
        from datetime import datetime as dt

        tomorrow = dt.now() + timedelta(days=1)
        tomorrow = tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)
        error, parsed = InputValidator.validate_date("2020-01-01", min_date=tomorrow)
        assert error is not None
        assert error.code == ValidationErrorCode.OUT_OF_RANGE

    def test_date_max_constraint(self):
        """Test date with maximum constraint."""
        from datetime import datetime as dt

        yesterday = dt.now() - timedelta(days=1)
        yesterday = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        error, parsed = InputValidator.validate_date("2099-12-31", max_date=yesterday)
        assert error is not None
        assert error.code == ValidationErrorCode.OUT_OF_RANGE


class TestInputValidatorDateRange:
    """Tests for InputValidator.validate_date_range."""

    def test_valid_date_range(self):
        """Test valid date range."""
        errors, start, end = InputValidator.validate_date_range("2024-01-01", "2024-01-31")
        assert len(errors) == 0
        # Results are datetime objects, compare date components
        assert start.date() == date(2024, 1, 1)
        assert end.date() == date(2024, 1, 31)

    def test_valid_same_day(self):
        """Test valid same day range."""
        errors, start, end = InputValidator.validate_date_range("2024-01-15", "2024-01-15")
        assert len(errors) == 0
        assert start.date() == end.date()

    def test_invalid_reversed_range(self):
        """Test invalid reversed range."""
        errors, start, end = InputValidator.validate_date_range("2024-01-31", "2024-01-01")
        assert len(errors) == 1
        assert errors[0].code == ValidationErrorCode.INVALID_DATE_RANGE

    def test_none_start_date(self):
        """Test None start date."""
        errors, start, end = InputValidator.validate_date_range(None, "2024-01-31")
        assert len(errors) == 0
        assert start is None
        assert end.date() == date(2024, 1, 31)


class TestInputValidatorInteger:
    """Tests for InputValidator.validate_integer."""

    def test_valid_integer(self):
        """Test valid integer."""
        error, value = InputValidator.validate_integer(42, "count")
        assert error is None
        assert value == 42

    def test_valid_integer_string(self):
        """Test valid integer from string."""
        error, value = InputValidator.validate_integer("42", "count")
        assert error is None
        assert value == 42

    def test_invalid_integer(self):
        """Test invalid integer."""
        error, value = InputValidator.validate_integer("not-a-number", "count")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_TYPE

    def test_integer_min_constraint(self):
        """Test integer with minimum constraint."""
        error, value = InputValidator.validate_integer(0, "page", min_value=1)
        assert error is not None
        assert error.code == ValidationErrorCode.OUT_OF_RANGE

    def test_integer_max_constraint(self):
        """Test integer with maximum constraint."""
        error, value = InputValidator.validate_integer(200, "page_size", max_value=100)
        assert error is not None
        assert error.code == ValidationErrorCode.OUT_OF_RANGE

    def test_empty_integer_required(self):
        """Test empty integer when required."""
        error, value = InputValidator.validate_integer(None, "count", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED


class TestInputValidatorPrice:
    """Tests for InputValidator.validate_price."""

    def test_valid_price_number(self):
        """Test valid price from number."""
        error, value = InputValidator.validate_price(99.99, "price")
        assert error is None
        assert value == Decimal("99.99")

    def test_valid_price_string(self):
        """Test valid price from string."""
        error, value = InputValidator.validate_price("49.99", "price")
        assert error is None
        assert value == Decimal("49.99")

    def test_valid_price_with_euro(self):
        """Test valid price with euro symbol."""
        error, value = InputValidator.validate_price("€50.00", "price")
        assert error is None
        assert value == Decimal("50.00")

    def test_valid_price_with_commas(self):
        """Test valid price with commas."""
        error, value = InputValidator.validate_price("1,234.56", "price")
        assert error is None
        assert value == Decimal("1234.56")

    def test_invalid_price_negative(self):
        """Test invalid negative price."""
        error, value = InputValidator.validate_price(-10, "price", min_value=0)
        assert error is not None
        assert error.code == ValidationErrorCode.OUT_OF_RANGE

    def test_invalid_price_text(self):
        """Test invalid price text."""
        error, value = InputValidator.validate_price("free", "price")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_PRICE


class TestInputValidatorTextLength:
    """Tests for InputValidator.validate_text_length."""

    def test_valid_text(self):
        """Test valid text length."""
        error = InputValidator.validate_text_length(
            "Hello World", "name", min_length=2, max_length=100
        )
        assert error is None

    def test_text_too_short(self):
        """Test text too short."""
        error = InputValidator.validate_text_length("A", "name", min_length=2)
        assert error is not None
        assert error.code == ValidationErrorCode.TOO_SHORT

    def test_text_too_long(self):
        """Test text too long."""
        error = InputValidator.validate_text_length("A" * 101, "name", max_length=100)
        assert error is not None
        assert error.code == ValidationErrorCode.TOO_LONG

    def test_empty_text_required(self):
        """Test empty text when required."""
        error = InputValidator.validate_text_length("", "name", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED


class TestInputValidatorStatus:
    """Tests for InputValidator.validate_status."""

    def test_valid_status(self):
        """Test valid status."""
        error, normalized = InputValidator.validate_status("Confirmed", "status")
        assert error is None
        assert normalized == "confirmed"

    def test_invalid_status(self):
        """Test invalid status."""
        error, normalized = InputValidator.validate_status("invalid", "status")
        assert error is not None
        assert error.code == ValidationErrorCode.INVALID_STATUS

    def test_custom_valid_statuses(self):
        """Test custom valid statuses."""
        error, normalized = InputValidator.validate_status(
            "active", "status", valid_statuses=["active", "inactive"]
        )
        assert error is None
        assert normalized == "active"

    def test_empty_status_required(self):
        """Test empty status when required."""
        error, normalized = InputValidator.validate_status("", "status", required=True)
        assert error is not None
        assert error.code == ValidationErrorCode.REQUIRED


class TestInputValidatorPagination:
    """Tests for InputValidator.validate_pagination."""

    def test_valid_pagination(self):
        """Test valid pagination params."""
        errors, params = InputValidator.validate_pagination(page=2, page_size=25)
        assert len(errors) == 0
        assert params == {"page": 2, "page_size": 25}

    def test_invalid_page_zero(self):
        """Test invalid page zero."""
        errors, params = InputValidator.validate_pagination(page=0, page_size=25)
        assert len(errors) == 1
        assert errors[0].field == "page"

    def test_invalid_page_size_too_large(self):
        """Test invalid page size too large."""
        errors, params = InputValidator.validate_pagination(page=1, page_size=200)
        assert len(errors) == 1
        assert errors[0].field == "page_size"


# Legacy compatibility tests


class TestValidateEmail:
    """Tests for legacy validate_email function."""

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


class TestValidateUUID:
    """Tests for legacy validate_uuid function."""

    def test_valid_uuid(self):
        """Test valid UUID."""
        assert validate_uuid("550e8400-e29b-41d4-a716-446655440000") is True

    def test_invalid_uuid(self):
        """Test invalid UUID."""
        assert validate_uuid("not-a-uuid") is False

    def test_none_uuid(self):
        """Test None UUID."""
        assert validate_uuid(None) is False


class TestIsValidEmailAlias:
    """Tests for is_valid_email alias."""

    def test_valid_email(self):
        """Test is_valid_email alias."""
        assert is_valid_email("test@example.com") is True

    def test_invalid_email(self):
        """Test is_valid_email alias with invalid."""
        assert is_valid_email("invalid") is False


class TestIsValidUUIDAlias:
    """Tests for is_valid_uuid alias."""

    def test_valid_uuid(self):
        """Test is_valid_uuid alias."""
        assert is_valid_uuid("550e8400-e29b-41d4-a716-446655440000") is True

    def test_invalid_uuid(self):
        """Test is_valid_uuid alias with invalid."""
        assert is_valid_uuid("invalid") is False


class TestValidateDateRange:
    """Tests for legacy validate_date_range function."""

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
    """Tests for legacy validate_pagination_params function."""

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
        assert "must be at least 1" in str(exc_info.value)

    def test_invalid_page_negative(self):
        """Test invalid negative page."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(-1, None)
        assert "must be at least 1" in str(exc_info.value)

    def test_invalid_page_size_zero(self):
        """Test invalid page_size zero."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(None, 0)
        assert "must be at least 1" in str(exc_info.value)

    def test_invalid_page_size_negative(self):
        """Test invalid negative page_size."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(None, -5)
        assert "must be at least 1" in str(exc_info.value)

    def test_invalid_page_size_too_large(self):
        """Test invalid page_size too large."""
        with pytest.raises(ValueError) as exc_info:
            validate_pagination_params(None, 101)
        assert "must be at most 100" in str(exc_info.value)

    def test_boundary_page_size_1(self):
        """Test boundary page_size 1."""
        result = validate_pagination_params(None, 1)
        assert result == {"page_size": 1}

    def test_boundary_page_size_100(self):
        """Test boundary page_size 100."""
        result = validate_pagination_params(None, 100)
        assert result == {"page_size": 100}
