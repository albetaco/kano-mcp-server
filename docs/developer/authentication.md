# Authentication & Authorization

## Overview

The KanoParty MCP Server uses JWT (JSON Web Token) authentication with role-based access control (RBAC). This document explains how authentication works and how to implement secure tools.

> **Need a token?** See [Obtaining a JWT Token](../obtaining-jwt-token.md) for step-by-step instructions on how to get and use authentication tokens.

## Quick Start

1. **Get a JWT token** from KanoParty (see [Obtaining a JWT Token](../obtaining-jwt-token.md))
2. **Set the environment variable**:
   ```bash
   export KANOPARTY_ACCESS_TOKEN="your-jwt-token-here"
   ```
3. **Use MCP tools** - authentication is handled automatically

## Authentication Flow

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   AI Assistant  │────>│   MCP Server    │────>│  KanoParty API  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                       │                       │
        │ 1. Token in context   │                       │
        │──────────────────────>│                       │
        │                       │ 2. Validate token     │
        │                       │──────────────────────>│
        │                       │                       │
        │                       │ 3. Get user profile   │
        │                       │<──────────────────────│
        │                       │                       │
        │                       │ 4. Check roles        │
        │                       │                       │
        │                       │ 5. Execute tool       │
        │                       │──────────────────────>│
        │                       │                       │
        │ 6. Return result      │                       │
        │<──────────────────────│                       │
```

## JWT Token Structure

KanoParty JWT tokens contain:

```json
{
  "user_id": "usr_12345",
  "email": "user@example.com",
  "exp": 1735689600,
  "iat": 1735603200,
  "token_type": "access"
}
```

## Token Sources

The MCP server extracts tokens from multiple sources (in order of priority):

1. **Context State**: Token stored in FastMCP context
2. **Request Headers**: Authorization header
3. **Environment Variable**: `KANOPARTY_ACCESS_TOKEN` fallback

```python
def _extract_token_from_context(ctx: Optional[Context]) -> Optional[str]:
    """Extract authentication token from FastMCP context."""
    # Try context state
    if ctx:
        for key in ["access_token", "token", "auth_token", "bearer_token"]:
            token = ctx.get_state(key)
            if token:
                return token
    
    # Fallback to environment variable
    return os.getenv("KANOPARTY_ACCESS_TOKEN")
```

## Role-Based Access Control

### User Roles

```python
class UserRoles:
    ADMIN = "admin"
    MANAGER = "manager"
    PARTNER = "partner"
    CUSTOMER = "customer"
```

### Role Hierarchy

| Role | Description | Permissions |
|------|-------------|-------------|
| Admin | Platform administrators | Full access to all tools |
| Manager | Venue managers | Access to their venues, bookings, calendar |
| Partner | Service providers | Access to their services and quote requests |
| Customer | End users | Access to search, booking, profile tools |

### Role Detection

Roles are extracted from the user profile:

```python
def extract_user_roles(profile: Dict[str, Any]) -> List[str]:
    """Extract user roles from profile."""
    roles = []
    roles_data = profile.get("roles", {})
    
    # Admin detection
    if (roles_data.get("is_staff") or 
        roles_data.get("is_superuser") or 
        roles_data.get("is_admin")):
        roles.append(UserRoles.ADMIN)
    
    if roles_data.get("is_manager"):
        roles.append(UserRoles.MANAGER)
    
    if roles_data.get("is_partner"):
        roles.append(UserRoles.PARTNER)
    
    # Default to customer if no specific roles
    if not roles:
        roles.append(UserRoles.CUSTOMER)
    
    return roles
```

## Permission Decorators

### `@require_role`

Restricts tool access to specific roles:

```python
from mcp_server.auth.permissions import require_role, UserRoles

