# KanoParty MCP Server

Model Context Protocol (MCP) server for KanoParty using FastMCP framework.

## Overview

This MCP server enables AI assistants (like Claude, ChatGPT, etc.) to interact with the KanoParty platform, providing natural language interfaces for Admins, Managers, Partners, and Customers.

## Features

- Role-based access control (Admin, Manager, Partner, Customer)
- Integration with KanoParty Mobile API
- JWT authentication and authorization
- Natural language query processing
- Comprehensive error handling

## Installation

```bash
cd mcp_server
poetry install
```

## Configuration

Set the following environment variables:

- `KANOPARTY_API_BASE_URL` - Base URL for Mobile API (default: `https://kanoparty.gr/api/v1/mobile`)
- `KANOPARTY_API_TIMEOUT` - API request timeout in seconds (default: 30)
- `LOG_LEVEL` - Logging level (default: `INFO`)

## Running

```bash
poetry run python -m mcp_server.main
```

## Development

```bash
# Install dependencies
poetry install

# Run tests
poetry run pytest

# Format code
poetry run black .
poetry run isort .
```

## Project Structure

```
mcp_server/
├── src/
│   └── mcp_server/
│       ├── __init__.py
│       ├── main.py              # FastMCP server entry point
│       ├── config.py            # Configuration management
│       ├── auth/                 # Authentication & authorization
│       ├── api/                  # API client classes
│       └── utils/                # Utility functions
├── tests/                        # Test suite
├── docs/                         # Documentation
├── pyproject.toml               # Poetry configuration
└── README.md                     # This file
```

## Related Documentation

- [Product & Technical Plan](../../docs/kanoparty-mcp-server-ticket.md)
- [Epic #2079](https://github.com/albetaco/kano-party-web/issues/2079)

