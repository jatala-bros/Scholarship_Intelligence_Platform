from collections import defaultdict, deque
from threading import Lock
from time import monotonic
from fastapi import HTTPException, Request
from app.core.config import settings

_events: dict[str, deque[float]] = defaultdict(deque)
_lock = Lock()

def check_rate_limit(request: Request, bucket: str) -> None:
    """Small per-process guard for auth endpoints; use a shared Redis limiter when horizontally scaling."""
    try:
        amount, period = settings.rate_limit.split("/", 1)
        limit = int(amount)
        seconds = 60 if period.lower().startswith("min") else 3600 if period.lower().startswith("hour") else 60
    except (ValueError, AttributeError):
        limit, seconds = 10, 60
    ip = request.client.host if request.client else "unknown"
    key = f"{bucket}:{ip}"
    now = monotonic()
    with _lock:
        events = _events[key]
        while events and events[0] <= now - seconds:
            events.popleft()
        if len(events) >= limit:
            raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")
        events.append(now)