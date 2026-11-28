# Deployment Guide

This guide covers deploying the KanoParty MCP Server to production.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Configuration](#environment-configuration)
3. [Deployment Options](#deployment-options)
   - [Hosted mode](#hosted-mode)
4. [Docker Deployment](#docker-deployment)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [Monitoring & Logging](#monitoring--logging)
7. [Security Considerations](#security-considerations)
8. [Rollback Procedures](#rollback-procedures)
9. [Troubleshooting](#troubleshooting)

## Prerequisites

- Docker 20.10+ or Python 3.12+
- Access to KanoParty Mobile API
- Valid JWT tokens for testing

## Environment Configuration

### Required Environment Variables

| Variable                 | Description            | Default                              | Required |
| ------------------------ | ---------------------- | ------------------------------------ | -------- |
| `KANOPARTY_ENVIRONMENT`  | Deployment environment | `development`                        | Yes      |
| `KANOPARTY_API_BASE_URL` | Mobile API base URL    | `https://www.kanoparty.gr/api/v1/mobile` | Yes      |

### Optional Environment Variables

| Variable                            | Description                 | Default |
| ----------------------------------- | --------------------------- | ------- |
| `KANOPARTY_API_TIMEOUT`             | API timeout (seconds)       | `30`    |
| `KANOPARTY_API_MAX_RETRIES`         | Max retry attempts          | `3`     |
| `KANOPARTY_LOG_LEVEL`               | Logging level               | `INFO`  |
| `KANOPARTY_CACHE_PROFILE_TTL`       | Profile cache TTL (seconds) | `300`   |
| `KANOPARTY_CACHE_VENUE_TTL`         | Venue cache TTL (seconds)   | `600`   |
| `KANOPARTY_MAX_CONCURRENT_REQUESTS` | Max concurrent API calls    | `10`    |

### Environment-Specific Settings

**Development:**

```bash
KANOPARTY_ENVIRONMENT=development
KANOPARTY_LOG_LEVEL=DEBUG
KANOPARTY_API_BASE_URL=https://staging.kanoparty.gr/api/v1/mobile
```

**Staging:**

```bash
KANOPARTY_ENVIRONMENT=staging
KANOPARTY_LOG_LEVEL=INFO
KANOPARTY_API_BASE_URL=https://staging.kanoparty.gr/api/v1/mobile
```

**Production:**

```bash
KANOPARTY_ENVIRONMENT=production
KANOPARTY_LOG_LEVEL=WARNING
KANOPARTY_API_BASE_URL=https://www.kanoparty.gr/api/v1/mobile
```

## Deployment Options

### Option 1: FastMCP Cloud (Prefect Horizon)

For managed hosting with a production URL and optional OAuth, deploy to [Prefect Horizon](https://horizon.prefect.io) (FastMCP Cloud). No Docker or server management required; push your repo and configure the server in the Horizon dashboard.

See **[Hosting on FastMCP Cloud](fastmcp-cloud-hosting.md)** for step-by-step instructions, entrypoint configuration, environment variables, and client setup.

### Option 2: Docker (Recommended for self-hosted)

```bash
# Build image
docker build -t kanoparty-mcp-server:latest .

# Run container
docker run -d \
  --name kanoparty-mcp \
  -e KANOPARTY_ENVIRONMENT=production \
  -e KANOPARTY_API_BASE_URL=https://www.kanoparty.gr/api/v1/mobile \
  -e KANOPARTY_LOG_LEVEL=INFO \
  kanoparty-mcp-server:latest
```

### Option 3: Docker Compose

```bash
# Production deployment
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Option 4: Direct Python

```bash
# Install dependencies
poetry install --only main

# Run server
poetry run python -m mcp_server.main
```

## Hosted mode

Set `KANOPARTY_TRANSPORT=http` to run one server for many callers. The server then speaks Streamable HTTP, and each request carries the caller's own token. The default Docker image sets this variable.

```bash
docker build -t kanoparty-mcp-server .
docker run --rm -p 8080:8080 --read-only \
  -e KANOPARTY_API_BASE_URL=https://www.kanoparty.gr/api/v1/mobile \
  kanoparty-mcp-server
curl http://localhost:8080/health
```

### Hosted mode variables

| Variable              | Description                                             | Default   |
| --------------------- | ------------------------------------------------------- | --------- |
| `KANOPARTY_TRANSPORT` | `stdio` for a local client, `http` for a hosted server  | `stdio`   |
| `KANOPARTY_HTTP_HOST` | Address the server binds to                             | `0.0.0.0` |
| `KANOPARTY_HTTP_PORT` | Port the server listens on                              | `8080`    |
| `KANOPARTY_HTTP_PATH` | Path of the MCP endpoint                                | `/mcp`    |

### Endpoints

| Endpoint      | Token    | Use                                               |
| ------------- | -------- | ------------------------------------------------- |
| `POST /mcp`   | Required | The MCP endpoint                                  |
| `GET /health` | None     | Returns `200 {"status": "ok"}` for a load balancer |

### How a request is authenticated

A client sends `Authorization: Bearer <token>` with every request. The server asks the Mobile API (`auth/user-profile/`) who the token belongs to.

| Mobile API answer     | Server answer                         |
| --------------------- | ------------------------------------- |
| A profile                  | The request runs as that user          |
| 401                        | 401                                    |
| 403, an error or no answer | 500, so a good token is not called bad |

The profile endpoint never answers a bad token with 403. A 403 means that something between the server and the API blocks the request, for example a firewall rule.

The server caches a profile for `KANOPARTY_CACHE_PROFILE_TTL` seconds. After you revoke a token, the server can still list tools for it until the cache entry expires. The token cannot read data in that time, because the Mobile API checks it on every call.

Two rules for the environment of a hosted server:

- Do not set `KANOPARTY_ACCESS_TOKEN`. A hosted server ignores it.
- Do not give the server Django's `SECRET_KEY`, in `KANOPARTY_JWT_SECRET_KEY` or anywhere else. That key signs tokens for every user.

### OAuth sign-in

Set the three variables below to let users sign in from an MCP client such as Claude or ChatGPT. Without them the server accepts tokens that a caller already has and offers no sign-in.

| Variable                   | Description                                                             |
| -------------------------- | ----------------------------------------------------------------------- |
| `KANOPARTY_PUBLIC_URL`     | The address clients use for this server, for example `https://mcp.kanoparty.gr` |
| `KANOPARTY_OAUTH_ISSUER`   | The issuer URL of the authorization server, for example `https://www.kanoparty.gr/o` |
| `KANOPARTY_EXCHANGE_TOKEN` | This server's own service token for the token exchange. A secret        |

The server stops at startup if `KANOPARTY_OAUTH_ISSUER` is set and one of the other two is missing.

Switch sign-in on at the authorization server first, then set these variables. In the other order, this server sends clients to an authorization server that does not answer yet, and a call with a token that is not a service token fails with a server error.

What the server then does:

1. It answers a request without a token with 401 and a `WWW-Authenticate` header that names `/.well-known/oauth-protected-resource/mcp`. That document names the authorization server. An MCP client starts the sign-in from there.
2. The client comes back with an OAuth access token that the authorization server issued for this server.
3. The server sends that token to the Mobile API (`auth/mcp/exchange/`) with its own credential and the address the token must be bound to. It gets a short-lived Mobile API token of the same user.
4. Tool calls use the exchanged token. The client's token is never sent to the Mobile API.

The server keeps an exchanged token in memory until shortly before it expires. After a user's grant is revoked, tool calls stop when that token expires.

A user who signs in this way acts as a user. The Mobile API reports no admin role for an exchanged token, whoever the user is, so the server lists no admin tools. Admin tools need a service token.

A service token (`kpst_...`) is not exchanged and works as before. A Mobile API token that a staff user pasted into a client also still works: the exchange does not know it, and the profile check accepts it.

### Behind a load balancer

- The server keeps no session. Run two or more tasks without sticky sessions.
- A client that sends `DELETE /mcp` to end a session gets a 405. Its next request works.
- On SIGTERM the server gives calls in flight 10 seconds to finish.
- Each Mobile API call can take `KANOPARTY_API_TIMEOUT` seconds per attempt, and the server retries `KANOPARTY_API_MAX_RETRIES` times. Lower both when a caller has a time limit. For a caller that allows 20 seconds, use `KANOPARTY_API_TIMEOUT=5`, `KANOPARTY_API_MAX_RETRIES=1` and `KANOPARTY_API_RETRY_DELAY=0.5`.

## Docker Deployment

### Building the Image

```bash
# Standard build
docker build -t kanoparty-mcp-server:$(git rev-parse --short HEAD) .

# Multi-platform build
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t kanoparty-mcp-server:latest \
  --push .
```

### Running the Container

```bash
docker run -d \
  --name kanoparty-mcp \
  --restart unless-stopped \
  --memory 512m \
  --cpus 0.5 \
  -e KANOPARTY_ENVIRONMENT=production \
  -e KANOPARTY_API_BASE_URL=https://www.kanoparty.gr/api/v1/mobile \
  kanoparty-mcp-server:latest
```

### Health Checks

The hosted image has a health check that calls `GET /health`:

```bash
docker inspect --format '{{.State.Health.Status}}' kanoparty-mcp
```

## Kubernetes Deployment

### Deployment Manifest

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: kanoparty-mcp-server
  labels:
    app: kanoparty-mcp
spec:
  replicas: 2
  selector:
    matchLabels:
      app: kanoparty-mcp
  template:
    metadata:
      labels:
        app: kanoparty-mcp
    spec:
      containers:
        - name: mcp-server
          image: kanoparty-mcp-server:latest
          resources:
            requests:
              memory: "256Mi"
              cpu: "250m"
            limits:
              memory: "512Mi"
              cpu: "500m"
          env:
            - name: KANOPARTY_ENVIRONMENT
              value: "production"
            - name: KANOPARTY_API_BASE_URL
              valueFrom:
                configMapKeyRef:
                  name: kanoparty-config
                  key: api-base-url
            - name: KANOPARTY_LOG_LEVEL
              value: "INFO"
          livenessProbe:
            exec:
              command:
                - python
                - -c
                - "from mcp_server.config import settings; print('OK')"
            initialDelaySeconds: 10
            periodSeconds: 30
          readinessProbe:
            exec:
              command:
                - python
                - -c
                - "from mcp_server.config import settings; print('OK')"
            initialDelaySeconds: 5
            periodSeconds: 10
```

### ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: kanoparty-config
data:
  api-base-url: "https://www.kanoparty.gr/api/v1/mobile"
```

## Monitoring & Logging

### Log Configuration

For production, configure structured JSON logging:

```bash
KANOPARTY_LOG_LEVEL=INFO
KANOPARTY_LOG_FORMAT={"time":"%(asctime)s","name":"%(name)s","level":"%(levelname)s","message":"%(message)s"}
```

### Key Metrics to Monitor

1. **Response Times** - Target < 2s for simple queries, < 5s for complex
2. **Error Rates** - Target < 1% errors
3. **Cache Hit Rate** - Target > 90% for profile cache
4. **Memory Usage** - Monitor for leaks
5. **API Latency** - Time spent waiting for Mobile API

### Health Check Endpoint

The MCP server includes a `health_check` tool:

```python
@mcp.tool()
async def health_check() -> str:
    """Check if the MCP server is running."""
    return "MCP Server is running and ready to process requests."
```

### Alerting Recommendations

| Metric         | Warning | Critical |
| -------------- | ------- | -------- |
| Response time  | > 3s    | > 10s    |
| Error rate     | > 1%    | > 5%     |
| Cache hit rate | < 80%   | < 50%    |
| Memory usage   | > 80%   | > 95%    |

## Security Considerations

### Authentication

1. **JWT Tokens**: All API requests require valid JWT tokens
2. **Token Validation**: Tokens are validated against Mobile API
3. **Token Caching**: Profile data is cached (not tokens)

### Best Practices

1. **Never log sensitive data** (tokens, passwords)
2. **Use HTTPS** for all API communication
3. **Rotate credentials** regularly
4. **Limit network access** to required services only
5. **Set resource limits** to prevent DoS

### Security Checklist

- [ ] Environment variables secured (not in code)
- [ ] HTTPS enabled for API communication
- [ ] Logging configured to exclude sensitive data
- [ ] Resource limits configured
- [ ] Network access restricted
- [ ] Container runs as non-root user

## Rollback Procedures

### Docker Rollback

```bash
# Stop current container
docker stop kanoparty-mcp

# Start previous version
docker run -d \
  --name kanoparty-mcp \
  kanoparty-mcp-server:previous-tag
```

### Kubernetes Rollback

```bash
# Rollback to previous revision
kubectl rollout undo deployment/kanoparty-mcp-server

# Rollback to specific revision
kubectl rollout undo deployment/kanoparty-mcp-server --to-revision=2
```

### Rollback Triggers

Initiate rollback if:

- Error rate > 10% for 5 minutes
- Response time > 30s for 5 minutes
- Health check failures > 3 consecutive
- Critical security issue discovered

## Troubleshooting

### Common Issues

#### 1. API Connection Failures

**Symptoms**: `ConnectionError`, `TimeoutError`

**Solutions**:

- Check `KANOPARTY_API_BASE_URL` is correct
- Verify network connectivity to Mobile API
- Increase `KANOPARTY_API_TIMEOUT` if needed
- Check API rate limits

#### 2. Authentication Errors

**Symptoms**: `401 Unauthorized`, `Invalid token`

**Solutions**:

- Verify JWT token is valid and not expired
- Check token format (Bearer prefix)
- Ensure token has required permissions

#### 3. High Memory Usage

**Symptoms**: OOM errors, slow responses

**Solutions**:

- Reduce `KANOPARTY_CACHE_MAX_SIZE`
- Lower `KANOPARTY_RESPONSE_MAX_ITEMS`
- Increase container memory limits

#### 4. Slow Responses

**Symptoms**: Response times > 5s

**Solutions**:

- Enable caching (check TTL settings)
- Reduce `KANOPARTY_RESPONSE_MAX_ITEMS`
- Increase `KANOPARTY_MAX_CONCURRENT_REQUESTS`
- Check Mobile API latency

### Debug Mode

Enable debug logging for troubleshooting:

```bash
KANOPARTY_LOG_LEVEL=DEBUG
```

### Support Contacts

- **Technical Issues**: [GitHub Issues](https://github.com/albetaco/kano-mcp-server/issues)
- **Security Issues**: security@albetaco.com
- **API Questions**: api-support@kanoparty.gr
