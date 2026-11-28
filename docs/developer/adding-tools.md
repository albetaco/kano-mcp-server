# Adding New Tools

This guide explains how to add new MCP tools to the KanoParty MCP Server.

## Quick Start

### 1. Create the Tool Function

```python
# src/mcp_server/tools/manager/my_feature.py

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def my_new_tool(
    ctx: Context,
    required_param: str,
    optional_param: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Short description of what this tool does.
    
    Args:
        ctx: FastMCP context (injected by FastMCP)
        required_param: Description of this parameter
        optional_param: Description of this optional parameter
    
    Returns:
        Human-readable result
    
    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        response = await api_client.get("/endpoint/", params={"param": required_param})
        data = response.data
        
        return format_result(data)
    except APIError as e:
        return handle_api_error(e, "my operation", logger)
    except Exception as e:
        logger.error(f"Unexpected error in my_new_tool: {e}")
        return f"An error occurred: {str(e)}"


def format_result(data: Dict[str, Any]) -> str:
    """Format the API response for display."""
    lines = ["**Result**"]
    # Add formatting logic
    return "\n".join(lines)
```

### 2. Register the Tool

```python
# src/mcp_server/main.py

from mcp_server.tools.manager import my_feature

# ... existing registrations ...

# Register the new tool
mcp.tool()(my_feature.my_new_tool)
```

### 3. Run Lint and Test

```bash
make lint
make test
```

## Detailed Guide

### Tool Function Structure

Every tool function follows this pattern:

```python
@require_role([UserRoles.ROLE_NAME])
async def tool_name(
    ctx: Context,                           # Always first - FastMCP context
    required_param: str,                    # Required parameters
    optional_param: Optional[str] = None,   # Optional parameters with defaults
    api_client: Any = None,                 # Injected by decorator
    user_profile: Dict[str, Any] = None,    # Injected by decorator
) -> str:                                   # Always returns a string
    """
    Tool description (shown to AI assistants).
    
    Args:
        ctx: FastMCP context (injected by FastMCP)
        required_param: What this parameter does
        optional_param: What this parameter does (optional)
    
    Returns:
        Human-readable description of what's returned
    
    Raises:
        PermissionError: When user lacks required role
    """
    pass
```

### Parameter Types

#### Supported Types

| Type | Example | Notes |
|------|---------|-------|
| `str` | `name: str` | Basic text |
| `int` | `count: int` | Integer numbers |
| `float` | `price: float` | Decimal numbers |
| `bool` | `active: bool` | True/False |
| `Optional[T]` | `name: Optional[str] = None` | Optional parameter |
| `List[str]` | `tags: List[str]` | List of strings |

#### Date Parameters

Use the `parse_date_param` utility for flexible date input:

```python
from mcp_server.utils.parsers import parse_date_param

@require_role([UserRoles.MANAGER])
async def get_bookings(
    ctx: Context,
    start_date: Optional[str] = None,  # Accept ISO or natural language
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    params = {}
    if start_date:
        params["start_date"] = parse_date_param(start_date)  # Converts to ISO
    
    response = await api_client.get("/bookings/", params=params)
    # ...
```

### Docstrings

Docstrings are shown to AI assistants (LLMs) and used to choose and call tools. Write them so the LLM can match user intent and pick the right parameters. See **[Tool descriptions for LLM use](./tool-descriptions-for-llm.md)** for the full convention. In short:

- **First line**: Action-oriented summary (e.g. "Search for venues by name, location, or features.").
- **Use when**: Short "Use when the user wants to …" so the LLM knows applicability.
- **Args**: Clear parameter descriptions; for dates use "ISO or natural language (e.g. 'next Saturday')".

Docstrings are shown to AI assistants, so write them clearly:

