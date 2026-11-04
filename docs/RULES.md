# Development Rules

> [!NOTE]
> Decisions referenced as `ADR-NNN` are recorded in [DECISIONS.md](DECISIONS.md).

## Contents

1. [General Principles](#1-general-principles)
2. [Technology Standards](#2-technology-standards)
3. [Naming Conventions](#3-naming-conventions)
4. [API Development Standards](#4-api-development-standards)
5. [Test Execution Safety Rules](#5-test-execution-safety-rules)
6. [Error Handling and Logging](#6-error-handling-and-logging)
7. [Git and Commit Standards](#7-git-and-commit-standards)
8. [Development Tooling](#8-development-tooling)
9. [Code Review Checklist](#9-code-review-checklist)
10. [AI-Assisted Development Rules](#10-ai-assisted-development-rules)

---

## 1. General Principles

1. Prefer simple, readable, maintainable solutions.
2. Build only what is required by the current task.
3. Keep business logic out of route handlers and UI components where practical.
4. Separate concerns between frontend, backend, database, and testing services.
5. Validate inputs at system boundaries.
6. Handle errors explicitly; do not silently ignore failures.
7. Never commit credentials, tokens, private keys, or real environment files.
8. Update relevant documentation when behaviour or architecture changes.
9. Add tests for important business logic and bug fixes.
10. Avoid premature abstraction and unnecessary dependencies.
11. Do not add infrastructure (queues, caches, object storage) without a recorded decision in `DECISIONS.md`.

## 2. Technology Standards

<table>
<tr><th>Frontend</th><th>Backend</th><th>Database</th></tr>
<tr valign="top">
<td>

- Use Next.js (App Router) with TypeScript in strict mode.
- Prefer function components and hooks.
- Define explicit types for API data and component props.
- Keep reusable UI components in the shared component area.
- Keep feature-specific logic inside its feature directory.
- Use the typed API client generated from the backend OpenAPI document (ADR-015); do not scatter raw `fetch` calls or hand-write API types.
- Send `X-Requested-With: fetch` on state-changing requests (ADR-003).
- Handle loading, empty, success, and error states.
- Do not put secrets in client-side environment variables.

</td>
<td>

- Use FastAPI with Python 3.12 type hints.
- Use Pydantic schemas for request and response validation.
- Keep route handlers thin; delegate business logic to services.
- Use SQLAlchemy for database access and Alembic for migrations.
- Send requests to target APIs **only** through the safe HTTP client (ADR-006); never call HTTPX directly from services.
- Keep long-running work in the run worker, not in request handlers (ADR-004).
- Use environment variables for configuration.
- Return consistent HTTP status codes and error structures.
- Do not expose stack traces or internal secrets to clients.

</td>
<td>

- Use PostgreSQL.
- Use clear, consistent `snake_case` names and follow [DATABASE.md](DATABASE.md).
- Use `text` + `CHECK` constraints for enumerations.
- Define primary keys, foreign keys, uniqueness, and indexes deliberately.
- Add timestamps where useful (`created_at`, `updated_at`).
- Use migrations for every schema change.
- Avoid storing duplicate derived data unless there is a clear reason.
- Consider deletion and retention behaviour for test runs and response data.

</td>
</tr>
</table>

## 3. Naming Conventions

| Item                    | Convention         | Example                |
| ----------------------- | ------------------ | ---------------------- |
| Python files            | `snake_case`       | `execution_service.py` |
| Python functions        | `snake_case`       | `create_project()`     |
| Python classes          | `PascalCase`       | `RunService`           |
| TypeScript variables    | `camelCase`        | `projectId`            |
| React components        | `PascalCase`       | `ProjectCard.tsx`      |
| Database tables/columns | `snake_case`       | `test_results`         |
| Environment variables   | `UPPER_SNAKE_CASE` | `DATABASE_URL`         |
| Constants               | `UPPER_SNAKE_CASE` | `DEFAULT_TIMEOUT`      |

Use names that communicate intent. Avoid unexplained abbreviations.

> [!IMPORTANT]
> **Pytest naming (ADR-016):** application modules must not be named `test_*.py`,
> and domain classes starting with `Test` (`TestCase`, `TestRun`, `TestResult`)
> must set `__test__ = False`. Pytest is configured with `testpaths = ["tests"]`.

## 4. API Development Standards

- Use resource-oriented REST endpoints.
- Prefix all endpoints with `/api/v1` from the start (ADR-017).
- Use plural resource names where appropriate.
- Validate path, query, and body inputs.
- Return errors in the standard shape `{"error": {"code", "message", "details"}}` (ADR-017).
- Return `202 Accepted` for operations that start background work (test runs).
- Document important request and response schemas.
- Enforce ownership and authorization on protected resources.
- Avoid returning sensitive fields. Target credentials are write-only (ADR-005).

## 5. Test Execution Safety Rules

> [!WARNING]
> These rules protect both users and third-party systems. They are mandatory for
> the execution engine.

| Area                   | Rule                                                                                                                                                                                                                                                |
| ---------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Authorisation          | Only test systems the user is authorised to test. Require `target_authorized_at` before the first run.                                                                                                                                              |
| Timeouts               | Default 10 s request / 5 s connect timeout; per-project maximum 60 s (ADR-013).                                                                                                                                                                     |
| Limits                 | 1 MB response read limit, 64 KB stored body, 500 tests per run by default.                                                                                                                                                                          |
| Destinations           | Block loopback and private ranges unless `ALLOW_LOCALHOST_TARGETS` / `ALLOW_PRIVATE_NETWORK_TARGETS` are enabled by the operator. Always block link-local, metadata, unspecified, and multicast addresses. Honour `TARGET_HOST_ALLOWLIST` when set. |
| DNS / redirects        | Validate every resolved IP and pin the connection to it. Follow at most 5 redirects manually and re-validate each.                                                                                                                                  |
| Uploaded content       | Never execute content from a specification. Resolve local `$ref`s only; never fetch remote references. Use safe YAML loading and size limits (ADR-008).                                                                                             |
| State-changing methods | Skip `POST`/`PUT`/`PATCH`/`DELETE` unless the project allows them; require explicit confirmation to start such runs; create generated `DELETE` cases disabled (ADR-007).                                                                            |
| Secrets                | Encrypt target credentials at rest. Redact `Authorization`, cookies, tokens, and configured secret headers in snapshots, logs, and errors.                                                                                                          |
| Logging                | Avoid logging full sensitive request or response bodies.                                                                                                                                                                                            |
| Cancellation           | Every run must be cancellable; the worker checks for cancellation before each test case (ADR-004).                                                                                                                                                  |

## 6. Error Handling and Logging

- Use structured logs with useful context such as project ID, run ID, and operation ID.
- Never log passwords, access tokens, API keys, or unredacted secrets.
- Distinguish **validation failures**, **network errors**, **timeouts**, **blocked destinations**, **assertion failures**, and **internal errors** (see `error_category` in [DATABASE.md](DATABASE.md)).
- Give users actionable error messages without exposing internal implementation details.
- Preserve enough diagnostic information for debugging.

## 7. Git and Commit Standards

Use descriptive commit messages. Suggested format:

| Prefix      | Example                                     |
| ----------- | ------------------------------------------- |
| `feat:`     | `feat: add OpenAPI specification upload`    |
| `fix:`      | `fix: handle invalid YAML specification`    |
| `refactor:` | `refactor: separate test execution service` |
| `docs:`     | `docs: update architecture decisions`       |
| `test:`     | `test: add boundary-value generator tests`  |
| `chore:`    | `chore: configure development environment`  |

Recommended branch naming:

| Branch                                                  | Purpose                       |
| ------------------------------------------------------- | ----------------------------- |
| `main`                                                  | Stable branch                 |
| `develop`                                               | Integration branch, if needed |
| `feature/<short-description>`                           | New features                  |
| `fix/<short-description>`                               | Bug fixes                     |
| `docs/<short-description>`, `chore/<short-description>` | Documentation and maintenance |

AI assistant branches (for example `devin/<id>-<description>`) are acceptable.

> [!IMPORTANT]
> Do not commit directly to `main` for substantial features. Changes go through
> pull requests, and CI must pass before merging.

## 8. Development Tooling

See ADR-014 for details.

| Area     | Backend                            | Frontend                                 |
| -------- | ---------------------------------- | ---------------------------------------- |
| Packages | `uv` (`pyproject.toml`, `uv.lock`) | npm (`package-lock.json`)                |
| Lint     | `ruff check`                       | `eslint`                                 |
| Format   | `ruff format`                      | `prettier`                               |
| Types    | `mypy`                             | `tsc --noEmit`                           |
| Tests    | `pytest`                           | `vitest` (Playwright for E2E in Phase 9) |

- Install the **pre-commit** hooks (`pre-commit install`) before the first commit. Hooks run formatters, linters, file checks, and gitleaks secret scanning.
- **CI** (GitHub Actions) must pass on every pull request: lint, format check, type check, tests, Alembic migration check, `next build`, and generated API types up to date.
- Lockfiles are committed. Add dependencies deliberately and explain why in the PR.

## 9. Code Review Checklist

Before considering a task complete:

- [ ] Does the implementation meet the task acceptance criteria?
- [ ] Are inputs validated?
- [ ] Are errors handled?
- [ ] Are authorization and security checks present?
- [ ] Do outbound requests use the safe HTTP client?
- [ ] Are secrets redacted from logs, snapshots, and responses?
- [ ] Are tests added or updated?
- [ ] Is the code readable and consistent?
- [ ] Is documentation updated where necessary?
- [ ] Does CI pass and does the application still run?

## 10. AI-Assisted Development Rules

When using an AI coding assistant:

1. Read the relevant project documents before making changes.
2. Inspect existing code before proposing replacements.
3. Do not overwrite working files without understanding their purpose.
4. Make focused changes rather than unrelated large refactors.
5. Explain important dependencies and architectural decisions.
6. Run relevant tests or clearly state when they could not be run.
7. Update `MEMORY.md` and `TASK.md` after meaningful milestones, and add an ADR to `DECISIONS.md` for significant decisions.
8. Never claim a feature is complete without verifying it.
