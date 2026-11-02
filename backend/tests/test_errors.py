from fastapi import FastAPI, HTTPException, Query
from fastapi.testclient import TestClient

from app.core.errors import register_exception_handlers


def _app_with_test_routes() -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/items")
    def list_items(limit: int = Query(ge=1)) -> dict[str, int]:
        return {"limit": limit}

    @app.get("/protected")
    def protected() -> None:
        raise HTTPException(
            status_code=401, detail="Sign in required.", headers={"WWW-Authenticate": "Bearer"}
        )

    @app.get("/non-standard")
    def non_standard() -> None:
        raise HTTPException(status_code=599)

    @app.get("/non-standard-detail")
    def non_standard_detail() -> None:
        raise HTTPException(status_code=599, detail={"unexpected": "shape"})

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


def test_method_not_allowed_keeps_allow_header(client: TestClient) -> None:
    response = client.post("/api/v1/health")

    assert response.status_code == 405
    assert response.headers["allow"] == "GET"
    assert response.json() == {
        "error": {"code": "method_not_allowed", "message": "Method Not Allowed"}
    }


def test_http_exception_headers_are_preserved() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/protected")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json() == {"error": {"code": "unauthorized", "message": "Sign in required."}}


def test_non_standard_status_code_is_handled() -> None:
    client = TestClient(_app_with_test_routes(), raise_server_exceptions=True)

    for path in ("/non-standard", "/non-standard-detail"):
        response = client.get(path)

        assert response.status_code == 599
        assert response.json() == {"error": {"code": "http_error", "message": "HTTP error"}}
