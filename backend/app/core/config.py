from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings loaded from environment variables (ARCHITECTURE §11)."""

    model_config = SettingsConfigDict(
        env_file=(REPOSITORY_ROOT / ".env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "API Testing & Regression Platform"
    app_version: str = "0.1.0"
    secret_headers: str = ""

    # Required once the database (Phase 1) and secret store (Phase 3) are implemented.
    database_url: SecretStr | None = None
    secret_encryption_key: SecretStr | None = None

    session_ttl_hours: int = 168
    registration_enabled: bool = True

    allow_localhost_targets: bool = False
    allow_private_network_targets: bool = False
    target_host_allowlist: str = ""

    max_concurrent_runs: int = 1
    max_tests_per_run: int = 500
    request_timeout_seconds: int = 10
    connect_timeout_seconds: int = 5
    max_response_bytes: int = 1_048_576
    max_stored_response_bytes: int = 65_536
    max_spec_bytes: int = 5_242_880


@lru_cache
def get_settings() -> Settings:
    return Settings()
