import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("netramark")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        t0 = time.perf_counter()
        response = await call_next(request)
        dt = time.perf_counter() - t0
        logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({dt:.3f}s)")
        return response
