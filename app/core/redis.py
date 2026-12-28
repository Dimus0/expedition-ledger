from typing import Optional
import redis.asyncio as aioredis
import structlog

from app.core.config import settings

logger = structlog.get_logger(__name__)

redis_client: Optional[aioredis.Redis] = None


async def init_redis() -> Optional[aioredis.Redis]:
    global redis_client
    try:
        client = aioredis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )
        await client.ping()
        redis_client = client
        return redis_client
    except Exception as exc:
        logger.warning(
            "redis_init_failed",
            error_type=type(exc).__name__,
            error=str(exc),
            redis=settings.safe_redis_info(),
        )
        redis_client = None
        return None


async def close_redis() -> None:
    global redis_client
    if redis_client is not None:
        try:
            await redis_client.aclose()
        finally:
            redis_client = None


def get_redis() -> Optional[aioredis.Redis]:
    return redis_client


async def check_redis_connection() -> bool:
    client = redis_client
    if client is None:
        client = await init_redis()
    if client is None:
        return False
    return bool(await client.ping())
