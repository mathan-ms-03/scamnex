import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque, Dict, Tuple

from fastapi import HTTPException, Request, status

from app.core.config import get_settings

settings = get_settings()


class InMemoryRateLimiter:
    """Thread-safe sliding-window rate limiter per client IP / route bucket."""

    def __init__(self, max_requests: int = 90, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, limit_override: int | None = None) -> Tuple[bool, int]:
        limit = limit_override or self.max_requests
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self._lock:
            dq = self._buckets[key]
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= limit:
                return False, 0
            dq.append(now)
            return True, max(0, limit - len(dq))

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()


rate_limiter = InMemoryRateLimiter(max_requests=settings.RATE_LIMIT_REQUESTS_PER_MINUTE, window_seconds=60)


async def enforce_rate_limit(request: Request, bucket: str = "general", limit: int | None = None) -> None:
    client_ip = request.client.host if request.client else "unknown"
    key = f"{bucket}:{client_ip}"
    allowed, _remaining = rate_limiter.check(key, limit_override=limit)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please pause briefly before submitting another request.",
        )
