# Development Tasks

## Purpose

This document tracks implementation work for the API Testing & Regression
Platform. Tasks should be completed incrementally, tested, and marked complete
only after verification. Decisions referenced as `ADR-NNN` are in
[DECISIONS.md](DECISIONS.md).

**Status legend:** `[ ]` Not started · `[x]` Completed · `[-]` In progress

## Current Focus

> [!NOTE]
> **Current phase:** Phase 1 — Project Setup and Tooling\
> **Current milestone:** Establish the local development environment, tooling, and CI.\
> **Done:** Task 1 — project foundation (backend and frontend initialised, health endpoint, placeholder dashboard, lint/format configs).\
> **Done:** PostgreSQL Compose service, local backend/frontend/database verification, pre-commit configuration, GitHub Actions CI workflow, and Dependabot.\
> **GitHub Actions status:** In Progress / Awaiting Results for commit `7799b28`; no hosted result has been confirmed.\
> **Next task:** Continue the remaining Phase 1 tooling work and confirm the CI run.

## Roadmap Overview

```mermaid
flowchart LR
    P0[0. Planning] --> P1[1. Setup & Tooling]
    P1 --> P2[2. Auth]
    P2 --> P3[3. Projects & Target Config]
    P3 --> P4[4. Specs & Versioning]
    P4 --> P5[5. Test Generation]
    P5 --> P6[6. Execution Engine]
    P6 --> P7[7. Regression]
    P7 --> P8[8. Dashboard & Reports]
    P8 --> P9[9. Quality & Release]
```

