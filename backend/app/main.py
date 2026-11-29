from fastapi import FastAPI

from app.api.router import API_V1_PREFIX, api_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(
        header.strip() for header in settings.secret_headers.split(",") if header.strip()
    )
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        openapi_url=f"{API_V1_PREFIX}/openapi.json",
        docs_url=f"{API_V1_PREFIX}/docs",
        redoc_url=None,
    )
    register_exception_handlers(app)
    app.include_router(api_router)
    return app


app = create_app()
