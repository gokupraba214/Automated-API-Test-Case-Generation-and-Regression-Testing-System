# API Testing & Regression Platform

> Import an OpenAPI specification, generate test cases, run them against your
> API, and catch regressions between runs.

**Status:** Planning — Phase 1 (Project Setup). No application code yet.

```mermaid
flowchart LR
    A[OpenAPI spec] --> B[Generate tests] --> C[Review] --> D[Execute] --> E[Results] --> F[Regression diff]
```

## Documentation

| Document | Description |
|----------|-------------|
| [PRD](docs/PRD.md) | Product requirements, scope, and functional requirements |
| [Architecture](docs/ARCHITECTURE.md) | System design, components, data flow, and security boundaries |
| [Development Rules](docs/RULES.md) | Coding standards, naming, safety rules, and review checklist |
| [Design System](docs/DESIGN.md) | UI/UX direction, palette, components, and status labels |
| [Tasks / Roadmap](docs/TASK.md) | Phased implementation plan with acceptance criteria |
| [Project Memory](docs/MEMORY.md) | Current status, decisions, and open questions |

## Proposed Stack

| Frontend | Backend | Data | Tooling |
|----------|---------|------|---------|
| Next.js + TypeScript, Tailwind CSS | Python + FastAPI, HTTPX | PostgreSQL, SQLAlchemy + Alembic | Docker Compose |

Setup instructions will be added once the frontend and backend are initialised.
