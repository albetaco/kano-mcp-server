# Architecture Overview

## Introduction

The KanoParty MCP Server is a Model Context Protocol (MCP) server that enables AI assistants to interact with the KanoParty platform. It acts as a bridge between natural language requests and the KanoParty Mobile API.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        AI Assistant                              │
│                 (Claude, GPT, Cursor, etc.)                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ MCP Protocol
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     KanoParty MCP Server                         │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    FastMCP Framework                     │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │    │
│  │  │ Tool Router │  │  Context    │  │   Schema    │      │    │
│  │  │             │  │  Manager    │  │  Generator  │      │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘      │    │
│  └─────────────────────────────────────────────────────────┘    │
│                              │                                   │
│  ┌───────────────────────────┼───────────────────────────────┐  │
│  │                     Tool Modules                           │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐       │  │
│  │  │  Admin  │  │ Manager │  │ Partner │  │Customer │       │  │
│  │  │  Tools  │  │  Tools  │  │  Tools  │  │  Tools  │       │  │
│  │  └─────────┘  └─────────┘  └─────────┘  └─────────┘       │  │
│  └───────────────────────────┼───────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────┼───────────────────────────────┐  │
│  │                     Core Components                        │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │  │
│  │  │    Auth     │  │     API     │  │   Utils     │        │  │
│  │  │  Handlers   │  │   Client    │  │  (Format,   │        │  │
│  │  │             │  │             │  │   Parse)    │        │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘        │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTPS / REST API
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   KanoParty Mobile API                           │
│                     (Django REST Framework)                      │
└─────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
src/mcp_server/
├── __init__.py
├── main.py              # Entry point, tool registration
├── config.py            # Configuration management
│
├── api/                 # API client layer
│   ├── __init__.py
│   ├── client.py        # Base HTTP client
│   ├── clients.py       # Role-specific clients
│   └── generated/       # Auto-generated OpenAPI client
│
├── auth/                # Authentication & authorization
│   ├── __init__.py
│   ├── jwt_handler.py   # JWT token operations
│   └── permissions.py   # Role-based access control
│
├── tools/               # MCP tool implementations
│   ├── __init__.py
│   ├── admin/           # Admin-only tools
│   │   ├── __init__.py
│   │   ├── users.py
│   │   ├── venues.py
│   │   ├── bookings.py
│   │   ├── quotes.py
│   │   └── analytics.py
│   ├── manager/         # Manager tools
│   │   ├── __init__.py
│   │   ├── venues.py
│   │   ├── bookings.py
│   │   ├── calendar.py
│   │   ├── revenue.py
│   │   └── notifications.py
│   ├── partner/         # Partner tools
│   │   ├── __init__.py
│   │   ├── quotes.py
│   │   ├── services.py
│   │   └── notifications.py
│   └── customer/        # Customer tools
│       ├── __init__.py
│       ├── venues.py
│       ├── availability.py
│       ├── bookings.py
│       ├── profile.py
│       └── rendering.py
│
└── utils/               # Shared utilities
    ├── __init__.py
    ├── parsers.py       # Natural language parsing
    ├── formatters.py    # Response formatting
    ├── validators.py    # Input validation
    └── error_handlers.py # Centralized error handling
```

## Core Components

### 1. FastMCP Framework

The server is built on [FastMCP](https://github.com/jlowin/fastmcp), a Python framework for building MCP servers. FastMCP provides:

- **Tool Registration**: Decorator-based tool definition
- **Context Injection**: Automatic dependency injection for tools
- **Schema Generation**: Automatic OpenAPI schema from type hints
- **Transport Layer**: Handles MCP protocol communication

```python
from fastmcp import FastMCP

mcp = FastMCP("KanoParty MCP Server")

@mcp.tool()
async def my_tool(ctx: Context, param: str) -> str:
    """Tool description."""
    return "result"
```

### 2. API Client

The `BaseAPIClient` provides an async HTTP client for communicating with the KanoParty Mobile API:

```python
from mcp_server.api.client import BaseAPIClient

client = BaseAPIClient(
    base_url="https://www.kanoparty.gr/api/v1/mobile",
    access_token="jwt_token",
    timeout=30
)

