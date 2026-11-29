# Project Memory

> [!NOTE]
> Living context file for humans and AI assistants. Update it after meaningful
> milestones and when significant decisions are made.

## 1. Project Identity

|                     |                                                                                                                               |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| **Working name**    | API Testing & Regression Platform                                                                                             |
| **Repository**      | `gokupraba214/Automated-API-Test-Case-Generation-and-Regression-Testing-System` (also referred to as `api-testing-platform`)  |
| **Project type**    | Personal software development project                                                                                         |
| **Deployment**      | Self-hosted, local-first (Docker Compose)                                                                                     |
| **Primary purpose** | Import OpenAPI specifications, generate API test cases, execute tests, retain results, and identify regressions between runs. |

This is a practical software product, not an academic FYP deliverable.
Prioritise working software and maintainable implementation over academic report
writing.

## 2. Documentation Map

| Document                           | Use it for                                         |
| ---------------------------------- | -------------------------------------------------- |
| [PRD.md](PRD.md)                   | What to build and what is out of scope             |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Components, run lifecycle, security, configuration |
| [DATABASE.md](DATABASE.md)         | Tables, relationships, constraints                 |
| [DECISIONS.md](DECISIONS.md)       | Why things are the way they are (ADRs)             |
| [RULES.md](RULES.md)               | Coding standards, safety rules, tooling            |
| [DESIGN.md](DESIGN.md)             | UI direction and status labels                     |
| [TASK.md](TASK.md)                 | Roadmap and current tasks                          |

## 3. Product Scope

| In scope (initial)                                                     | Excluded (initial)                                  |
| ---------------------------------------------------------------------- | --------------------------------------------------- |
| Authentication (cookie sessions)                                       | Hosted / multi-tenant mode                          |
| Projects with target authorisation and safety settings                 | Load and browser testing                            |
| Bearer token and custom header target auth                             | OAuth / cookie target auth, environments, variables |
| OpenAPI 3.0/3.1 single-file import with versioning and stale detection | Swagger 2.0, remote `$ref`s                         |
| Deterministic test generation and management                           | AI-generated tests, request chaining                |
| Background execution with progress and cancellation                    | Parallel requests within a run, Celery/Redis        |
| Result snapshots and regression comparison                             | Scheduled runs, CLI, CI/CD integration              |
| Dashboard and run reports                                              | Team collaboration                                  |

## 4. Technology Stack

| Layer             | Choice                                                                   |
| ----------------- | ------------------------------------------------------------------------ |
| Frontend          | Next.js (App Router) + TypeScript, Node.js 22 LTS, npm                   |
| Styling           | Tailwind CSS                                                             |
| Backend           | Python 3.12 + FastAPI + Pydantic v2, `uv`                                |
| Database          | PostgreSQL 16                                                            |
| ORM / migrations  | SQLAlchemy 2.x / Alembic                                                 |
| HTTP client       | HTTPX behind a safe HTTP client                                          |
| Tooling           | Ruff, mypy, pytest, ESLint, Prettier, Vitest, pre-commit, GitHub Actions |
| Local environment | Docker Compose (postgres, backend, frontend)                             |

## 5. Key Decisions (summary)

Full rationale in [DECISIONS.md](DECISIONS.md).

| ADR     | Decision                                                                                                         |
| ------- | ---------------------------------------------------------------------------------------------------------------- |
| 001     | Self-hosted, local-first; operator controls network policy                                                       |
| 003     | Same-origin cookie sessions via Next.js `/api` rewrite; Argon2id; DB sessions                                    |
| 004     | Background runs via a DB-backed queue and in-process worker; polling progress; cooperative cancellation          |
| 005     | Bearer token + custom headers per project, Fernet-encrypted, write-only                                          |
| 006     | Safe HTTP client: localhost/private blocked unless enabled; metadata always blocked; IP pinning; redirect checks |
| 007     | State-changing methods skipped unless allowed; run confirmation; generated `DELETE` disabled                     |
| 008     | OpenAPI 3.0/3.1 single file, local `$ref` only, stored in PostgreSQL                                             |
| 009     | Spec versions with operation keys and fingerprints; changed → stale (runnable), removed → stale (skipped)        |
| 010     | Test case UUID is identity; `revision` + result snapshots; `generation_key` for idempotent regeneration          |
| 011–013 | Assertion types, status vocabulary, limits and retention                                                         |
| 014–017 | Tooling/CI, generated TS client, pytest naming, `/api/v1` + error format                                         |

