"""Input validation utilities."""

import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union

from mcp_server.utils.parsers import parse_date


class ValidationErrorCode(Enum):
    """Standard validation error codes."""

    REQUIRED = "required"
    INVALID_FORMAT = "invalid_format"
    OUT_OF_RANGE = "out_of_range"
    TOO_SHORT = "too_short"
    TOO_LONG = "too_long"
    INVALID_DATE = "invalid_date"
    INVALID_DATE_RANGE = "invalid_date_range"
    INVALID_EMAIL = "invalid_email"
    INVALID_UUID = "invalid_uuid"
    INVALID_SLUG = "invalid_slug"
    INVALID_PHONE = "invalid_phone"
    INVALID_PRICE = "invalid_price"
    INVALID_STATUS = "invalid_status"
    INVALID_TYPE = "invalid_type"


@dataclass
class ValidationError:
    """Represents a validation error with context."""

    field: str
    code: ValidationErrorCode
    message: str
    suggestion: Optional[str] = None
    value: Optional[Any] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API responses."""
        result = {
            "field": self.field,
            "code": self.code.value,
            "message": self.message,
        }
        if self.suggestion:
            result["suggestion"] = self.suggestion
        return result

    def __str__(self) -> str:
        msg = f"{self.field}: {self.message}"
        if self.suggestion:
            msg += f" {self.suggestion}"
        return msg


@dataclass
class ValidationResult:
    """Result of validation containing errors and validated data."""

    is_valid: bool
    errors: List[ValidationError]
    data: Dict[str, Any]

    @classmethod
    def success(cls, data: Dict[str, Any]) -> "ValidationResult":
        """Create a successful validation result."""
        return cls(is_valid=True, errors=[], data=data)

    @classmethod
    def failure(cls, errors: List[ValidationError]) -> "ValidationResult":
        """Create a failed validation result."""
        return cls(is_valid=False, errors=errors, data={})

    def get_error_messages(self) -> List[str]:
        """Get all error messages as strings."""
        return [str(e) for e in self.errors]


class InputValidator:
    """Comprehensive input validator with standardized error messages."""

    # Common regex patterns
    EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    PHONE_PATTERN = re.compile(r"^\+?[0-9]{7,15}$")  # International format

    # Valid booking statuses
    VALID_BOOKING_STATUSES = ["pending", "confirmed", "cancelled", "rejected", "completed"]
    VALID_QUOTE_STATUSES = ["pending", "accepted", "rejected", "expired"]

    @classmethod
    def validate_required(cls, value: Any, field_name: str) -> Optional[ValidationError]:
        """Validate that a value is provided."""
        if value is None or (isinstance(value, str) and not value.strip()):
            return ValidationError(
                field=field_name,
                code=ValidationErrorCode.REQUIRED,
                message=f"{field_name} is required.",
                suggestion=f"Please provide a valid {field_name}.",
            )
        return None

    @classmethod
    def validate_uuid(
        cls, value: Optional[str], field_name: str = "id", required: bool = False
    ) -> Optional[ValidationError]:
        """
        Validate UUID string format.

        Args:
            value: UUID string to validate
            field_name: Name of the field for error messages
            required: Whether the field is required

        Returns:
            ValidationError if invalid, None if valid
        """
        if not value:
            if required:
                return ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.REQUIRED,
                    message=f"{field_name} is required.",
                    suggestion="Please provide a valid UUID.",
                )
            return None

        try:
            uuid.UUID(str(value))
            return None
        except (ValueError, AttributeError):
            return ValidationError(
                field=field_name,
                code=ValidationErrorCode.INVALID_UUID,
                message=f"'{value}' is not a valid UUID.",
                suggestion="UUID should be in format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
                value=value,
            )

    @classmethod
    def validate_email(
        cls, value: Optional[str], field_name: str = "email", required: bool = False
    ) -> Optional[ValidationError]:
        """
        Validate email address format.

        Args:
            value: Email address string
            field_name: Name of the field for error messages
            required: Whether the field is required

        Returns:
            ValidationError if invalid, None if valid
        """
        if not value:
            if required:
                return ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.REQUIRED,
                    message=f"{field_name} is required.",
                    suggestion="Please provide a valid email address.",
                )
            return None

        value = value.strip()
        if not cls.EMAIL_PATTERN.match(value):
            return ValidationError(
                field=field_name,
                code=ValidationErrorCode.INVALID_EMAIL,
                message=f"'{value}' is not a valid email address.",
                suggestion="Email should be in format: user@example.com",
                value=value,
            )
        return None

    @classmethod
    def validate_slug(
        cls, value: Optional[str], field_name: str = "slug", required: bool = False
    ) -> Optional[ValidationError]:
        """
        Validate slug format (lowercase letters, numbers, hyphens).

        Args:
            value: Slug string to validate
            field_name: Name of the field for error messages
            required: Whether the field is required

        Returns:
            ValidationError if invalid, None if valid
        """
        if not value:
            if required:
                return ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.REQUIRED,
                    message=f"{field_name} is required.",
                    suggestion="Please provide a valid slug.",
                )
            return None

        value = value.strip()
        if not cls.SLUG_PATTERN.match(value):
            return ValidationError(
                field=field_name,
                code=ValidationErrorCode.INVALID_SLUG,
                message=f"'{value}' is not a valid slug.",
                suggestion="Slug should contain only lowercase letters, numbers, and hyphens (e.g., 'my-venue-name').",
                value=value,
            )
        return None

    @classmethod
    def validate_phone(
        cls, value: Optional[str], field_name: str = "phone", required: bool = False
    ) -> Optional[ValidationError]:
        """
        Validate phone number format.

        Args:
            value: Phone number string
            field_name: Name of the field for error messages
            required: Whether the field is required

        Returns:
            ValidationError if invalid, None if valid
        """
        if not value:
            if required:
                return ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.REQUIRED,
                    message=f"{field_name} is required.",
                    suggestion="Please provide a valid phone number.",
                )
            return None

        # Remove common formatting characters
        cleaned = re.sub(r"[\s\-\(\)\.]", "", value.strip())
        if not cls.PHONE_PATTERN.match(cleaned):
            return ValidationError(
                field=field_name,
                code=ValidationErrorCode.INVALID_PHONE,
                message=f"'{value}' is not a valid phone number.",
                suggestion="Phone number should be 7-15 digits, optionally starting with +.",
                value=value,
            )
        return None

    @classmethod
    def validate_date(
        cls,
        value: Optional[str],
        field_name: str = "date",
        required: bool = False,
        min_date: Optional[datetime] = None,
        max_date: Optional[datetime] = None,
    ) -> Tuple[Optional[ValidationError], Optional[datetime]]:
        """
        Validate date string and optionally check range.

        Args:
            value: Date string to validate
            field_name: Name of the field for error messages
            required: Whether the field is required
            min_date: Minimum allowed date
            max_date: Maximum allowed date

        Returns:
            Tuple of (ValidationError if invalid or None, parsed date or None)
        """
        if not value:
            if required:
                return (
                    ValidationError(
                        field=field_name,
                        code=ValidationErrorCode.REQUIRED,
                        message=f"{field_name} is required.",
                        suggestion="Please provide a date (e.g., '2024-01-15' or 'next Saturday').",
                    ),
                    None,
                )
            return (None, None)

        parsed = parse_date(value)
        if not parsed:
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.INVALID_DATE,
                    message=f"Could not parse '{value}' as a date.",
                    suggestion="Try formats like '2024-01-15', 'January 15', 'next Saturday', or 'tomorrow'.",
                    value=value,
                ),
                None,
            )

        if min_date and parsed < min_date:
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.OUT_OF_RANGE,
                    message=f"Date '{value}' is before the minimum allowed date ({min_date}).",
                    suggestion=f"Please provide a date on or after {min_date}.",
                    value=value,
                ),
                None,
            )

        if max_date and parsed > max_date:
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.OUT_OF_RANGE,
                    message=f"Date '{value}' is after the maximum allowed date ({max_date}).",
                    suggestion=f"Please provide a date on or before {max_date}.",
                    value=value,
                ),
                None,
            )

        return (None, parsed)

    @classmethod
    def validate_date_range(
        cls,
        start_date: Optional[str],
        end_date: Optional[str],
        start_field: str = "start_date",
        end_field: str = "end_date",
    ) -> Tuple[List[ValidationError], Optional[datetime], Optional[datetime]]:
        """
        Validate a date range ensuring start is before end.

        Args:
            start_date: Start date string
            end_date: End date string
            start_field: Name of start date field
            end_field: Name of end date field

        Returns:
            Tuple of (list of errors, parsed start date, parsed end date)
        """
        errors = []
        parsed_start = None
        parsed_end = None

        if start_date:
            error, parsed_start = cls.validate_date(start_date, start_field)
            if error:
                errors.append(error)

        if end_date:
            error, parsed_end = cls.validate_date(end_date, end_field)
            if error:
                errors.append(error)

        if parsed_start and parsed_end and parsed_start > parsed_end:
            errors.append(
                ValidationError(
                    field=start_field,
                    code=ValidationErrorCode.INVALID_DATE_RANGE,
                    message=f"Start date ({parsed_start}) must be before or equal to end date ({parsed_end}).",
                    suggestion="Please adjust the date range so the start date comes first.",
                )
            )

        return (errors, parsed_start, parsed_end)

    @classmethod
    def validate_integer(
        cls,
        value: Optional[Union[int, str]],
        field_name: str,
        required: bool = False,
        min_value: Optional[int] = None,
        max_value: Optional[int] = None,
    ) -> Tuple[Optional[ValidationError], Optional[int]]:
        """
        Validate integer value and optionally check range.

        Args:
            value: Integer or string to validate
            field_name: Name of the field for error messages
            required: Whether the field is required
            min_value: Minimum allowed value
            max_value: Maximum allowed value

        Returns:
            Tuple of (ValidationError if invalid or None, parsed integer or None)
        """
        if value is None or (isinstance(value, str) and not value.strip()):
            if required:
                return (
                    ValidationError(
                        field=field_name,
                        code=ValidationErrorCode.REQUIRED,
                        message=f"{field_name} is required.",
                        suggestion="Please provide a valid number.",
                    ),
                    None,
                )
            return (None, None)

        try:
            int_value = int(value)
        except (ValueError, TypeError):
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.INVALID_TYPE,
                    message=f"'{value}' is not a valid integer.",
                    suggestion="Please provide a whole number.",
                    value=value,
                ),
                None,
            )

        if min_value is not None and int_value < min_value:
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.OUT_OF_RANGE,
                    message=f"{field_name} ({int_value}) must be at least {min_value}.",
                    suggestion=f"Please provide a value of {min_value} or greater.",
                    value=int_value,
                ),
                None,
            )

        if max_value is not None and int_value > max_value:
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.OUT_OF_RANGE,
                    message=f"{field_name} ({int_value}) must be at most {max_value}.",
                    suggestion=f"Please provide a value of {max_value} or less.",
                    value=int_value,
                ),
                None,
            )

        return (None, int_value)

    @classmethod
    def validate_price(
        cls,
        value: Optional[Union[float, str, Decimal]],
        field_name: str = "price",
        required: bool = False,
        min_value: float = 0,
        max_value: Optional[float] = None,
    ) -> Tuple[Optional[ValidationError], Optional[Decimal]]:
        """
        Validate price/currency value.

        Args:
            value: Price value to validate
            field_name: Name of the field for error messages
            required: Whether the field is required
            min_value: Minimum allowed value (default 0)
            max_value: Maximum allowed value

        Returns:
            Tuple of (ValidationError if invalid or None, Decimal value or None)
        """
        if value is None or (isinstance(value, str) and not value.strip()):
            if required:
                return (
                    ValidationError(
                        field=field_name,
                        code=ValidationErrorCode.REQUIRED,
                        message=f"{field_name} is required.",
                        suggestion="Please provide a valid price.",
                    ),
                    None,
                )
            return (None, None)

        try:
            # Handle string values with currency symbols
            if isinstance(value, str):
                # Remove common currency symbols and whitespace
                cleaned = re.sub(r"[€$£¥,\s]", "", value.strip())
                decimal_value = Decimal(cleaned)
            else:
                decimal_value = Decimal(str(value))
        except (InvalidOperation, ValueError):
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.INVALID_PRICE,
                    message=f"'{value}' is not a valid price.",
                    suggestion="Please provide a numeric value (e.g., '50.00' or '€50').",
                    value=value,
                ),
                None,
            )

        if decimal_value < Decimal(str(min_value)):
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.OUT_OF_RANGE,
                    message=f"Price ({decimal_value}) must be at least {min_value}.",
                    suggestion=f"Please provide a price of €{min_value} or more.",
                    value=decimal_value,
                ),
                None,
            )

        if max_value is not None and decimal_value > Decimal(str(max_value)):
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.OUT_OF_RANGE,
                    message=f"Price ({decimal_value}) must be at most {max_value}.",
                    suggestion=f"Please provide a price of €{max_value} or less.",
                    value=decimal_value,
                ),
                None,
            )

        return (None, decimal_value)

    @classmethod
    def validate_text_length(
        cls,
        value: Optional[str],
        field_name: str,
        required: bool = False,
        min_length: Optional[int] = None,
        max_length: Optional[int] = None,
    ) -> Optional[ValidationError]:
        """
        Validate text length.

        Args:
            value: Text string to validate
            field_name: Name of the field for error messages
            required: Whether the field is required
            min_length: Minimum allowed length
            max_length: Maximum allowed length

        Returns:
            ValidationError if invalid, None if valid
        """
        if not value or not value.strip():
            if required:
                return ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.REQUIRED,
                    message=f"{field_name} is required.",
                    suggestion=f"Please provide a value for {field_name}.",
                )
            return None

        length = len(value.strip())

        if min_length is not None and length < min_length:
            return ValidationError(
                field=field_name,
                code=ValidationErrorCode.TOO_SHORT,
                message=f"{field_name} must be at least {min_length} characters (currently {length}).",
                suggestion=f"Please provide at least {min_length} characters.",
                value=value,
            )

        if max_length is not None and length > max_length:
            return ValidationError(
                field=field_name,
                code=ValidationErrorCode.TOO_LONG,
                message=f"{field_name} must be at most {max_length} characters (currently {length}).",
                suggestion=f"Please shorten to {max_length} characters or less.",
                value=value,
            )

        return None

    @classmethod
    def validate_status(
        cls,
        value: Optional[str],
        field_name: str = "status",
        valid_statuses: Optional[List[str]] = None,
        required: bool = False,
    ) -> Tuple[Optional[ValidationError], Optional[str]]:
        """
        Validate status against allowed values.

        Args:
            value: Status string to validate
            field_name: Name of the field for error messages
            valid_statuses: List of allowed status values
            required: Whether the field is required

        Returns:
            Tuple of (ValidationError if invalid or None, normalized status or None)
        """
        if valid_statuses is None:
            valid_statuses = cls.VALID_BOOKING_STATUSES

        if not value:
            if required:
                return (
                    ValidationError(
                        field=field_name,
                        code=ValidationErrorCode.REQUIRED,
                        message=f"{field_name} is required.",
                        suggestion=f"Valid options are: {', '.join(valid_statuses)}",
                    ),
                    None,
                )
            return (None, None)

        normalized = value.strip().lower()
        if normalized not in valid_statuses:
            return (
                ValidationError(
                    field=field_name,
                    code=ValidationErrorCode.INVALID_STATUS,
                    message=f"'{value}' is not a valid {field_name}.",
                    suggestion=f"Valid options are: {', '.join(valid_statuses)}",
                    value=value,
                ),
                None,
            )

        return (None, normalized)

    @classmethod
    def validate_pagination(
        cls,
        page: Optional[int] = None,
        page_size: Optional[int] = None,
        max_page_size: int = 100,
    ) -> Tuple[List[ValidationError], Dict[str, int]]:
        """
        Validate pagination parameters.

        Args:
            page: Page number
            page_size: Number of results per page
            max_page_size: Maximum allowed page size

        Returns:
            Tuple of (list of errors, validated params dict)
        """
        errors = []
        params = {}

        if page is not None:
            error, validated_page = cls.validate_integer(page, "page", min_value=1)
            if error:
                errors.append(error)
            elif validated_page:
                params["page"] = validated_page

        if page_size is not None:
            error, validated_size = cls.validate_integer(
                page_size, "page_size", min_value=1, max_value=max_page_size
            )
            if error:
                errors.append(error)
            elif validated_size:
                params["page_size"] = validated_size

        return (errors, params)


# Legacy compatibility functions
def validate_uuid(value: Optional[str]) -> bool:
    """Legacy: Validate UUID string format."""
    if not value:
        return False
    return InputValidator.validate_uuid(value, "id") is None


def is_valid_uuid(value: Optional[str]) -> bool:
    """Alias for validate_uuid."""
    return validate_uuid(value)


def validate_email(email: Optional[str]) -> bool:
    """Legacy: Validate email address format."""
    if not email:
        return False
    return InputValidator.validate_email(email, "email") is None


def is_valid_email(email: Optional[str]) -> bool:
    """Alias for validate_email."""
    return validate_email(email)


def validate_date_range(start_date: Optional[str], end_date: Optional[str]) -> bool:
    """Legacy: Validate that start_date is before end_date."""
    # If either date can't be parsed, defer to API for validation
    if start_date:
        parsed_start = parse_date(start_date)
        if not parsed_start:
            return True  # Can't validate, defer to API
    else:
        parsed_start = None

    if end_date:
        parsed_end = parse_date(end_date)
        if not parsed_end:
            return True  # Can't validate, defer to API
    else:
        parsed_end = None

    if parsed_start and parsed_end:
        return parsed_start <= parsed_end

    return True  # If either is missing, let the API handle it


def validate_pagination_params(page: Optional[int], page_size: Optional[int]) -> Dict[str, Any]:
    """Legacy: Validate and normalize pagination parameters."""
    errors, params = InputValidator.validate_pagination(page, page_size)
    if errors:
        raise ValueError(errors[0].message)
    return params
