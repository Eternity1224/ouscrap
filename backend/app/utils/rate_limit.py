import time
import uuid
from collections import defaultdict
from threading import Lock

from app.config import settings

try:
    import redis
except Exception:  # pragma: no cover
    redis = None

_LUA_SCRIPT = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local max_requests = tonumber(ARGV[3])
local member = ARGV[4]
redis.call('ZREMRANGEBYSCORE', key, 0, now - window)
local count = redis.call('ZCARD', key)
if count >= max_requests then
  return 0
end
redis.call('ZADD', key, now, member)
redis.call('EXPIRE', key, math.ceil(window))
return 1
"""


class RateLimiter:
    """Rate limiter par cle (ex. IP). Redis si disponible, sinon repli memoire local."""

    def __init__(self, max_requests: int, window_seconds: int, max_keys: int = 10_000, key_prefix: str = "rl"):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_keys = max_keys
        self.key_prefix = key_prefix
        self._hits: dict[str, list[float]] = defaultdict(list)
        self._lock = Lock()
        self._redis = None
        self._redis_failed_at = 0.0

    def _get_redis(self):
        if redis is None:
            return None
        now = time.time()
        if self._redis is not None:
            return self._redis
        # Apres un echec, on retente Redis au plus une fois par minute.
        if self._redis_failed_at and now - self._redis_failed_at < 60:
            return None
        try:
            client = redis.Redis.from_url(
                settings.REDIS_URL,
                socket_connect_timeout=0.15,
                socket_timeout=0.15,
                decode_responses=True,
            )
            client.ping()
            self._redis = client
            return client
        except Exception:
            self._redis_failed_at = now
            return None

    def _allow_redis(self, key: str) -> bool | None:
        client = self._get_redis()
        if client is None:
            return None
        try:
            now = time.time()
            member = f"{now}:{uuid.uuid4().hex}"
            redis_key = f"ouscrap:{self.key_prefix}:{key}"
            result = client.eval(
                _LUA_SCRIPT, 1, redis_key, now, self.window_seconds, self.max_requests, member
            )
            return bool(result)
        except Exception:
            self._redis = None
            self._redis_failed_at = time.time()
            return None

    def _purge(self, now: float) -> None:
        stale = [key for key, hits in self._hits.items() if not hits or now - hits[-1] >= self.window_seconds]
        for key in stale:
            del self._hits[key]

    def _allow_memory(self, key: str) -> bool:
        now = time.time()
        with self._lock:
            if len(self._hits) > self.max_keys:
                self._purge(now)
            hits = [t for t in self._hits[key] if now - t < self.window_seconds]
            self._hits[key] = hits
            if len(hits) >= self.max_requests:
                return False
            hits.append(now)
            return True

    def allow(self, key: str) -> bool:
        redis_decision = self._allow_redis(key)
        if redis_decision is not None:
            return redis_decision
        return self._allow_memory(key)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()
        client = self._get_redis()
        if client is not None:
            try:
                keys = list(client.scan_iter(f"ouscrap:{self.key_prefix}:*"))
                if keys:
                    client.delete(*keys)
            except Exception:
                self._redis = None
                self._redis_failed_at = time.time()


# Limite : 5 requetes par minute par IP sur les endpoints d'authentification sensibles
auth_limiter = RateLimiter(max_requests=5, window_seconds=60, key_prefix="auth")
# Limite : 20 inscriptions par minute par IP
register_limiter = RateLimiter(max_requests=20, window_seconds=60, key_prefix="register")
