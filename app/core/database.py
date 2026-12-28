import logging
import ssl
from collections.abc import AsyncGenerator
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlsplit, urlunsplit

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    pass

def _resolve_ssl_options() -> tuple[Path | None, bool, str]:
    ca_file = getattr(settings, "DB_SSL_CA_FILE", None) or getattr(
        settings, "db_ssl_ca_file", None
    )
    ca_path: Path | None = None
    if ca_file:
        ca_path = Path(ca_file)
        if not ca_path.is_file():
            raise FileNotFoundError(f"DB_SSL_CA_FILE not found: {ca_path}")

    skip_verify = bool(
        getattr(settings, "DB_SSL_INSECURE_SKIP_VERIFY", False)
        or getattr(settings, "db_ssl_insecure_skip_verify", False)
    )
    app_env = str(
        getattr(settings, "APP_ENV", None)
        or getattr(settings, "app_env", "dev")
    ).lower()

    if skip_verify and app_env in {"prod", "production"}:
        raise RuntimeError(
            "DB_SSL_INSECURE_SKIP_VERIFY is forbidden when APP_ENV is prod/production"
        )
    return ca_path, skip_verify, app_env


def get_db_connect_args(database_url: str) -> dict:
    """Build driver-specific connect_args compatible with Supabase Transaction Pooler."""
    parsed = urlparse(database_url)
    hostname = parsed.hostname or ""
    is_local = hostname in {"localhost", "127.0.0.1", "::1"}

    if "psycopg" in parsed.scheme:
        connect_args: dict = {"prepare_threshold": None}
        if is_local:
            return connect_args

        ca_path, skip_verify, _ = _resolve_ssl_options()
        if ca_path:
            connect_args["sslmode"] = "verify-full"
            connect_args["sslrootcert"] = str(ca_path)
            return connect_args

        connect_args["sslmode"] = "require" if skip_verify else "verify-full"
        return connect_args

    connect_args = {"statement_cache_size": 0}
    if is_local:
        return connect_args

    ca_path, skip_verify, app_env = _resolve_ssl_options()
    ssl_ctx = ssl.create_default_context()

    if ca_path:
        ssl_ctx.load_verify_locations(cafile=str(ca_path))
        logger.info("Loaded custom DB CA certificate from %s", ca_path)

    if skip_verify:
        ssl_ctx.check_hostname = False
        ssl_ctx.verify_mode = ssl.CERT_NONE
        logger.warning(
            "TLS certificate verification is DISABLED for DB (app_env=%s). Local debug only!",
            app_env,
        )

    connect_args["ssl"] = ssl_ctx
    return connect_args


def normalize_async_database_url(database_url: str) -> str:
    """Strip libpq-only query params (e.g. sslmode) for asyncpg URLs."""
    parts = urlsplit(database_url)
    if "psycopg" in parts.scheme:
        return database_url
    filtered_query = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if k.lower() not in {"sslmode", "sslrootcert"}
    ]
    return urlunsplit(parts._replace(query=urlencode(filtered_query)))


engine = create_async_engine(
    normalize_async_database_url(settings.DATABASE_URL),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
    pool_recycle=1800,
    connect_args=get_db_connect_args(settings.DATABASE_URL),
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def check_db_connection() -> None:
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))


async def close_db() -> None:
    await engine.dispose()
