"""
Timing Middleware
Tracks request processing time for performance monitoring

Features:
- Measures total request processing time
- Adds X-Process-Time header to responses
- Logs slow requests for debugging
- Integrates with request ID for tracing
"""

import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from .request_id import get_request_id

logger = logging.getLogger(__name__)


class TimingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that tracks request processing time.
    
    - Adds X-Process-Time header (in milliseconds)
    - Logs slow requests (configurable threshold)
    """
    
    def __init__(self, app, slow_request_threshold_ms: float = 1000.0):
        """
        Initialize timing middleware.
        
        Args:
            app: The ASGI application
            slow_request_threshold_ms: Threshold in ms above which to log warning
        """
        super().__init__(app)
        self.slow_request_threshold_ms = slow_request_threshold_ms
    
    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.perf_counter()
        
        response = await call_next(request)
        
        # Calculate processing time
        process_time_ms = (time.perf_counter() - start_time) * 1000
        
        # Add to response headers
        response.headers["X-Process-Time"] = f"{process_time_ms:.2f}ms"
        
        # Log slow requests
        if process_time_ms > self.slow_request_threshold_ms:
            request_id = get_request_id()
            logger.warning(
                f"Slow request detected | "
                f"request_id={request_id} | "
                f"method={request.method} | "
                f"path={request.url.path} | "
                f"duration_ms={process_time_ms:.2f}"
            )
        
        return response
