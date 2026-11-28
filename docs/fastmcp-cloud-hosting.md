# Hosting on FastMCP Cloud (Prefect Horizon)

This guide explains how to deploy the KanoParty MCP Server to **FastMCP Cloud** using [Prefect Horizon](https://horizon.prefect.io)—the official managed hosting platform from the FastMCP team.

## What is FastMCP Cloud?

Prefect Horizon (referred to here as FastMCP Cloud) provides:

- **Managed hosting** – Deploy your FastMCP server and get a production URL (e.g. `https://your-server-name.fastmcp.app/mcp`) in under a minute
- **Free personal tier** – No cost for personal and small-team use
- **Built-in auth** – Optional OAuth so only authenticated users can connect
- **CI/CD** – Automatic redeploys when you push to `main`; preview deployments for pull requests
- **Testing tools** – Inspector and ChatMCP to verify your server before connecting clients

Use FastMCP Cloud when you want a secure, production-ready MCP URL without managing Docker, Kubernetes, or servers yourself. For self-hosted options (Docker, Kubernetes, direct Python), see the [Deployment Guide](deployment-guide.md).

## Prerequisites

- A [GitHub](https://github.com) account
- This repository (or your fork) on GitHub—public or private
- The repo must contain a FastMCP server; this project exposes its server in `src/mcp_server/main.py` with the instance named `mcp`

To confirm Horizon can see your server, from the repo root run:

```bash
fastmcp inspect src/mcp_server/main.py:mcp
```

(Requires [FastMCP CLI](https://gofastmcp.com/patterns/cli); optional.)

## Step 1: Connect Your Repository

1. Go to [horizon.prefect.io](https://horizon.prefect.io) and sign in with GitHub.
2. Connect your GitHub account so Horizon can access your repositories.
3. Select the repo that contains the KanoParty MCP Server (e.g. `albetaco/kano-mcp-server`).

## Step 2: Configure Your Server

On the configuration screen, set:

| Field | Value / notes |
| ----- | ----------------- |
| **Server name** | A unique name (e.g. `kanoparty-mcp`). This becomes part of your URL: `https://<server-name>.fastmcp.app/mcp`. |
| **Description** | Short description, e.g. "KanoParty MCP Server – venue, booking, and quote tools for Admins, Managers, Partners, and Customers." |
| **Entrypoint** | `src/mcp_server/main.py:mcp` — the Python file and the FastMCP instance name. |
| **Authentication** | Enable if you want only authenticated users (e.g. your organization) to connect. Horizon handles OAuth. |

Horizon will detect dependencies from `pyproject.toml` (or `requirements.txt`) in the repo and install them during build.

### Environment Variables and Secrets

The KanoParty MCP Server uses environment variables for API URL, logging, and optional JWT validation. Configure these in Horizon’s dashboard (e.g. **Settings** or **Environment** for the deployed server), where supported:

| Variable | Description | Required in Horizon |
| -------- | ----------- | -------------------- |
| `KANOPARTY_API_BASE_URL` | Mobile API base URL (e.g. `https://www.kanoparty.gr/api/v1/mobile`) | Yes |
| `KANOPARTY_ENVIRONMENT` | `development`, `staging`, or `production` | Recommended |
| `KANOPARTY_LOG_LEVEL` | e.g. `INFO`, `WARNING` | Optional |
| `KANOPARTY_JWT_SECRET_KEY` | If you validate JWT locally | Optional, use secrets |

If Horizon does not expose environment variables in the UI yet, check the [Horizon documentation](https://gofastmcp.com/deployment/prefect-horizon) or Prefect docs for the current way to set env vars or secrets for deployed MCP servers.

## Step 3: Deploy and Get Your URL

1. Click **Deploy Server**.
2. Horizon will clone the repo, install dependencies, and deploy. Deployment usually finishes in under 60 seconds.
3. Your server will be available at:

   ```text
   https://<your-server-name>.fastmcp.app/mcp
   ```

4. Pushes to `main` trigger automatic redeploys. Pull requests get preview deployments so you can test before merging.

## Testing Your Deployment

### Inspector

Use the **Inspector** in the Horizon dashboard to:

- See all tools, resources, and prompts your server exposes
- Run individual tools with sample inputs
- Debug behavior without an external client

### ChatMCP

Use **ChatMCP** in Horizon to:

- Talk to your server in natural language
- Verify end-to-end behavior and tool calls
- Confirm the server is ready before sharing the URL with others

### Connecting Clients

After testing, connect MCP clients to your server URL:

- **Claude Desktop / Claude Code** – Add an MCP server with URL `https://<your-server-name>.fastmcp.app/mcp` (and auth if enabled).
- **Cursor** – Add the same URL in MCP settings.
- **FastMCP client** – Use the URL with the FastMCP client library; see [FastMCP docs](https://gofastmcp.com/clients/client).

If you enabled authentication in Horizon, follow Horizon’s instructions for obtaining and sending credentials (e.g. OAuth) from your client.

## Security and Production Notes

- **Secrets** – Store `KANOPARTY_JWT_SECRET_KEY` and any API keys in Horizon’s secrets/env configuration, not in code.
- **HTTPS** – Horizon serves your endpoint over HTTPS.
- **Auth** – Enabling Horizon authentication is recommended for production so only authorized users can call your tools.
- **KanoParty tokens** – End users still need valid KanoParty JWT tokens when calling tools that talk to the Mobile API; the MCP server forwards those to the API.

## Troubleshooting

- **Build fails** – Ensure `pyproject.toml` (or `requirements.txt`) lists all dependencies and that the entrypoint path and object name (`src/mcp_server/main.py:mcp`) are correct.
- **Tools not listed** – Confirm the entrypoint points to the same `mcp` instance that registers tools in `main.py`.
- **API errors** – Verify `KANOPARTY_API_BASE_URL` (and optional env vars) are set correctly in Horizon for the deployed server.

## References

- [Prefect Horizon – FastMCP deployment guide](https://gofastmcp.com/deployment/prefect-horizon)
- [Running Your Server](https://gofastmcp.com/deployment/running-server)
- [HTTP Deployment](https://gofastmcp.com/deployment/http)
- [Horizon platform](https://horizon.prefect.io)
- [Deployment Guide](deployment-guide.md) (Docker, Kubernetes, direct Python)
