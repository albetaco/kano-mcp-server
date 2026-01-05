# KanoParty MCP Server

Model Context Protocol (MCP) server for KanoParty using FastMCP 2.0 framework.

## Overview

This MCP server enables AI assistants (like Claude, ChatGPT, etc.) to interact with the KanoParty platform, providing natural language interfaces for Admins, Managers, Partners, and Customers.

## Features

- Role-based access control (Admin, Manager, Partner, Customer)
- Integration with KanoParty Mobile API
- JWT authentication and authorization
- Natural language query processing
- Comprehensive error handling
- Docker Compose support for easy local development

## Quick Start with Docker

The easiest way to get started is using Docker Compose:

```bash
# Copy environment variables
cp .env.example .env

# Build and start containers
make build
make up

# Run tests
make test
```

See [Docker Setup Guide](docs/docker-setup.md) for detailed instructions.

## Installation

### Using Docker (Recommended)

```bash
# Build containers
make build

# Install dependencies
make install
```

### Local Installation

```bash
# Install Poetry if not already installed
pip install poetry

# Install dependencies
poetry install
```

## Configuration

Set the following environment variables (or create a `.env` file):

- `KANOPARTY_API_BASE_URL` - Base URL for Mobile API (default: `https://kanoparty.gr/api/v1/mobile`)
- `KANOPARTY_API_TIMEOUT` - API request timeout in seconds (default: 30)
- `KANOPARTY_LOG_LEVEL` - Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: `INFO`)
- `KANOPARTY_SERVER_NAME` - Server name (default: `KanoParty MCP Server`)
- `KANOPARTY_SERVER_VERSION` - Server version (default: `0.1.0`)
- `KANOPARTY_JWT_SECRET_KEY` - JWT secret key for token validation (optional)

Copy `.env.example` to `.env` and update with your values.

## Running

### Using Docker

```bash
make up
```

### Local

```bash
poetry run python -m mcp_server.main
```

## Development

### Using Docker (Recommended)

```bash
# Install dependencies
make install

# Run tests
make test

# Check code formatting
make lint

# Format code
make format

# Open interactive shell
make shell

# View logs
make logs
```

### Local Development

```bash
# Install dependencies
poetry install

# Run tests
poetry run pytest

# Format code
poetry run black .
poetry run isort .

# Check formatting
poetry run black --check .
poetry run isort --check-only .
```

## Makefile Commands

The project includes a Makefile with convenient commands:

- `make help` - Show all available commands
- `make install` - Install dependencies using Poetry
- `make build` - Build Docker containers
- `make up` - Start containers
- `make down` - Stop containers
- `make test` - Run tests
- `make lint` - Check code formatting
- `make format` - Format code
- `make shell` - Open shell in container
- `make logs` - View container logs
- `make clean` - Clean up containers and volumes
- `make fetch-openapi-spec` - Fetch latest OpenAPI spec from KanoParty
- `make generate-client` - Generate Python client from OpenAPI spec
- `make update-openapi` - Fetch spec and generate client

See [Docker Setup Guide](docs/docker-setup.md) for detailed documentation.

## OpenAPI Client Generation

The project uses OpenAPI specifications to generate type-safe Python clients for the KanoParty Mobile API.

### Quick Start

```bash
# Fetch the latest OpenAPI spec and generate client
make update-openapi
```

### Manual Steps

1. **Fetch the OpenAPI spec:**

   ```bash
   make fetch-openapi-spec
   ```

2. **Generate the Python client:**
   ```bash
   make generate-client
   ```

The generated client is located in `src/mcp_server/api/generated/` and provides type-safe access to all KanoParty Mobile API endpoints.

See [OpenAPI Documentation](openapi/README.md) for detailed information.

## Project Structure

```
kano-mcp-server/
├── src/
│   └── mcp_server/
│       ├── __init__.py
│       ├── main.py              # FastMCP server entry point
│       ├── config.py            # Configuration management
│       ├── auth/                 # Authentication & authorization
│       ├── api/                  # API client classes
│       │   └── generated/        # Generated OpenAPI client (auto-generated)
│       └── utils/                # Utility functions
├── openapi/                      # OpenAPI specifications
│   ├── kanoparty-mobile-api.yaml  # KanoParty Mobile API spec
│   └── README.md                 # OpenAPI documentation
├── scripts/                      # Utility scripts
│   ├── fetch-openapi-spec.sh     # Fetch OpenAPI spec
│   └── generate-client.sh        # Generate Python client
├── tests/                        # Test suite
├── docs/                         # Documentation
│   ├── docker-setup.md          # Docker setup guide
│   ├── architecture.md          # Architecture documentation
│   └── kanoparty-mcp-server-ticket.md  # Product & technical plan
├── Dockerfile                    # Docker image definition
├── docker-compose.yml            # Docker Compose configuration
├── Makefile                      # Development commands
├── .env.example                  # Environment variables template
├── pyproject.toml               # Poetry configuration
└── README.md                     # This file
```

## Related Documentation

- [Docker Setup Guide](docs/docker-setup.md) - Detailed Docker setup and usage
- [Architecture Documentation](docs/architecture.md) - System architecture overview
- [OpenAPI Documentation](openapi/README.md) - OpenAPI spec and client generation
- [OpenAPI Client Guide](docs/openapi-client.md) - Comprehensive guide to working with OpenAPI specs and generated clients
- [Product & Technical Plan](docs/kanoparty-mcp-server-ticket.md) - Full product and technical implementation plan
- [Epic #1](https://github.com/albetaco/kano-mcp-server/issues/1) - Main Epic issue
