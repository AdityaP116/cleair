from collections import defaultdict
import logging
import time
from fastapi import Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.core.redis_client import get_redis_client

_rl_logger = logging.getLogger("cleair.ratelimit")
_rate_limit_store = defaultdict(list)


def extract_client_ip(request: Request) -> str:
    """Resolve client IP, honoring X-Forwarded-For only from trusted proxies."""
    direct_ip = request.client.host if request.client else "unknown"
    if direct_ip in settings.TRUSTED_PROXIES:
        xff = request.headers.get("x-forwarded-for")
        if xff:
            return xff.split(",")[0].strip()
    return direct_ip


async def security_headers_middleware(request: Request, call_next):
    """Attach standard HTTP security headers to every response."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(self), microphone=()"
    if settings.ENV == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


async def rate_limit_middleware(request: Request, call_next):
    """Enforce distributed Redis rate limiting with configurable local/fail-open fallback."""
    client_ip = extract_client_ip(request)
    limit = settings.RATE_LIMIT_MAX_REQUESTS
    window_sec = settings.RATE_LIMIT_WINDOW_SEC
    r = get_redis_client()
    if r is not None:
        try:
            bucket = int(time.time() // window_sec)
            key = f"rl:{client_ip}:{bucket}"
            pipe = r.pipeline()
            pipe.incr(key)
            pipe.expire(key, window_sec + 1)
            count, _ = pipe.execute()
            if count > limit:
                return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Try again later."})
            return await call_next(request)
        except Exception as exc:
            _rl_logger.warning("Redis rate-limit error (%s); fail_open=%s", type(exc).__name__, settings.RATE_LIMIT_FAIL_OPEN)
            if not settings.RATE_LIMIT_FAIL_OPEN:
                return JSONResponse(status_code=503, content={"detail": "Rate limiter unavailable."})
            return await call_next(request)

    now = time.time()
    window = _rate_limit_store[client_ip]
    _rate_limit_store[client_ip] = [t for t in window if now - t < window_sec]
    if len(_rate_limit_store[client_ip]) >= limit:
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Try again later."})
    _rate_limit_store[client_ip].append(now)
    return await call_next(request)
