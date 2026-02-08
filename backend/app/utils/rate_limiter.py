import time
import redis
from typing import Optional
from app.config import settings


class RateLimiter:
    """Token bucket rate limiter using Redis."""

    def __init__(self, redis_url: str = None):
        self.redis_client = redis.from_url(redis_url or settings.REDIS_URL)

    def acquire(self, key: str, max_requests: int, time_window: int = 60) -> bool:
        """
        Acquire a token from the bucket.

        Args:
            key: Unique key for this rate limit (e.g., "linkedin_scraper")
            max_requests: Maximum number of requests allowed in time_window
            time_window: Time window in seconds (default: 60 seconds)

        Returns:
            True if token acquired, False if rate limit exceeded
        """
        current_time = int(time.time())
        bucket_key = f"rate_limit:{key}"

        # Use Redis pipeline for atomic operations
        pipe = self.redis_client.pipeline()

        # Remove old entries outside the time window
        pipe.zremrangebyscore(bucket_key, 0, current_time - time_window)

        # Count current requests in the window
        pipe.zcard(bucket_key)

        # Add current request
        pipe.zadd(bucket_key, {str(current_time): current_time})

        # Set expiry on the key
        pipe.expire(bucket_key, time_window)

        results = pipe.execute()

        # Check if we're under the limit
        current_count = results[1]

        return current_count < max_requests

    def wait_if_needed(self, key: str, max_requests: int, time_window: int = 60, timeout: int = 300) -> bool:
        """
        Wait until a token is available, with timeout.

        Args:
            key: Unique key for this rate limit
            max_requests: Maximum requests per time window
            time_window: Time window in seconds
            timeout: Maximum time to wait in seconds

        Returns:
            True if token acquired, False if timeout exceeded
        """
        start_time = time.time()

        while True:
            if self.acquire(key, max_requests, time_window):
                return True

            # Check timeout
            if time.time() - start_time > timeout:
                return False

            # Wait before retrying (exponential backoff with max 5 seconds)
            wait_time = min(5, (time.time() - start_time) / 10)
            time.sleep(wait_time)

    def get_remaining_requests(self, key: str, max_requests: int, time_window: int = 60) -> int:
        """Get number of remaining requests in current window."""
        current_time = int(time.time())
        bucket_key = f"rate_limit:{key}"

        # Clean up old entries
        self.redis_client.zremrangebyscore(bucket_key, 0, current_time - time_window)

        # Count current requests
        current_count = self.redis_client.zcard(bucket_key)

        return max(0, max_requests - current_count)

    def reset(self, key: str):
        """Reset rate limit for a key."""
        bucket_key = f"rate_limit:{key}"
        self.redis_client.delete(bucket_key)


# Platform-specific rate limiters
class PlatformRateLimiter:
    """Platform-specific rate limiters."""

    def __init__(self):
        self.limiter = RateLimiter()

    def linkedin_acquire(self) -> bool:
        """Acquire token for LinkedIn (30 requests per minute)."""
        return self.limiter.wait_if_needed(
            "linkedin", settings.LINKEDIN_RATE_LIMIT, time_window=60
        )

    def indeed_acquire(self) -> bool:
        """Acquire token for Indeed (60 requests per minute)."""
        return self.limiter.wait_if_needed(
            "indeed", settings.INDEED_RATE_LIMIT, time_window=60
        )

    def greenhouse_acquire(self) -> bool:
        """Acquire token for Greenhouse (100 requests per minute)."""
        return self.limiter.wait_if_needed(
            "greenhouse", settings.GREENHOUSE_RATE_LIMIT, time_window=60
        )

    def lever_acquire(self) -> bool:
        """Acquire token for Lever (100 requests per minute)."""
        return self.limiter.wait_if_needed(
            "lever", settings.GREENHOUSE_RATE_LIMIT, time_window=60
        )
