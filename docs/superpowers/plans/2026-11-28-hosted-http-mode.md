# Hosted HTTP Mode Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let the server run as a shared HTTP service where every request carries the caller's own token.

**Architecture:** `KANOPARTY_TRANSPORT=http` starts FastMCP's Streamable HTTP transport, stateless, with JSON responses. A `TokenVerifier` confirms each bearer token by asking the Mobile API for the caller's profile. Tools read the confirmed token from the request, and the Mobile API keeps enforcing permissions. Stdio mode is unchanged and stays the default.

**Tech Stack:** Python 3.12, FastMCP 2.14.2, httpx, pydantic-settings, pytest.

**Spec:** [kano-party-web#3777](https://github.com/albetaco/kano-party-web/issues/3777), milestone 1, the first two `kano-mcp-server` items.

## Global Constraints

- Stdio mode keeps its current behaviour, including the `KANOPARTY_ACCESS_TOKEN` fallback.
- In HTTP mode a request without a token that the Mobile API confirms gets a 401. The server never uses a token from its environment.
- `/health` answers 200 without a token.
- The server holds no session state, so two tasks behind a load balancer need no sticky sessions.
- `initialize`, `tools/list` and `tools/call` together must fit in 20 seconds. `KANOPARTY_API_TIMEOUT` and `KANOPARTY_API_MAX_RETRIES` must take effect.
- The task never receives Django's `SECRET_KEY`. Leave `KANOPARTY_JWT_SECRET_KEY` unset in HTTP mode.
- Run `make lint` before each commit.

## Review Focus

- Two callers whose tokens share the first 16 characters must get their own profiles. Every HS256 JWT starts with the same 16 characters.
- The Mobile API is down while a token is checked: the caller must get a server error, not a 401 that says the token is bad.
- `KANOPARTY_ACCESS_TOKEN` is set on a hosted task by mistake: no request may run as that user.
- A client sends `DELETE /mcp` to end a session: the server answers 405 and later calls still work.
- A token is revoked in Django: the server stops listing tools for it within `KANOPARTY_CACHE_PROFILE_TTL` seconds. Data calls fail at once, because the Mobile API checks the token on every call.

## File Structure

| File | Responsibility |
| --- | --- |
| `src/mcp_server/config.py` | New settings: `transport`, `http_host`, `http_port`, `http_path` |
| `src/mcp_server/auth/verifier.py` (new) | `MobileAPITokenVerifier`: confirms a bearer token with the Mobile API |
| `src/mcp_server/auth/permissions.py` | Profile cache key from the full token. Token lookup that fails closed in HTTP mode |
| `src/mcp_server/api/client.py` | Retry count and delay come from settings |
| `src/mcp_server/main.py` | Auth wiring, `/health` route, HTTP run mode |
| `Dockerfile`, `docker-compose.yml` | `dev` stage for compose and CI, `runtime` stage for the hosted image |
| `docs/deployment-guide.md` | Hosted mode section |

---

### Task 1: Profile cache key

**Files:** Modify `src/mcp_server/auth/permissions.py`. Test `tests/test_permissions.py`.

**Interfaces:** Produces `profile_cache_key(token: str) -> str`, used by `get_user_profile` and `invalidate_profile_cache`. `get_user_profile` takes its TTL from `settings.cache_profile_ttl`.

- [ ] Write `test_profiles_are_cached_per_token`: two `BaseAPIClient` objects whose tokens share the first 16 characters and return different profiles. Assert each caller gets its own profile on the second call.
- [ ] Run it. Expected: the second caller gets the first caller's profile.
- [ ] Key the cache on the SHA-256 of the full token. Use `settings.cache_profile_ttl` for the TTL.
- [ ] Run the full suite. Commit.

### Task 2: Settings

**Files:** Modify `src/mcp_server/config.py`. Test `tests/test_config.py`.

**Interfaces:** Produces `settings.transport: Literal["stdio", "http"]` (default `"stdio"`), `settings.http_host: str` (default `"0.0.0.0"`), `settings.http_port: int` (default `8080`), `settings.http_path: str` (default `"/mcp"`), and `settings.is_hosted: bool`.

- [ ] Write tests for the defaults and for `KANOPARTY_TRANSPORT=http` setting `is_hosted`.
- [ ] Run them. Expected: `AttributeError`.
- [ ] Add the fields. Run the suite. Commit.

### Task 3: Retry settings take effect

**Files:** Modify `src/mcp_server/api/client.py`. Test `tests/test_api_client.py`.

- [ ] Write `test_request_uses_retry_count_from_settings`: with `api_max_retries=0`, a timeout raises `APIError` after one attempt.
- [ ] Run it. Expected: four attempts.
- [ ] `_request` takes `max_retries: Optional[int] = None` and `retry_delay: Optional[float] = None` and falls back to `settings.api_max_retries` and `settings.api_retry_delay`.
- [ ] Run the suite. Commit.

### Task 4: Token lookup fails closed

**Files:** Modify `src/mcp_server/auth/permissions.py`. Test `tests/test_permissions.py`.

**Interfaces:** Consumes `settings.is_hosted`. `_extract_token_from_context(ctx)` keeps its signature.

- [ ] Write `test_hosted_mode_ignores_environment_token`: hosted, `KANOPARTY_ACCESS_TOKEN` set, no request token. Expect `None`.
- [ ] Write `test_request_token_is_used`: `get_access_token()` returns a token. Expect its `token` value, in both modes.
- [ ] Run them. Expected: the environment token comes back.
- [ ] Read `fastmcp.server.dependencies.get_access_token()` first. In hosted mode return `None` when it has none. In stdio mode fall through to the current lookups.
- [ ] Run the suite. Commit.

### Task 5: Token verifier

**Files:** Create `src/mcp_server/auth/verifier.py`. Test `tests/test_verifier.py`.

**Interfaces:** Produces `MobileAPITokenVerifier(TokenVerifier)` with `async verify_token(token: str) -> Optional[AccessToken]`. The `AccessToken` has `client_id` set to the user id, `scopes` set to `extract_user_roles(profile)`, and `claims={"profile": profile}`.

- [ ] Tests: a confirmed token returns scopes and user id. A 401 or 403 from the Mobile API returns `None`. Another `APIError` propagates. An empty token returns `None` without a call.
- [ ] Run them. Expected: import error.
- [ ] Implement with `get_user_profile`, so the profile fetched for the check is the one the tool reuses.
- [ ] Run the suite. Commit.

### Task 6: HTTP mode

**Files:** Modify `src/mcp_server/main.py`. Test `tests/test_hosted_mode.py`.

**Interfaces:** Produces `build_auth() -> Optional[TokenVerifier]`, `build_http_app() -> Starlette`, and a `GET /health` route that returns `{"status": "ok"}`.

- [ ] Tests against `build_http_app()` through `httpx.ASGITransport`: `/health` is 200 without a token. `POST /mcp` without a token is 401. A token the Mobile API rejects is 401. With a confirmed token, `tools/call list_my_venues` reaches the Mobile API with that same token. `DELETE /mcp` is 405 and the next call works. No `mcp-session-id` header comes back.
- [ ] Run them. Expected: `build_http_app` is missing.
- [ ] Implement. `main()` runs `mcp.run(transport="http", stateless_http=True, json_response=True, ...)` when hosted, with `uvicorn_config={"timeout_graceful_shutdown": 10}` so a deploy does not cut calls in flight.
- [ ] Run the suite. Commit.

### Task 7: Image and docs

**Files:** Modify `Dockerfile`, `docker-compose.yml`, `docs/deployment-guide.md`, `.env.example`.

- [ ] `Dockerfile` gets two stages. `dev` is today's image. `runtime` installs the main dependencies only, runs as a non-root user, exposes 8080 and sets `KANOPARTY_TRANSPORT=http`.
- [ ] `docker-compose.yml` builds the `dev` stage.
- [ ] Verify: `docker build --target runtime` succeeds, the container answers `GET /health` with 200 and `POST /mcp` without a token with 401.
- [ ] Add a hosted mode section to the deployment guide and the new variables to `.env.example`. Commit.
