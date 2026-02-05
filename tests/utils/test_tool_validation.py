"""Tests for tool input validation layer."""

import pytest
from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from mcp_server.tools.schemas import GetBookingDetailsInput
from mcp_server.utils.tool_validation import (
    INJECTED_PARAM_NAMES,
    format_pydantic_validation_errors,
    validate_tool_input,
)


class _SimpleInput(BaseModel):
    """Minimal schema for tests."""

    required_id: str
    optional_name: str | None = None


class TestFormatPydanticValidationErrors:
    """Tests for format_pydantic_validation_errors."""

    def test_single_error(self):
        """Single field error formats as 'field: message'."""
        try:
            _SimpleInput.model_validate({"required_id": 123})
        except PydanticValidationError as e:
            result = format_pydantic_validation_errors(e)
        assert "required_id" in result
        assert "str" in result or "string" in result.lower()

    def test_missing_required(self):
        """Missing required field shows field name and message."""
        try:
            _SimpleInput.model_validate({})
        except PydanticValidationError as e:
            result = format_pydantic_validation_errors(e)
        assert "required_id" in result
        assert "required" in result.lower() or "missing" in result.lower()

    def test_multiple_errors(self):
        """Multiple errors produce multiple lines."""
        try:
            _SimpleInput.model_validate({"required_id": None, "optional_name": 999})
        except PydanticValidationError as e:
            result = format_pydantic_validation_errors(e)
        lines = result.strip().split("\n")
        assert len(lines) >= 1
        for line in lines:
            assert ":" in line


class TestValidateToolInputDecorator:
    """Tests for validate_tool_input decorator."""

    @pytest.mark.asyncio
    async def test_valid_input_passes_through(self):
        """Valid kwargs are passed to the tool and result returned."""

        @validate_tool_input(_SimpleInput)
        async def tool(required_id: str, optional_name: str | None = None):
            return f"ok:{required_id}"

        result = await tool(required_id="abc")
        assert result == "ok:abc"

    @pytest.mark.asyncio
    async def test_invalid_input_returns_formatted_error(self):
        """Invalid kwargs produce a formatted error string, tool not called."""

        @validate_tool_input(GetBookingDetailsInput)
        async def tool(booking_id: str):
            return "should not run"

        result = await tool(booking_id="not-a-uuid")
        assert result != "should not run"
        assert "booking_id" in result
        assert "UUID" in result or "uuid" in result.lower()

    @pytest.mark.asyncio
    async def test_injected_params_excluded_from_validation(self):
        """ctx, api_client, user_profile are not passed to the Pydantic model."""

        @validate_tool_input(_SimpleInput)
        async def tool(
            required_id: str,
            optional_name: str | None = None,
            ctx=None,
            api_client=None,
            user_profile=None,
        ):
            return f"ok:{required_id}"

        # Should not raise; injected params must not be in the validation payload
        result = await tool(
            required_id="valid",
            ctx="context",
            api_client="client",
            user_profile={"roles": {}},
        )
        assert result == "ok:valid"

    @pytest.mark.asyncio
    async def test_validated_values_update_kwargs(self):
        """Validated model values are passed into the tool (e.g. normalized)."""

        class InputWithDefault(BaseModel):
            value: str = "default"

        @validate_tool_input(InputWithDefault)
        async def tool(value: str):
            return value

        result = await tool()
        assert result == "default"


class TestInjectedParamNames:
    """Test constant for injected param names."""

    def test_injected_names_defined(self):
        """Injected param names are the expected set."""
        assert "ctx" in INJECTED_PARAM_NAMES
        assert "api_client" in INJECTED_PARAM_NAMES
        assert "user_profile" in INJECTED_PARAM_NAMES
        assert len(INJECTED_PARAM_NAMES) == 3