## 6. Current Status

**Overall status:** Project foundation in place; Phase 1 in progress\
**Current phase:** Phase 1 — Project Setup and Tooling

<table>
<tr><th>Completed</th><th>Next</th><th>Not yet started</th></tr>
<tr valign="top">
<td>

- [x] GitHub repository created
- [x] Documentation moved to `docs/`
- [x] Documentation review completed
- [x] PRD, architecture, rules, tasks revised
- [x] `DATABASE.md` and `DECISIONS.md` created
- [x] Backend initialised (`uv`, Python 3.12, FastAPI, `/api/v1`, error format, settings, health endpoint, Ruff/mypy/pytest)
- [x] Database foundation added (SQLAlchemy 2.x, Psycopg 3, session/engine management, Alembic, empty initial migration, DB-backed health check)
- [x] PostgreSQL 16 Compose service added with persistent named volume, health check, and documented local setup
- [x] Verified the local frontend and backend against PostgreSQL via the database-backed health endpoint
- [x] Added root pre-commit hooks for Ruff, Prettier, ESLint, file checks, and Gitleaks
- [x] Frontend initialised (Next.js 16 App Router, TypeScript strict, Tailwind, ESLint/Prettier, `/api` rewrite, placeholder dashboard)
- [x] `.gitignore`, `.env.example`, `.editorconfig`
- [x] Added GitHub Actions CI with separate backend and frontend jobs, triggered by pushes and pull requests targeting `main`
- [x] Added weekly Dependabot updates for npm, uv, Docker Compose, and GitHub Actions
- [x] Updated Next.js and `eslint-config-next` to 16.4.6; `npm audit fix` applied and `npm audit` reports zero vulnerabilities
- [x] Added JSON backend logging with redaction for credentials, cookies, tokens, configured secret headers, and exception text

</td>
<td>

- **In Progress / Awaiting Results:** GitHub Actions run for commit `7799b28`
- [ ] Vitest, generated API types (ADR-015)
- [-] CI migration check configured; awaiting CI execution

</td>
<td>

- Authentication
- Projects and target configuration
- Specification management
- Test generation
- Execution engine
- Regression comparison
- Dashboard and reporting

</td>
</tr>
</table>

## 7. Open Questions

| #   | Question                                                | Notes                                                                                                                                                                                                                                    |
| --- | ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Exact patch versions of dependencies                    | Locked in `backend/uv.lock` and `frontend/package-lock.json` (Next.js and `eslint-config-next` 16.4.6, React 19.3, FastAPI 0.162). After `npm audit fix`, `npm audit` reports zero vulnerabilities. |
| 2   | Final OpenAPI validation library                        | Confirm in Phase 4 (ADR-008)                                                                                                                                                                                                             |
| 3   | Report export format (FR-13)                            | HTML, JSON, or both — decide in Phase 8                                                                                                                                                                                                  |
| 4   | Encryption key rotation for target credentials          | Needed before first release                                                                                                                                                                                                              |
| 5   | Whether to cache comparison results (`run_comparisons`) | Computed on request in v1                                                                                                                                                                                                                |
| 6   | Project licence (open source or private)                | Owner decision                                                                                                                                                                                                                           |

Record significant decisions in `DECISIONS.md` and summarise them here.

## 8. Working Agreement for AI-Assisted Development