@require_role([UserRoles.ADMIN])
async def admin_only_tool(
    ctx: Context,
    param: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """Tool only accessible by admins."""
    # api_client and user_profile are injected by the decorator
    pass
```

**How it works:**

1. Extracts JWT token from context
2. Creates API client with token
3. Fetches user profile from API
4. Extracts user roles from profile
5. Verifies user has at least one required role
6. Injects `api_client` and `user_profile` into function
7. Calls the wrapped function

**Multiple roles:**

```python
@require_role([UserRoles.ADMIN, UserRoles.MANAGER])
async def admin_or_manager_tool(...):
    """Accessible by admins OR managers."""
    pass
```

### `@require_venue_access`

Verifies the user has access to a specific venue:

```python
from mcp_server.auth.permissions import require_venue_access

@require_venue_access
async def venue_specific_tool(
    ctx: Context,
    venue_slug: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """Tool that requires venue access."""
    pass
```

**How it works:**

1. Validates user authentication (like `@require_role`)
2. Extracts `venue_slug` from function parameters
3. Verifies user is a manager of the specified venue
4. Raises `PermissionError` if access denied

## Implementing Secure Tools

### Basic Template

```python
"""Tool module docstring."""

import logging
from typing import Any, Dict, Optional

from fastmcp import Context

from mcp_server.api.client import APIError
from mcp_server.auth.permissions import UserRoles, require_role
from mcp_server.utils.error_handlers import handle_api_error

logger = logging.getLogger(__name__)


@require_role([UserRoles.MANAGER])
async def my_secure_tool(
    ctx: Context,
    required_param: str,
    optional_param: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """
    Tool description for AI assistants.
    
    Args:
        ctx: FastMCP context (injected by FastMCP)
        required_param: Description of required parameter
        optional_param: Description of optional parameter
    
    Returns:
        Human-readable result string
    
    Raises:
        PermissionError: If user doesn't have manager role
    """
    try:
        # Use api_client for API calls
        response = await api_client.get("/endpoint/", params={"q": required_param})
        data = response.data
        
        # Format and return result
        return format_result(data)
    except APIError as e:
        return handle_api_error(e, "operation description", logger)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return f"An error occurred: {str(e)}"
```

### Multi-Role Access

For tools accessible by multiple roles:

```python
@require_role([UserRoles.CUSTOMER, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.ADMIN])
async def search_venues(
    ctx: Context,
    query: str,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """Search venues - accessible by all authenticated users."""
    pass
```

### Role-Specific Behavior

Implement different behavior based on role:

```python
@require_role([UserRoles.ADMIN, UserRoles.MANAGER])
async def list_bookings(
    ctx: Context,
    venue_slug: Optional[str] = None,
    api_client: Any = None,
    user_profile: Dict[str, Any] = None,
) -> str:
    """List bookings with role-specific filtering."""
    roles = extract_user_roles(user_profile)
    
    if UserRoles.ADMIN in roles:
        # Admins see all bookings
        endpoint = "/admin/bookings/"
    else:
        # Managers see only their venues' bookings
        endpoint = "/manager/bookings/"
    
    response = await api_client.get(endpoint)
    return format_bookings(response.data)
```

## Error Handling

### Authentication Errors

```python
from mcp_server.api.client import AuthenticationError

try:
    response = await api_client.get("/protected/")
except AuthenticationError:
    return "Authentication failed. Please check your token."
```

### Permission Errors

```python
from mcp_server.api.client import PermissionError

try:
    response = await api_client.get("/admin/")
except PermissionError:
    return "You don't have permission to access this resource."
```

## Security Best Practices

### 1. Always Use Decorators

Never access protected endpoints without role checks:

```python
# ✅ Good
@require_role([UserRoles.ADMIN])
async def admin_tool(...):
    pass

# ❌ Bad - no authentication
async def insecure_tool(...):
    pass
```

### 2. Validate Input

Always validate user input:

```python
from mcp_server.utils.validators import is_valid_email

if email and not is_valid_email(email):
    return "Please provide a valid email address."
```

### 3. Don't Log Sensitive Data

```python
# ✅ Good
logger.info(f"User {user_id} requested data")

# ❌ Bad - logging tokens
logger.info(f"Token: {token}")
```

### 4. Handle Errors Gracefully

```python
try:
    # Operation
except APIError as e:
    # Use centralized handler
    return handle_api_error(e, "operation", logger)
except Exception as e:
    # Log and return user-friendly message
    logger.error(f"Unexpected error: {e}")
    return "An unexpected error occurred."
```

### 5. Minimal Permissions

Request only the permissions needed:

```python
# ✅ Good - specific role
@require_role([UserRoles.MANAGER])

# ❌ Bad - too broad when not needed
@require_role([UserRoles.ADMIN, UserRoles.MANAGER, UserRoles.PARTNER, UserRoles.CUSTOMER])
```

## Testing Authentication

### Mock API Client

```python
import pytest
from unittest.mock import AsyncMock, MagicMock

@pytest.fixture
def mock_api_client():
    """Create mock API client."""
    client = MagicMock()
    client.get = AsyncMock(return_value=MagicMock(data={"results": []}))
    return client

@pytest.fixture
def mock_user_profile():
    """Create mock user profile."""
    return {
        "id": "usr_123",
        "email": "test@example.com",
        "roles": {"is_manager": True}
    }
```

### Testing Role Restrictions

```python
async def test_admin_tool_denies_manager():
    """Test that manager cannot access admin tools."""
    with pytest.raises(PermissionError):
        await admin_only_tool(
            ctx=mock_context,
            api_client=mock_api_client,
            user_profile={"roles": {"is_manager": True}}
        )
```

