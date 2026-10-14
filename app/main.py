from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import settings
from app.db.session import engine,Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan"""
    # Startup
    print(f"Starting up {settings.PROJECT_NAME}")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    print(f"Shutting down {settings.PROJECT_NAME}")
    await engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    debug=settings.DEBUG,
    description="API Documentation",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def read_root():
    return {
        "status": "ok",
        "project": settings.PROJECT_NAME,
        "debug": settings.DEBUG
    }