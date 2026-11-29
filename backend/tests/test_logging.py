import json
import logging
from io import StringIO

from app.core.logging import (
    REDACTED,
    JsonLogFormatter,
    redact_headers,
    redact_sensitive_data,
)


def test_json_formatter_emits_structured_fields() -> None:
    formatter = JsonLogFormatter()
    record = logging.LogRecord(
        "app.test", logging.INFO, __file__, 1, "Request completed: %s", ("/health",), None
    )

    output = json.loads(formatter.format(record))

    assert output["level"] == "INFO"
    assert output["logger"] == "app.test"
    assert output["message"] == "Request completed: /health"
    assert output["timestamp"].endswith("Z")


def test_json_formatter_redacts_configured_secret_header_values() -> None:
    formatter = JsonLogFormatter(("X-Internal-Credential",))
    record = logging.LogRecord(
        "app.test",
        logging.INFO,
        __file__,
        1,
        "X-Internal-Credential: custom-secret",
        (),
        None,
    )

    output = json.loads(formatter.format(record))

    assert "custom-secret" not in output["message"]
    assert REDACTED in output["message"]


def test_redacts_sensitive_and_configured_headers() -> None:
    headers = {
        "Authorization": "Bearer authorization-secret",
        "X-API-Key": "api-secret",
        "Cookie": "session=session-secret; preference=dark",
        "X-Internal-Credential": "custom-secret",
        "X-Trace-ID": "trace-123",
    }

    redacted = redact_headers(headers, ("X-Internal-Credential",))

    assert redacted == {
        "Authorization": REDACTED,
        "X-API-Key": REDACTED,
        "Cookie": REDACTED,
        "X-Internal-Credential": REDACTED,
        "X-Trace-ID": "trace-123",
    }
    assert all(
        secret not in json.dumps(redacted)
        for secret in ("authorization-secret", "api-secret", "session-secret", "custom-secret")
    )


def test_redacts_passwords_bearer_tokens_and_session_tokens() -> None:
    output = redact_sensitive_data(
        "password=hunter2 token=token-value session_token=session-value "
        "Authorization: Bearer bearer-value"
    )

    for secret in ("hunter2", "token-value", "session-value", "bearer-value"):
        assert secret not in output
    assert REDACTED in output


def test_exception_text_is_redacted_in_json_output() -> None:
    formatter = JsonLogFormatter()
    stream = StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(formatter)
    logger = logging.getLogger("app.logging-test")
    logger.addHandler(handler)
    logger.propagate = False
    logger.setLevel(logging.ERROR)

    try:
        try:
            raise RuntimeError(
                "Authorization: Bearer exception-secret password=hidden-secret "
                "database=postgresql://user:url-secret@database/private"
            )
        except RuntimeError:
            logger.exception("Operation failed")
    finally:
        logger.removeHandler(handler)

    output = json.loads(stream.getvalue())

    assert output["message"] == "Operation failed"
    assert "RuntimeError" in output["exception"]
    assert "exception-secret" not in output["exception"]
    assert "hidden-secret" not in output["exception"]
    assert "url-secret" not in output["exception"]
    assert REDACTED in output["exception"]


def test_normal_log_messages_remain_readable() -> None:
    formatter = JsonLogFormatter()
    record = logging.LogRecord(
        "app.test", logging.INFO, __file__, 1, "Database health check succeeded", (), None
    )

    output = json.loads(formatter.format(record))

    assert output["message"] == "Database health check succeeded"