| Phase | Name                                                                             | Status      | Acceptance criteria                                                                                                              |
| ----- | -------------------------------------------------------------------------------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------- |
| 0     | [Planning and Documentation](#phase-0--planning-and-documentation)               | Done        | Requirements, architecture, database design, and decisions documented.                                                           |
| 1     | [Project Setup and Tooling](#phase-1--project-setup-and-tooling)                 | In progress | Stack runs via Docker Compose; frontend reaches backend health endpoint; backend connects to PostgreSQL; pre-commit and CI pass. |
| 2     | [Authentication and Authorization](#phase-2--authentication-and-authorization)   | Not started | Users can register and sign in; unauthorised users cannot access protected resources.                                            |
| 3     | [Projects and Target Configuration](#phase-3--projects-and-target-configuration) | Not started | Users manage their own projects, confirm target authorisation, and configure safety settings and target credentials.             |
| 4     | [OpenAPI Specification Management](#phase-4--openapi-specification-management)   | Not started | Users upload specs, see operations and version changes; affected tests are flagged stale.                                        |
| 5     | [Automated Test Case Generation](#phase-5--automated-test-case-generation)       | Not started | Explainable draft tests are generated idempotently and can be reviewed and managed.                                              |
| 6     | [API Test Execution Engine](#phase-6--api-test-execution-engine)                 | Not started | Runs execute safely in the background with progress, cancellation, target auth, and snapshots.                                   |
| 7     | [Regression Testing](#phase-7--regression-testing)                               | Not started | Users compare two runs and see classified changes.                                                                               |
| 8     | [Dashboard and Reporting](#phase-8--dashboard-and-reporting)                     | Not started | Users understand project test health and navigate to details.                                                                    |
| 9     | [Quality, Deployment, and Release](#phase-9--quality-deployment-and-release)     | Not started | Core workflow is tested end-to-end, documented, and deployable with Docker Compose.                                              |

---

## Phase 0 — Planning and Documentation

- [x] Create GitHub repository.
- [x] Add the initial documentation under `docs/`.
- [x] Review documentation for inconsistencies and gaps.
- [x] Record architectural decisions (`DECISIONS.md`, ADR-001 to ADR-017).
- [x] Design the initial database schema (`DATABASE.md`).
- [x] Revise PRD, architecture, rules, tasks, and memory.

## Phase 1 — Project Setup and Tooling

### Repository

- [x] Add `.gitignore`, `.env.example` (all variables from ARCHITECTURE §11), and `.editorconfig`.
- [x] Add `.pre-commit-config.yaml` (Ruff, Prettier, ESLint, file checks, gitleaks). _Formatted the 18 initial Prettier failures and established LF rules for targeted files; `pre-commit run prettier --all-files` and `pre-commit run --all-files` pass._
- [x] Add GitHub Actions CI workflow with backend and frontend jobs (ADR-014). _Backend: dependency installation, Ruff lint/format, mypy, and pytest. Frontend: dependency installation, ESLint, TypeScript, Prettier, and production build. Local validation passed; the hosted run for `7799b28` is In Progress / Awaiting Results._
- [x] Add weekly Dependabot updates for npm (`/frontend`), uv (`/backend`), Docker Compose (`/`), and GitHub Actions (`/`).
- [x] Update root README with setup instructions (local, without Docker; Docker steps follow with Compose).

### Backend

- [x] Initialise the project with `uv` and Python 3.12 (`pyproject.toml`, `uv.lock`).
- [x] Configure Ruff, mypy, and pytest (`testpaths = ["tests"]`, ADR-016).
- [x] Initialise FastAPI with `/api/v1` router and the standard error format (ADR-017).
- [x] Add settings from environment variables (Pydantic Settings).
- [x] Add `GET /api/v1/health` (checks database connectivity with `SELECT 1`; returns 503 when unavailable).
- [x] Add structured logging with secret redaction helpers.
- [x] Add initial backend tests (health endpoint and error format).

### Database

- [x] Configure SQLAlchemy 2.x, the Psycopg 3 PostgreSQL driver, and Alembic.
- [x] Add an initial empty migration and configure Alembic to use application settings and metadata.
- [ ] Add a CI migration check against PostgreSQL 16. _Workflow is configured; awaiting a CI run to verify migration execution._

### Frontend

- [x] Initialise Next.js (App Router) with TypeScript strict mode and Node.js 22. _Next.js and `eslint-config-next` are 16.4.6; `npm audit fix` was applied and `npm audit` reports zero vulnerabilities._
- [-] Configure Tailwind CSS, ESLint, Prettier, and Vitest. _Tailwind, ESLint, and Prettier done; Vitest pending._
- [x] Configure `/api/*` rewrite to the backend (ADR-003).
- [ ] Set up OpenAPI type generation with `openapi-typescript` and a freshness check (ADR-015).
- [x] Create the application shell and placeholder dashboard showing backend health.

### Local environment

- [x] Add root `compose.yaml` with PostgreSQL 16, persistent storage, local port mapping, and a readiness health check. Backend and frontend remain locally run processes.
- [x] Document prerequisites, environment setup, PostgreSQL lifecycle, migrations, and the localhost/private network settings.
- [x] Verify frontend, backend, and database run together.

> [!IMPORTANT]
> **Acceptance criteria:** `docker compose up` starts the stack, the frontend
> shows the backend health status, the backend connects to PostgreSQL, and
> pre-commit and CI pass.

> **Current verification:** Backend lint, formatting, type checking, and tests;
> frontend lint, type checking, formatting, and production build; YAML syntax;
> and `git diff --check` passed locally. The GitHub Actions run is still
> **In Progress / Awaiting Results**.

## Phase 2 — Authentication and Authorization

- [ ] Create `users` and `user_sessions` tables (DATABASE.md).
- [ ] Implement registration (respecting `REGISTRATION_ENABLED`) with Argon2id hashing.
- [ ] Implement login, logout, and revocable cookie sessions (ADR-003).
- [ ] Implement failed-login lockout.
- [ ] Enforce the CSRF header on state-changing requests.
- [ ] Add current-user dependency and protected routes.
- [ ] Add frontend sign-in/registration screens and route protection.
- [ ] Test invalid credentials, lockout, expired/revoked sessions, and unauthorised access.

> [!IMPORTANT]
> **Acceptance criteria:** A user can register and sign in, and protected
> resources cannot be accessed by unauthorised users.

## Phase 3 — Projects and Target Configuration

- [ ] Create `api_projects` and `target_credentials` tables.
- [ ] Implement project CRUD with ownership checks.
- [ ] Validate base URLs (scheme, format, network policy preview) (ADR-006).
- [ ] Implement target authorisation confirmation (`target_authorized_at`).
- [ ] Implement safety settings: request timeout and `allow_state_changing_requests` (ADR-007).
- [ ] Implement the secret store (Fernet) and write-only Bearer token / custom header endpoints (ADR-005).
- [ ] Build project list, create/edit, overview, and settings UI.
- [ ] Add validation, ownership, encryption, and masking tests.

> [!IMPORTANT]
> **Acceptance criteria:** Authenticated users manage their own projects,
> confirm target authorisation, and configure safety settings and credentials
> that are never shown again in plain text.

## Phase 4 — OpenAPI Specification Management

- [ ] Choose and verify the validation library (ADR-008).
- [ ] Implement JSON/YAML upload with size limits, safe YAML loading, and alias/node limits.
- [ ] Reject Swagger 2.0 and external/remote `$ref`s with clear messages.
- [ ] Create `api_specifications` and `api_operations` tables.
- [ ] Extract operations, compute `operation_key` and `fingerprint`.
- [ ] Implement versioning, active version, and duplicate detection (ADR-009).
- [ ] Compute change summaries and mark affected test cases stale.
- [ ] Build upload, version history, change summary, and operation list UI.
- [ ] Add parser tests: valid 3.0/3.1, invalid, Swagger 2.0, remote refs, circular refs, YAML bombs, version diffs.

> [!IMPORTANT]
> **Acceptance criteria:** A user can upload a valid specification, inspect its
> operations, upload a new version, and see what changed.

## Phase 5 — Automated Test Case Generation

- [ ] Create the `test_cases` table and assertion schema (ADR-011).
- [ ] Design the generator interface and `generation_key` format (ADR-010).
- [ ] Generate valid cases from examples and schemas.
- [ ] Generate missing-required, invalid-type/format, and boundary cases.
- [ ] Generate unauthenticated cases for operations with security requirements.
- [ ] Set expected assertions and `generation_reason` for each case.
- [ ] Mark cases needing input; create generated `DELETE` cases disabled.
- [ ] Implement idempotent regeneration that never touches manual cases.
- [ ] Implement manual case creation, edit (revision increment), enable/disable, soft delete, and mark-reviewed.
- [ ] Build test case list, detail, and editor UI with stale/needs-input badges.
- [ ] Add generator unit tests.

> [!IMPORTANT]
> **Acceptance criteria:** The system generates explainable draft tests,
> regenerating does not create duplicates, and users can review and manage them.

## Phase 6 — API Test Execution Engine

### Safe HTTP client

- [ ] Implement scheme, DNS, and IP validation with the network policy settings (ADR-006).
- [ ] Pin connections to validated IPs while preserving `Host` and TLS server name.
- [ ] Implement manual redirect handling with re-validation (max 5).
- [ ] Enforce timeouts and response read limits (ADR-013).

### Runs and worker

- [ ] Create `test_runs` and `test_results` tables.
- [ ] Implement `POST /projects/{id}/runs` (202) with authorisation, state-changing confirmation, and limit checks.
- [ ] Implement the run worker: claim with `SKIP LOCKED`, sequential execution, counters, heartbeat (ADR-004).
- [ ] Implement cancellation and stale-run recovery on startup.
- [ ] Apply target credentials and `auth_mode`.
- [ ] Skip removed-operation and disallowed state-changing cases with reasons.

### Results

- [ ] Evaluate assertions (status code, header, JSON field, response schema, duration).
- [ ] Store request/assertion snapshots and results with redaction and body truncation.
- [ ] Build run start (with confirmation dialog), progress, cancel, and result inspector UI.
- [ ] Add tests: SSRF cases (localhost, private, metadata, DNS rebinding, redirects), cancellation, recovery, redaction, limits, using a controlled test API.

> [!IMPORTANT]
> **Acceptance criteria:** Users start a run that executes in the background,
> watch progress, can cancel it, and inspect persisted results; blocked
> destinations and state-changing requests are handled safely.

## Phase 7 — Regression Testing

- [ ] Implement comparison by `test_case_id` with categories from ADR-010.
- [ ] Flag definition changes using `test_case_revision`.
- [ ] Compare status codes and per-assertion outcomes; show body differences as informational.
- [ ] Build run comparison selector and comparison UI.
- [ ] Add regression comparison tests (including edited, deleted, and added cases).

> [!IMPORTANT]
> **Acceptance criteria:** Users compare two runs and understand which outcomes
> changed and whether the test definition changed.

## Phase 8 — Dashboard and Reporting

- [ ] Show project summary and recent runs.
- [ ] Show pass/fail/error/skipped counts and run history.
- [ ] Add filters and search where useful.
- [ ] Provide a readable run report page.
- [ ] Consider report export (FR-13, format to be decided).

> [!IMPORTANT]
> **Acceptance criteria:** Users understand project test health and navigate to
> detailed results.

## Phase 9 — Quality, Deployment, and Release

- [ ] Add Playwright end-to-end test for the main workflow.
- [ ] Review security (SSRF, auth, redaction) and data deletion behaviour.
- [ ] Improve error messages and empty states.
- [ ] Document self-hosted setup, configuration, upgrades, and backups.
- [ ] Build and verify production Docker images.
- [ ] Tag the first usable release.

> [!IMPORTANT]
> **Acceptance criteria:** The core workflow is tested end-to-end, documented,
> and deployable with Docker Compose.

## Later / Optional Work

- [ ] Additional target auth (OAuth, cookies), reusable environments and variables.
- [ ] Request chaining and test data setup/teardown.
- [ ] Parallel execution within a run; SSE/WebSocket progress.
- [ ] Automatic data-retention policies.
- [ ] Scheduled test runs.
- [ ] CLI runner and CI/CD integrations.
- [ ] Team collaboration and role management.
- [ ] Additional protocols or specification formats (Swagger 2.0, multi-file specs).
- [ ] Hosted/multi-tenant mode.
