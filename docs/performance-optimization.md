# Performance Optimization Guide

This document describes the performance optimizations implemented in the KanoParty MCP Server.

## Overview

The MCP server is optimized to meet the following performance targets:

| Operation | Target Response Time |
|-----------|---------------------|
| Simple queries (list, get) | < 2 seconds |
| Complex queries (search, filter) | < 3 seconds |
| Multi-venue operations | < 5 seconds |
| Report generation | < 10 seconds |

## Caching Layer

### TTL Cache (`mcp_server.utils.cache`)

The server uses an in-memory TTL (Time-To-Live) cache for frequently accessed data:

```python
from mcp_server.utils.cache import TTLCache, cached, cache_key

# Create a cache with 5-minute TTL
cache = TTLCache(default_ttl=300, max_size=1000)

# Use cached helper for automatic caching
async def get_user_profile(token: str) -> dict:
    async def fetch():
        return await api_client.get("/auth/user-profile/")
    
    key = cache_key("profile", token[:16])
    return await cached(cache, key, fetch, ttl=300)
```

### Global Cache Instances

Two global caches are available:

- **Profile Cache** (`get_profile_cache()`): 5-minute TTL, 500 entries max
- **Venue Cache** (`get_venue_cache()`): 10-minute TTL, 200 entries max

### Cache Features

- **Thread-safe**: Uses `asyncio.Lock` for concurrent access
- **Automatic expiration**: Entries expire after TTL
- **LRU-like eviction**: Oldest entries evicted when max size reached
- **Background cleanup**: Optional task to remove expired entries
- **Statistics tracking**: Hit rate, misses, evictions

### Cache Statistics

```python
cache = get_profile_cache()
stats = cache.get_stats()
# Returns: {"entries": 42, "max_size": 500, "hits": 100, "misses": 10, "hit_rate": "90.91%"}
```

## Parallel Execution

### Parallel API Calls (`mcp_server.utils.parallel`)

Use `asyncio.gather` for parallel API calls:

```python
from mcp_server.utils.parallel import (
    gather_with_results,
    gather_with_errors,
    parallel_map,
    parallel_tasks,
)

# Execute multiple coroutines in parallel
results = await gather_with_results(
    api_client.get("/venues/"),
    api_client.get("/bookings/"),
    api_client.get("/statistics/"),
)

# Or use the task builder for named results
results = await (
    parallel_tasks()
    .add("venues", api_client.get("/venues/"))
    .add("bookings", api_client.get("/bookings/"))
    .add("stats", api_client.get("/statistics/"))
    .execute()
)
# Access results by name: results["venues"], results["bookings"], etc.
```

### Parallel Map with Concurrency Limit

For processing lists with controlled parallelism:

```python
async def fetch_venue_details(venue_id: str):
    return await api_client.get(f"/venues/{venue_id}/")

# Process 20 venues with max 5 concurrent requests
results = await parallel_map(
    fetch_venue_details,
    venue_ids,
    max_concurrent=5,
)
```

### Error Handling in Parallel Operations

```python
# Continue on error, collect successful results
successful, errors = await gather_with_errors(
    task1(),
    task2(),
    task3(),
)

# First successful result (cancel others)
result = await first_successful(
    slow_api(),
    fast_api(),
    timeout=5.0,
)
```

## Response Formatting

### Truncation

Large responses are automatically truncated:

```python
from mcp_server.utils.formatters import truncate_text

# Truncate large text
text = truncate_text(large_content, max_chars=2000)
```

### List Pagination

List formatters support pagination:

```python
from mcp_server.utils.formatters import format_venue_list

# Format first 10 venues with pagination hints
formatted = format_venue_list(
    venues,
    max_items=10,
    show_pagination=True,
    total_count=150,
)
```

## Best Practices

### 1. Use Caching for Read Operations

```python
# Good: Cache user profile (fetched frequently)
profile = await get_user_profile(api_client, use_cache=True)

# Bad: Don't cache write operations
await api_client.post("/bookings/", data)  # Never cache
```

### 2. Batch API Calls

```python
# Good: Parallel requests
venues, bookings = await gather_with_results(
    api_client.get("/venues/"),
    api_client.get("/bookings/"),
)

# Bad: Sequential requests
venues = await api_client.get("/venues/")
bookings = await api_client.get("/bookings/")
```

### 3. Limit Concurrent Requests

```python
# Good: Control concurrency to avoid overwhelming the API
await parallel_map(fetch_details, items, max_concurrent=5)

# Bad: Unlimited concurrent requests
await gather_with_results(*[fetch_details(i) for i in items])  # Could be thousands
```

### 4. Truncate Large Responses

```python
# Good: Limit items and truncate
formatted = format_booking_list(bookings[:50], max_items=20)
description = truncate_text(booking.notes, max_chars=500)

# Bad: Return everything
formatted = format_booking_list(bookings)  # Could be thousands
```

### 5. Invalidate Cache on Writes

```python
# After updating user profile
await invalidate_profile_cache(token)
```

## Performance Testing

Run performance benchmarks:

```bash
# Run all performance tests
make test TESTS="tests/test_performance.py"

# Run with verbose output
docker compose run --rm mcp-server poetry run pytest tests/test_performance.py -v
```

### Key Performance Tests

- `test_cache_read_performance`: Cache reads < 1ms
- `test_cache_write_performance`: Cache writes < 1ms
- `test_parallel_speedup`: Parallel execution provides >3x speedup
- `test_simple_query_under_2_seconds`: Simple queries < 2s
- `test_complex_query_under_3_seconds`: Complex queries < 3s
- `test_multi_venue_under_5_seconds`: Multi-venue ops < 5s

## Monitoring

### Cache Statistics

Monitor cache hit rates in production:

```python
# Log cache stats periodically
import logging

logger = logging.getLogger(__name__)

profile_cache = get_profile_cache()
stats = profile_cache.get_stats()
logger.info(f"Profile cache stats: {stats}")
```

### Performance Metrics

Key metrics to monitor:

- **Response time**: Per-tool execution time
- **Cache hit rate**: Higher is better (target >90%)
- **API latency**: Time spent waiting for Mobile API
- **Concurrent requests**: Number of parallel operations

## Troubleshooting

### High Response Times

1. Check cache hit rate - low hit rate means cache TTL may be too short
2. Verify API latency - network issues or slow backend
3. Check for sequential operations that could be parallelized

### Memory Usage

1. Monitor cache size - reduce `max_size` if needed
2. Check for memory leaks in long-running processes
3. Use cache cleanup task for automatic expiration

### Cache Stale Data

1. Reduce TTL for frequently changing data
2. Implement cache invalidation on writes
3. Add manual cache clear endpoint for admin use

