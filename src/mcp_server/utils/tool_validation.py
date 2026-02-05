"""
Tool input validation layer.

Validates tool arguments before execution using Pydantic models, so invalid
args are rejected at the boundary with clear, LLM-friendly error messages.
Injected parameters (ctx, api_client, user_profile) are never validated.
"""

from functools import wraps
from typing import Any, Callable, Dict, Set, Type, TypeVar

from pydantic import BaseModel, ValidationError as PydanticValidationError

# Parameter names that are injected by the server; never validate as user input.
INJECTED_PARAM_NAMES: Set[str] = {"ctx", "api_client", "user_profile"}

F = TypeVar("F", bound=Callable[..., Any])


def format_pydantic_validation_errors(exc: PydanticValidationError) -> str:
    """
    Format Pydantic validation errors as a single LLM-friendly message.

    Each line is "parameter_name: message" so the client can correct and retry.
    No stack traces or internal details are included.

    Args:
        exc: Pydantic ValidationError from model_validate() or similar.

    Returns:
        Multi-line string, e.g. "booking_id: must be a valid UUID"
    """
    lines: list[str] = []
    for err in exc.errors():
        loc = err.get("loc", ())
        # loc is typically (field_name,) or ('key', index) for lists
        if not loc:
            lines.append(f"input: {err.get('msg', 'Invalid value')}")
            continue
        field = loc[0] if isinstance(loc[0], str) else ".".join(str(x) for x in loc)
        msg = err.get("msg", "Invalid value")
        ctx = err.get("ctx")
        if ctx:
            # Add context like "ensure this value has at least X characters"
            extra = ctx.get("limit_value") or ctx.get("min_length") or ctx.get("max_length")
            if extra is not None:
                msg = f"{msg} (got: {extra})"
        lines.append(f"{field}: {msg}")
    return "\n".join(lines)


def validate_tool_input(InputModel: Type[BaseModel]) -> Callable[[F], F]:
    """
    Decorator that validates tool keyword arguments with a Pydantic model.

    User-facing parameters are validated; ctx, api_client, and user_profile
    are excluded. On validation failure, the tool returns a single formatted
    error string (parameter names and messages) so the LLM can correct and retry.
    On success, validated (and possibly coerced) values are passed to the tool.

    Use below @require_role so validation runs after auth but before the tool body:

        @require_role([UserRoles.MANAGER])
        @validate_tool_input(GetBookingDetailsInput)
        async def get_booking_details(ctx, booking_id, api_client=None, user_profile=None):
            ...

    Args:
        InputModel: Pydantic model whose fields match the tool's user-facing parameters.

    Returns:
        Decorator that wraps the tool function.
    """

    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            user_kwargs = {
                k: v for k, v in kwargs.items() if k not in INJECTED_PARAM_NAMES
            }
            try:
                model = InputModel.model_validate(user_kwargs)
            except PydanticValidationError as e:
                return format_pydantic_validation_errors(e)
            # Update kwargs with validated/coerced values; keep injected params
            validated = model.model_dump()
            for key, value in validated.items():
                kwargs[key] = value
            return await func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator
