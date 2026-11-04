# API Testing & Regression Platform

> Import an OpenAPI specification, generate test cases, run them against your
> API, and catch regressions between runs. Self-hosted and local-first.

**Status:** Phase 1 foundations, Docker Compose, PostgreSQL, and pre-commit are complete. GitHub Actions CI and Dependabot remain.

```mermaid
flowchart LR
    A[OpenAPI spec] --> B[Generate tests] --> C[Review] --> D[Background run] --> E[Results] --> F[Regression diff]
```

## Documentation

| Document                             | Description                                                      |
| ------------------------------------ | ---------------------------------------------------------------- |
| [PRD](docs/PRD.md)                   | Product requirements, scope, and functional requirements         |
| [Architecture](docs/ARCHITECTURE.md) | System design, run lifecycle, security boundaries, configuration |
| [Database](docs/DATABASE.md)         | Entities, relationships, and constraints                         |
| [Decisions](docs/DECISIONS.md)       | Architecture decision records (ADRs) and rationale               |
| [Development Rules](docs/RULES.md)   | Coding standards, safety rules, tooling, review checklist        |
| [Design System](docs/DESIGN.md)      | UI/UX direction, palette, components, and status labels          |
| [Tasks / Roadmap](docs/TASK.md)      | Phased implementation plan with acceptance criteria              |
| [Project Memory](docs/MEMORY.md)     | Current status, decisions summary, and open questions            |

## Stack

| Frontend                           | Backend                     | Data                                | Tooling                                                         |
| ---------------------------------- | --------------------------- | ----------------------------------- | --------------------------------------------------------------- |
| Next.js + TypeScript, Tailwind CSS | Python 3.12, FastAPI, HTTPX | PostgreSQL 16, SQLAlchemy + Alembic | Docker Compose, uv, npm, Ruff, ESLint, Prettier, GitHub Actions |

## Local Development

**Prerequisites:** Docker Desktop with Docker Compose, [uv](https://docs.astral.sh/uv/) (installs Python 3.12 automatically), and Node.js 22 with npm.

```bash
cp .env.example .env            # only if .env does not already exist
```

In Windows PowerShell, avoid overwriting an existing `.env`:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
} else {
    Write-Host "Existing .env preserved. Add or update the PostgreSQL settings from .env.example manually."
}
```

`.env.example` contains local-development PostgreSQL settings and a matching
`DATABASE_URL`. If you change the database name, user, or password, update both
the `POSTGRES_*` values and `DATABASE_URL` to match. Do not commit `.env`.
The sample URL uses `127.0.0.1` to match Compose's IPv4 loopback-only port binding.

### PostgreSQL (Docker Compose)

Compose starts PostgreSQL 16 only; run the backend and frontend locally using
the commands below. The database is published on `127.0.0.1:5432` by default
and persists in a named Docker volume.

From the repository root:

```powershell
docker compose config
docker compose up -d postgres
docker compose ps
docker compose exec postgres sh -c 'pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

Apply the current Alembic migrations:

```powershell
Set-Location backend
uv sync
uv run alembic upgrade head
Set-Location ..
```

Start the backend and frontend in separate terminals as described below. Once
the backend is running, verify its database-backed health check with:

```powershell
Invoke-RestMethod http://localhost:8000/api/v1/health
```

Stop PostgreSQL but keep its container and data:

```powershell
docker compose stop postgres
```

Stop and remove the container while preserving the database volume:

```powershell
docker compose down
```

**Warning:** to intentionally delete the database volume and all persisted
PostgreSQL data, run `docker compose down -v`. This permanently removes the
local database contents.

<table>
<tr><th>Backend (FastAPI, port 8000)</th><th>Frontend (Next.js, port 3000)</th></tr>
<tr valign="top">
<td>

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

</td>
<td>

```bash
cd frontend
npm install
npm run dev
```

</td>
</tr>
</table>

Open <http://localhost:3000>. The dashboard shows the backend status from
`GET /api/v1/health`, proxied through Next.js (`/api/*` → `BACKEND_URL`).

`BACKEND_URL` is resolved when Next.js starts, in this order: process environment,
`frontend/.env*` files, the repository-root `.env`, then the default `http://localhost:8000`.
`next build` bakes the value into the build, so rebuild after changing it for `npm run start`.
API docs: <http://localhost:8000/api/v1/docs>.

### Checks

| Area   | Backend (`backend/`)           | Frontend (`frontend/`) |
| ------ | ------------------------------ | ---------------------- |
| Lint   | `uv run ruff check .`          | `npm run lint`         |
| Format | `uv run ruff format --check .` | `npm run format:check` |
| Types  | `uv run mypy`                  | `npm run typecheck`    |
| Tests  | `uv run pytest`                | — (Vitest pending)     |
| Build  | —                              | `npm run build`        |

GitHub Actions CI and Dependabot are the remaining Phase 1 tasks.

### Pre-commit hooks

Install the hook runner with `uv`, then enable the repository hooks:

```powershell
uv tool install pre-commit
pre-commit install
```

Run all configured hooks manually:

```powershell
pre-commit run --all-files
```

The ESLint and Prettier hooks use the frontend's npm dependencies. Gitleaks uses
the official Docker hook and therefore requires Docker Desktop to be running.
