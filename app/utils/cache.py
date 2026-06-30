import time
import asyncio
from typing import Any, Dict, Optional, Tuple
from app.utils.logging_config import logger

class InMemoryCache:
    """
    A simple, async-safe in-memory cache with Time-To-Live (TTL) expiration.
    This manages cached responses in memory without requiring external dependencies (like Redis).
    """
    def __init__(self) -> None:
        # Stores key -> (cached_value, expiration_timestamp)
        self._store: Dict[str, Tuple[Any, float]] = {}
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> Optional[Any]:
        """
        Retrieve a value from the cache. Returns None if the key doesn't exist or is expired.
        """
        async with self._lock:
            if key not in self._store:
                return None
            
            value, expiration = self._store[key]
            # Check if current time has passed the expiration timestamp
            if time.time() > expiration:
                logger.info(f"Cache miss (expired): key={key}")
                del self._store[key]  # Clean up expired item
                return None
            
            logger.info(f"Cache hit: key={key}")
            return value

    async def set(self, key: str, value: Any, ttl_seconds: int) -> None:
        """
        Store a value in the cache with a specified expiration time (TTL).
        """
        async with self._lock:
            expiration = time.time() + ttl_seconds
            self._store[key] = (value, expiration)
            logger.info(f"Cache set: key={key}, ttl={ttl_seconds}s")

    async def delete(self, key: str) -> None:
        """
        Remove an item from the cache.
        """
        async with self._lock:
            if key in self._store:
                del self._store[key]
                logger.info(f"Cache deleted: key={key}")

    async def clear(self) -> None:
        """
        Clear all entries from the cache.
        """
        async with self._lock:
            self._store.clear()
            logger.info("Cache cleared successfully.")

# Global cache instance
cache = InMemoryCache()
