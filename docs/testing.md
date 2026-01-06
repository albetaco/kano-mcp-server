# Testing Guide

This document describes the testing strategy, patterns, and best practices for the KanoParty MCP Server.

## Overview

The project uses pytest for testing with the following goals:
- **> 80% coverage** for all tool modules
- **> 90% coverage** for utility and auth modules
- Fast test execution with proper mocking
- Clear test organization and naming

## Running Tests

### Basic Commands

```bash
# Run all tests
make test

# Run tests with coverage report
make test-cov

# Run tests with HTML coverage report
make coverage-html

# Run tests with coverage threshold enforcement
make coverage-report
```

### Running Specific Tests

```bash
# Run a specific test file
docker compose run --rm mcp-server poetry run pytest tests/utils/test_formatters.py

# Run a specific test class
docker compose run --rm mcp-server poetry run pytest tests/utils/test_formatters.py::TestFormatUser

# Run a specific test
docker compose run --rm mcp-server poetry run pytest tests/utils/test_formatters.py::TestFormatUser::test_basic_user

# Run tests matching a pattern
docker compose run --rm mcp-server poetry run pytest -k "format"
```

### Test Markers

Tests can be marked with custom markers:

```python
import pytest

@pytest.mark.integration
def test_api_integration():
    """Integration test that requires API access."""
    pass

@pytest.mark.slow
def test_large_dataset():
    """Slow test that processes large data."""
    pass
```

Run tests excluding specific markers:

```bash
# Skip integration tests
docker compose run --rm mcp-server poetry run pytest -m "not integration"

# Skip slow tests
docker compose run --rm mcp-server poetry run pytest -m "not slow"
```

## Test Organization

```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── test_api_client.py       # API client tests
├── test_auth.py             # Auth module tests
├── test_permissions.py      # Permission decorator tests
├── tools/                   # Tool tests
│   ├── admin/
│   │   ├── test_users.py
│   │   ├── test_venues.py
│   │   ├── test_bookings.py
│   │   ├── test_analytics.py
│   │   └── test_quotes.py
│   ├── manager/
│   ├── partner/
│   └── customer/
│       ├── test_availability.py
│       ├── test_bookings.py
│       └── test_venues.py
└── utils/                   # Utility tests
    ├── test_formatters.py
    ├── test_parsers.py
    ├── test_validators.py
    └── test_error_handlers.py
```

## Test Patterns

### Testing Admin Tools

Admin tools require authentication bypass. Use the `bypass_auth` fixture:

```python
@pytest.mark.asyncio
async def test_list_users(mock_context, bypass_auth, sample_users):
    """Test listing users."""
    bypass_auth.get = AsyncMock(
        return_value=MagicMock(data={"results": sample_users})
    )

    result = await list_users(ctx=mock_context)

    assert "user1@example.com" in result
```

### Testing Formatters

Formatters are pure functions - test them directly:

```python
def test_format_user_with_roles():
    """Test formatting user with roles."""
    user = {
        "email": "test@example.com",
        "roles": {"is_manager": True},
    }
    result = format_user(user)
    
    assert "test@example.com" in result
    assert "Manager" in result
```

### Testing Validators

Test both valid and invalid inputs:

```python
def test_valid_email():
    assert validate_email("test@example.com") is True

def test_invalid_email():
    assert validate_email("invalid") is False

def test_none_email():
    assert validate_email(None) is False
```

### Testing Parsers

Test natural language parsing with various inputs:

```python
def test_parse_date_today():
    result = parse_date("today")
    assert result.date() == datetime.now().date()

def test_parse_date_iso():
    result = parse_date("2024-01-15")
    assert result.year == 2024
    assert result.month == 1
    assert result.day == 15
```

### Testing Error Handlers

Use mock loggers and API errors:

```python
def test_handle_api_error_404(mock_logger):
    error = APIError("404 Not Found")
    result = handle_api_error(
        error, "user lookup", mock_logger, 
        "User not found"
    )
    assert result == "User not found"
```

## Fixtures

### Common Fixtures (conftest.py)

```python
@pytest.fixture
def mock_context():
    """Mock FastMCP context with authentication token."""
    ctx = MagicMock()
    def get_state_side_effect(key):
        if key in ["access_token", "token"]:
            return "test-jwt-token"
        return None
    ctx.get_state = MagicMock(side_effect=get_state_side_effect)
    return ctx

@pytest.fixture
def mock_api_client():
    """Mock API client with async methods."""
    client = MagicMock()
    client.get = AsyncMock()
    client.post = AsyncMock()
    client.patch = AsyncMock()
    client.delete = AsyncMock()
    client.close = AsyncMock()
    return client

@pytest.fixture
def bypass_auth(mock_api_client, mock_admin_profile):
    """Bypass authentication for testing protected tools."""
    with (
        patch("mcp_server.auth.permissions._extract_token_from_context",
              return_value="test-jwt-token"),
        patch("mcp_server.auth.permissions.get_user_profile",
              new_callable=AsyncMock, return_value=mock_admin_profile),
        patch("mcp_server.auth.permissions.BaseAPIClient",
              return_value=mock_api_client),
    ):
        yield mock_api_client
```

