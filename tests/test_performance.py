"""Performance benchmark tests.

These tests measure and verify performance characteristics of key components.
Run with: pytest tests/test_performance.py -v
"""

import asyncio
import time
from typing import Any, Dict
from unittest.mock import AsyncMock, patch

import pytest

from mcp_server.utils.cache import TTLCache, cached
from mcp_server.utils.formatters import (
    format_booking_list,
    format_user_list,
    format_venue_list,
    truncate_text,
)
from mcp_server.utils.parallel import gather_with_results, parallel_map, parallel_tasks


class TestCachePerformance:
    """Performance tests for caching utilities."""

    @pytest.mark.asyncio
    async def test_cache_read_performance(self):
        """Test cache read performance - should be < 1ms per read."""
        cache = TTLCache(default_ttl=60, max_size=1000)

        # Populate cache
        for i in range(100):
            await cache.set(f"key{i}", f"value{i}" * 100)  # ~500 byte values

        # Measure read performance
        iterations = 1000
        start = time.perf_counter()
        for i in range(iterations):
            await cache.get(f"key{i % 100}")
        elapsed = time.perf_counter() - start

        avg_time_ms = (elapsed / iterations) * 1000
        assert avg_time_ms < 1.0, f"Cache read took {avg_time_ms:.3f}ms avg, expected < 1ms"

    @pytest.mark.asyncio
    async def test_cache_write_performance(self):
        """Test cache write performance - should be < 1ms per write."""
        cache = TTLCache(default_ttl=60, max_size=10000)

        iterations = 1000
        start = time.perf_counter()
        for i in range(iterations):
            await cache.set(f"key{i}", f"value{i}" * 100)
        elapsed = time.perf_counter() - start

        avg_time_ms = (elapsed / iterations) * 1000
        assert avg_time_ms < 1.0, f"Cache write took {avg_time_ms:.3f}ms avg, expected < 1ms"

    @pytest.mark.asyncio
    async def test_cached_helper_hit_rate_improvement(self):
        """Test that caching improves hit rate for repeated requests."""
        cache = TTLCache(default_ttl=60)
        call_count = 0

        async def expensive_operation():
            nonlocal call_count
            call_count += 1
            await asyncio.sleep(0.01)  # Simulate slow operation
            return {"data": "expensive"}

        # Make many requests for same key
        for _ in range(100):
            await cached(cache, "expensive_key", expensive_operation)

        # Should only fetch once
        assert call_count == 1
        stats = cache.get_stats()
        assert stats["hits"] == 99
        assert stats["misses"] == 1


class TestParallelPerformance:
    """Performance tests for parallel execution utilities."""

    @pytest.mark.asyncio
    async def test_parallel_speedup(self):
        """Test parallel execution provides speedup."""

        async def slow_task():
            await asyncio.sleep(0.1)
            return "done"

        # Sequential time
        start = time.perf_counter()
        for _ in range(5):
            await slow_task()
        sequential_time = time.perf_counter() - start

        # Parallel time
        start = time.perf_counter()
        await gather_with_results(*[slow_task() for _ in range(5)])
        parallel_time = time.perf_counter() - start

        speedup = sequential_time / parallel_time
        assert speedup > 3.0, f"Expected >3x speedup, got {speedup:.2f}x"

    @pytest.mark.asyncio
    async def test_parallel_map_scales(self):
        """Test parallel_map scales with workload."""

        async def task(x):
            await asyncio.sleep(0.05)
            return x * 2

        # Process 20 items with concurrency of 10
        start = time.perf_counter()
        results = await parallel_map(task, list(range(20)), max_concurrent=10)
        elapsed = time.perf_counter() - start

        # Should complete in ~2 batches of 10 = 0.1s + overhead
        assert elapsed < 0.3, f"Expected < 0.3s, got {elapsed:.2f}s"
        assert results == [x * 2 for x in range(20)]

    @pytest.mark.asyncio
    async def test_task_builder_overhead(self):
        """Test ParallelTaskBuilder has minimal overhead."""

        async def instant_task():
            return "done"

        # Measure overhead of builder vs raw gather
        iterations = 100

        # Raw gather
        start = time.perf_counter()
        for _ in range(iterations):
            await asyncio.gather(*[instant_task() for _ in range(5)])
        raw_time = time.perf_counter() - start

        # Task builder
        start = time.perf_counter()
        for _ in range(iterations):
            await (
                parallel_tasks()
                .add("a", instant_task())
                .add("b", instant_task())
                .add("c", instant_task())
                .add("d", instant_task())
                .add("e", instant_task())
                .execute()
            )
        builder_time = time.perf_counter() - start

        # Builder should have < 3x overhead (accounting for dict creation)
        overhead_ratio = builder_time / raw_time
        assert overhead_ratio < 3.0, f"Builder overhead {overhead_ratio:.2f}x, expected < 3x"