- Read this file and the relevant project documents before making significant changes.
- Inspect the current repository before editing files.
- Do not assume a task has been completed unless verified.
- Make focused changes and explain important trade-offs.
- Run relevant checks and report their actual outcomes.
- Update `TASK.md` and this file after meaningful progress; add ADRs for significant decisions.
- Ask before making major changes to the agreed architecture or product scope.
- Do not add infrastructure without a recorded decision.

## 9. Next Session Starting Point

1. Read `TASK.md` Phase 1 (remaining unchecked items).
2. Confirm the GitHub Actions run for commit `7799b28`; its current status is In Progress / Awaiting Results.
3. Confirm the CI migration check passes; then continue with Vitest and `openapi-typescript` generation.

**Implementation notes**

- Backend entry point: `backend/app/main.py` (`create_app()`); routes are mounted under `/api/v1` by `app/api/router.py`; OpenAPI is served at `/api/v1/openapi.json`.
- Settings (`app/core/config.py`) read the repository-root `.env`, then `backend/.env`, then environment variables. `DATABASE_URL` remains optional at startup; database access and migrations require it. The SQLAlchemy engine uses Psycopg 3, adapting `postgresql://` URLs to `postgresql+psycopg://`.
- Database access is in `app/db/session.py`; sessions close after each request. Alembic configuration and the initial empty migration are in `backend/alembic.ini` and `backend/migrations/`; the metadata contains no business tables yet.
- Root `compose.yaml` runs PostgreSQL 16 only. The backend and frontend currently run locally; `.env.example` contains matching `POSTGRES_*` settings and a Psycopg 3 `DATABASE_URL`. Preserve an existing `.env` and merge those settings manually.
- `.pre-commit-config.yaml` pins Ruff, general file-check, and Gitleaks hook revisions. Prettier and ESLint use the installed frontend npm scripts/dependencies; Gitleaks uses its official Docker hook.
- Added explicit LF rules for Prettier-targeted files in `.gitattributes` and formatted the 18 reported files. `pre-commit run prettier --all-files`, `pre-commit run --all-files`, `npm --prefix frontend run lint`, backend Ruff lint and format checks, and `git diff --check` all pass.
- Added `.github/workflows/ci.yml` with independent backend and frontend jobs and `.github/dependabot.yml` with weekly npm, uv, Docker Compose, and GitHub Actions updates. Backend lint, format, mypy, and pytest; frontend lint, typecheck, format, and production build; YAML syntax validation; and `git diff --check` passed locally. The GitHub Actions run triggered by commit `7799b28` is **In Progress / Awaiting Results**; do not record it as passed until confirmed.
- Updated Next.js and `eslint-config-next` to 16.4.6 and applied `npm audit fix`; `npm audit` reports zero vulnerabilities, and `npm ci` succeeds. The CI/dependency changes were committed and pushed to `main` as `7799b28` (`ci: add GitHub Actions and Dependabot`); that commit was `main`'s HEAD and matched `origin/main` before these documentation edits.
- `GET /api/v1/health` runs `SELECT 1`; missing configuration and database errors return the standard 503 error shape without exposing connection details. Backend tests override the database with SQLite and do not require PostgreSQL.
- The frontend proxies `/api/*` to `BACKEND_URL` (server-side, default `http://localhost:8000`). `next.config.ts` resolves it from the process env / `frontend/.env*`, then the repository-root `.env` (only `BACKEND_URL` is read from it), then the default; the value is fixed at `next dev` start or `next build` time.
- The error handlers keep `HTTPException` headers (e.g. `Allow` on 405, `WWW-Authenticate`). Status codes that are not in `HTTPStatus` (such as 599) map to code `http_error` instead of raising. `src/lib/api/health.ts` holds a temporary hand-written type until ADR-015 generation is added.
- `next.config.ts` sets `agentRules: false` so `next dev` does not generate an `AGENTS.md` file.
- Starlette emits a deprecation warning about `httpx` in `TestClient`; harmless for now, revisit when the safe HTTP client is built (Phase 6).
