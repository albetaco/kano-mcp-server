# MCP Server Architecture

## Overview

The KanoParty MCP Server is built using FastMCP framework and provides a natural language interface to the KanoParty Mobile API.

## Architecture

```
┌─────────────────┐
│  AI Assistant   │  (Claude, ChatGPT, etc.)
│  (MCP Client)   │
└────────┬────────┘
         │ MCP Protocol
         │ (JSON-RPC over stdio/HTTP)
         ▼
┌─────────────────┐
│  KanoParty MCP  │
│     Server      │
│   (FastMCP)     │
└────────┬────────┘
         │ HTTP/REST
         │ JWT Authentication
         ▼
┌─────────────────┐
│  KanoParty      │
│  Mobile API     │
│  (/api/v1/      │
│   mobile/)      │
└─────────────────┘
```

## Components

### Core Modules

- **`main.py`**: FastMCP server entry point
- **`config.py`**: Configuration management using Pydantic Settings
- **`auth/`**: Authentication and authorization
  - `jwt_handler.py`: JWT token extraction and validation
  - `permissions.py`: Role-based access control and permission decorators
- **`api/`**: API client classes
  - `client.py`: Base HTTP client with retry logic
  - `clients.py`: Role-specific API clients (Manager, Partner, Admin, Customer)
- **`utils/`**: Utility functions

## Authentication Flow

1. MCP client provides JWT token in context
2. Server extracts token using `JWTHandler.extract_token_from_context()`
3. Token is validated (optional verification if secret key is configured)
4. User profile is fetched from Mobile API `/auth/user-profile/`
5. User roles are extracted from profile
6. Permission decorators enforce role-based access

## Permission System

### Role-Based Access Control

- **Admin**: Full platform access (when endpoints available)
- **Manager**: Access to their venues and bookings
- **Partner**: Access to their quote requests and services
- **Customer**: Access to their own bookings and profile

### Permission Decorators

- `@require_role([roles])`: Require specific user roles
- `@require_venue_access(venue_slug_param)`: Require access to specific venue

## Error Handling

- **Retry Logic**: Automatic retry with exponential backoff for network errors
- **Rate Limiting**: Handles 429 responses with backoff
- **Error Types**: Specific exceptions for different error scenarios
  - `AuthenticationError`: 401 errors
  - `PermissionError`: 403 errors
  - `NotFoundError`: 404 errors
  - `APIError`: Other API errors

## Configuration

Configuration is managed via environment variables with `KANOPARTY_` prefix:

- `KANOPARTY_API_BASE_URL`: Mobile API base URL
- `KANOPARTY_API_TIMEOUT`: Request timeout in seconds
- `KANOPARTY_LOG_LEVEL`: Logging level
- `KANOPARTY_JWT_SECRET_KEY`: Optional JWT secret for token validation

