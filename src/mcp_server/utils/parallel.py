"""Parallel execution utilities for performance optimization.

This module provides utilities for executing multiple async operations
in parallel using asyncio.gather() for improved performance.
"""

import asyncio
import logging
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


class ParallelExecutionError(Exception):
    """Error during parallel execution."""

    def __init__(
        self,
        message: str,
        successful_results: List[Any],
        failed_tasks: List[Tuple[int, Exception]],
    ):
        super().__init__(message)
        self.successful_results = successful_results
        self.failed_tasks = failed_tasks


async def gather_with_results(
    *coros: Awaitable[T],
    return_exceptions: bool = False,
) -> List[T]:
    """
    Execute coroutines in parallel and return results.

    Args:
        coros: Coroutines to execute
        return_exceptions: If True, exceptions are returned as results

    Returns:
        List of results in the same order as input coroutines

    Raises:
        Exception from first failed coroutine if return_exceptions is False
    """
    results = await asyncio.gather(*coros, return_exceptions=return_exceptions)
    return list(results)


async def gather_with_errors(
    *coros: Awaitable[T],
) -> Tuple[List[T], List[Tuple[int, Exception]]]:
    """
    Execute coroutines in parallel, collecting both results and errors.

    Args:
        coros: Coroutines to execute

    Returns:
        Tuple of (successful_results, list of (index, exception) for failures)
    """
    results = await asyncio.gather(*coros, return_exceptions=True)

    successful = []
    errors = []

    for i, result in enumerate(results):
        if isinstance(result, Exception):
            errors.append((i, result))
            logger.warning(f"Task {i} failed: {result}")
        else:
            successful.append(result)

    return successful, errors


async def parallel_map(
    func: Callable[[T], Awaitable[Any]],
    items: List[T],
    max_concurrent: int = 10,
) -> List[Any]:
    """
    Apply async function to items in parallel with concurrency limit.

    Args:
        func: Async function to apply
        items: Items to process
        max_concurrent: Maximum concurrent operations

    Returns:
        List of results in the same order as items
    """
    semaphore = asyncio.Semaphore(max_concurrent)

    async def limited_func(item: T) -> Any:
        async with semaphore:
            return await func(item)

    tasks = [limited_func(item) for item in items]
    return await asyncio.gather(*tasks)


async def parallel_batch(
    coros: List[Awaitable[T]],
    batch_size: int = 10,
) -> List[T]:
    """
    Execute coroutines in batches for controlled parallelism.

    Args:
        coros: List of coroutines to execute
        batch_size: Number of coroutines per batch

    Returns:
        List of results in the same order as input
    """
    results = []

    for i in range(0, len(coros), batch_size):
        batch = coros[i : i + batch_size]
        batch_results = await asyncio.gather(*batch)
        results.extend(batch_results)
        logger.debug(
            f"Completed batch {i // batch_size + 1}, processed {len(results)}/{len(coros)}"
        )

    return results


async def first_successful(
    *coros: Awaitable[T],
    timeout: Optional[float] = None,
) -> Optional[T]:
    """
    Return first successful result, cancelling remaining tasks.

    Args:
        coros: Coroutines to try
        timeout: Optional timeout in seconds

    Returns:
        First successful result or None if all fail or no coroutines provided
    """
    if not coros:
        return None

    tasks = [asyncio.create_task(coro) for coro in coros]

    try:
        done, pending = await asyncio.wait(
            tasks,
            timeout=timeout,
            return_when=asyncio.FIRST_COMPLETED,
        )

        # Cancel pending tasks
        for task in pending:
            task.cancel()

        # Return first successful result
        for task in done:
            try:
                return task.result()
            except Exception:
                continue

        return None
    except asyncio.TimeoutError:
        # Cancel all tasks on timeout
        for task in tasks:
            task.cancel()
        return None


class ParallelTaskBuilder:
    """Builder for constructing parallel task groups."""

    def __init__(self):
        self._tasks: List[Tuple[str, Awaitable[Any]]] = []

    def add(self, name: str, coro: Awaitable[Any]) -> "ParallelTaskBuilder":
        """Add a named task."""
        self._tasks.append((name, coro))
        return self

    async def execute(self) -> Dict[str, Any]:
        """
        Execute all tasks in parallel and return named results.

        Returns:
            Dict mapping task names to results
        """
        if not self._tasks:
            return {}

        names = [t[0] for t in self._tasks]
        coros = [t[1] for t in self._tasks]

        results = await asyncio.gather(*coros, return_exceptions=True)

        return dict(zip(names, results))

    async def execute_strict(self) -> Dict[str, Any]:
        """
        Execute all tasks, raising on first error.

        Returns:
            Dict mapping task names to results

        Raises:
            First exception encountered
        """
        if not self._tasks:
            return {}

        names = [t[0] for t in self._tasks]
        coros = [t[1] for t in self._tasks]

        results = await asyncio.gather(*coros)

        return dict(zip(names, results))


def parallel_tasks() -> ParallelTaskBuilder:
    """Create a new parallel task builder."""
    return ParallelTaskBuilder()
