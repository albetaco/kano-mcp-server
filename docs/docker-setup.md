# Docker Setup Guide

This guide explains how to set up and use Docker Compose for local development of the KanoParty MCP Server.

## Prerequisites

- Docker Desktop (or Docker Engine + Docker Compose)
- Git

## Quick Start

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone https://github.com/albetaco/kano-mcp-server.git
   cd kano-mcp-server
   ```

2. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration if needed
   ```

3. **Build and start the containers**:
   ```bash
   make build
   make up
   ```

4. **Run tests**:
   ```bash
   make test
   ```

## Makefile Commands

The project includes a Makefile with convenient commands for common tasks:

### `make help`
Show all available commands and their descriptions.

### `make install` or `make deps`
Install Python dependencies using Poetry inside the Docker container.

```bash
make install
```

### `make build`
Build the Docker images for all services.

```bash
make build
```

### `make up`
Start all containers in detached mode.

```bash
make up
```

### `make down`
Stop and remove all containers.

```bash
make down
```

### `make test`
Run the test suite inside the Docker container.

```bash
make test
```

### `make lint`
Check code formatting with black and isort (does not modify files).

```bash
make lint
```

### `make format`
Format code with black and isort (modifies files).

```bash
make format
```

### `make shell`
Open an interactive bash shell in the running container.

```bash
make shell
```

### `make logs`
View logs from the MCP server container.

```bash
make logs
```

### `make clean`
Remove all containers, volumes, and locally built images.

```bash
make clean
```

## Docker Compose Configuration

### Services

#### `mcp-server`
The main MCP server application container.

**Configuration:**
- Base image: `python:3.12-slim`
- Working directory: `/app`
- Volume mounts:
  - Project root → `/app` (for live code reloading)
  - Poetry cache volume (for faster dependency installation)

**Environment Variables:**
- `KANOPARTY_API_BASE_URL` - Mobile API base URL
- `KANOPARTY_API_TIMEOUT` - API request timeout in seconds
- `KANOPARTY_LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `KANOPARTY_SERVER_NAME` - Server name
- `KANOPARTY_SERVER_VERSION` - Server version
- `KANOPARTY_JWT_SECRET_KEY` - JWT secret key (optional)

### Volumes

- `poetry-cache` - Caches Poetry packages to speed up subsequent builds

## Environment Variables

Create a `.env` file in the project root (copy from `.env.example`) to configure the application:

```bash
# Mobile API Configuration
KANOPARTY_API_BASE_URL=https://www.kanoparty.gr/api/v1/mobile
KANOPARTY_API_TIMEOUT=30

# Logging Configuration
KANOPARTY_LOG_LEVEL=INFO

# Server Configuration
KANOPARTY_SERVER_NAME=KanoParty MCP Server
KANOPARTY_SERVER_VERSION=0.1.0

# JWT Configuration (Optional)
# KANOPARTY_JWT_SECRET_KEY=your-secret-key-here
```

## Development Workflow

### Initial Setup

1. Copy environment file:
   ```bash
   cp .env.example .env
   ```

2. Build containers:
   ```bash
   make build
   ```

3. Install dependencies:
   ```bash
   make install
   ```

### Daily Development

1. Start containers:
   ```bash
   make up
   ```

2. Make code changes (files are mounted as volumes, so changes are reflected immediately)

3. Run tests:
   ```bash
   make test
   ```

4. Check code formatting:
   ```bash
   make lint
   ```

5. Format code if needed:
   ```bash
   make format
   ```

6. View logs:
   ```bash
   make logs
   ```

7. Stop containers when done:
   ```bash
   make down
   ```

### Interactive Development

Open a shell in the container for interactive development:

```bash
make shell
```

Inside the container, you can run:
- `poetry run pytest` - Run tests
- `poetry run black .` - Format code
- `poetry run python -m mcp_server.main` - Run the server
- Any other Poetry commands

## Architecture

```
┌─────────────────────────────────────┐
│         Docker Compose              │
│                                     │
│  ┌───────────────────────────────┐ │
│  │      mcp-server Container     │ │
│  │                               │ │
│  │  ┌─────────────────────────┐ │ │
│  │  │   Python 3.12 + Poetry   │ │ │
│  │  │   FastMCP 2.0            │ │ │
│  │  │   MCP Server Code        │ │ │
│  │  └─────────────────────────┘ │ │
│  │                               │ │
│  │  Volume: /app (project root)  │ │
│  │  Volume: poetry-cache         │ │
│  └───────────────────────────────┘ │
│                                     │
└─────────────────────────────────────┘
```

## Troubleshooting

### Container won't start

1. Check if port is already in use:
   ```bash
   docker compose ps
   ```

2. View logs for errors:
   ```bash
   make logs
   ```

3. Rebuild containers:
   ```bash
   make clean
   make build
   ```

### Dependencies not installing

1. Clear Poetry cache:
   ```bash
   docker compose down -v
   make build
   ```

2. Check network connectivity:
   ```bash
   make shell
   # Inside container:
   curl https://pypi.org
   ```

### Code changes not reflected

1. Ensure volumes are mounted correctly:
   ```bash
   docker compose exec mcp-server ls -la /app
   ```

2. Restart containers:
   ```bash
   make down
   make up
   ```

### Tests failing

1. Run tests with verbose output:
   ```bash
   docker compose run --rm mcp-server poetry run pytest -v
   ```

2. Check test logs:
   ```bash
   docker compose run --rm mcp-server poetry run pytest --tb=short
   ```

### Permission issues

If you encounter permission issues with mounted volumes:

1. Check file ownership:
   ```bash
   ls -la
   ```

2. Fix permissions if needed:
   ```bash
   sudo chown -R $USER:$USER .
   ```

## Performance Considerations

- **Poetry Cache Volume**: The `poetry-cache` volume persists between container rebuilds, significantly speeding up dependency installation.
- **Volume Mounts**: Code is mounted as a volume, so changes are immediately available without rebuilding.
- **Build Cache**: Docker caches layers, so rebuilding only updates changed layers.

## Production Considerations

This Docker setup is optimized for development. For production:

1. Use multi-stage builds to reduce image size
2. Remove development dependencies
3. Use specific version tags instead of `latest`
4. Add health checks
5. Configure resource limits
6. Use secrets management for sensitive data
7. Set up proper logging and monitoring

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Poetry Documentation](https://python-poetry.org/docs/)
- [FastMCP Documentation](https://gofastmcp.com/)

