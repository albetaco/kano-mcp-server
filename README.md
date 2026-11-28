# KanoParty MCP Server

[![CI](https://github.com/albetaco/kano-mcp-server/actions/workflows/ci.yml/badge.svg)](https://github.com/albetaco/kano-mcp-server/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/badge/coverage-91%25-brightgreen)](https://github.com/albetaco/kano-mcp-server/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Proprietary-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![FastMCP](https://img.shields.io/badge/FastMCP-2.0-purple)](https://github.com/jlowin/fastmcp)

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

- `KANOPARTY_API_BASE_URL` - Base URL for Mobile API (default: `https://www.kanoparty.gr/api/v1/mobile`)
- `KANOPARTY_API_TIMEOUT` - API request timeout in seconds (default: 30)
- `KANOPARTY_LOG_LEVEL` - Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: `INFO`)
- `KANOPARTY_SERVER_NAME` - Server name (default: `KanoParty MCP Server`)
- `KANOPARTY_SERVER_VERSION` - Server version (default: `1.0.0`)
- `KANOPARTY_JWT_SECRET_KEY` - JWT secret key for token validation (optional)

Copy `.env.example` to `.env` and update with your values.

## Running

### FastMCP Cloud (managed hosting)

Deploy to [Prefect Horizon](https://horizon.prefect.io) for a production URL with no server management. See [Hosting on FastMCP Cloud](docs/fastmcp-cloud-hosting.md).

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

### Test Coverage

```bash
# Run tests with coverage report
make test-cov

# Generate HTML coverage report
make coverage-html

# Run tests with coverage threshold enforcement
make coverage-report
```

See [Testing Guide](docs/testing.md) for comprehensive testing documentation.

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
│       ├── tools/                # MCP tool implementations
│       │   ├── admin/           # Admin-only tools
│       │   ├── manager/         # Manager tools
│       │   ├── partner/         # Partner tools
│       │   └── customer/        # Customer tools
│       └── utils/                # Utility functions
├── openapi/                      # OpenAPI specifications
│   ├── kanoparty-mobile-api.yaml  # KanoParty Mobile API spec
│   └── README.md                 # OpenAPI documentation
├── scripts/                      # Utility scripts
│   ├── fetch-openapi-spec.sh     # Fetch OpenAPI spec
│   └── generate-client.sh        # Generate Python client
├── tests/                        # Test suite
│   ├── conftest.py               # Shared test fixtures
│   ├── tools/                    # Tool tests (admin, manager, etc.)
│   └── utils/                    # Utility function tests
├── docs/                         # Documentation
│   ├── user-guides/             # User documentation
│   │   ├── admin.md             # Admin user guide
│   │   ├── manager.md           # Manager user guide
│   │   ├── partner.md           # Partner user guide
│   │   └── customer.md          # Customer user guide
│   ├── developer/               # Developer documentation
│   │   ├── architecture.md      # System architecture
│   │   ├── authentication.md    # Auth & permissions guide
│   │   └── adding-tools.md      # How to add new tools
│   ├── api-reference.md         # Complete API reference
│   ├── docker-setup.md          # Docker setup guide
│   ├── openapi-client.md        # OpenAPI client guide
│   └── kanoparty-mcp-server-ticket.md  # Product & technical plan
├── Dockerfile                    # Docker image definition
├── docker-compose.yml            # Docker Compose configuration
├── Makefile                      # Development commands
├── .env.example                  # Environment variables template
├── pyproject.toml               # Poetry configuration
└── README.md                     # This file
```

## Documentation

### User Guides

- [Admin Guide](docs/user-guides/admin.md) - Platform administration tools
- [Manager Guide](docs/user-guides/manager.md) - Venue management tools
- [Partner Guide](docs/user-guides/partner.md) - Service provider tools
- [Customer Guide](docs/user-guides/customer.md) - Customer-facing tools

### Developer Documentation

- [Architecture Overview](docs/developer/architecture.md) - System architecture and design
- [Authentication Guide](docs/developer/authentication.md) - JWT auth and role-based access control
- [Adding New Tools](docs/developer/adding-tools.md) - How to create new MCP tools
- [API Reference](docs/api-reference.md) - Complete tool reference

### Setup & Configuration

- [Docker Setup Guide](docs/docker-setup.md) - Docker Compose setup and usage
- [Hosting on FastMCP Cloud](docs/fastmcp-cloud-hosting.md) - Deploy to Prefect Horizon (managed MCP hosting)
- [Obtaining a JWT Token](docs/obtaining-jwt-token.md) - How to get and use authentication tokens
- [OpenAPI Client Guide](docs/openapi-client.md) - Working with OpenAPI specs and generated clients
- [OpenAPI Documentation](openapi/README.md) - OpenAPI spec management
- [Testing Guide](docs/testing.md) - Test patterns, coverage, and CI/CD

### Project Resources

- [Product & Technical Plan](docs/kanoparty-mcp-server-ticket.md) - Full product and implementation plan
- [Epic #1](https://github.com/albetaco/kano-mcp-server/issues/1) - Main Epic issue
