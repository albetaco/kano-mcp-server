#!/bin/bash
# Fetch the latest OpenAPI spec from KanoParty Mobile API

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OPENAPI_DIR="$PROJECT_ROOT/openapi"
SPEC_URL="https://www.kanoparty.gr/api/v1/mobile/schema/"
OUTPUT_FILE="$OPENAPI_DIR/kanoparty-mobile-api.yaml"

# Ensure openapi directory exists
mkdir -p "$OPENAPI_DIR"

echo "Fetching OpenAPI spec from $SPEC_URL..."
if command -v curl &> /dev/null; then
    curl -fsS "$SPEC_URL" -o "$OUTPUT_FILE" || {
        echo "Error: Failed to fetch OpenAPI spec from $SPEC_URL using curl" >&2
        exit 1
    }
elif command -v wget &> /dev/null; then
    wget -q --show-errors -O "$OUTPUT_FILE" "$SPEC_URL" || {
        echo "Error: Failed to fetch OpenAPI spec from $SPEC_URL using wget" >&2
        exit 1
    }
else
    echo "Error: Neither curl nor wget is available" >&2
    exit 1
fi

# Validate that we got valid YAML
if command -v yq &> /dev/null; then
    echo "Validating YAML..."
    yq eval '.' "$OUTPUT_FILE" > /dev/null
    echo "✓ Valid YAML"
fi

# Get spec info
if command -v yq &> /dev/null; then
    TITLE=$(yq eval '.info.title' "$OUTPUT_FILE")
    VERSION=$(yq eval '.info.version' "$OUTPUT_FILE")
    echo "✓ Fetched: $TITLE v$VERSION"
fi

# Add metadata comment at the top
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
cat > "$OUTPUT_FILE.tmp" <<EOF
# KanoParty Mobile API OpenAPI Specification
# Source: $SPEC_URL
# Fetched: $TIMESTAMP
# 
# This file is auto-generated. Do not edit manually.
# To update, run: ./scripts/fetch-openapi-spec.sh
#
---

EOF
cat "$OUTPUT_FILE" >> "$OUTPUT_FILE.tmp"
mv "$OUTPUT_FILE.tmp" "$OUTPUT_FILE"

echo "✓ Spec saved to $OUTPUT_FILE"
echo "✓ Last updated: $TIMESTAMP"

