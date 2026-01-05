#!/bin/bash
# Generate Python client from OpenAPI spec using openapi-python-client

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OPENAPI_DIR="$PROJECT_ROOT/openapi"
SPEC_FILE="$OPENAPI_DIR/kanoparty-mobile-api.yaml"
CLIENT_DIR="$PROJECT_ROOT/src/mcp_server/api/generated"

if [ ! -f "$SPEC_FILE" ]; then
    echo "Error: OpenAPI spec not found at $SPEC_FILE"
    echo "Run ./scripts/fetch-openapi-spec.sh first"
    exit 1
fi

echo "Generating Python client from $SPEC_FILE..."

# Remove old generated client
if [ -d "$CLIENT_DIR" ]; then
    echo "Removing old generated client..."
    rm -rf "$CLIENT_DIR"
fi

# Generate client using openapi-python-client
# Use poetry run to ensure we're using the installed version
poetry run openapi-python-client generate \
    --path "$SPEC_FILE" \
    --output-path "$CLIENT_DIR" \
    --meta none \
    --overwrite

# Validate that the client was generated successfully
if [ ! -d "$CLIENT_DIR" ]; then
    echo "Error: Client directory was not created at $CLIENT_DIR" >&2
    exit 1
fi

if [ -z "$(ls -A "$CLIENT_DIR" 2>/dev/null)" ]; then
    echo "Error: Client directory at $CLIENT_DIR is empty after generation" >&2
    exit 1
fi

# Format the generated code
echo "Formatting generated code..."
poetry run black "$CLIENT_DIR" || {
    echo "Warning: Failed to format generated code with black" >&2
}
poetry run isort "$CLIENT_DIR" || {
    echo "Warning: Failed to sort imports in generated code with isort" >&2
}

echo "✓ Client generated to $CLIENT_DIR"

