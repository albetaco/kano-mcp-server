"""In-memory caching utilities for performance optimization.

This module provides a simple in-memory cache with TTL support for
frequently accessed data like user profiles and venue lists.
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


@dataclass
class CacheEntry:
    """Cache entry with value and expiration time."""

    value: Any
    expires_at: float
    hits: int = 0

    def is_expired(self) -> bool:
        """Check if entry has expired."""
        return time.time() > self.expires_at


class TTLCache:
    """
    Thread-safe in-memory cache with TTL (Time-To-Live) support.

    Features:
    - Automatic expiration of entries
    - Hit count tracking
    - Max size with LRU-like eviction
    - Background cleanup of expired entries
    """

    def __init__(
        self,
        default_ttl: int = 300,  # 5 minutes
        max_size: int = 1000,
        cleanup_interval: int = 60,  # 1 minute
    ):
        """
        Initialize cache.

        Args:
            default_ttl: Default TTL in seconds
            max_size: Maximum number of entries
            cleanup_interval: Interval for cleanup task in seconds
        """
        self._cache: Dict[str, CacheEntry] = {}
        self._default_ttl = default_ttl
        self._max_size = max_size
        self._cleanup_interval = cleanup_interval
        self._lock = asyncio.Lock()
        self._cleanup_task: Optional[asyncio.Task] = None
        self._stats = {"hits": 0, "misses": 0, "evictions": 0}

    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found/expired
        """
        async with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                self._stats["misses"] += 1
                return None

            if entry.is_expired():
                del self._cache[key]
                self._stats["misses"] += 1
                return None

            entry.hits += 1
            self._stats["hits"] += 1
            return entry.value

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> None:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: TTL in seconds (uses default if not specified). Use -1 for immediate expiration.
        """
        async with self._lock:
            # Evict if at max size
            if len(self._cache) >= self._max_size and key not in self._cache:
                await self._evict_oldest()

            # Handle TTL: -1 means immediate expiration, 0 uses default, >0 uses specified value
            if ttl is not None and ttl < 0:
                expires_at = time.time() - 1  # Already expired
            else:
                expires_at = time.time() + (ttl if ttl is not None else self._default_ttl)
            self._cache[key] = CacheEntry(value=value, expires_at=expires_at)

    async def delete(self, key: str) -> bool:
        """
        Delete entry from cache.

        Args:
            key: Cache key

        Returns:
            True if entry was deleted, False if not found
        """
        async with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False

    async def clear(self) -> None:
        """Clear all entries from cache."""
        async with self._lock:
            self._cache.clear()
            logger.info("Cache cleared")

    async def _evict_oldest(self) -> None:
        """Evict oldest/least used entry (must be called with lock held)."""
        if not self._cache:
            return

        # Find entry with oldest expiration or least hits
        oldest_key = min(
            self._cache.keys(),
            key=lambda k: (self._cache[k].expires_at, -self._cache[k].hits),
        )
        del self._cache[oldest_key]
        self._stats["evictions"] += 1
        logger.debug(f"Evicted cache entry: {oldest_key}")

    async def cleanup(self) -> int:
        """
        Remove expired entries.

        Returns:
            Number of entries removed
        """
        async with self._lock:
            now = time.time()
            expired_keys = [key for key, entry in self._cache.items() if entry.expires_at < now]
            for key in expired_keys:
                del self._cache[key]
            if expired_keys:
                logger.debug(f"Cleaned up {len(expired_keys)} expired cache entries")
            return len(expired_keys)

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total = self._stats["hits"] + self._stats["misses"]
        hit_rate = self._stats["hits"] / total if total > 0 else 0.0
        return {
            "entries": len(self._cache),
            "max_size": self._max_size,
            "hits": self._stats["hits"],
            "misses": self._stats["misses"],
            "evictions": self._stats["evictions"],
            "hit_rate": f"{hit_rate:.2%}",
        }

    async def start_cleanup_task(self) -> None:
        """Start background cleanup task."""
        if self._cleanup_task is None or self._cleanup_task.done():
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())
            logger.info("Cache cleanup task started")

    async def stop_cleanup_task(self) -> None:
        """Stop background cleanup task."""
        if self._cleanup_task and not self._cleanup_task.done():
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
            logger.info("Cache cleanup task stopped")

    async def _cleanup_loop(self) -> None:
        """Background cleanup loop."""
        while True:
            try:
                await asyncio.sleep(self._cleanup_interval)
                await self.cleanup()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Cache cleanup error: {e}")


# Global cache instances
_profile_cache: Optional[TTLCache] = None
_venue_cache: Optional[TTLCache] = None


def get_profile_cache() -> TTLCache:
    """Get or create profile cache (TTL: 5 minutes)."""
    global _profile_cache
    if _profile_cache is None:
        _profile_cache = TTLCache(default_ttl=300, max_size=500)
    return _profile_cache


def get_venue_cache() -> TTLCache:
    """Get or create venue cache (TTL: 10 minutes)."""
    global _venue_cache
    if _venue_cache is None:
        _venue_cache = TTLCache(default_ttl=600, max_size=200)
    return _venue_cache


async def cached(
    cache: TTLCache,
    key: str,
    fetch_func: Callable[[], Any],
    ttl: Optional[int] = None,
) -> Any:
    """
    Get value from cache or fetch and cache it.

    Args:
        cache: Cache instance
        key: Cache key
        fetch_func: Async function to fetch value if not cached
        ttl: Optional TTL override

    Returns:
        Cached or freshly fetched value
    """
    # Try to get from cache
    value = await cache.get(key)
    if value is not None:
        logger.debug(f"Cache hit for key: {key}")
        return value

    # Fetch and cache
    logger.debug(f"Cache miss for key: {key}, fetching...")
    value = await fetch_func()
    await cache.set(key, value, ttl)
    return value


def cache_key(*parts: str) -> str:
    """
    Generate cache key from parts.

    Args:
        parts: Key parts to join

    Returns:
        Cache key string
    """
    return ":".join(str(p) for p in parts if p)