response = await client.get("/venues/")
response = await client.post("/bookings/", data={...})
```

Features:
- Async HTTP requests with HTTPX
- Automatic retry logic
- Custom exception hierarchy
- JWT authentication

### 3. Authentication

JWT-based authentication with role-based access control:

```python
from mcp_server.auth.permissions import require_role, UserRoles

@require_role([UserRoles.MANAGER])
async def manager_only_tool(ctx: Context, ...):
    # Only managers can access this
    pass
```

The `require_role` decorator:
1. Extracts the JWT token from context
2. Validates the token
3. Fetches user profile
4. Checks user roles
5. Injects `api_client` and `user_profile` into the function

### 4. Tool Modules

Tools are organized by user role:

| Module | Description | Example Tools |
|--------|-------------|---------------|
| `admin/` | Platform administration | User management, system health |
| `manager/` | Venue management | Bookings, calendar, revenue |
| `partner/` | Service provider tools | Quote requests, services |
| `customer/` | Customer-facing tools | Search, availability, bookings |

### 5. Utilities

Shared utilities for common operations:

- **`parsers.py`**: Natural language date/query parsing
- **`formatters.py`**: Response formatting for display
- **`validators.py`**: Input validation helpers
- **`error_handlers.py`**: Centralized error handling

## Data Flow

### Request Flow

```
1. AI Assistant sends tool call
           │
           ▼
2. FastMCP routes to tool function
           │
           ▼
3. Permission decorator validates access
   ├── Extract JWT from context
   ├── Validate token
   ├── Check user roles
   └── Inject dependencies
           │
           ▼
4. Tool function executes
   ├── Parse input parameters
   ├── Call API client
   └── Format response
           │
           ▼
5. Return formatted string to AI
```

### Authentication Flow

```
1. User provides JWT token
           │
           ▼
2. Token stored in FastMCP context
           │
           ▼
3. @require_role decorator extracts token
           │
           ▼
4. Fetch user profile from API
           │
           ▼
5. Extract roles from profile
           │
           ▼
6. Verify required role(s)
           │
           ▼
7. Inject api_client and user_profile
```

## Configuration

Configuration is managed through Pydantic settings:

```python
from mcp_server.config import settings

# Available settings
settings.api_url          # KanoParty API base URL
settings.api_timeout      # API request timeout
settings.server_name      # MCP server name
settings.server_version   # Server version
settings.log_level        # Logging level
```

Environment variables:
- `KANOPARTY_API_BASE_URL`
- `KANOPARTY_API_TIMEOUT`
- `KANOPARTY_ACCESS_TOKEN`
- `LOG_LEVEL`

## Error Handling

Centralized error handling provides consistent error responses:

```python
from mcp_server.utils.error_handlers import handle_api_error
from mcp_server.api.client import APIError

try:
    response = await api_client.get("/endpoint/")
except APIError as e:
    return handle_api_error(e, "operation name", logger)
```

Exception hierarchy:
- `APIError`: Base API error
- `AuthenticationError`: 401 errors
- `PermissionError`: 403 errors
- `NotFoundError`: 404 errors
- `ValidationError`: 400 errors

## Testing

Tests are organized to mirror the source structure:

```
tests/
├── conftest.py          # Shared fixtures
├── test_api_client.py   # API client tests
├── test_auth.py         # Authentication tests
├── tools/
│   ├── admin/
│   ├── manager/
│   ├── partner/
│   └── customer/
└── utils/
    ├── test_parsers.py
    ├── test_formatters.py
    └── test_validators.py
```

Run tests with:
```bash
make test
```

## Performance Considerations

1. **Connection Pooling**: HTTPX client reuses connections
2. **Async Operations**: All API calls are non-blocking
3. **Concurrent Requests**: Use `asyncio.gather()` for parallel API calls
4. **Response Formatting**: Lazy formatting only when needed

## Security

1. **JWT Validation**: All requests require valid JWT tokens
2. **Role-Based Access**: Tools are restricted by user role
3. **Input Validation**: All inputs are validated before processing
4. **No Sensitive Data in Logs**: Tokens and passwords are never logged

