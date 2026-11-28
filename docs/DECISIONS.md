# Architecture Decision Records

This file records significant decisions and why they were made. Each decision
has a stable ID (`ADR-NNN`) so other documents can reference it.

**Status values:** `Accepted` · `Proposed` · `Superseded by ADR-NNN` · `Deprecated`

> [!TIP]
> To change a decision, add a new ADR that supersedes the old one instead of
> rewriting history. Update [MEMORY.md](MEMORY.md) when a decision is added.

## Index

| ID                                                                           | Decision                                                  | Status   |
| ---------------------------------------------------------------------------- | --------------------------------------------------------- | -------- |
| [ADR-001](#adr-001-self-hosted-local-first-deployment)                       | Self-hosted, local-first deployment                       | Accepted |
| [ADR-002](#adr-002-technology-stack-and-versions)                            | Technology stack and versions                             | Accepted |
| [ADR-003](#adr-003-same-origin-cookie-sessions-for-application-auth)         | Same-origin cookie sessions for application auth          | Accepted |
| [ADR-004](#adr-004-database-backed-background-execution-without-celeryredis) | Database-backed background execution without Celery/Redis | Accepted |
| [ADR-005](#adr-005-basic-target-api-authentication)                          | Basic target API authentication                           | Accepted |
| [ADR-006](#adr-006-outbound-network-policy-and-ssrf-protection)              | Outbound network policy and SSRF protection               | Accepted |
| [ADR-007](#adr-007-state-changing-request-safeguards)                        | State-changing request safeguards                         | Accepted |
| [ADR-008](#adr-008-openapi-support-and-parsing-limits)                       | OpenAPI support and parsing limits                        | Accepted |
| [ADR-009](#adr-009-specification-versioning-and-stale-test-handling)         | Specification versioning and stale test handling          | Accepted |
| [ADR-010](#adr-010-stable-test-identity-and-result-snapshots)                | Stable test identity and result snapshots                 | Accepted |
| [ADR-011](#adr-011-assertion-model-and-expected-outcomes)                    | Assertion model and expected outcomes                     | Accepted |
| [ADR-012](#adr-012-run-and-result-status-vocabulary)                         | Run and result status vocabulary                          | Accepted |
| [ADR-013](#adr-013-response-storage-limits-and-retention)                    | Response storage limits and retention                     | Accepted |
| [ADR-014](#adr-014-development-tooling-and-ci)                               | Development tooling and CI                                | Accepted |
| [ADR-015](#adr-015-generated-typed-api-client)                               | Generated typed API client                                | Accepted |
| [ADR-016](#adr-016-pytest-collection-and-test-prefixed-domain-names)         | Pytest collection and `Test`-prefixed domain names        | Accepted |
| [ADR-017](#adr-017-api-versioning-and-error-format)                          | API versioning and error format                           | Accepted |

---

## ADR-001: Self-hosted, local-first deployment

**Status:** Accepted

**Context.** The primary users are developers who mostly test APIs running on
their own machine or on an internal network. A hosted multi-tenant service would
need strict outbound isolation, abuse prevention, and tenancy controls that are
out of proportion for the first release.

**Decision.**

- The initial release is **self-hosted**: a user runs the platform on their own
  machine or server with Docker Compose (PostgreSQL, backend, frontend).
- The instance **operator** controls outbound network policy through environment
  variables (see ADR-006).
- Multiple accounts per instance are allowed, but every project has exactly one
  owner (single-user ownership). Registration can be disabled with
  `REGISTRATION_ENABLED=false`.
- A hosted/SaaS mode is out of scope.

**Consequences.** Simpler infrastructure and a useful default for local APIs.
Security defaults must still be safe because an instance may be reachable by
others on a network.

## ADR-002: Technology stack and versions

**Status:** Accepted (exact patch versions pinned during Phase 1)

| Area               | Choice                                               |
| ------------------ | ---------------------------------------------------- |
| Backend runtime    | Python 3.12                                          |
| Backend framework  | FastAPI, Pydantic v2                                 |
| Database access    | SQLAlchemy 2.x, Alembic                              |
| Database           | PostgreSQL 16                                        |
| Outbound HTTP      | HTTPX                                                |
| Python packaging   | `uv` with `pyproject.toml` and a committed `uv.lock` |
| Frontend runtime   | Node.js 22 LTS                                       |
| Frontend framework | Next.js (App Router) + TypeScript (strict)           |
| Styling            | Tailwind CSS                                         |
| Frontend packaging | npm with a committed `package-lock.json`             |
| Local services     | Docker Compose                                       |

**Rationale.** These are mature, well-maintained choices. `uv` gives fast,
reproducible Python installs with a lockfile. npm avoids an extra tool.

## ADR-003: Same-origin cookie sessions for application auth

**Status:** Accepted

**Decision.**

- The Next.js app proxies `/api/*` to the FastAPI backend using rewrites, so the
  browser only talks to a single origin. No CORS configuration is needed.
- Sessions are opaque random tokens stored in an `HttpOnly`, `SameSite=Lax`
  cookie (`Secure` when served over HTTPS). Only a SHA-256 hash of the token is
  stored in `user_sessions`, so sessions can be revoked server-side.
- CSRF protection: `SameSite=Lax` plus a required custom header
  (`X-Requested-With: fetch`) on state-changing requests.
- Passwords are hashed with Argon2id.
- Login brute-force protection uses a per-account failed-attempt counter and a
  temporary lockout stored in the database (no Redis).

**Rationale.** Revocable sessions and no tokens in JavaScript-accessible storage.
Same-origin avoids CORS/CSRF complexity. JWTs add no benefit for a single backend.

## ADR-004: Database-backed background execution without Celery/Redis

**Status:** Accepted

**Context.** Runs can take minutes. Users need progress feedback and the ability
to cancel. FastAPI `BackgroundTasks` are tied to a request and have no recovery.

**Decision.**

- Starting a run inserts a `test_runs` row with status `queued` and returns
  immediately (`202 Accepted`).
- A **run worker** loop starts with the backend (FastAPI lifespan). It claims
  queued runs with `SELECT … FOR UPDATE SKIP LOCKED`, so the same code can later
  run as a separate process (`python -m app.worker`) without changes.
- Test cases in a run execute **sequentially** in v1. `MAX_CONCURRENT_RUNS`
  defaults to `1`. At most one queued or running run is allowed per project.
- **Progress:** the worker updates counters (`completed_count`, `passed_count`,
  …) and `heartbeat_at` after each result. The frontend polls
  `GET /api/v1/runs/{id}` every ~2 seconds while a run is active.
- **Cancellation:** `POST /api/v1/runs/{id}/cancel` sets `cancel_requested_at`.
  The worker checks the flag before each test case; the in-flight request
  finishes or times out, remaining cases are recorded as `skipped`
  (reason `cancelled`), and the run ends as `cancelled`.
- **Recovery:** on startup, runs left `running` with a stale heartbeat are
  marked `failed` with reason `interrupted`.

**Consequences.** No extra infrastructure. Throughput is limited, which is
acceptable for the first release (see PRD §9). WebSockets/SSE can replace
polling later if needed.

## ADR-005: Basic target API authentication

**Status:** Accepted

**Decision.**

- Each project has one set of target credentials: an optional **Bearer token**
  and zero or more **custom headers** (for example `X-API-Key`).
- Credential values are encrypted at rest with Fernet (`cryptography`) using
  `SECRET_ENCRYPTION_KEY` from the environment. They are **write-only** in the
  API: responses only show the header name and a masked value.
- Credentials are applied at execution time. Each test case has
  `auth_mode = inherit | none`; `none` sends the request without credentials
  (used by generated "unauthenticated" cases).
- Credential values are redacted in request snapshots, logs, and errors.
- OAuth flows, cookie auth, multiple environments, and variables are out of scope.

**Rationale.** Without target auth, most real APIs would return `401` for every
test, which makes generation and regression results meaningless.

## ADR-006: Outbound network policy and SSRF protection

**Status:** Accepted

**Decision.** All requests to target APIs go through one **safe HTTP client**
that enforces the operator's network policy:

| Setting                         | Default | Effect                                                                |
| ------------------------------- | ------- | --------------------------------------------------------------------- |
| `ALLOW_LOCALHOST_TARGETS`       | `false` | Allow loopback addresses (`127.0.0.0/8`, `::1`).                      |
| `ALLOW_PRIVATE_NETWORK_TARGETS` | `false` | Allow private ranges (`10/8`, `172.16/12`, `192.168/16`, `fc00::/7`). |
| `TARGET_HOST_ALLOWLIST`         | empty   | If set, only these hostnames (exact or `*.suffix`) are allowed.       |

Always blocked regardless of settings: link-local (`169.254.0.0/16`,
`fe80::/10`) including cloud metadata endpoints, `0.0.0.0`/`::`, multicast,
broadcast, and non-`http(s)` schemes.

Enforcement:

1. Validate the project base URL when saved and again at execution time.
2. Resolve DNS, validate **every** resolved IP, then connect to a validated IP
   while keeping the original `Host` header and TLS server name (prevents DNS
   rebinding).
3. Disable automatic redirects; follow up to 5 redirects manually, validating
   each destination.
4. A blocked destination produces an `error` result with category
   `blocked_destination` and an actionable message naming the setting.

The project owner must confirm they are authorised to test the target before the
first run (`target_authorized_at`).

**Docker note.** Inside the backend container, `localhost` is the container
itself. To test an API on the host machine use `host.docker.internal`, which
resolves to a private address and therefore needs
`ALLOW_PRIVATE_NETWORK_TARGETS=true`.

## ADR-007: State-changing request safeguards

**Status:** Accepted

**Decision.**

- `GET`, `HEAD`, and `OPTIONS` are **safe** methods. `POST`, `PUT`, `PATCH`,
  and `DELETE` are **state-changing**.
- Each project has `allow_state_changing_requests` (default `false`). While it
  is `false`, state-changing test cases are recorded as `skipped` with reason
  `state_changing_not_allowed`.
- When it is `true`, starting a run that includes state-changing cases requires
  explicit confirmation (`confirm_state_changing: true` in the request). The UI
  shows a dialog with counts per method.
- Generated `DELETE` cases are created **disabled** by default.

**Rationale.** Generated tests can create or delete real data. Safe defaults
protect users without blocking legitimate use.

## ADR-008: OpenAPI support and parsing limits

**Status:** Accepted

**Decision.**

- Supported: OpenAPI **3.0.x** and **3.1.x**, single-file JSON or YAML.
- Swagger 2.0 is rejected with a message suggesting conversion to 3.x.
- `$ref` resolution is **local only** (`#/…`). External file and remote URL
  references are rejected and never fetched.
- YAML is parsed with a safe loader. Uploads are limited to `MAX_SPEC_BYTES`
  (default 5 MB) and documents with excessive alias expansion or node counts
  are rejected.
- Circular schemas are supported; generation uses a depth limit.
- Validation uses an established library (for example `openapi-spec-validator`);
  the final library choice is confirmed in Phase 4.
- The raw document and its normalised JSON are stored in PostgreSQL. No file or
  object storage is required.

## ADR-009: Specification versioning and stale test handling

**Status:** Accepted

**Decision.**

- Every successful upload creates a new `api_specifications` row with a
  per-project `version_number`. Uploading a document identical to an existing
  version (same SHA-256) is rejected as a duplicate.
- The newest upload becomes the project's **active** specification.
- Each operation has an `operation_key` (`METHOD` + normalised path template, for
  example `GET /users/{}`) and a `fingerprint` (SHA-256 of its resolved
  parameters, request body, responses, and security requirements).
- Test cases reference operations by `operation_key` and store the
  `operation_fingerprint` they were generated or last reviewed against.
- On import, operations are compared with the previous active version:

| Change                        | Effect on linked test cases                                                    |
| ----------------------------- | ------------------------------------------------------------------------------ |
| Unchanged                     | No change.                                                                     |
| Changed (fingerprint differs) | Marked stale (`operation_changed`). Still runnable; flagged in UI and results. |
| Removed                       | Marked stale (`operation_removed`). Excluded from runs (`skipped`).            |
| Added                         | No tests until the user generates them.                                        |

- Stale flags clear when the user **marks the case reviewed** (updates its
  fingerprint), **edits** it, or **regenerates** it.
- Regeneration is always explicit. It never overwrites manual cases. Generated
  cases are matched by `generation_key` (ADR-010), so regenerating updates
  existing cases instead of duplicating them.
- A change summary (added/changed/removed operations) is stored on the new
  specification version.

## ADR-010: Stable test identity and result snapshots

**Status:** Accepted

**Decision.**

- **Identity:** a test case's UUID is its stable identity across runs. Test
  cases are soft-deleted (`deleted_at`) so history remains intact.
- **Revision:** `revision` increments whenever the request definition,
  assertions, or `auth_mode` change.
- **Generation key:** generated cases also have a `generation_key`, for example
  `missing_required:POST /users:body.email`, unique among live cases in a project.
- **Snapshots:** every `test_results` row stores an immutable snapshot of what was
  executed: `test_case_revision`, the resolved request (credentials redacted),
  the assertions, and the per-assertion outcomes.
- **Comparison:** two runs of the same project are matched by `test_case_id`:

| Category      | Rule                                                         |
| ------------- | ------------------------------------------------------------ |
| Regression    | `passed` → `failed` or `error`                               |
| Fixed         | `failed`/`error` → `passed`                                  |
| Still failing | `failed`/`error` in both                                     |
| Unchanged     | `passed` in both                                             |
| Added         | Only in the newer run                                        |
| Removed       | Only in the older run                                        |
| Skipped       | `skipped` in either run (shown separately, not a regression) |

If the revision differs between runs, the row is flagged **definition changed**
so users can tell API changes from test edits.

- Status code changes and assertion changes are always shown. Response body
  differences are informational and never count as regressions by themselves.

## ADR-011: Assertion model and expected outcomes

**Status:** Accepted

**Decision.** Assertions are stored as a JSON array on the test case, each with
a stable `id`. v1 assertion types:

| Type              | Example                                                     |
| ----------------- | ----------------------------------------------------------- |
| `status_code`     | Exact (`201`), list (`[200, 204]`), or class (`2XX`, `4XX`) |
| `header`          | Header exists, or equals a value                            |
| `json_field`      | JSON Pointer exists, or equals a value                      |
| `response_schema` | Body matches the documented schema for the returned status  |
| `max_duration_ms` | Response time under a limit                                 |

Expected status for generated cases:

- Positive cases expect any documented `2XX` code.
- Negative cases expect the documented `400`/`422` code when exactly one is
  documented, otherwise the `4XX` class.
- Unauthenticated cases (operation declares security) expect `401` or `403`.

Each generated case stores a human-readable `generation_reason`. When a required
path parameter has no example or default, the case is created with
`needs_input = true` and stays disabled until the user provides a value. Request
chaining is out of scope.

## ADR-012: Run and result status vocabulary

**Status:** Accepted

| Run status  | Meaning                                                       |
| ----------- | ------------------------------------------------------------- |
| `queued`    | Waiting for the worker                                        |
| `running`   | Executing                                                     |
| `completed` | All cases finished (individual cases may have failed)         |
| `cancelled` | Stopped by the user                                           |
| `failed`    | The run itself could not complete (for example `interrupted`) |

| Result outcome | Meaning                                                                                |
| -------------- | -------------------------------------------------------------------------------------- |
| `passed`       | All assertions passed                                                                  |
| `failed`       | One or more assertions failed                                                          |
| `error`        | Request could not complete (timeout, network, blocked destination, response too large) |
| `skipped`      | Not executed (cancelled, stale/removed, state-changing not allowed)                    |

In the UI, **Pending** means a case in an active run without a result yet.
Error results also carry an `error_category`.

## ADR-013: Response storage limits and retention

**Status:** Accepted

| Setting                                                       | Default |
| ------------------------------------------------------------- | ------- |
| `REQUEST_TIMEOUT_SECONDS` (default / max per project)         | 10 / 60 |
| `CONNECT_TIMEOUT_SECONDS`                                     | 5       |
| `MAX_RESPONSE_BYTES` (read limit; larger → `error`)           | 1 MB    |
| `MAX_STORED_RESPONSE_BYTES` (stored body; larger → truncated) | 64 KB   |
| `MAX_TESTS_PER_RUN`                                           | 500     |
| `MAX_REDIRECTS`                                               | 5       |

Runs are kept until the user deletes them. Deleting a project deletes all its
data. Automatic retention policies are deferred.

## ADR-014: Development tooling and CI

**Status:** Accepted

| Area          | Backend                | Frontend                       |
| ------------- | ---------------------- | ------------------------------ |
| Lint          | Ruff                   | ESLint (Next.js config)        |
| Format        | Ruff formatter         | Prettier                       |
| Types         | mypy                   | `tsc --noEmit` (strict)        |
| Tests         | pytest, pytest-asyncio | Vitest + React Testing Library |
| E2E (Phase 9) | —                      | Playwright (main workflow)     |

- **pre-commit** runs Ruff, Prettier, ESLint, basic file checks, and gitleaks
  secret scanning.
- **GitHub Actions** runs on pull requests and pushes to `main`. The current
  workflow runs backend dependency installation, Ruff lint and format checks,
  mypy, and pytest (the current tests use SQLite fixtures; no PostgreSQL service
  is required). The frontend job runs dependency installation, ESLint,
  Prettier, typecheck, and `next build`. CI migration checking, Vitest, and
  generated API type freshness remain planned Phase 1 work; see [TASK.md](TASK.md).
- Dependabot keeps dependencies and GitHub Actions current.

## ADR-015: Generated typed API client

**Status:** Accepted

**Decision.** TypeScript types for the backend API are generated from FastAPI's
`/openapi.json` with `openapi-typescript` and committed under
`frontend/src/lib/api/`. A thin typed client wraps `fetch`. CI fails when the
generated file is out of date.

**Rationale.** One source of truth for API contracts; the project also
dogfoods OpenAPI.

## ADR-016: Pytest collection and `Test`-prefixed domain names

**Status:** Accepted

**Context.** The domain naturally uses names like `TestCase`, `TestRun`, and
`TestResult`. Pytest collects `Test*` classes in test modules and any
`test_*.py` file it finds.

**Decision.**

- Configure pytest with `testpaths = ["tests"]`.
- Application modules must not be named `test_*.py` (use for example
  `execution_service.py`).
- Domain classes whose names start with `Test` set `__test__ = False`.

## ADR-017: API versioning and error format

**Status:** Accepted

**Decision.** All endpoints live under `/api/v1` from the start. Errors use one
shape:

```json
{
  "error": {
    "code": "spec_validation_failed",
    "message": "The document is not valid OpenAPI 3.x.",
    "details": [{ "path": "paths./users.get", "message": "…" }]
  }
}
```

`code` is a stable machine-readable string; `message` is safe to show to users;
`details` is optional.