```python
async def search_venues(
    ctx: Context,
    query: str,
    location: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Search for venues by name, location, or features.
    
    This tool allows searching the venue database using natural language
    queries. Results can be filtered by location.
    
    Args:
        ctx: FastMCP context (injected by FastMCP)
        query: Search query (e.g., "kids party venues with pool")
        location: Optional location filter (e.g., "Athens", "Piraeus")
    
    Returns:
        A list of matching venues with names, locations, and ratings.
        Returns a message if no venues are found.
    
    Examples:
        - "Search for venues in Athens" -> query="venues", location="Athens"
        - "Find party venues with outdoor space" -> query="party outdoor"
    
    Raises:
        PermissionError: If user is not authenticated
    """
```

### Error Handling

Use the centralized error handler:

```python
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.api.client import APIError, NotFoundError

try:
    response = await api_client.get(f"/venues/{venue_slug}/")
    return format_venue(response.data)
except NotFoundError:
    return f"Venue '{venue_slug}' not found."
except APIError as e:
    return handle_api_error(e, "venue retrieval", logger)
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    return f"An error occurred: {str(e)}"
```

### Response Formatting

Create helper functions for consistent formatting:

```python
def format_venue_list(venues: List[Dict[str, Any]]) -> str:
    """Format venue list for display."""
    if not venues:
        return "No venues found."
    
    lines = ["**Venues Found:**", f"Total: {len(venues)}", ""]
    
    for i, venue in enumerate(venues, 1):
        name = venue.get("name", "N/A")
        address = venue.get("address", "N/A")
        rating = venue.get("rating", "N/A")
        
        lines.append(f"{i}. **{name}**")
        lines.append(f"   📍 {address}")
        lines.append(f"   ⭐ Rating: {rating}")
        lines.append("")
    
    return "\n".join(lines)
```

### Input Validation

Validate inputs before making API calls. Two approaches:

**1. Schema-based validation (recommended for new tools)**

Use a Pydantic model and the `@validate_tool_input` decorator so invalid args are
rejected at the boundary with clear, LLM-friendly messages (e.g. `booking_id: must be a valid UUID`).
Injected parameters (`ctx`, `api_client`, `user_profile`) are never validated.

- Define a Pydantic model in `src/mcp_server/tools/schemas/` (or next to the module) with
  fields matching the tool’s user-facing parameters. Use `@field_validator` to delegate
  to `InputValidator` so validation logic stays in one place.
- Apply `@validate_tool_input(YourInputModel)` **below** `@require_role` on the tool.
- On validation failure the tool returns a formatted error string; on success the tool
  receives validated (and possibly coerced) kwargs.

Example:

```python
# In tools/schemas/manager_bookings.py
from pydantic import BaseModel, field_validator
from mcp_server.utils.validators import InputValidator

class GetBookingDetailsInput(BaseModel):
    booking_id: str

    @field_validator("booking_id")
    @classmethod
    def booking_id_uuid(cls, v: str) -> str:
        err = InputValidator.validate_uuid(v, "booking_id", required=True)
        if err:
            raise ValueError(err.message)
        return v
```

```python
# In the tool module
from mcp_server.utils.tool_validation import validate_tool_input
from mcp_server.tools.schemas import GetBookingDetailsInput

@require_role([UserRoles.MANAGER])
@validate_tool_input(GetBookingDetailsInput)
async def get_booking_details(ctx, booking_id, api_client=None, user_profile=None):
    # booking_id already validated; invalid args never reach here
    ...
```

**2. Manual validation**

For tools without a schema, use `InputValidator` and return `create_validation_error(errors).format()`:

```python
from mcp_server.utils.validators import InputValidator
from mcp_server.utils.error_handlers import create_validation_error

if email and not is_valid_email(email):
    err = InputValidator.validate_email(email, "email")
    if err:
        return create_validation_error([err]).format()
```

### Role Selection

Choose the appropriate roles for your tool:

```python
# Admin only - system management
@require_role([UserRoles.ADMIN])

# Managers - venue operations
@require_role([UserRoles.MANAGER])

# Partners - service operations
@require_role([UserRoles.PARTNER])

# All authenticated users
@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])

# Admin or Manager
@require_role([UserRoles.ADMIN, UserRoles.MANAGER])
```

