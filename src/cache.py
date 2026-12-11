import json

from redis.exceptions import RedisError

from src.connections.redis import redis_client


def get_json(key: str):
    try:
        cached = redis_client.get(key)
    except RedisError:
        return None
    return json.loads(cached) if cached is not None else None


def set_json(key: str, value, ttl: int) -> None:
    try:
        redis_client.setex(key, ttl, json.dumps(value, default=str))
    except RedisError:
        pass