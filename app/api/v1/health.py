from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.core.database import check_db_connection
from app.core.redis import check_redis_connection

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/ready")
async def health_ready():
    services: dict[str, dict[str, str]] = {}

    try:
        await check_db_connection()
        services["database"] = {"status": "ok"}
    except Exception as exc:
        services["database"] = {
            "status": "error",
            "detail": f"{type(exc).__name__}: {exc}",
        }

    try:
        redis_ok = await check_redis_connection()
        if redis_ok:
            services["redis"] = {"status": "ok"}
        else:
            services["redis"] = {
                "status": "error",
                "detail": "Redis PING failed or client unavailable",
            }
    except Exception as exc:
        services["redis"] = {
            "status": "error",
            "detail": f"{type(exc).__name__}: {exc}",
        }

    all_ready = all(svc["status"] == "ok" for svc in services.values())
    http_status = status.HTTP_200_OK if all_ready else status.HTTP_503_SERVICE_UNAVAILABLE

    return JSONResponse(
        status_code=http_status,
        content={
            "status": "ready" if all_ready else "degraded",
            "services": services,
        },
    )