## Complete Example

Here's a complete example of adding a new "promotions" feature for managers:

### Step 1: Create the Tool Module

```python
# src/mcp_server/tools/manager/promotions.py

"""Manager promotion management tools."""

import logging
from typing import Any, Dict, List, Optional

from fastmcp import Context

from mcp_server.api.client import APIError, NotFoundError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.utils.parsers import parse_date_param

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def list_promotions(
    ctx: Context,
    venue_slug: Optional[str] = None,
    active_only: bool = False,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    List promotions for your venues.
    
    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Filter by specific venue (optional)
        active_only: Only show active promotions (default: False)
    
    Returns:
        List of promotions with details
    
    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        params = {}
        if venue_slug:
            params["venue_slug"] = venue_slug
        if active_only:
            params["active"] = "true"
        
        response = await api_client.get("/manager/promotions/", params=params)
        promotions = response.data.get("results", [])
        
        if not promotions:
            return "No promotions found."
        
        return format_promotion_list(promotions)
    except APIError as e:
        return handle_api_error(e, "promotion listing", logger)
    except Exception as e:
        logger.error(f"Unexpected error in list_promotions: {e}")
        return f"An error occurred: {str(e)}"


@require_role([UserRoles.MANAGER])
async def create_promotion(
    ctx: Context,
    venue_slug: str,
    name: str,
    discount_percent: int,
    start_date: str,
    end_date: str,
    description: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Create a new promotion for your venue.
    
    Args:
        ctx: FastMCP context (injected by FastMCP)
        venue_slug: Venue to create promotion for
        name: Promotion name
        discount_percent: Discount percentage (1-100)
        start_date: When promotion starts (ISO format or natural language)
        end_date: When promotion ends (ISO format or natural language)
        description: Optional promotion description
    
    Returns:
        Confirmation with promotion details
    
    Raises:
        PermissionError: If user doesn't have manager role or venue access
    """
    # Validate discount
    if not 1 <= discount_percent <= 100:
        return "Discount must be between 1 and 100 percent."
    
    # Parse dates
    parsed_start = parse_date_param(start_date)
    parsed_end = parse_date_param(end_date)
    
    if not parsed_start or not parsed_end:
        return "Please provide valid start and end dates."
    
    try:
        data = {
            "venue_slug": venue_slug,
            "name": name,
            "discount_percent": discount_percent,
            "start_date": parsed_start,
            "end_date": parsed_end,
        }
        if description:
            data["description"] = description
        
        response = await api_client.post("/manager/promotions/", data=data)
        promotion = response.data
        
        return f"✅ Promotion '{name}' created successfully!\n\n{format_promotion_details(promotion)}"
    except APIError as e:
        return handle_api_error(e, "promotion creation", logger)
    except Exception as e:
        logger.error(f"Unexpected error in create_promotion: {e}")
        return f"An error occurred: {str(e)}"


# Helper formatters

def format_promotion_list(promotions: List[Dict[str, Any]]) -> str:
    """Format promotion list for display."""
    lines = ["**Your Promotions**", f"Total: {len(promotions)}", ""]
    
    for promo in promotions:
        status = "🟢 Active" if promo.get("active") else "⚪ Inactive"
        lines.append(f"• **{promo.get('name', 'N/A')}** ({status})")
        lines.append(f"  🏷️ {promo.get('discount_percent', 0)}% off")
        lines.append(f"  📅 {promo.get('start_date', 'N/A')} - {promo.get('end_date', 'N/A')}")
        lines.append("")
    
    return "\n".join(lines)


def format_promotion_details(promotion: Dict[str, Any]) -> str:
    """Format single promotion details."""
    lines = [
        f"**{promotion.get('name', 'N/A')}**",
        f"🏷️ Discount: {promotion.get('discount_percent', 0)}%",
        f"📅 Valid: {promotion.get('start_date', 'N/A')} - {promotion.get('end_date', 'N/A')}",
    ]
    if promotion.get("description"):
        lines.append(f"📝 {promotion['description']}")
    return "\n".join(lines)
```

