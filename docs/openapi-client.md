# OpenAPI Client Generation Guide

This guide explains how to work with OpenAPI specifications and generated Python clients in the KanoParty MCP Server.

## Overview

The KanoParty MCP Server uses OpenAPI specifications to generate type-safe Python clients for the KanoParty Mobile API. This ensures:

- **Type Safety**: All API calls are type-checked at development time
- **Accuracy**: Client code matches the API specification exactly
- **Maintainability**: Client updates automatically when the API changes
- **Documentation**: Generated code includes API documentation

## OpenAPI Specification

### Source

The OpenAPI specification is fetched from:
- **URL**: https://www.kanoparty.gr/api/v1/mobile/schema/
- **Format**: OpenAPI 3.0.3
- **Version**: 1.0.0

### Storage

The specification is stored in:
- **File**: `openapi/kanoparty-mobile-api.yaml`
- **Location**: Repository root under `openapi/` directory
- **Version Control**: The spec is committed to git to track API changes over time

## Fetching the Latest Specification

### Using Make (Recommended)

```bash
make fetch-openapi-spec
```

### Using Script Directly

```bash
./scripts/fetch-openapi-spec.sh
```

### What It Does

1. Downloads the latest OpenAPI spec from KanoParty API
2. Validates the YAML format (if `yq` is available)
3. Adds metadata header with:
   - Source URL
   - Fetch timestamp
   - Instructions for updating
4. Saves to `openapi/kanoparty-mobile-api.yaml`

### Error Handling

The script includes robust error handling:
- Checks for `curl` or `wget` availability
- Validates HTTP response codes
- Provides clear error messages on failure
- Exits with appropriate error codes

## Generating the Python Client

### Using Make (Recommended)

```bash
make generate-client
```

### Using Script Directly

```bash
./scripts/generate-client.sh
```

### What It Does

1. Validates that the OpenAPI spec exists
2. Removes old generated client (if present)
3. Generates new Python client using `openapi-python-client`
4. Formats generated code with `black` and `isort`
5. Validates that generation was successful

### Generated Client Location

The generated client is saved to:
- **Directory**: `src/mcp_server/api/generated/`
- **Structure**:
  ```
  generated/
  ├── __init__.py
  ├── client.py              # Main client class
  ├── errors.py              # Error classes
  ├── types.py               # Type definitions
  ├── api/                   # API endpoint methods
  │   ├── account/           # Account endpoints
  │   ├── manager/           # Manager endpoints
  │   ├── partner/           # Partner endpoints
  │   └── ...
  └── models/                # Pydantic models
  ```

## Using the Generated Client

### Basic Usage

```python
from mcp_server.api.generated import Client
from mcp_server.api.generated.models import AccountDetail

# Create client instance
client = Client(
    base_url="https://kanoparty.gr",
    token="your-jwt-token"
)

# Make API calls
response = client.account.auth_account_retrieve()
account: AccountDetail = response.parsed
```

### With Authentication

```python
from mcp_server.api.generated import Client

# Client automatically includes token in Authorization header
client = Client(
    base_url="https://kanoparty.gr",
    token="your-jwt-token"
)

# All requests are authenticated
profile = client.core.auth_user_profile_retrieve()
```

### Error Handling

```python
from mcp_server.api.generated import Client
from mcp_server.api.generated.errors import UnexpectedStatus

try:
    response = client.manager.manager_venues_retrieve(venue_slug="my-venue")
    venue = response.parsed
except UnexpectedStatus as e:
    if e.status_code == 404:
        print("Venue not found")
    elif e.status_code == 403:
        print("Access denied")
    else:
        print(f"API error: {e.status_code}")
```

## Updating the Client

When the KanoParty API changes, update the client:

### Step-by-Step Process

1. **Fetch the latest spec:**
   ```bash
   make fetch-openapi-spec
   ```

2. **Review changes:**
   ```bash
   git diff openapi/kanoparty-mobile-api.yaml
   ```

3. **Regenerate the client:**
   ```bash
   make generate-client
   ```

4. **Review generated changes:**
   ```bash
   git diff src/mcp_server/api/generated/
   ```

5. **Test the changes:**
   ```bash
   make test
   ```

6. **Commit both spec and client:**
   ```bash
   git add openapi/ src/mcp_server/api/generated/
   git commit -m "chore: Update OpenAPI spec and regenerate client"
   ```

### One-Command Update

For convenience, use the combined command:

```bash
make update-openapi
```

This fetches the spec and generates the client in one step.

## Integration with MCP Server

### Current Architecture

The MCP server currently uses a custom `BaseAPIClient` for API calls. The generated client can be integrated in several ways:

1. **Direct Replacement**: Replace `BaseAPIClient` with generated client
2. **Hybrid Approach**: Use generated client for new features, keep `BaseAPIClient` for existing code
3. **Wrapper Pattern**: Wrap generated client to match existing `BaseAPIClient` interface

### Example Integration

```python
from mcp_server.api.generated import Client as GeneratedClient
from mcp_server.api.client import BaseAPIClient

class APIClientWrapper(BaseAPIClient):
    """Wrapper around generated client to match BaseAPIClient interface."""
    
    def __init__(self, access_token: str):
        super().__init__(access_token)
        self._generated = GeneratedClient(
            base_url=self.base_url,
            token=access_token
        )
    
    async def get(self, endpoint: str):
        # Map endpoint to generated client method
        # ...
        pass
```

## Best Practices

### Version Control

- ✅ **Commit the OpenAPI spec** - Track API changes over time
- ✅ **Commit the generated client** - Ensures reproducibility
- ✅ **Review changes** - Always review spec and client changes before committing

### Testing

- ✅ **Test after regeneration** - Ensure compatibility with existing code
- ✅ **Update tests** - Update tests when API changes
- ✅ **Check for breaking changes** - Review generated code for API changes

### Maintenance

- ✅ **Regular updates** - Periodically fetch latest spec to stay current
- ✅ **Monitor API changes** - Watch for breaking changes in the spec
- ✅ **Document changes** - Document any manual modifications to generated code

## Troubleshooting

### Client Generation Fails

**Problem**: `openapi-python-client` command not found

**Solution**: Ensure dependencies are installed:
```bash
make install
```

### Formatting Issues

**Problem**: Generated code doesn't match project formatting

**Solution**: The generation script automatically formats code. If issues persist:
```bash
make format
```

### Import Errors

**Problem**: Cannot import generated client

**Solution**: Ensure the client was generated successfully:
```bash
ls -la src/mcp_server/api/generated/
```

### API Changes

**Problem**: Generated client doesn't match current API

**Solution**: Fetch and regenerate:
```bash
make update-openapi
```

## Related Documentation

- [OpenAPI README](../openapi/README.md) - Quick reference
- [Docker Setup Guide](docker-setup.md) - Development environment
- [Architecture Documentation](architecture.md) - System architecture

