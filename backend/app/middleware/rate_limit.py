"""
Rate Limiting Middleware
Simple in-memory rate limiting for API protection

Features:
- Per-IP rate limiting
- Configurable limits for different endpoints
- Returns 429 Too Many Requests when exceeded
- Automatic cleanup of old entries

Note: For production with multiple instances, use Redis-based rate limiting
"""

import time
import logging
from collections import defaultdict
from typing import Dict, Tuple, Optional
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse

from .request_id import get_request_id

logger = logging.getLogger(__name__)


class RateLimitExceeded(Exception):
    """Exception raised when rate limit is exceeded"""
    pass


class InMemoryRateLimiter:
    """
    Simple in-memory rate limiter using sliding window.
    
    Note: This is suitable for single-instance deployments.
    For multi-instance, use Redis-based rate limiting.
    """
    
    def __init__(self):
        # Structure: {key: [(timestamp, count), ...]}
        self._requests: Dict[str, list] = defaultdict(list)
        self._last_cleanup = time.time()
        self._cleanup_interval = 60  # Cleanup every 60 seconds
    
    def is_allowed(
        self, 
        key: str, 
        max_requests: int, 
        window_seconds: int
    ) -> Tuple[bool, int, int]:
        """
        Check if request is allowed under rate limit.
        
        Args:
            key: Unique identifier (e.g., IP address or user ID)
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds
            
        Returns:
            Tuple of (is_allowed, remaining_requests, reset_time)
        """
        now = time.time()
        window_start = now - window_seconds
        
        # Cleanup old entries periodically
        if now - self._last_cleanup > self._cleanup_interval:
            self._cleanup(window_start)
        
        # Filter out old requests
        self._requests[key] = [
            ts for ts in self._requests[key] 
            if ts > window_start
        ]
        
        current_count = len(self._requests[key])
        
        if current_count >= max_requests:
            # Calculate reset time (when oldest request expires)
            if self._requests[key]:
                reset_time = int(self._requests[key][0] + window_seconds - now)
            else:
                reset_time = window_seconds
            return False, 0, reset_time
        
        # Record this request
        self._requests[key].append(now)
        
        remaining = max_requests - current_count - 1
        reset_time = window_seconds
        
        return True, remaining, reset_time
    
    def _cleanup(self, cutoff: float):
        """Remove expired entries to prevent memory leak"""
        keys_to_delete = []
        for key, timestamps in self._requests.items():
            self._requests[key] = [ts for ts in timestamps if ts > cutoff]
            if not self._requests[key]:
                keys_to_delete.append(key)
        
        for key in keys_to_delete:
            del self._requests[key]
        
        self._last_cleanup = time.time()


# Global rate limiter instance
_rate_limiter = InMemoryRateLimiter()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware for FastAPI.
    
    Configurable limits:
    - Default: 100 requests per minute
    - Bulk endpoints: 10 requests per minute
    - Auth endpoints: 20 requests per minute
    """
    
    def __init__(
        self, 
        app,
        default_limit: int = 100,
        default_window: int = 60,
        bulk_limit: int = 10,
        auth_limit: int = 20,
        enabled: bool = True
    ):
        super().__init__(app)
        self.default_limit = default_limit
        self.default_window = default_window
        self.bulk_limit = bulk_limit
        self.auth_limit = auth_limit
        self.enabled = enabled
        
        # Paths to exclude from rate limiting
        self.excluded_paths = {"/health", "/docs", "/redoc", "/openapi.json"}
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP address from request"""
        # Check for forwarded header (behind proxy/load balancer)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        # Check for real IP header
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fall back to direct client
        if request.client:
            return request.client.host
        
        return "unknown"
    
    def _get_rate_limit(self, path: str) -> Tuple[int, int]:
        """Get rate limit based on endpoint path"""
        if "/bulk" in path or "/upload" in path:
            return self.bulk_limit, self.default_window
        elif "/auth" in path or "/login" in path or "/signup" in path:
            return self.auth_limit, self.default_window
        return self.default_limit, self.default_window
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Skip if disabled
        if not self.enabled:
            return await call_next(request)
        
        # Skip excluded paths
        if request.url.path in self.excluded_paths:
            return await call_next(request)
        
        # Get client identifier
        client_ip = self._get_client_ip(request)
        
        # Get rate limit for this endpoint
        max_requests, window_seconds = self._get_rate_limit(request.url.path)
        
        # Create rate limit key
        rate_key = f"{client_ip}:{request.url.path}"
        
        # Check rate limit
        is_allowed, remaining, reset_time = _rate_limiter.is_allowed(
            rate_key, max_requests, window_seconds
        )
        
        if not is_allowed:
            request_id = get_request_id()
            logger.warning(
                f"Rate limit exceeded | "
                f"request_id={request_id} | "
                f"ip={client_ip} | "
                f"path={request.url.path}"
            )
            
            return JSONResponse(
                status_code=429,
                content={
                    "success": False,
                    "error": "Too many requests",
                    "message": f"Rate limit exceeded. Try again in {reset_time} seconds.",
                    "retry_after": reset_time
                },
                headers={
                    "Retry-After": str(reset_time),
                    "X-RateLimit-Limit": str(max_requests),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(reset_time)
                }
            )
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(reset_time)
        
        return response
