from collections.abc import Iterator
from functools import lru_cache

from fastapi import HTTPException
from sqlalchemy import URL, Engine, create_engine, make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette import status

from app.core.config import Settings, get_settings


class DatabaseConfigurationError(RuntimeError):
    """Raised when the database connection is not configured."""


@lru_cache(maxsize=1)
def _create_engine(database_url: str) -> Engine:
    return create_engine(database_url, pool_pre_ping=True)


def get_database_url(settings: Settings | None = None) -> URL:
    current_settings = settings or get_settings()
    if current_settings.database_url is None:
        raise DatabaseConfigurationError("DATABASE_URL is not configured.")

    url = make_url(current_settings.database_url.get_secret_value())
    if url.drivername == "postgresql":
        url = url.set(drivername="postgresql+psycopg")
    return url


def get_engine(settings: Settings | None = None) -> Engine:
    database_url = get_database_url(settings).render_as_string(hide_password=False)
    return _create_engine(database_url)


def get_db_session() -> Iterator[Session]:
    try:
        session = Session(get_engine())
    except (DatabaseConfigurationError, SQLAlchemyError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        ) from exc

    try:
        yield session
    finally:
        session.close()
