# Obtaining a JWT Token for KanoParty MCP Server

This guide explains how to obtain a JWT (JSON Web Token) for authenticating with the KanoParty MCP Server.

## Overview

The KanoParty MCP Server uses JWT Bearer authentication. You need a valid JWT token from the KanoParty platform to:

- Access protected MCP tools
- Identify your user role (Admin, Manager, Partner, Customer)
- Access venue-specific features

## Token Structure

KanoParty JWT tokens contain the following claims:

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "exp": 1735689600,
  "iat": 1735603200,
  "token_type": "access"
}
```

| Claim | Description |
|-------|-------------|
| `user_id` | Unique user identifier (UUID) |
| `email` | User's email address |
| `exp` | Token expiration timestamp (Unix time) |
| `iat` | Token issued-at timestamp (Unix time) |
| `token_type` | Token type (typically "access") |

## Token Lifetimes

| Token Type | Lifetime | Purpose |
|------------|----------|---------|
| Access Token | 1 hour | API authentication |
| Refresh Token | 30 days | Obtaining new access tokens |

## Methods to Obtain a Token

### Method 1: Via KanoParty Web Application (Recommended)

The easiest way to obtain a token is through the KanoParty web application:

1. **Sign in to KanoParty**
   - Go to [https://kanoparty.gr](https://kanoparty.gr)
   - Sign in with your account (email/password or social login)

2. **Access Developer Settings** (for API users)
   - Navigate to your account settings
   - Look for API access or developer options
   - Generate an API token

3. **Copy the Token**
   - The token will be displayed once
   - Store it securely (it won't be shown again)

### Method 2: Via Social Authentication

KanoParty supports social authentication:

1. **Sign in via Social Provider**
   - Use Google, Facebook, or Apple to sign in
   - The platform issues a JWT upon successful authentication

2. **Token is Available in Session**
   - After social login, your session contains the JWT
   - Mobile apps receive the token in the OAuth callback

### Method 3: For Developers (Test Environment)

During development, you can generate tokens programmatically:

```python
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

User = get_user_model()

# Get or create a user
user = User.objects.get(email="developer@example.com")

# Generate tokens
refresh = RefreshToken.for_user(user)
access_token = str(refresh.access_token)
refresh_token = str(refresh)

print(f"Access Token: {access_token}")
print(f"Refresh Token: {refresh_token}")
```

### Method 4: Via Mobile App (iOS/Android)

If you're building a mobile app:

1. User authenticates through the app
2. App receives tokens via the authentication flow
3. App stores tokens securely (Keychain/Keystore)
4. Tokens are passed to MCP server when needed

## Using the Token with MCP Server

### Option 1: Environment Variable (Simplest)

Set the token as an environment variable:

```bash
export KANOPARTY_ACCESS_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

Or in your `.env` file:

```bash
KANOPARTY_ACCESS_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

The MCP server automatically reads this variable:

```python
# From mcp_server/auth/permissions.py
token = os.getenv("KANOPARTY_ACCESS_TOKEN")
```

### Option 2: Context State (For AI Assistants)

AI assistants can pass the token in the MCP context:

```python
# Set token in context
ctx.set_state("access_token", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...")

# The server checks these keys in order:
# - access_token
# - token
# - auth_token
# - bearer_token
```

### Option 3: Authorization Header (HTTP Requests)

For direct API calls:

```bash
curl -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
     https://api.kanoparty.gr/api/v1/mobile/auth/account/
```

## Token Refresh

Access tokens expire after 1 hour. To refresh:

### Manual Refresh

```bash
# Use refresh token to get new access token
curl -X POST https://kanoparty.gr/api/token/refresh/ \
     -H "Content-Type: application/json" \
     -d '{"refresh": "your-refresh-token-here"}'
```

### Automatic Refresh

The MCP server does **not** automatically refresh tokens. You need to:

1. Monitor token expiration
2. Request a new token before the current one expires
3. Update the `KANOPARTY_ACCESS_TOKEN` environment variable

## Verifying Your Token

### Check Token Contents

Decode your token (without verification) at [jwt.io](https://jwt.io) to inspect:

- User ID
- Expiration time
- Claims

### Test Token Validity

Use the MCP health check or account endpoint:

```bash
# Via MCP Server
make shell
poetry run python -c "
from mcp_server.api.client import BaseAPIClient
import asyncio

async def test():
    client = BaseAPIClient(token='your-token-here')
    response = await client.get('/auth/account/')
    print(response.data)

asyncio.run(test())
"
```

## Token Security Best Practices

### Do

✅ Store tokens securely (environment variables, secure storage)
✅ Use HTTPS for all token transmissions
✅ Rotate tokens regularly
✅ Monitor for unauthorized access
✅ Revoke tokens when compromised

### Don't

❌ Log tokens in application logs
❌ Store tokens in version control
❌ Share tokens across environments
❌ Use tokens in client-side JavaScript
❌ Ignore token expiration warnings

## Troubleshooting

### "No authentication token provided"

**Cause**: Token not found in expected locations.

**Solution**:
1. Check `KANOPARTY_ACCESS_TOKEN` environment variable
2. Verify token is passed in context state
3. Ensure token is not empty or malformed

### "Token has expired"

**Cause**: Access token lifetime exceeded.

**Solution**:
1. Obtain a new token
2. Use refresh token to get new access token
3. Implement automatic token refresh in your application

### "Invalid token"

**Cause**: Token is malformed or tampered with.

**Solution**:
1. Re-authenticate to get a fresh token
2. Verify token format (three parts separated by dots)
3. Check for encoding issues (no extra whitespace)

### "Permission denied"

**Cause**: User doesn't have required role.

**Solution**:
1. Verify your account has the correct role (Admin/Manager/Partner/Customer)
2. Contact KanoParty support if role is incorrect
3. Use a different account with appropriate permissions

## Role-Based Access

Your token grants access based on your KanoParty role:

| Role | Access Level |
|------|--------------|
| **Admin** | Full platform access, user management, analytics |
| **Manager** | Venue management, bookings, calendar, statistics |
| **Partner** | Service management, quote requests |
| **Customer** | Search venues, make bookings, manage profile |

The server automatically detects your role from the user profile associated with your token.

## Quick Reference

```bash
# Set token in environment
export KANOPARTY_ACCESS_TOKEN="your-jwt-token"

# Verify token works
cd /path/to/kano-mcp-server
make shell
# Then in container:
poetry run python -c "
import os
import jwt
token = os.getenv('KANOPARTY_ACCESS_TOKEN')
decoded = jwt.decode(token, options={'verify_signature': False})
print(f'User ID: {decoded.get(\"user_id\")}')
print(f'Email: {decoded.get(\"email\")}')
import time
exp = decoded.get('exp')
if exp:
    remaining = exp - time.time()
    print(f'Expires in: {remaining/60:.0f} minutes')
"
```

## Related Documentation

- [Authentication & Authorization](developer/authentication.md) - Technical authentication details
- [Docker Setup Guide](docker-setup.md) - Environment configuration
- [API Reference](api-reference.md) - Available MCP tools

