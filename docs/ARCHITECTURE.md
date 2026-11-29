# Architecture

> [!NOTE]
> Decisions referenced as `ADR-NNN` are recorded in [DECISIONS.md](DECISIONS.md).
> The database schema is described in [DATABASE.md](DATABASE.md).

## Contents

1. [Overview](#1-overview)
2. [Deployment Model](#2-deployment-model)
3. [High-Level Architecture](#3-high-level-architecture)
4. [Main Backend Components](#4-main-backend-components)
5. [Test Run Lifecycle](#5-test-run-lifecycle)
6. [Specification Versioning and Test Identity](#6-specification-versioning-and-test-identity)
7. [Frontend Structure](#7-frontend-structure)
8. [Repository Structure](#8-repository-structure)
9. [Data Flow](#9-data-flow)
10. [Security and Execution Boundaries](#10-security-and-execution-boundaries)
11. [Configuration](#11-configuration)
12. [Development Tooling and CI](#12-development-tooling-and-ci)

---

## 1. Overview

The application uses a separated frontend/backend architecture. The frontend
provides the user interface. The backend exposes a versioned REST API
(`/api/v1`) and coordinates specification parsing, test generation, background
test execution, persistence, and regression comparison.

| Layer                 | Technology                                        | Responsibility                         |
| --------------------- | ------------------------------------------------- | -------------------------------------- |
| Frontend              | Next.js (App Router) + TypeScript, Node.js 22 LTS | Web application and user interface     |
| Styling               | Tailwind CSS                                      | Layout and visual styling              |
| Backend               | Python 3.12 + FastAPI + Pydantic v2               | REST API, services, and run worker     |
| Database              | PostgreSQL 16                                     | Persistent data and the run queue      |
| ORM / migrations      | SQLAlchemy 2.x + Alembic                          | Data access and schema migrations      |
| HTTP client           | HTTPX (wrapped by a safe client)                  | Requests to target APIs                |
| Specification parsing | `openapi-spec-validator` (confirmed in Phase 4)   | Validate OpenAPI 3.0/3.1 documents     |
| Secrets               | `cryptography` (Fernet)                           | Encrypt target credentials at rest     |
| Local services        | Docker Compose                                    | Self-hosted deployment and development |

See ADR-002 for versions and package managers.

## 2. Deployment Model

The initial release is **self-hosted and local-first** (ADR-001). Docker Compose
runs three services; there is no Redis, Celery, or object storage.

```mermaid
flowchart LR
    subgraph Host[User machine or server]
        subgraph Compose[Docker Compose]
            FE[frontend<br/>Next.js :3000]
            BE[backend<br/>FastAPI + run worker :8000]
            DB[(postgres :5432)]
        end
    end
    User([Browser]) --> FE
    FE -- "/api/* (rewrite)" --> BE
    BE --> DB
    BE -- "safe HTTP client" --> T[(Target APIs<br/>local, internal, or public)]
```

- The browser only talks to the frontend origin; Next.js rewrites `/api/*` to the
  backend, so no CORS configuration is needed (ADR-003).
- The run worker runs inside the backend process by default and can be started
  as a separate process later without code changes (ADR-004).
- Production-style hardening (TLS termination, backups) is documented in Phase 9.

## 3. High-Level Architecture

```mermaid
flowchart TD
    Browser([Browser]) --> FE[Next.js Frontend]
    FE -- "HTTPS / REST /api/v1" --> API

    subgraph Backend[FastAPI Backend]
        API[API Layer] --> AUTH[Auth Service]
        API --> PROJ[Project Service]
        API --> SPEC[Specification Service]
        API --> GEN[Test Generation Service]
        API --> RUNS[Run Service]
        API --> REG[Regression Service]
        SPEC --> PARSER[OpenAPI Parser]
        PROJ --> SECRETS[Secret Store]
        WORKER[Run Worker] --> EXEC[Execution Service]
        EXEC --> SAFE[Safe HTTP Client<br/>network policy]
        EXEC --> SECRETS
    end

    RUNS -. "queue (test_runs)" .-> DB
    WORKER -. "claim queued runs" .-> DB
    Backend --> DB[(PostgreSQL)]
    SAFE -- HTTPX --> TARGET[(Target APIs)]
```

## 4. Main Backend Components

| Component                   | Responsibilities                                                                                                                                                                                                               |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **API Layer**               | Routes and Pydantic schemas under `/api/v1` · session authentication and ownership checks · consistent error format (ADR-017) · delegates to services.                                                                         |
| **Auth Service**            | Registration (can be disabled), login, logout · Argon2id hashing · revocable DB-backed sessions · failed-login lockout (ADR-003).                                                                                              |
| **Project Service**         | Projects, base URL validation, target authorisation confirmation, safety settings · ownership scoping.                                                                                                                         |
| **Secret Store**            | Encrypts and decrypts target credentials (Fernet, `SECRET_ENCRYPTION_KEY`) · never returns plain values to the API (ADR-005).                                                                                                  |
| **Specification Service**   | Upload limits · OpenAPI 3.0/3.1 validation · local `$ref` resolution only · version creation, duplicate detection, operation extraction and fingerprinting · change summary and stale marking (ADR-008, ADR-009).              |
| **Test Generation Service** | Deterministic generators (valid, missing required, invalid type, boundary, unauthenticated) · `generation_key`, `generation_reason`, expected assertions · needs-input detection · idempotent regeneration (ADR-010, ADR-011). |
| **Run Service**             | Validates run requests (authorisation confirmed, state-changing confirmation, limits) · creates queued runs · exposes progress and cancellation (ADR-004, ADR-007).                                                            |
| **Run Worker**              | Claims queued runs with `FOR UPDATE SKIP LOCKED` · executes cases sequentially · updates counters and heartbeat · honours cancellation · recovers interrupted runs.                                                            |
| **Execution Service**       | Builds requests from test cases and credentials · evaluates assertions · writes results with request/assertion snapshots and redaction.                                                                                        |
| **Safe HTTP Client**        | Scheme, DNS, and IP validation · IP pinning · manual redirect validation · timeouts and response size limits (ADR-006, ADR-013).                                                                                               |
| **Regression Service**      | Matches results by `test_case_id` · classifies regression/fixed/still failing/unchanged/added/removed/skipped · flags definition changes (ADR-010).                                                                            |

## 5. Test Run Lifecycle

```mermaid
stateDiagram-v2
    [*] --> queued: POST /runs
    queued --> running: worker claims run
    queued --> cancelled: cancel before start
    running --> completed: all cases finished
    running --> cancelled: cancel requested
    running --> failed: worker crash / interrupted
    completed --> [*]
    cancelled --> [*]
    failed --> [*]
```

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant API as Run Service
    participant DB as PostgreSQL
    participant W as Run Worker
    participant T as Target API

    User->>FE: Start run (confirm state-changing if needed)
    FE->>API: POST /api/v1/projects/{id}/runs
    API->>DB: INSERT test_runs (queued)
    API-->>FE: 202 Accepted + run id
    loop every ~2 s while active
        FE->>API: GET /api/v1/runs/{id}
        API-->>FE: status + counters
    end
    W->>DB: claim queued run (SKIP LOCKED)
    loop each enabled test case
        W->>DB: check cancel_requested_at
        W->>T: request via safe HTTP client
        T-->>W: response
        W->>DB: INSERT test_results + update counters/heartbeat
    end
    User->>FE: Cancel (optional)
    FE->>API: POST /api/v1/runs/{id}/cancel
    API->>DB: set cancel_requested_at
    W->>DB: remaining cases skipped, status cancelled
```

## 6. Specification Versioning and Test Identity

```mermaid
flowchart LR
    U[Upload v2] --> V{Valid & not duplicate?}
    V -- no --> E[Reject with errors]
    V -- yes --> S[Store version, extract operations, fingerprint]
    S --> D[Diff against previous active version]
    D --> C1[Unchanged ops: no change]
    D --> C2[Changed ops: tests stale - still runnable]
    D --> C3[Removed ops: tests stale - skipped]
    D --> C4[Added ops: available for generation]
```

- **Operation key:** `METHOD` + normalised path template, for example `GET /users/{}`.
- **Fingerprint:** SHA-256 of the operation's resolved definition.
- **Test identity:** the test case UUID; `revision` increments on definition changes.
- **Snapshots:** each result stores the executed request (redacted) and assertions,
  so comparisons stay correct even after test cases are edited or deleted.

Details: ADR-009, ADR-010, and [DATABASE.md](DATABASE.md).

## 7. Frontend Structure

The frontend is organised **by feature**:

| Feature area           | Purpose                                                                |
| ---------------------- | ---------------------------------------------------------------------- |
| Authentication         | Sign-in, registration, session handling                                |
| Dashboard              | Recent runs and overall health                                         |
| API projects           | Project list, details, target authorisation, safety settings           |
| Target authentication  | Bearer token and custom headers (masked)                               |
| Specifications         | Upload, version history, change summary, operation browsing            |
| Test cases             | Review, edit, enable/disable, stale and needs-input states, regenerate |
| Test runs              | Start (with confirmation), progress, cancel, result inspection         |
| Regression comparisons | Run-to-run diffs                                                       |
| Shared UI components   | Reusable building blocks                                               |

The API client uses TypeScript types generated from the backend's OpenAPI
document (ADR-015), so contracts are not duplicated in components.

## 8. Repository Structure

```text
<repository root>/
├── .github/
│   ├── workflows/ci.yml
│   └── dependabot.yml
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/{ui,layout}/
│   │   ├── features/
│   │   │   ├── auth/  projects/  specifications/
│   │   │   ├── test-cases/  test-runs/  regressions/
│   │   └── lib/api/          # generated types + typed client
│   ├── package.json
│   └── package-lock.json
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── core/             # settings, security, logging
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── specifications/  generation/
│   │   │   ├── execution/       regression/
│   │   ├── worker/           # run worker loop
│   │   └── main.py
│   ├── migrations/           # Alembic
│   ├── tests/
│   ├── pyproject.toml
│   └── uv.lock
├── docs/
│   ├── PRD.md  ARCHITECTURE.md  DATABASE.md  DECISIONS.md
│   ├── RULES.md  DESIGN.md  TASK.md  MEMORY.md
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── docker-compose.yml
└── README.md
```

> [!TIP]
> Create directories when their implementation is needed; avoid empty
> abstractions.

## 9. Data Flow

1. A user creates a project, sets the base URL, and confirms they are authorised to test it.
2. The user optionally configures a Bearer token and custom headers.
3. The user uploads an OpenAPI document; the backend validates it, stores a new version, and marks affected tests stale.
4. The user generates test cases and reviews, edits, or completes them.
5. The user starts a run; the backend queues it and returns immediately.
6. The worker executes enabled cases through the safe HTTP client and stores results with snapshots.
7. The frontend polls progress; the user can cancel.
8. The user compares two runs; the regression service returns a classified change summary.

## 10. Security and Execution Boundaries

> [!WARNING]
> Testing arbitrary URLs creates **server-side request forgery (SSRF)** risk.
> All outbound requests go through the safe HTTP client (ADR-006).

| Control                | Behaviour                                                                          |
| ---------------------- | ---------------------------------------------------------------------------------- |
| Localhost              | Blocked unless `ALLOW_LOCALHOST_TARGETS=true`                                      |
| Private networks       | Blocked unless `ALLOW_PRIVATE_NETWORK_TARGETS=true`                                |
| Host allowlist         | Optional `TARGET_HOST_ALLOWLIST` restricts targets to listed hosts                 |
| Always blocked         | Link-local / cloud metadata, unspecified, multicast, non-HTTP(S) schemes           |
| DNS rebinding          | All resolved IPs validated; connection pinned to a validated IP                    |
| Redirects              | Followed manually (max 5); each destination re-validated                           |
| Target authorisation   | Owner confirms authorisation before the first run                                  |
| State-changing methods | Skipped unless the project allows them; run start requires confirmation (ADR-007)  |
| Limits                 | Timeouts, response read limit, stored body limit, tests per run (ADR-013)          |
| Specifications         | Never executed; local `$ref` only; safe YAML loading; size limits (ADR-008)        |
| Credentials            | Encrypted at rest, write-only in the API, redacted in snapshots and logs (ADR-005) |
| Application auth       | Revocable cookie sessions, CSRF header, login lockout (ADR-003)                    |

## 11. Configuration

All configuration uses environment variables documented in `.env.example`.

| Variable                                              | Purpose                           | Default             |
| ----------------------------------------------------- | --------------------------------- | ------------------- |
| `DATABASE_URL`                                        | PostgreSQL connection             | —                   |
| `SECRET_ENCRYPTION_KEY`                               | Fernet key for target credentials | — (required)        |
| `SECRET_HEADERS`                                      | Comma-separated additional header names to redact from logs | empty |
| `SESSION_TTL_HOURS`                                   | Session lifetime                  | `168`               |
| `REGISTRATION_ENABLED`                                | Allow new accounts                | `true`              |
| `ALLOW_LOCALHOST_TARGETS`                             | Allow loopback targets            | `false`             |
| `ALLOW_PRIVATE_NETWORK_TARGETS`                       | Allow private-range targets       | `false`             |
| `TARGET_HOST_ALLOWLIST`                               | Comma-separated allowed hosts     | empty               |
| `MAX_CONCURRENT_RUNS`                                 | Runs executed at the same time    | `1`                 |
| `MAX_TESTS_PER_RUN`                                   | Upper limit per run               | `500`               |
| `REQUEST_TIMEOUT_SECONDS` / `CONNECT_TIMEOUT_SECONDS` | Default timeouts                  | `10` / `5`          |
| `MAX_RESPONSE_BYTES` / `MAX_STORED_RESPONSE_BYTES`    | Response limits                   | `1048576` / `65536` |
| `MAX_SPEC_BYTES`                                      | Upload limit                      | `5242880`           |

> [!IMPORTANT]
> In Docker, `localhost` inside the backend container is the container itself.
> To test an API on the host machine, use `host.docker.internal` and set
> `ALLOW_PRIVATE_NETWORK_TARGETS=true`.

## 12. Development Tooling and CI

| Area          | Backend                             | Frontend                                              |
| ------------- | ----------------------------------- | ----------------------------------------------------- |
| Packages      | `uv`                                | npm                                                   |
| Lint / format | Ruff                                | ESLint + Prettier                                     |
| Types         | mypy                                | `tsc --noEmit`                                        |
| Tests         | pytest (current tests use SQLite fixtures) | Vitest + React Testing Library; Playwright in Phase 9 |

- **pre-commit** runs formatters, linters, file checks, and gitleaks.
- **GitHub Actions** (`.github/workflows/ci.yml`) runs backend and frontend jobs on
  pull requests and pushes to `main`. The current workflow checks backend
  dependencies, Ruff, mypy, and pytest, and frontend dependencies, ESLint,
  TypeScript, Prettier, and `next build`. The CI migration check and generated
  API-types freshness check remain Phase 1 tasks; see [TASK.md](TASK.md).
- Execution tests use a controlled test API started inside the test suite with
  localhost targets enabled for tests only.

See ADR-014 to ADR-016.
