# OpenAPI Specifications

This directory contains OpenAPI specifications for the APIs used by the KanoParty MCP Server.

For detailed documentation on working with OpenAPI specs and generated clients, see [OpenAPI Client Guide](../docs/openapi-client.md).

## KanoParty Mobile API

- **File**: `kanoparty-mobile-api.yaml`
- **Source**: https://www.kanoparty.gr/api/v1/mobile/schema/
- **Version**: 1.0.0
- **Format**: OpenAPI 3.0.3

### Fetching the Latest Spec

To fetch the latest OpenAPI specification from KanoParty:

```bash
./scripts/fetch-openapi-spec.sh
```

Or using Docker Compose:

```bash
make fetch-openapi-spec
```

The script will:

1. Download the spec from the KanoParty API
2. Validate the YAML format
3. Add metadata (timestamp, source URL) to the file
4. Save it to `openapi/kanoparty-mobile-api.yaml`

### Generating Python Client

After fetching the spec, generate the Python client:

```bash
./scripts/generate-client.sh
```

Or using Docker Compose:

```bash
make generate-client
```

This will:

1. Generate a type-safe Python client using `openapi-python-client`
2. Save it to `src/mcp_server/api/generated/`
3. The generated client can be imported and used in the MCP server

### Updating the Spec

1. Fetch the latest spec: `make fetch-openapi-spec`
2. Review changes: `git diff openapi/kanoparty-mobile-api.yaml`
3. Regenerate client: `make generate-client`
4. Test the changes: `make test`
5. Commit both spec and generated client

## Notes

- The OpenAPI spec is version-controlled to track API changes over time
- The generated client should be committed to the repository for reproducibility
- Always test after regenerating the client to ensure compatibility
- Generated code is automatically formatted with black and isort

## Related Documentation

- [OpenAPI Client Guide](../docs/openapi-client.md) - Comprehensive guide to working with OpenAPI specs and generated clients
- [Main README](../README.md) - Project overview and quick start
