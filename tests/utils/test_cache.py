"""Tests for caching utilities."""

import asyncio
import time

import pytest

from mcp_server.utils.cache import (
    CacheEntry,
    TTLCache,
    cache_key,
    cached,
    get_profile_cache,
    get_venue_cache,
)


class TestCacheEntry:
    """Tests for CacheEntry dataclass."""

    def test_cache_entry_creation(self):
        """Test cache entry creation."""
        entry = CacheEntry(value="test", expires_at=time.time() + 100)
        assert entry.value == "test"
        assert entry.hits == 0
        assert not entry.is_expired()

    def test_cache_entry_expired(self):
        """Test expired cache entry."""
        entry = CacheEntry(value="test", expires_at=time.time() - 1)
        assert entry.is_expired()

    def test_cache_entry_not_expired(self):
        """Test non-expired cache entry."""
        entry = CacheEntry(value="test", expires_at=time.time() + 100)
        assert not entry.is_expired()


class TestTTLCache:
    """Tests for TTLCache class."""

    @pytest.fixture
    def cache(self):
        """Create a fresh cache instance."""
        return TTLCache(default_ttl=60, max_size=10)

    @pytest.mark.asyncio
    async def test_set_and_get(self, cache):
        """Test basic set and get operations."""
        await cache.set("key1", "value1")
        result = await cache.get("key1")
        assert result == "value1"

    @pytest.mark.asyncio
    async def test_get_nonexistent_key(self, cache):
        """Test getting a nonexistent key returns None."""
        result = await cache.get("nonexistent")
        assert result is None

    @pytest.mark.asyncio
    async def test_get_expired_key(self, cache):
        """Test getting an expired key returns None."""
        await cache.set("key1", "value1", ttl=-1)  # Immediate expiration
        result = await cache.get("key1")
        assert result is None

    @pytest.mark.asyncio
    async def test_delete(self, cache):
        """Test delete operation."""
        await cache.set("key1", "value1")
        result = await cache.delete("key1")
        assert result is True
        assert await cache.get("key1") is None

    @pytest.mark.asyncio
    async def test_delete_nonexistent(self, cache):
        """Test deleting nonexistent key returns False."""
        result = await cache.delete("nonexistent")
        assert result is False

    @pytest.mark.asyncio
    async def test_clear(self, cache):
        """Test clear operation."""
        await cache.set("key1", "value1")
        await cache.set("key2", "value2")
        await cache.clear()
        assert await cache.get("key1") is None
        assert await cache.get("key2") is None

    @pytest.mark.asyncio
    async def test_max_size_eviction(self):
        """Test eviction when max size is reached."""
        cache = TTLCache(default_ttl=60, max_size=3)
        await cache.set("key1", "value1")
        await cache.set("key2", "value2")
        await cache.set("key3", "value3")
        await cache.set("key4", "value4")  # Should trigger eviction
        stats = cache.get_stats()
        assert stats["entries"] <= 3

    @pytest.mark.asyncio
    async def test_hit_tracking(self, cache):
        """Test hit count tracking."""
        await cache.set("key1", "value1")
        await cache.get("key1")
        await cache.get("key1")
        await cache.get("key1")
        stats = cache.get_stats()
        assert stats["hits"] == 3

    @pytest.mark.asyncio
    async def test_miss_tracking(self, cache):
        """Test miss count tracking."""
        await cache.get("nonexistent1")
        await cache.get("nonexistent2")
        stats = cache.get_stats()
        assert stats["misses"] == 2

    @pytest.mark.asyncio
    async def test_cleanup(self, cache):
        """Test cleanup of expired entries."""
        await cache.set("key1", "value1", ttl=-1)  # Immediately expired
        await cache.set("key2", "value2", ttl=60)
        removed = await cache.cleanup()
        assert removed == 1
        assert await cache.get("key2") == "value2"

    @pytest.mark.asyncio
    async def test_get_stats(self, cache):
        """Test getting cache statistics."""
        await cache.set("key1", "value1")
        await cache.get("key1")
        await cache.get("nonexistent")
        stats = cache.get_stats()
        assert "entries" in stats
        assert "max_size" in stats
        assert "hits" in stats
        assert "misses" in stats
        assert "evictions" in stats
        assert "hit_rate" in stats

    @pytest.mark.asyncio
    async def test_custom_ttl(self, cache):
        """Test custom TTL per entry."""
        await cache.set("short", "value", ttl=-1)  # Immediately expired
        await cache.set("long", "value", ttl=3600)
        assert await cache.get("short") is None
        assert await cache.get("long") == "value"


