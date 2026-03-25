"""
Middleware components for KnowledgeHub AI.
"""

import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from config.logging import get_logger

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging HTTP requests and responses.
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and log details."""
        # Skip logging for health checks
        if request.url.path == "/health":
            return await call_next(request)

        # Record start time
        start_time = time.time()

        # Log request
        logger.info(
            "Request started",
            extra={
                "method": request.method,
                "path": request.url.path,
                "query_params": dict(request.query_params),
                "client_ip": request.client.host if request.client else None,
            },
        )

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000

        # Log response
        logger.info(
            "Request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration_ms, 2),
            },
        )

        # Add timing header
        response.headers["X-Process-Time"] = str(round(duration_ms, 2))

        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Simple rate limiting middleware using in-memory storage.
    For production, use Redis-based rate limiting.
    """

    def __init__(self, app, requests_per_minute: int = 100):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self._requests: dict = {}  # In-memory store (not suitable for multi-worker)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Apply rate limiting."""
        # Skip rate limiting for health checks
        if request.url.path == "/health":
            return await call_next(request)

        # Get client identifier (IP or user ID if authenticated)
        client_id = request.client.host if request.client else "unknown"

        # Check rate limit
        current_time = time.time()
        minute_ago = current_time - 60

        # Clean old requests
        if client_id in self._requests:
            self._requests[client_id] = [
                t for t in self._requests[client_id] if t > minute_ago
            ]
        else:
            self._requests[client_id] = []

        # Check if rate limit exceeded
        if len(self._requests[client_id]) >= self.requests_per_minute:
            from fastapi.responses import JSONResponse

            return JSONResponse(
                status_code=429,
                content={
                    "error": "RATE_LIMIT_EXCEEDED",
                    "message": "Rate limit exceeded. Please try again later.",
                },
                headers={"Retry-After": "60"},
            )

        # Record request
        self._requests[client_id].append(current_time)

        # Process request
        return await call_next(request)
