import json
import logging
import re
import sys
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime

REDACTED = "[REDACTED]"

_SECRET_NAMES = frozenset(
    {
        "authorization",
        "proxy-authorization",
        "x-api-key",
        "api-key",
        "api_key",
        "password",
        "passwd",
        "passphrase",
        "secret",
        "client-secret",
        "client_secret",
        "cookie",
        "set-cookie",
        "session",
        "sessionid",
        "session-id",
        "session_id",
        "session-token",
        "session_token",
        "token",
        "access-token",
        "access_token",
        "refresh-token",
        "refresh_token",
        "id-token",
        "id_token",
    }
)
_BEARER_PATTERN = re.compile(r"(?i)\bBearer\s+[^\s,;}'\"]+")
_URL_PASSWORD_PATTERN = re.compile(r"(?i)([a-z][a-z0-9+.-]*://[^/\s:@]+:)[^@\s/]+(@)")


def _normalize_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _secret_names(configured_secret_headers: Iterable[str]) -> set[str]:
    return {
        _normalize_name(name.strip())
        for name in (*_SECRET_NAMES, *configured_secret_headers)
        if name.strip()
    }


def _secret_value_pattern(names: set[str], *, cookie_values: bool = False) -> re.Pattern[str]:
    alternatives = "|".join(
        "[-_\\s]*".join(re.escape(character) for character in name)
        for name in sorted(names, key=len, reverse=True)
    )
    value_pattern = (
        r"\"[^\"]*\"|'[^']*'|[^\r\n]*" if cookie_values else (r"\"[^\"]*\"|'[^']*'|[^\r\n,}\]]+")
    )
    return re.compile(
        rf"(?i)(?P<prefix>(?<![A-Za-z0-9])[\"']?(?:{alternatives})"
        rf"[\"']?\s*[:=]\s*)(?P<value>{value_pattern})"
    )


def redact_sensitive_data(text: str, configured_secret_headers: Iterable[str] = ()) -> str:
    """Redact labeled secrets and common credential formats from text."""
    names = _secret_names(configured_secret_headers)
    cookie_names = names & {"cookie", "setcookie"}
    other_names = names - cookie_names
    redacted = text
    if cookie_names:
        redacted = _secret_value_pattern(cookie_names, cookie_values=True).sub(
            lambda match: f"{match.group('prefix')}{REDACTED}", redacted
        )
    if other_names:
        redacted = _secret_value_pattern(other_names).sub(
            lambda match: f"{match.group('prefix')}{REDACTED}", redacted
        )
    redacted = _BEARER_PATTERN.sub(f"Bearer {REDACTED}", redacted)
    return _URL_PASSWORD_PATTERN.sub(rf"\1{REDACTED}\2", redacted)


def redact_headers(
    headers: Mapping[str, str], configured_secret_headers: Iterable[str] = ()
) -> dict[str, str]:
    """Return a copy of headers with credential-bearing values redacted."""
    configured_headers = tuple(configured_secret_headers)
    sensitive_names = _secret_names(configured_headers)
    return {
        name: (
            REDACTED
            if _normalize_name(name) in sensitive_names
            else redact_sensitive_data(value, configured_headers)
        )
        for name, value in headers.items()
    }


class JsonLogFormatter(logging.Formatter):
    """Format log records as JSON while redacting sensitive text and exceptions."""

    def __init__(self, configured_secret_headers: Iterable[str] = ()) -> None:
        super().__init__()
        self._configured_secret_headers = tuple(configured_secret_headers)

    def format(self, record: logging.LogRecord) -> str:
        message = redact_sensitive_data(record.getMessage(), self._configured_secret_headers)
        log_entry: dict[str, str] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": message,
        }
        if record.exc_info:
            exception = self.formatException(record.exc_info)
            log_entry["exception"] = redact_sensitive_data(
                exception, self._configured_secret_headers
            )
        return json.dumps(log_entry, ensure_ascii=True)


def configure_logging(configured_secret_headers: Iterable[str] = ()) -> None:
    """Configure application and Uvicorn loggers to emit redacted JSON."""
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(JsonLogFormatter(configured_secret_headers))

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.INFO)
        logger.handlers.clear()
        logger.addHandler(handler)
        logger.propagate = False
