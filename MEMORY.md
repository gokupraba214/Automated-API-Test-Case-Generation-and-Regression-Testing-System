# Project Memory

## 1. Project Identity

**Working name:** API Testing & Regression Platform\
**Project type:** Personal software development project\
**Primary purpose:** Import OpenAPI specifications, generate API test
cases, execute tests, retain results, and identify regressions between
runs.

This is a practical software product, not an academic FYP deliverable.
Prioritise working software and maintainable implementation over
academic report writing.

## 2. Product Scope

The initial product focuses on:

1.  User authentication.
2.  API project management.
3.  OpenAPI 3.x JSON/YAML import and parsing.
4.  Specification-driven test case generation.
5.  Test case review and management.
6.  HTTP API test execution.
7.  Test run history and result storage.
8.  Regression comparison.
9.  Dashboard and reporting.

Initial scope excludes load testing, browser testing, GraphQL/gRPC,
AI-generated tests, and advanced CI/CD orchestration.

## 3. Proposed Technology Stack

These choices are initial proposals and should be confirmed during
setup.

-   Frontend: Next.js + TypeScript.
-   Styling: Tailwind CSS.
-   Backend: Python + FastAPI.
-   Database: PostgreSQL.
-   ORM: SQLAlchemy.
-   Migrations: Alembic.
-   HTTP client: HTTPX.
-   Local environment: Docker Compose where useful.

## 4. Important Engineering Decisions

-   Keep frontend and backend as separate applications.
-   Keep route handlers thin and put business logic in services.
-   Separate specification parsing, test generation, execution, and
    regression comparison.
-   Generate initial tests deterministically from specification data; do
    not introduce AI/ML without a clear product reason.
-   Let users review generated tests before execution.
-   Persist test runs and individual results.
-   Apply strict outbound-request safeguards to reduce SSRF risk.
-   Never commit secrets or real `.env` files.
-   Use database migrations for schema changes.
-   Build incrementally and verify each milestone.

## 5. Current Status

**Overall status:** Planning / repository setup\
**Current phase:** Phase 1 --- Project Setup

### Completed

-   [x] Initial product direction agreed.
-   [x] Initial PRD prepared.
-   [x] Initial architecture proposal prepared.
-   [x] Development rules prepared.
-   [x] UI/UX design direction prepared.
-   [x] Development roadmap prepared.
-   [x] Initial project memory prepared.

### In Progress

-   [ ] GitHub repository creation by project owner.
-   [ ] Confirm technology stack and repository setup.
-   [ ] Initialise frontend and backend applications.

### Not Yet Started

-   Authentication implementation.
-   API project management.
-   OpenAPI import and parsing.
-   Test case generation.
-   Test execution.
-   Regression comparison.
-   Dashboard and reporting.

## 6. Current Folder Structure

The intended root structure is:

``` text
api-testing-platform/
├── frontend/
├── backend/
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── RULES.md
│   ├── DESIGN.md
│   ├── TASK.md
│   └── MEMORY.md
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

Create implementation directories as they become necessary rather than
creating empty folders for every future feature.

## 7. Known Open Decisions

-   Confirm exact Next.js and Python versions.
-   Confirm package manager and dependency management approach.
-   Decide whether authentication uses secure cookie sessions or bearer
    tokens.
-   Decide how uploaded specification files and versions are stored.
-   Decide when background execution becomes necessary.
-   Define supported OpenAPI 3.x versions and reference resolution
    behaviour.
-   Define safe target-host allowlisting and outbound network policy.
-   Decide response-body retention and redaction defaults.

Record significant decisions here when they are made.

## 8. Working Agreement for AI-Assisted Development

-   Read this file and the relevant project documents before making
    significant changes.
-   Inspect the current repository before editing files.
-   Do not assume a task has been completed unless verified.
-   Make focused changes and explain important trade-offs.
-   Run relevant checks and report their actual outcomes.
-   Update `TASK.md` and this file after meaningful progress.
-   Ask before making major changes to the agreed architecture or
    product scope.

## 9. Next Session Starting Point

1.  Confirm the GitHub repository has been created.
2.  Place these documents under the repository's `docs/` directory.
3.  Confirm the proposed technology stack.
4.  Initialise Next.js and FastAPI.
5.  Connect the backend to PostgreSQL.
6.  Verify the frontend-to-backend health-check flow.
