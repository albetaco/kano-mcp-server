"""Tests for parallel execution utilities."""

import asyncio

import pytest

from mcp_server.utils.parallel import (
    ParallelExecutionError,
    ParallelTaskBuilder,
    first_successful,
    gather_with_errors,
    gather_with_results,
    parallel_batch,
    parallel_map,
    parallel_tasks,
)


class TestGatherWithResults:
    """Tests for gather_with_results function."""

    @pytest.mark.asyncio
    async def test_gather_success(self):
        """Test gathering successful coroutines."""

        async def task1():
            return 1

        async def task2():
            return 2

        results = await gather_with_results(task1(), task2())
        assert results == [1, 2]

    @pytest.mark.asyncio
    async def test_gather_empty(self):
        """Test gathering no coroutines."""
        results = await gather_with_results()
        assert results == []

    @pytest.mark.asyncio
    async def test_gather_with_exception(self):
        """Test gathering with exception (default behavior)."""

        async def success():
            return 1

        async def fail():
            raise ValueError("test error")

        with pytest.raises(ValueError, match="test error"):
            await gather_with_results(success(), fail())

    @pytest.mark.asyncio
    async def test_gather_return_exceptions(self):
        """Test gathering with return_exceptions=True."""

        async def success():
            return 1

        async def fail():
            raise ValueError("test error")

        results = await gather_with_results(success(), fail(), return_exceptions=True)
        assert results[0] == 1
        assert isinstance(results[1], ValueError)


class TestGatherWithErrors:
    """Tests for gather_with_errors function."""

    @pytest.mark.asyncio
    async def test_all_successful(self):
        """Test all tasks successful."""

        async def task(value):
            return value

        successful, errors = await gather_with_errors(task(1), task(2), task(3))
        assert successful == [1, 2, 3]
        assert errors == []

    @pytest.mark.asyncio
    async def test_some_failures(self):
        """Test some tasks fail."""

        async def success():
            return "ok"

        async def fail():
            raise ValueError("error")

        successful, errors = await gather_with_errors(success(), fail(), success())
        assert successful == ["ok", "ok"]
        assert len(errors) == 1
        assert errors[0][0] == 1  # Index of failed task
        assert isinstance(errors[0][1], ValueError)

    @pytest.mark.asyncio
    async def test_all_failures(self):
        """Test all tasks fail."""

        async def fail(msg):
            raise ValueError(msg)

        successful, errors = await gather_with_errors(fail("e1"), fail("e2"))
        assert successful == []
        assert len(errors) == 2


class TestParallelMap:
    """Tests for parallel_map function."""

    @pytest.mark.asyncio
    async def test_map_simple(self):
        """Test simple parallel map."""

        async def double(x):
            return x * 2

        results = await parallel_map(double, [1, 2, 3, 4, 5])
        assert results == [2, 4, 6, 8, 10]

    @pytest.mark.asyncio
    async def test_map_empty_list(self):
        """Test map with empty list."""

        async def double(x):
            return x * 2

        results = await parallel_map(double, [])
        assert results == []

    @pytest.mark.asyncio
    async def test_map_concurrency_limit(self):
        """Test map respects concurrency limit."""
        active_count = 0
        max_active = 0

        async def track_concurrency(x):
            nonlocal active_count, max_active
            active_count += 1
            max_active = max(max_active, active_count)
            await asyncio.sleep(0.05)
            active_count -= 1
            return x

        await parallel_map(track_concurrency, list(range(20)), max_concurrent=5)
        assert max_active <= 5


class TestParallelBatch:
    """Tests for parallel_batch function."""

    @pytest.mark.asyncio
    async def test_batch_simple(self):
        """Test simple batched execution."""

        async def task(x):
            return x

        coros = [task(i) for i in range(10)]
        results = await parallel_batch(coros, batch_size=3)
        assert results == list(range(10))

    @pytest.mark.asyncio
    async def test_batch_empty(self):
        """Test batching empty list."""
        results = await parallel_batch([])
        assert results == []

    @pytest.mark.asyncio
    async def test_batch_smaller_than_batch_size(self):
        """Test list smaller than batch size."""

        async def task(x):
            return x

        coros = [task(i) for i in range(3)]
        results = await parallel_batch(coros, batch_size=10)
        assert results == [0, 1, 2]


