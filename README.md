# API Testing & Regression Platform

> Import an OpenAPI specification, generate test cases, run them against your
> API, and catch regressions between runs. Self-hosted and local-first.

**Status:** Planning — documentation revised; Phase 1 (Project Setup) next. No application code yet.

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

Setup instructions will be added once the frontend and backend are initialised.
