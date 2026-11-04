from collections.abc import Iterator
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from pydantic import SecretStr
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

import app.db.session as database
from app.core.config import Settings


def test_engine_uses_database_url_from_settings() -> None:
    settings = Settings(database_url=SecretStr("postgresql://user:secret@localhost/platform"))
    database._create_engine.cache_clear()

    try:
        engine = database.get_engine(settings)

        assert engine.url.drivername == "postgresql+psycopg"
        assert engine.url.database == "platform"
        assert str(settings.database_url) == "**********"
    finally:
        database._create_engine.cache_clear()


def test_missing_database_url_is_rejected_safely() -> None:
    with pytest.raises(database.DatabaseConfigurationError, match="DATABASE_URL is not configured"):
        database.get_engine(Settings(_env_file=None, database_url=None))


def test_database_session_executes_queries_and_closes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine: Engine = create_engine("sqlite+pysqlite://")
    monkeypatch.setattr(database, "get_engine", lambda settings=None: engine)
    session_generator: Iterator[Session] = database.get_db_session()
    session = next(session_generator)
    close = Mock(wraps=session.close)
    monkeypatch.setattr(session, "close", close)

    assert session.execute(text("SELECT 1")).scalar_one() == 1

    with pytest.raises(StopIteration):
        next(session_generator)
    close.assert_called_once()
    engine.dispose()


def test_session_dependency_returns_service_unavailable_without_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        database,
        "get_settings",
        lambda: Settings(_env_file=None, database_url=None),
    )
    session_generator = database.get_db_session()

    with pytest.raises(HTTPException) as error:
        next(session_generator)

    assert error.value.status_code == 503
    assert error.value.detail == "Database is unavailable."