class TestFormatterPerformance:
    """Performance tests for response formatters."""

    def test_truncate_text_performance(self):
        """Test truncate_text is fast for large inputs."""
        large_text = "x" * 100000  # 100KB

        iterations = 1000
        start = time.perf_counter()
        for _ in range(iterations):
            truncate_text(large_text, 1000)
        elapsed = time.perf_counter() - start

        avg_time_us = (elapsed / iterations) * 1_000_000
        assert avg_time_us < 100, f"Truncate took {avg_time_us:.1f}μs avg, expected < 100μs"

    def test_format_large_list(self):
        """Test formatting large lists is efficient."""
        # Create 1000 venue entries
        venues = [
            {
                "id": f"venue-{i}",
                "name": f"Venue {i}",
                "address": f"Address {i}",
                "capacity": i * 10,
            }
            for i in range(1000)
        ]

        iterations = 100
        start = time.perf_counter()
        for _ in range(iterations):
            format_venue_list(venues, max_items=50)
        elapsed = time.perf_counter() - start

        avg_time_ms = (elapsed / iterations) * 1000
        assert avg_time_ms < 10, f"Format took {avg_time_ms:.1f}ms avg, expected < 10ms"

    def test_format_user_list_performance(self):
        """Test formatting user list is efficient."""
        users = [
            {
                "id": f"user-{i}",
                "email": f"user{i}@example.com",
                "first_name": f"First{i}",
                "last_name": f"Last{i}",
            }
            for i in range(1000)
        ]

        iterations = 100
        start = time.perf_counter()
        for _ in range(iterations):
            format_user_list(users, max_items=50)
        elapsed = time.perf_counter() - start

        avg_time_ms = (elapsed / iterations) * 1000
        assert avg_time_ms < 10, f"Format took {avg_time_ms:.1f}ms avg, expected < 10ms"

    def test_format_booking_list_performance(self):
        """Test formatting booking list is efficient."""
        bookings = [
            {
                "id": f"booking-{i}",
                "status": "confirmed",
                "venue": {"name": f"Venue {i}"},
                "event_date": "2025-01-15",
            }
            for i in range(1000)
        ]

        iterations = 100
        start = time.perf_counter()
        for _ in range(iterations):
            format_booking_list(bookings, max_items=50)
        elapsed = time.perf_counter() - start

        avg_time_ms = (elapsed / iterations) * 1000
        assert avg_time_ms < 10, f"Format took {avg_time_ms:.1f}ms avg, expected < 10ms"


class TestResponseTimeTargets:
    """Tests for response time targets from Issue #31."""

    @pytest.mark.asyncio
    async def test_simple_query_under_2_seconds(self):
        """Test simple queries complete under 2 seconds."""

        async def simulate_simple_api_call():
            # Simulate API latency
            await asyncio.sleep(0.5)
            return {"venues": [{"id": "1", "name": "Test"}]}

        start = time.perf_counter()

        # Simulate a simple list query
        result = await simulate_simple_api_call()
        formatted = format_venue_list(result.get("venues", []))

        elapsed = time.perf_counter() - start
        assert elapsed < 2.0, f"Simple query took {elapsed:.2f}s, target < 2s"

    @pytest.mark.asyncio
    async def test_complex_query_under_3_seconds(self):
        """Test complex queries complete under 3 seconds."""

        async def simulate_search_api_call():
            await asyncio.sleep(0.8)
            return {"venues": [{"id": str(i), "name": f"Venue {i}"} for i in range(100)]}

        start = time.perf_counter()

        # Simulate a search with filtering
        result = await simulate_search_api_call()
        formatted = format_venue_list(result.get("venues", []), max_items=20)

        elapsed = time.perf_counter() - start
        assert elapsed < 3.0, f"Complex query took {elapsed:.2f}s, target < 3s"

    @pytest.mark.asyncio
    async def test_multi_venue_under_5_seconds(self):
        """Test multi-venue operations complete under 5 seconds."""

        async def simulate_venue_api_call(venue_id):
            await asyncio.sleep(0.3)
            return {"id": venue_id, "name": f"Venue {venue_id}"}

        start = time.perf_counter()

        # Fetch 10 venues in parallel
        results = await parallel_map(
            simulate_venue_api_call,
            [f"venue-{i}" for i in range(10)],
            max_concurrent=5,
        )

        elapsed = time.perf_counter() - start
        assert elapsed < 5.0, f"Multi-venue op took {elapsed:.2f}s, target < 5s"
        assert len(results) == 10


class TestMemoryEfficiency:
    """Tests for memory efficiency."""

    def test_large_response_truncation(self):
        """Test large responses are properly truncated."""
        large_text = "data" * 10000  # 40KB
        truncated = truncate_text(large_text, 2000)
        assert len(truncated) <= 2000

    def test_list_pagination(self):
        """Test list formatting respects max_items."""
        venues = [{"id": f"venue-{i}", "name": f"Venue {i}"} for i in range(1000)]
        formatted = format_venue_list(venues, max_items=10)

        # Should only show 10 items plus pagination info
        lines = formatted.split("\n")
        # Count actual venue entries (lines that start with a number)
        venue_lines = [l for l in lines if l.strip() and l[0].isdigit()]
        assert len(venue_lines) == 10


class TestConcurrencyHandling:
    """Tests for concurrent request handling."""

    @pytest.mark.asyncio
    async def test_concurrent_cache_access(self):
        """Test cache handles concurrent access correctly."""
        cache = TTLCache(default_ttl=60)
        errors = []

        async def concurrent_operation(i):
            try:
                key = f"key{i % 10}"
                await cache.set(key, f"value{i}")
                result = await cache.get(key)
                if result is None:
                    errors.append(f"Key {key} was None")
            except Exception as e:
                errors.append(str(e))

        # Run 100 concurrent operations
        await asyncio.gather(*[concurrent_operation(i) for i in range(100)])

        assert len(errors) == 0, f"Concurrent access errors: {errors}"

    @pytest.mark.asyncio
    async def test_concurrent_parallel_tasks(self):
        """Test parallel task builders work concurrently."""

        async def task(n):
            await asyncio.sleep(0.01)
            return n

        async def run_parallel_tasks(batch_id):
            return await (
                parallel_tasks().add(f"a{batch_id}", task(1)).add(f"b{batch_id}", task(2)).execute()
            )

        # Run 20 parallel task builders concurrently
        results = await asyncio.gather(*[run_parallel_tasks(i) for i in range(20)])

        assert len(results) == 20
        for result in results:
            assert len(result) == 2
