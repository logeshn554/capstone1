import json
import os
from datetime import datetime

try:
    import redis
except ImportError:  # pragma: no cover
    redis = None


class RedisService:
    def __init__(self) -> None:
        self.ttl_seconds = int(os.getenv("PRIVATE_CHAT_TTL_SECONDS", "3600"))
        self._memory_store: dict[str, list[str]] = {}
        self._client = None

        if redis is not None:
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
            try:
                self._client = redis.Redis.from_url(redis_url, decode_responses=True)
                self._client.ping()
            except Exception:
                self._client = None

    def _key(self, user_id: str) -> str:
        return f"private_chat:{user_id}"

    def push_private_message(self, user_id: str, role: str, content: str) -> None:
        item = json.dumps(
            {
                "id": f"{datetime.utcnow().timestamp()}-{role}",
                "role": role,
                "content": content,
                "timestamp": datetime.utcnow().isoformat(),
            }
        )
        key = self._key(user_id)

        if self._client is not None:
            self._client.lpush(key, item)
            self._client.expire(key, self.ttl_seconds)
            return

        self._memory_store.setdefault(key, []).insert(0, item)

    def get_private_messages(self, user_id: str) -> list[dict]:
        key = self._key(user_id)
        if self._client is not None:
            rows = self._client.lrange(key, 0, 99)
        else:
            rows = self._memory_store.get(key, [])

        rows = list(reversed(rows))
        return [json.loads(row) for row in rows]


redis_service = RedisService()
