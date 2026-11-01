# Project Memory

> [!NOTE]
> Living context file for humans and AI assistants. Update it after meaningful
> milestones and when significant decisions are made.

## 1. Project Identity

| | |
|---|---|
| **Working name** | API Testing & Regression Platform |
| **Repository** | `gokupraba214/Automated-API-Test-Case-Generation-and-Regression-Testing-System` (also referred to as `api-testing-platform`) |
| **Project type** | Personal software development project |
| **Deployment** | Self-hosted, local-first (Docker Compose) |
| **Primary purpose** | Import OpenAPI specifications, generate API test cases, execute tests, retain results, and identify regressions between runs. |

This is a practical software product, not an academic FYP deliverable.
Prioritise working software and maintainable implementation over academic report
writing.

## 2. Documentation Map

| Document | Use it for |
|----------|-----------|
| [PRD.md](PRD.md) | What to build and what is out of scope |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Components, run lifecycle, security, configuration |
| [DATABASE.md](DATABASE.md) | Tables, relationships, constraints |
| [DECISIONS.md](DECISIONS.md) | Why things are the way they are (ADRs) |
| [RULES.md](RULES.md) | Coding standards, safety rules, tooling |
| [DESIGN.md](DESIGN.md) | UI direction and status labels |
| [TASK.md](TASK.md) | Roadmap and current tasks |

## 3. Product Scope

| In scope (initial) | Excluded (initial) |
|--------------------|--------------------|
| Authentication (cookie sessions) | Hosted / multi-tenant mode |
| Projects with target authorisation and safety settings | Load and browser testing |
| Bearer token and custom header target auth | OAuth / cookie target auth, environments, variables |
| OpenAPI 3.0/3.1 single-file import with versioning and stale detection | Swagger 2.0, remote `$ref`s |
| Deterministic test generation and management | AI-generated tests, request chaining |
| Background execution with progress and cancellation | Parallel requests within a run, Celery/Redis |
| Result snapshots and regression comparison | Scheduled runs, CLI, CI/CD integration |
| Dashboard and run reports | Team collaboration |

## 4. Technology Stack

| Layer | Choice |
|-------|--------|
| Frontend | Next.js (App Router) + TypeScript, Node.js 22 LTS, npm |
| Styling | Tailwind CSS |
| Backend | Python 3.12 + FastAPI + Pydantic v2, `uv` |
| Database | PostgreSQL 16 |
| ORM / migrations | SQLAlchemy 2.x / Alembic |
| HTTP client | HTTPX behind a safe HTTP client |
| Tooling | Ruff, mypy, pytest, ESLint, Prettier, Vitest, pre-commit, GitHub Actions |
| Local environment | Docker Compose (postgres, backend, frontend) |

## 5. Key Decisions (summary)

Full rationale in [DECISIONS.md](DECISIONS.md).

| ADR | Decision |
|-----|----------|
| 001 | Self-hosted, local-first; operator controls network policy |
| 003 | Same-origin cookie sessions via Next.js `/api` rewrite; Argon2id; DB sessions |
| 004 | Background runs via a DB-backed queue and in-process worker; polling progress; cooperative cancellation |
| 005 | Bearer token + custom headers per project, Fernet-encrypted, write-only |
| 006 | Safe HTTP client: localhost/private blocked unless enabled; metadata always blocked; IP pinning; redirect checks |
| 007 | State-changing methods skipped unless allowed; run confirmation; generated `DELETE` disabled |
| 008 | OpenAPI 3.0/3.1 single file, local `$ref` only, stored in PostgreSQL |
| 009 | Spec versions with operation keys and fingerprints; changed → stale (runnable), removed → stale (skipped) |
| 010 | Test case UUID is identity; `revision` + result snapshots; `generation_key` for idempotent regeneration |
| 011–013 | Assertion types, status vocabulary, limits and retention |
| 014–017 | Tooling/CI, generated TS client, pytest naming, `/api/v1` + error format |

## 6. Current Status

**Overall status:** Planning complete; implementation not started\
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

</td>
<td>

- [ ] Initialise backend and frontend
- [ ] Tooling, pre-commit, and CI
- [ ] Docker Compose and health check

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

| # | Question | Notes |
|---|----------|-------|
| 1 | Exact patch versions of dependencies | Pin during Phase 1 |
| 2 | Final OpenAPI validation library | Confirm in Phase 4 (ADR-008) |
| 3 | Report export format (FR-13) | HTML, JSON, or both — decide in Phase 8 |
| 4 | Encryption key rotation for target credentials | Needed before first release |
| 5 | Whether to cache comparison results (`run_comparisons`) | Computed on request in v1 |
| 6 | Project licence (open source or private) | Owner decision |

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

1. Read `TASK.md` Phase 1.
2. Initialise the backend with `uv` and FastAPI; add the health endpoint.
3. Initialise the frontend with Next.js and the `/api` rewrite.
4. Add Docker Compose, `.env.example`, pre-commit, and CI.
5. Verify the frontend-to-backend health-check flow.
