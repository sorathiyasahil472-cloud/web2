from collections import defaultdict, deque
import time
from typing import Deque, Dict, Tuple

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory sliding-window rate limiter with stricter limits on auth routes."""

    def __init__(self, app):
        super().__init__(app)
        self._hits: Dict[Tuple[str, str], Deque[float]] = defaultdict(deque)
        self._settings = get_settings()

    async def dispatch(self, request: Request, call_next) -> Response:
        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path
        is_auth = "/auth/" in path or "/payments/webhook" in path
        bucket = "auth" if is_auth else "default"
        limit = (
            self._settings.RATE_LIMIT_AUTH_PER_MINUTE
            if is_auth
            else self._settings.RATE_LIMIT_DEFAULT_PER_MINUTE
        )
        now = time.monotonic()
        window_start = now - 60.0
        queue = self._hits[(client_ip, bucket)]
        while queue and queue[0] < window_start:
            queue.popleft()

        if len(queue) >= limit:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded. Please wait before retrying.",
                },
            )
        queue.append(now)
        return await call_next(request)
