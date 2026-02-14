"""
Request ID Middleware
Adds unique request IDs for distributed tracing and debugging

Features:
- Generates UUID for each request
- Accepts existing X-Request-ID header for upstream tracing
- Adds request ID to response headers
- Makes request ID available throughout request lifecycle
"""

import uuid
from contextvars import ContextVar
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


# Context variable to store request ID (thread-safe)
request_id_var: ContextVar[str] = ContextVar("request_id", default="")


def get_request_id() -> str:
    """Get the current request ID from context"""
    return request_id_var.get()


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware that adds a unique request ID to each request.
    
    - If X-Request-ID header exists, uses that (for upstream tracing)
    - Otherwise generates a new UUID
    - Adds X-Request-ID to response headers
    - Stores in context variable for logging access
    """
    
    HEADER_NAME = "X-Request-ID"
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Get existing request ID or generate new one
        request_id = request.headers.get(self.HEADER_NAME)
        if not request_id:
            request_id = str(uuid.uuid4())
        
        # Store in context variable for access in other parts of the app
        token = request_id_var.set(request_id)
        
        try:
            # Add to request state for easy access
            request.state.request_id = request_id
            
            # Process the request
            response = await call_next(request)
            
            # Add request ID to response headers
            response.headers[self.HEADER_NAME] = request_id
            
            return response
        finally:
            # Reset context variable
            request_id_var.reset(token)
