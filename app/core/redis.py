from typing import Optional
import redis.asyncio as aioredis

from app.core.config import settings

redis_client: Optional[aioredis.Redis] = None

async def init_redis() -> aioredis.Redis:
    global redis_client
    redis_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    
    return redis_client

async def close_redis() -> None:
    global redis_client
    if redis_client is not None:
        await redis_client.aclose()
        redis_client = None

def get_redis() -> aioredis.Redis:
    if redis_client is None:
        raise RuntimeError("Redis client isn't initialized")

    return redis_client
    