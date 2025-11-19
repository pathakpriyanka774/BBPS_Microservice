"""Rate limiting middleware using Redis."""

import logging
from typing import Callable
from fastapi import Request, HTTPException, status
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.settings import settings

logger = logging.getLogger(__name__)


def get_identifier(request: Request) -> str:
    """
    Get identifier for rate limiting.
    Uses API key if present, otherwise IP address.
    """
    # Check for API key in header
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return f"apikey:{api_key}"

    # Check for authenticated user
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        # Extract user from token (simplified)
        return f"user:{auth_header[7:20]}"  # Use part of token as identifier

    # Fall back to IP address
    return get_remote_address(request)


# Initialize rate limiter
limiter = Limiter(
    key_func=get_identifier,
    default_limits=["100/minute", "1000/hour"],
    storage_uri=settings.REDIS_URL,
    strategy="fixed-window",
    headers_enabled=True,
)


async def rate_limit_middleware(request: Request, call_next: Callable):
    """
    Rate limiting middleware.
    Adds rate limit headers to responses.
    """
    try:
        response = await call_next(request)

        # Add custom rate limit headers
        identifier = get_identifier(request)
        logger.debug(f"Request from identifier: {identifier}")

        return response

    except RateLimitExceeded as exc:
        logger.warning(
            f"Rate limit exceeded for {get_identifier(request)} on {request.url.path}"
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": "Rate limit exceeded",
                "message": "Too many requests. Please try again later.",
                "retry_after": exc.detail,
            },
        )


class CustomRateLimiter:
    """Custom rate limiter for specific endpoints."""

    def __init__(self, redis_client):
        self.redis_client = redis_client

    async def check_rate_limit(
        self,
        identifier: str,
        limit: int,
        window: int,
    ) -> bool:
        """
        Check if rate limit is exceeded.

        Args:
            identifier: Unique identifier for rate limiting
            limit: Maximum requests allowed
            window: Time window in seconds

        Returns:
            True if within limit, False if exceeded
        """
        if not self.redis_client:
            return True  # Allow if Redis is not available

        try:
            key = f"ratelimit:{identifier}"
            current = await self.redis_client.incr(key)

            if current == 1:
                await self.redis_client.expire(key, window)

            if current > limit:
                return False

            return True

        except Exception as e:
            logger.error(f"Rate limit check error: {e}")
            return True  # Allow on error
