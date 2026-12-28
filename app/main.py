from contextlib import asynccontextmanager

from fastapi import FastAPI
import structlog

from app.api.v1.health import router as health_router
from app.core.config import settings
from app.core.database import Base, check_db_connection, close_db, engine
from app.core.redis import close_redis, init_redis

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan with per-component diagnostics."""
    logger.info(
        "app_startup_begin",
        project=settings.PROJECT_NAME,
        env=settings.app_env,
        database=settings.safe_database_info(),
        redis=settings.safe_redis_info(),
    )

    # 1. Redis check (graceful degradation)
    try:
        client = await init_redis()
        if client is not None:
            logger.info("redis_ready", redis=settings.safe_redis_info())
        else:
            logger.warning("redis_unavailable_degraded", redis=settings.safe_redis_info())
    except Exception as exc:
        logger.error(
            "redis_startup_error",
            error_type=type(exc).__name__,
            error=str(exc),
            redis=settings.safe_redis_info(),
        )

    # 2. Supabase PostgreSQL check (preserve diagnostics on failure)
    try:
        await check_db_connection()
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("database_ready", database=settings.safe_database_info())
    except Exception as exc:
        logger.error(
            "database_startup_error",
            error_type=type(exc).__name__,
            error=str(exc),
            database=settings.safe_database_info(),
        )

    yield

    logger.info("app_shutdown_begin", project=settings.PROJECT_NAME)

    try:
        await close_redis()
        logger.info("redis_closed")
    except Exception as exc:
        logger.error("redis_close_error", error_type=type(exc).__name__, error=str(exc))

    try:
        await close_db()
        logger.info("database_closed")
    except Exception as exc:
        logger.error("database_close_error", error_type=type(exc).__name__, error=str(exc))


app = FastAPI(
    title=settings.PROJECT_NAME,
    debug=settings.DEBUG,
    description="API Documentation",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(health_router)


@app.get("/")
def read_root():
    return {
        "status": "ok",
        "project": settings.PROJECT_NAME,
        "debug": settings.DEBUG,
    }
