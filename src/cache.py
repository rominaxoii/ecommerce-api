import json

from redis.exceptions import RedisError

from src.connections.redis import redis_client


def get_json(key: str):
    try:
        cached = redis_client.get(key)
    except RedisError:
        return None
    return json.loads(cached) if cached is not None else None


def set_json(key: str, value, ttl: int | None) -> None:
    data = json.dumps(value, default=str)
    try:
        if ttl is None:
            redis_client.set(key, data)
        else:
            redis_client.setex(key, ttl, data)
    except RedisError as error:
        print("cache set failed:", error)


def delete(*keys: str) -> None:
    try:
        redis_client.delete(*keys)
    except RedisError as error:
        print("cache delete failed:", error)