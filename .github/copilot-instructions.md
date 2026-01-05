# GitHub Copilot Instructions for KanoParty MCP Server

## Project Context

This is a FastMCP-based Model Context Protocol (MCP) server that provides AI assistants with access to the KanoParty venue management platform. The server acts as a bridge between AI assistants and the KanoParty Mobile API.

## Technology Stack

- **Python 3.12** with type hints
- **FastMCP 2.0** for MCP server implementation
- **Poetry** for dependency management
- **Docker Compose** for local development
- **Pytest** for testing
- **Black & isort** for code formatting

## Code Style Guidelines

### Import Organization
- **CRITICAL**: All imports must be at the top of the file
- Standard library → Third-party → Local imports
- Use absolute imports only
- Inline imports are ONLY for circular dependency resolution

### Code Formatting
- Line length: 100 characters
- Use Black for formatting
- Use isort with "black" profile for imports
- **MANDATORY**: Always run `make lint` before committing - never skip this step
- If linting fails, run `make format` and then `make lint` again

### Type Hints
- Always use type hints for function parameters and return types
- Use `typing` module types (Dict, List, Optional, etc.)
- Prefer `Optional[T]` syntax

## Project Structure

```
src/mcp_server/
├── main.py              # FastMCP server entry point
├── config.py            # Pydantic settings
├── api/
│   ├── client.py        # BaseAPIClient (async HTTP client)
│   └── clients.py       # Role-specific API clients
├── auth/
│   ├── jwt_handler.py   # JWT token extraction/validation
│   └── permissions.py   # RBAC decorators
└── utils/               # Utility functions
```

## Development Patterns

### Creating MCP Tools

```python
@mcp.tool()
async def my_tool(param1: str, param2: int) -> str:
    """
    Tool description.
    
    Args:
        param1: Description
        param2: Description
    
    Returns:
        Description
    """
    # Implementation
    return result
```

### Using API Client

```python
from mcp_server.api.client import BaseAPIClient

api_client = BaseAPIClient(access_token=token)
try:
    response = await api_client.get("/endpoint/")
    data = response.data
finally:
    await api_client.close()
```

### Using Permission Decorators

```python
from mcp_server.auth.permissions import require_role, UserRoles

@require_role([UserRoles.MANAGER, UserRoles.ADMIN])
async def admin_tool(context, **kwargs):
    api_client = kwargs["api_client"]
    profile = kwargs["user_profile"]
    # Implementation
```

### Error Handling

```python
from mcp_server.api.client import APIError

try:
    response = await api_client.get("/endpoint/")
except APIError as e:
    logger.error(f"API request failed: {e}")
    raise ValueError(f"Failed to fetch data: {e}")
```

## Testing Patterns

```python
import pytest
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_my_function():
    with patch("mcp_server.api.client.BaseAPIClient") as mock_client:
        # Test implementation
        pass
```

## Configuration

- Use `mcp_server.config.settings` for all configuration
- Settings are loaded from environment variables via Pydantic
- Never hardcode values

## Common Tasks

1. **Adding a new MCP tool**: Add function with `@mcp.tool()` decorator in appropriate module
2. **Adding API endpoint**: Use `BaseAPIClient` methods (get, post, put, delete)
3. **Adding permissions**: Use `@require_role()` or `@require_venue_access()` decorators
4. **Adding tests**: Create test file in `tests/` directory

## Important Reminders

- Always use async/await for API calls
- Always close API clients in finally blocks
- Always validate tokens before API calls
- Always use type hints
- Always place imports at top of file
- Always run `make lint` before committing
- Never commit `.env` files
- Never use relative imports

## Docker Commands

**IMPORTANT**: All Make commands use `docker compose` - never run commands directly outside Docker.

- `make install` - Install dependencies (via docker compose)
- `make build` - Build containers
- `make up` - Start containers
- `make test` - Run tests (via docker compose)
- `make lint` - Check formatting (via docker compose) - **MUST run before committing**
- `make format` - Format code (via docker compose)