class TestCacheHelpers:
    """Tests for cache helper functions."""

    def test_cache_key_single_part(self):
        """Test cache key with single part."""
        result = cache_key("user")
        assert result == "user"

    def test_cache_key_multiple_parts(self):
        """Test cache key with multiple parts."""
        result = cache_key("profile", "user123", "details")
        assert result == "profile:user123:details"

    def test_cache_key_empty_parts_filtered(self):
        """Test that empty parts are filtered."""
        result = cache_key("profile", "", "user123", None, "details")
        assert result == "profile:user123:details"

    @pytest.mark.asyncio
    async def test_cached_miss_then_hit(self):
        """Test cached helper fetches on miss and returns from cache on hit."""
        cache = TTLCache(default_ttl=60)
        call_count = 0

        async def fetch_func():
            nonlocal call_count
            call_count += 1
            return {"data": "test"}

        # First call - cache miss, should fetch
        result1 = await cached(cache, "test_key", fetch_func)
        assert result1 == {"data": "test"}
        assert call_count == 1

        # Second call - cache hit, should not fetch
        result2 = await cached(cache, "test_key", fetch_func)
        assert result2 == {"data": "test"}
        assert call_count == 1  # Still 1

    @pytest.mark.asyncio
    async def test_cached_with_custom_ttl(self):
        """Test cached helper with custom TTL."""
        cache = TTLCache(default_ttl=60)

        async def fetch_func():
            return {"data": "test"}

        # First call - caches with short TTL
        result1 = await cached(cache, "test_key", fetch_func, ttl=-1)
        assert result1 == {"data": "test"}

        # Second call - entry should be expired, so fetch again
        result2 = await cache.get("test_key")
        assert result2 is None  # Entry expired immediately


class TestGlobalCaches:
    """Tests for global cache instances."""

    def test_get_profile_cache(self):
        """Test profile cache singleton."""
        cache1 = get_profile_cache()
        cache2 = get_profile_cache()
        assert cache1 is cache2

    def test_get_venue_cache(self):
        """Test venue cache singleton."""
        cache1 = get_venue_cache()
        cache2 = get_venue_cache()
        assert cache1 is cache2

    def test_profile_cache_ttl(self):
        """Test profile cache has correct TTL."""
        cache = get_profile_cache()
        assert cache._default_ttl == 300  # 5 minutes

    def test_venue_cache_ttl(self):
        """Test venue cache has correct TTL."""
        cache = get_venue_cache()
        assert cache._default_ttl == 600  # 10 minutes


class TestCacheCleanupTask:
    """Tests for background cleanup task."""

    @pytest.mark.asyncio
    async def test_start_and_stop_cleanup_task(self):
        """Test starting and stopping cleanup task."""
        cache = TTLCache(default_ttl=60, cleanup_interval=1)

        await cache.start_cleanup_task()
        assert cache._cleanup_task is not None
        assert not cache._cleanup_task.done()

        await cache.stop_cleanup_task()
        assert cache._cleanup_task.done()

    @pytest.mark.asyncio
    async def test_cleanup_task_removes_expired(self):
        """Test cleanup task removes expired entries."""
        cache = TTLCache(default_ttl=60, cleanup_interval=0.1)
        await cache.set("key1", "value1", ttl=-1)  # Immediately expired

        await cache.start_cleanup_task()
        await asyncio.sleep(0.15)  # Wait for cleanup
        await cache.stop_cleanup_task()

        # Entry should be cleaned up
        stats = cache.get_stats()
        assert stats["entries"] == 0


class TestCacheConcurrency:
    """Tests for concurrent cache operations."""

    @pytest.mark.asyncio
    async def test_concurrent_gets_and_sets(self):
        """Test concurrent get and set operations."""
        cache = TTLCache(default_ttl=60, max_size=100)

        async def writer(i):
            await cache.set(f"key{i}", f"value{i}")

        async def reader(i):
            return await cache.get(f"key{i}")

        # Run concurrent writes
        await asyncio.gather(*[writer(i) for i in range(50)])

        # Run concurrent reads
        results = await asyncio.gather(*[reader(i) for i in range(50)])

        # All values should be retrieved
        for i, result in enumerate(results):
            assert result == f"value{i}"

    @pytest.mark.asyncio
    async def test_concurrent_cached_calls(self):
        """Test concurrent cached helper calls."""
        cache = TTLCache(default_ttl=60)
        call_count = 0
        call_lock = asyncio.Lock()

        async def fetch_func():
            nonlocal call_count
            async with call_lock:
                call_count += 1
            await asyncio.sleep(0.1)  # Simulate slow fetch
            return {"data": "test"}

        # Run multiple concurrent cached calls
        results = await asyncio.gather(*[cached(cache, "same_key", fetch_func) for _ in range(10)])

        # All results should be the same
        for result in results:
            assert result == {"data": "test"}
