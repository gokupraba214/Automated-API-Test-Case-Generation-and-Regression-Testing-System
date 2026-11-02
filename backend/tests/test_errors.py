from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

from app.core.errors import register_exception_handlers


def _app_with_test_routes() -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/items")
    def list_items(limit: int = Query(ge=1)) -> dict[str, int]:
        return {"limit": limit}

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("secret internal detail")

    return app


def test_unknown_route_uses_standard_error_shape(client: TestClient) -> None:
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    assert response.json() == {"error": {"code": "not_found", "message": "Not Found"}}


def test_validation_error_uses_standard_error_shape() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/items", params={"limit": 0})

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["details"][0]["path"] == "query.limit"


def test_unhandled_error_hides_internal_details() -> None:
    client = TestClient(_app_with_test_routes(), raise_server_exceptions=False)

    response = client.get("/boom")

    assert response.status_code == 500
    assert response.json() == {
        "error": {"code": "internal_error", "message": "An unexpected error occurred."}
    }
    assert "secret" not in response.text
