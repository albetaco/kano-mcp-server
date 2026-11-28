# Troubleshooting Guide

This guide helps diagnose and resolve common issues with the KanoParty MCP Server.

## Quick Diagnostics

### Health Check

```bash
# Docker
docker exec kanoparty-mcp python -c "from mcp_server.config import settings; print(f'Environment: {settings.environment}'); print('OK')"

# Direct
python -c "from mcp_server.config import settings; print(f'Environment: {settings.environment}'); print('OK')"
```

### Check Configuration

```bash
# Print current settings
docker exec kanoparty-mcp python -c "
from mcp_server.config import settings
print(f'Environment: {settings.environment}')
print(f'API URL: {settings.api_url}')
print(f'Log Level: {settings.log_level}')
print(f'Cache TTL: {settings.cache_profile_ttl}s')
"
```

## Common Issues

### 1. Authentication Errors

#### Symptoms

- `401 Unauthorized` responses
- `Authentication failed. Invalid or expired token.`
- `No authentication token provided.`

#### Causes & Solutions

**No token provided:**

```bash
# Set token via environment variable
export KANOPARTY_ACCESS_TOKEN="your-jwt-token"
```

**Token expired:**

```bash
# Check token expiration
python -c "
import jwt
token = 'your-token-here'
decoded = jwt.decode(token, options={'verify_signature': False})
print(f'Expires: {decoded.get(\"exp\")}')
"
```

**Invalid token format:**

- Ensure token doesn't have `Bearer ` prefix when setting via environment
- Token should be the raw JWT string

### 2. Permission Denied

#### Symptoms

- `403 Forbidden` responses
- `Access denied. Required roles: [...], User roles: [...]`
- `You don't have permission to access venue 'xxx'`

#### Causes & Solutions

**Wrong user role:**

```python
# Check user roles
from mcp_server.auth.permissions import get_user_profile, extract_user_roles

profile = await get_user_profile(api_client)
roles = extract_user_roles(profile)
print(f"User roles: {roles}")
```

**Not a venue manager:**

- Ensure user has `is_manager: true` in their profile
- Verify venue is in user's `manager_venues` list

### 3. API Connection Issues

#### Symptoms

- `Connection refused`
- `Timeout` errors
- `Network error after X attempts`

#### Causes & Solutions

**Wrong API URL:**

```bash
# Check URL is accessible
curl -v https://www.kanoparty.gr/api/v1/mobile/health/
```

**Timeout too short:**

```bash
# Increase timeout
export KANOPARTY_API_TIMEOUT=60
```

**Network issues:**

```bash
# Test DNS resolution
nslookup kanoparty.gr

# Test connectivity
curl -I https://kanoparty.gr
```

### 4. High Response Times

#### Symptoms

- Responses > 5 seconds
- Timeouts on complex queries
- Slow list operations

#### Causes & Solutions

**Check cache hit rate:**

```python
from mcp_server.utils.cache import get_profile_cache
cache = get_profile_cache()
print(cache.get_stats())
# Target: hit_rate > 90%
```

**Reduce response size:**

```bash
# Limit items returned
export KANOPARTY_RESPONSE_MAX_ITEMS=20
```

**Increase parallelism:**

```bash
export KANOPARTY_MAX_CONCURRENT_REQUESTS=15
```

### 5. Memory Issues

#### Symptoms

- Out of memory errors
- Increasing memory usage over time
- Slow garbage collection

#### Causes & Solutions

**Reduce cache size:**

```bash
export KANOPARTY_CACHE_MAX_SIZE=500
```

**Limit response sizes:**

```bash
export KANOPARTY_RESPONSE_MAX_CHARS=2000
```

**Check for memory leaks:**

```python
import tracemalloc
tracemalloc.start()

# Run operations...

current, peak = tracemalloc.get_traced_memory()
print(f"Current memory: {current / 1024 / 1024:.1f} MB")
print(f"Peak memory: {peak / 1024 / 1024:.1f} MB")
```

### 6. Rate Limiting

#### Symptoms

- `429 Too Many Requests`
- Exponential backoff messages in logs
- Slow responses due to retries

#### Causes & Solutions

**Reduce concurrent requests:**

```bash
export KANOPARTY_MAX_CONCURRENT_REQUESTS=5
```

**Increase retry delay:**

```bash
export KANOPARTY_API_RETRY_DELAY=2.0
```

**Check rate limit headers:**

```python
# Mobile API returns rate limit info
# X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset
```

