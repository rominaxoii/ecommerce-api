import json
import logging

from redis.exceptions import RedisError

from src.connections.redis import redis_client

logger = logging.getLogger(__name__)

def get_json(key: str):
    try:
        cached = redis_client.get(key)
    except RedisError as error:
        logger.warning("cache get failed: %s", error)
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
        logger.warning("cache set failed: %s", error)


def delete(*keys: str) -> None:
    try:
        redis_client.delete(*keys)
    except RedisError as error:
        logger.warning("cache delete failed: %s", error)