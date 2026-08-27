import json
from redis import Redis
from app.core.config import settings

redis_client = Redis.from_url(settings.redis_url, decode_responses=True)


def get_json(key: str):
    value = redis_client.get(key)
    return json.loads(value) if value else None


def set_json(key: str, value, ttl: int | None = None) -> None:
    redis_client.setex(key, ttl or settings.cache_ttl_seconds, json.dumps(value, default=str))


def invalidate_job_lists() -> None:
    for key in redis_client.scan_iter("jobpulse:jobs:*"):
        redis_client.delete(key)