class TestFirstSuccessful:
    """Tests for first_successful function."""

    @pytest.mark.asyncio
    async def test_first_wins(self):
        """Test first successful result is returned."""

        async def fast():
            return "fast"

        async def slow():
            await asyncio.sleep(1)
            return "slow"

        result = await first_successful(fast(), slow())
        assert result == "fast"

    @pytest.mark.asyncio
    async def test_all_fail(self):
        """Test all tasks fail returns None."""

        async def fail():
            raise ValueError("error")

        result = await first_successful(fail(), fail())
        assert result is None

    @pytest.mark.asyncio
    async def test_timeout(self):
        """Test timeout returns None."""

        async def slow():
            await asyncio.sleep(10)
            return "done"

        result = await first_successful(slow(), timeout=0.1)
        assert result is None

    @pytest.mark.asyncio
    async def test_empty(self):
        """Test empty coroutines."""
        result = await first_successful()
        assert result is None


class TestParallelTaskBuilder:
    """Tests for ParallelTaskBuilder class."""

    @pytest.mark.asyncio
    async def test_builder_empty(self):
        """Test empty builder."""
        builder = ParallelTaskBuilder()
        results = await builder.execute()
        assert results == {}

    @pytest.mark.asyncio
    async def test_builder_single_task(self):
        """Test single task."""

        async def task():
            return "result"

        results = await parallel_tasks().add("task1", task()).execute()
        assert results == {"task1": "result"}

    @pytest.mark.asyncio
    async def test_builder_multiple_tasks(self):
        """Test multiple tasks."""

        async def task1():
            return 1

        async def task2():
            return 2

        async def task3():
            return 3

        results = await (
            parallel_tasks()
            .add("first", task1())
            .add("second", task2())
            .add("third", task3())
            .execute()
        )
        assert results == {"first": 1, "second": 2, "third": 3}

    @pytest.mark.asyncio
    async def test_builder_with_exception(self):
        """Test builder with exception returns exception in results."""

        async def success():
            return "ok"

        async def fail():
            raise ValueError("error")

        results = await parallel_tasks().add("success", success()).add("fail", fail()).execute()
        assert results["success"] == "ok"
        assert isinstance(results["fail"], ValueError)

    @pytest.mark.asyncio
    async def test_builder_execute_strict(self):
        """Test builder execute_strict raises on first error."""

        async def success():
            return "ok"

        async def fail():
            raise ValueError("error")

        with pytest.raises(ValueError, match="error"):
            await parallel_tasks().add("success", success()).add("fail", fail()).execute_strict()

    @pytest.mark.asyncio
    async def test_builder_execute_strict_all_success(self):
        """Test builder execute_strict with all success."""

        async def task(n):
            return n

        results = await parallel_tasks().add("a", task(1)).add("b", task(2)).execute_strict()
        assert results == {"a": 1, "b": 2}

    @pytest.mark.asyncio
    async def test_builder_chaining(self):
        """Test builder method chaining."""

        async def task(n):
            return n

        builder = parallel_tasks()
        builder.add("a", task(1)).add("b", task(2)).add("c", task(3))
        results = await builder.execute()
        assert len(results) == 3


class TestParallelTasksFactory:
    """Tests for parallel_tasks factory function."""

    def test_creates_builder(self):
        """Test factory creates ParallelTaskBuilder."""
        builder = parallel_tasks()
        assert isinstance(builder, ParallelTaskBuilder)

    @pytest.mark.asyncio
    async def test_factory_usage(self):
        """Test typical factory usage."""

        async def fetch_user():
            return {"id": 1, "name": "Test"}

        async def fetch_stats():
            return {"views": 100}

        results = await (
            parallel_tasks().add("user", fetch_user()).add("stats", fetch_stats()).execute()
        )

        assert results["user"]["name"] == "Test"
        assert results["stats"]["views"] == 100


class TestParallelPerformance:
    """Performance tests for parallel execution."""

    @pytest.mark.asyncio
    async def test_parallel_faster_than_sequential(self):
        """Test parallel execution is faster than sequential."""
        import time

        async def slow_task(n):
            await asyncio.sleep(0.1)
            return n

        # Parallel execution
        start = time.time()
        await gather_with_results(*[slow_task(i) for i in range(5)])
        parallel_time = time.time() - start

        # Sequential execution
        start = time.time()
        for i in range(5):
            await slow_task(i)
        sequential_time = time.time() - start

        # Parallel should be significantly faster
        assert parallel_time < sequential_time * 0.5

    @pytest.mark.asyncio
    async def test_batch_processing_efficiency(self):
        """Test batch processing is efficient."""
        import time

        async def task(n):
            await asyncio.sleep(0.05)
            return n

        coros = [task(i) for i in range(20)]

        start = time.time()
        await parallel_batch(coros, batch_size=5)
        batch_time = time.time() - start

        # Should complete in roughly 4 batches * 0.05s = 0.2s
        # (plus some overhead)
        assert batch_time < 0.5
