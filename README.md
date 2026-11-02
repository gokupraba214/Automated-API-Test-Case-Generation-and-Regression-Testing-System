# API Testing & Regression Platform

> Import an OpenAPI specification, generate test cases, run them against your
> API, and catch regressions between runs. Self-hosted and local-first.

**Status:** Phase 1 (Project Setup) in progress — backend and frontend foundations are in place.

```mermaid
flowchart LR
    A[OpenAPI spec] --> B[Generate tests] --> C[Review] --> D[Background run] --> E[Results] --> F[Regression diff]
```

## Documentation

| Document | Description |
|----------|-------------|
| [PRD](docs/PRD.md) | Product requirements, scope, and functional requirements |
| [Architecture](docs/ARCHITECTURE.md) | System design, run lifecycle, security boundaries, configuration |
| [Database](docs/DATABASE.md) | Entities, relationships, and constraints |
| [Decisions](docs/DECISIONS.md) | Architecture decision records (ADRs) and rationale |
| [Development Rules](docs/RULES.md) | Coding standards, safety rules, tooling, review checklist |
| [Design System](docs/DESIGN.md) | UI/UX direction, palette, components, and status labels |
| [Tasks / Roadmap](docs/TASK.md) | Phased implementation plan with acceptance criteria |
| [Project Memory](docs/MEMORY.md) | Current status, decisions summary, and open questions |

## Stack

| Frontend | Backend | Data | Tooling |
|----------|---------|------|---------|
| Next.js + TypeScript, Tailwind CSS | Python 3.12, FastAPI, HTTPX | PostgreSQL 16, SQLAlchemy + Alembic | Docker Compose, uv, npm, Ruff, ESLint, Prettier, GitHub Actions |

## Local Development

**Prerequisites:** [uv](https://docs.astral.sh/uv/) (installs Python 3.12 automatically) and Node.js 22 with npm.

```bash
cp .env.example .env            # adjust values; never commit .env
```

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

| Area | Backend (`backend/`) | Frontend (`frontend/`) |
|------|----------------------|------------------------|
| Lint | `uv run ruff check .` | `npm run lint` |
| Format | `uv run ruff format --check .` | `npm run format:check` |
| Types | `uv run mypy` | `npm run typecheck` |
| Tests | `uv run pytest` | — (Vitest pending) |
| Build | — | `npm run build` |

Docker Compose, PostgreSQL, pre-commit, and CI are added in the remaining Phase 1 tasks.