### Sample Data Fixtures

```python
@pytest.fixture
def sample_users():
    """Sample user data for testing."""
    return [
        {"id": "user-1", "email": "user1@example.com", "first_name": "User", "last_name": "One"},
        {"id": "user-2", "email": "user2@example.com", "first_name": "User", "last_name": "Two"},
    ]

@pytest.fixture
def sample_venues():
    """Sample venue data for testing."""
    return [
        {"id": "venue-1", "name": "Kids Party Zone", "slug": "kids-party-zone"},
        {"id": "venue-2", "name": "Birthday Palace", "slug": "birthday-palace"},
    ]
```

## Coverage Configuration

Coverage is configured in `pyproject.toml`:

```toml
[tool.coverage.run]
source = ["src/mcp_server"]
branch = true
omit = [
    "*/api/generated/*",   # Exclude auto-generated code
    "*/__pycache__/*",
]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise NotImplementedError",
    "if TYPE_CHECKING:",
]
fail_under = 80
show_missing = true
```

## Coverage Targets

| Module | Target | Current | Status |
|--------|--------|---------|--------|
| Utils | > 90% | 97-100% | ✅ Complete |
| Tools (Admin) | > 80% | 85-90% | ✅ Complete |
| Auth | > 90% | 59% | 🔄 In Progress |
| API Client | > 85% | 48% | 🔄 In Progress |
| Tools (Manager) | > 80% | 0% | ⏳ Pending |
| Tools (Partner) | > 80% | 0% | ⏳ Pending |
| Tools (Customer) | > 80% | 54-67% | 🔄 In Progress |

### Coverage Roadmap

The coverage threshold is currently set to 35% (initial baseline) and will be
incrementally increased as more tests are added:

1. **Phase 1 (Current)**: Utils + Admin tools = 35%+
2. **Phase 2**: Add Manager tools tests = 50%+
3. **Phase 3**: Add Partner tools tests = 65%+
4. **Phase 4**: Add Customer tools tests = 80%+

## CI Integration

The CI pipeline:

1. **Lint job**: Runs black and isort checks
2. **Test job**: Runs tests with coverage (fails if < 80%)
3. **Coverage report job**: Posts coverage summary to PRs

Coverage reports are:
- Uploaded as artifacts (retained 30 days)
- Posted as PR comments
- Enforced with 80% minimum threshold

## Best Practices

### 1. Test Naming

Use descriptive test names that explain what's being tested:

```python
# Good
def test_format_user_with_manager_role():

# Bad
def test_user():
```

### 2. Test Independence

Each test should be independent and not rely on other tests:

```python
# Good - self-contained test
def test_validate_email_valid():
    assert validate_email("test@example.com") is True

# Bad - depends on external state
def test_validate_email_valid():
    email = get_email_from_previous_test()  # Don't do this
    assert validate_email(email) is True
```

### 3. Use Fixtures for Common Setup

```python
# Good - use fixtures
def test_list_users(mock_context, bypass_auth, sample_users):
    bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": sample_users}))
    # ...

# Bad - duplicate setup
def test_list_users():
    mock_context = MagicMock()
    mock_api_client = MagicMock()
    sample_users = [...]  # Duplicated data
    # ...
```

### 4. Test Edge Cases

Always test:
- Empty inputs
- None values
- Boundary conditions
- Error conditions

```python
def test_format_user_list_empty():
    result = format_user_list([])
    assert "No users found" in result

def test_format_user_missing_email():
    result = format_user({})
    assert "N/A" in result
```

### 5. Mock External Dependencies

Never make real API calls in unit tests:

```python
# Good - mocked API
bypass_auth.get = AsyncMock(return_value=MagicMock(data={"results": []}))

# Bad - real API call
response = await api_client.get("/users/")  # Don't do this in unit tests
```

## Troubleshooting

### Tests Failing with PermissionError

Ensure you're using the `bypass_auth` fixture for admin tool tests:

```python
async def test_admin_tool(mock_context, bypass_auth):  # Include bypass_auth
    # ...
```

### Async Tests Not Running

Ensure tests are marked with `@pytest.mark.asyncio`:

```python
@pytest.mark.asyncio
async def test_async_function():
    result = await some_async_function()
    # ...
```

### Coverage Not Reporting

Check that coverage is configured correctly:

```bash
# Verify coverage is installed
docker compose run --rm mcp-server poetry show pytest-cov

# Run with verbose coverage
docker compose run --rm mcp-server poetry run pytest --cov=src/mcp_server --cov-report=term-missing -v
```

