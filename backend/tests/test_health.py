from collections.abc import Iterator
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import Engine, event
from sqlalchemy.engine import Connection
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.main import create_app


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0"}


def test_health_reports_database_failure_without_exposing_details(
    db_engine: Engine,
) -> None:
    def fail_query(
        _: Connection,
        __: Any,
        statement: str,
        parameters: Any,
        ___: Any,
        ____: bool,
    ) -> None:
        raise OperationalError(
            statement,
            parameters,
            Exception("postgresql://user:secret@database/private"),
        )

    event.listen(db_engine, "before_cursor_execute", fail_query)
    app = create_app()

    def override_db_session() -> Iterator[Session]:
        with Session(db_engine) as session:
            yield session

    app.dependency_overrides[get_db_session] = override_db_session
    try:
        with TestClient(app) as client:
            response = client.get("/api/v1/health")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json() == {
        "error": {"code": "service_unavailable", "message": "Database is unavailable."}
    }
    assert "secret" not in response.text
    assert "private" not in response.text


def test_health_is_only_served_under_api_v1(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 404