### 7. Validation Errors

#### Symptoms

- `Invalid UUID format`
- `Invalid email format`
- `Date parsing failed`

#### Causes & Solutions

**UUID format:**

```python
# Valid: "550e8400-e29b-41d4-a716-446655440000"
# Invalid: "550e8400", "not-a-uuid"
```

**Date formats supported:**

```python
# ISO format: "2025-01-15"
# Natural: "tomorrow", "next Saturday", "January 15th"
# Relative: "last week", "next month"
```

**Email format:**

```python
# Valid: "user@example.com"
# Invalid: "user@", "@example.com", "user"
```

## Debug Mode

Enable debug logging for detailed troubleshooting:

```bash
export KANOPARTY_LOG_LEVEL=DEBUG

# Restart server
docker restart kanoparty-mcp
```

### Debug Log Examples

**Successful request:**

```
DEBUG - Making GET request to https://www.kanoparty.gr/api/v1/mobile/auth/user-profile/
DEBUG - Cache miss for key: profile:abc123, fetching...
DEBUG - Cache set for key: profile:abc123
```

**Failed request:**

```
WARNING - Rate limited. Retrying in 1.0s (attempt 1/4)
WARNING - Rate limited. Retrying in 2.0s (attempt 2/4)
ERROR - Request failed after 4 attempts: 429 Too Many Requests
```

## Log Analysis

### Find Errors

```bash
# Docker
docker logs kanoparty-mcp 2>&1 | grep -i error

# Tail logs
docker logs -f kanoparty-mcp 2>&1 | grep -E "(ERROR|WARNING)"
```

### Performance Analysis

```bash
# Find slow requests (> 5s)
docker logs kanoparty-mcp 2>&1 | grep -E "completed in [5-9]\.|completed in [0-9]{2,}"
```

### Authentication Issues

```bash
# Find auth failures
docker logs kanoparty-mcp 2>&1 | grep -E "(401|authentication|token)"
```

## Testing Connectivity

### Test Mobile API

```bash
# Health check
curl -s https://www.kanoparty.gr/api/v1/mobile/health/ | jq .

# Authenticated request
curl -s -H "Authorization: Bearer $KANOPARTY_ACCESS_TOKEN" \
  https://www.kanoparty.gr/api/v1/mobile/auth/user-profile/ | jq .
```

### Test MCP Tools

```python
# Test health check
from mcp_server.main import health_check
result = await health_check()
print(result)  # Should print health status

# Test admin tool (with proper auth)
from mcp_server.tools.admin.analytics import check_system_health
result = await check_system_health(ctx=authenticated_context)
print(result)
```

## Recovery Procedures

### Restart Container

```bash
# Graceful restart
docker restart kanoparty-mcp

# Force restart
docker kill kanoparty-mcp
docker start kanoparty-mcp
```

### Clear Cache

```python
# Clear all caches
from mcp_server.utils.cache import get_profile_cache, get_venue_cache

await get_profile_cache().clear()
await get_venue_cache().clear()
```

### Reset Configuration

```bash
# Reset to defaults
unset KANOPARTY_LOG_LEVEL
unset KANOPARTY_API_TIMEOUT
# ... unset other custom settings

# Restart with defaults
docker restart kanoparty-mcp
```

## Getting Help

### Information to Collect

When reporting issues, include:

1. **Error message** (full text)
2. **Environment** (development/staging/production)
3. **MCP server version** (`KANOPARTY_SERVER_VERSION`)
4. **Log output** (last 50 lines with DEBUG level)
5. **Steps to reproduce**

### Support Channels

- **GitHub Issues**: https://github.com/albetaco/kano-mcp-server/issues
- **Documentation**: https://github.com/albetaco/kano-mcp-server/docs

### Diagnostic Script

Run this script to collect diagnostic information:

```bash
#!/bin/bash
echo "=== KanoParty MCP Server Diagnostics ==="
echo ""
echo "--- Environment ---"
env | grep KANOPARTY

echo ""
echo "--- Config Check ---"
docker exec kanoparty-mcp python -c "
from mcp_server.config import settings
print(f'Environment: {settings.environment}')
print(f'API URL: {settings.api_url}')
print(f'Log Level: {settings.log_level}')
print(f'Version: {settings.server_version}')
"

echo ""
echo "--- Last 20 Log Lines ---"
docker logs --tail 20 kanoparty-mcp 2>&1

echo ""
echo "--- Container Status ---"
docker ps -f name=kanoparty-mcp
```