### Step 2: Register Tools

```python
# src/mcp_server/main.py

from mcp_server.tools.manager import promotions

# ... existing registrations ...

# Manager Promotion Tools
mcp.tool()(promotions.list_promotions)
mcp.tool()(promotions.create_promotion)
```

### Step 3: Add Tests

```python
# tests/tools/manager/test_promotions.py

import pytest
from unittest.mock import AsyncMock, MagicMock

from mcp_server.tools.manager.promotions import (
    list_promotions,
    create_promotion,
    format_promotion_list,
)


class TestListPromotions:
    """Tests for list_promotions tool."""
    
    @pytest.mark.asyncio
    async def test_list_promotions_success(self, mock_context, mock_api_client):
        """Test successful promotion listing."""
        mock_api_client.get = AsyncMock(
            return_value=MagicMock(data={"results": [
                {"name": "Summer Sale", "discount_percent": 20, "active": True}
            ]})
        )
        
        result = await list_promotions(
            ctx=mock_context,
            api_client=mock_api_client,
            user_profile={"roles": {"is_manager": True}},
        )
        
        assert "Summer Sale" in result
        assert "20%" in result
    
    @pytest.mark.asyncio
    async def test_list_promotions_empty(self, mock_context, mock_api_client):
        """Test empty promotion list."""
        mock_api_client.get = AsyncMock(
            return_value=MagicMock(data={"results": []})
        )
        
        result = await list_promotions(
            ctx=mock_context,
            api_client=mock_api_client,
            user_profile={"roles": {"is_manager": True}},
        )
        
        assert "No promotions found" in result


class TestCreatePromotion:
    """Tests for create_promotion tool."""
    
    @pytest.mark.asyncio
    async def test_invalid_discount(self, mock_context, mock_api_client):
        """Test validation of discount percentage."""
        result = await create_promotion(
            ctx=mock_context,
            venue_slug="test-venue",
            name="Test",
            discount_percent=150,  # Invalid
            start_date="2026-01-01",
            end_date="2026-01-31",
            api_client=mock_api_client,
            user_profile={"roles": {"is_manager": True}},
        )
        
        assert "between 1 and 100" in result
```

### Step 4: Update Documentation

Add documentation in `docs/user-guides/manager.md`:

```markdown
### Promotions

#### `list_promotions`
List promotions for your venues.

```
"Show me my promotions"
"List active promotions"
```

#### `create_promotion`
Create a new promotion.

```
"Create a 20% discount promotion for next week"
```
```

### Step 5: Run Quality Checks

```bash
make lint
make test
```

## Checklist

Before submitting your new tool:

- [ ] Tool function has `@require_role` decorator
- [ ] For tools with strict params: add Pydantic schema and `@validate_tool_input(InputModel)` (see Input Validation)
- [ ] All imports are at the top of the file
- [ ] Docstring explains what the tool does
- [ ] Parameter types are properly annotated
- [ ] Errors are handled with `handle_api_error`
- [ ] Response is formatted as a readable string
- [ ] Tool is registered in `main.py`
- [ ] Unit tests are written
- [ ] Documentation is updated
- [ ] `make lint` passes
- [ ] `make test` passes

## Check a tool against a live API

Unit tests mock the Mobile API, so they pass when a tool and the API disagree about a route or a field name. Before you release a change to a customer tool, run it against a real API:

```bash
LIVE_CHECK_PASSWORD=... python scripts/live_check.py \
    --email parent@example.com --venue party-palace --date 2026-12-05
```

`scripts/live_check.py` signs in to a running MCP server the way an MCP client does, with OAuth, and calls every customer tool. It prints each answer. Read the answers: the script does not judge them.

Use a local or test stack and a test user with a password. The script types that password into the site's sign-in pages. With `--write` it also updates the profile and sends a cancellation request. `--other-booking` takes the id of another user's booking and shows that it cannot be read.
