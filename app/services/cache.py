import json
from typing import Any

from redis import Redis

from app.config import settings


class OutlineCache:
    def __init__(self) -> None:
        self.redis = Redis.from_url(settings.redis_url, decode_responses=True)

    @staticmethod
    def key(outline_id: str) -> str:
        return f"outline:{outline_id}"

    @staticmethod
    def session_key(session_id: str) -> str:
        return f"session:{session_id}:outline_id"

    def get_outline(self, outline_id: str) -> dict[str, Any] | None:
        raw = self.redis.get(self.key(outline_id))
        return json.loads(raw) if raw else None

    def set_outline(self, outline_id: str, payload: dict[str, Any]) -> None:
        self.redis.setex(self.key(outline_id), settings.outline_cache_ttl_seconds, json.dumps(payload))

    def bind_session_outline(self, session_id: str, outline_id: str) -> None:
        self.redis.setex(self.session_key(session_id), settings.outline_cache_ttl_seconds, outline_id)

    def get_session_outline(self, session_id: str) -> str | None:
        return self.redis.get(self.session_key(session_id))
