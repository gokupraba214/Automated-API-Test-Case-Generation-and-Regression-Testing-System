# Development Tasks

## Purpose

This document tracks implementation work for the API Testing & Regression
Platform. Tasks should be completed incrementally, tested, and marked complete
only after verification.

**Status legend:** `[ ]` Not started · `[x]` Completed · `[-]` In progress

## Current Focus

> [!NOTE]
> **Current phase:** Phase 1 — Project Setup\
> **Current milestone:** Create repository and establish the local development environment.\
> **Next task:** Initialise the frontend and backend projects after confirming the repository structure.

## Roadmap Overview

```mermaid
flowchart LR
    P1[1. Project Setup] --> P2[2. Auth]
    P2 --> P3[3. Projects]
    P3 --> P4[4. OpenAPI Specs]
    P4 --> P5[5. Test Generation]
    P5 --> P6[6. Execution Engine]
    P6 --> P7[7. Regression]
    P7 --> P8[8. Dashboard & Reports]
    P8 --> P9[9. Quality & Release]
```

| Phase | Name | Status | Acceptance criteria |
|-------|------|--------|---------------------|
| 1 | [Project Setup](#phase-1--project-setup) | In progress | App starts locally; frontend reaches backend health endpoint; backend connects to PostgreSQL. |
| 2 | [Authentication and Authorization](#phase-2--authentication-and-authorization) | Not started | Users can register and sign in; unauthorised users cannot access protected resources. |
| 3 | [API Project Management](#phase-3--api-project-management) | Not started | Authenticated users can manage their own API projects. |
| 4 | [OpenAPI Specification Management](#phase-4--openapi-specification-management) | Not started | Users can upload a valid spec and inspect its parsed operations. |
| 5 | [Automated Test Case Generation](#phase-5--automated-test-case-generation) | Not started | Explainable draft tests are generated and can be reviewed and managed. |
| 6 | [API Test Execution Engine](#phase-6--api-test-execution-engine) | Not started | Users can execute selected tests safely and inspect persisted results. |
| 7 | [Regression Testing](#phase-7--regression-testing) | Not started | Users can compare compatible runs and see which outcomes changed. |
| 8 | [Dashboard and Reporting](#phase-8--dashboard-and-reporting) | Not started | Users can understand project test health and navigate to detailed results. |
| 9 | [Quality, Deployment, and Release](#phase-9--quality-deployment-and-release) | Not started | Core workflow is tested, documented, and deployable. |

---

## Phase 1 — Project Setup

### Repository and tooling

- [x] Create GitHub repository.
- [x] Add the initial documentation files.
- [ ] Create frontend and backend directories.
- [ ] Add `.gitignore` and `.env.example`.
- [ ] Add a root README with setup instructions.
- [ ] Establish the initial Git branch and commit conventions.

### Frontend

- [ ] Initialise Next.js with TypeScript.
- [ ] Configure Tailwind CSS.
- [ ] Create the application layout.
- [ ] Add basic navigation and placeholder dashboard.
- [ ] Configure environment-based backend API URL.

### Backend

- [ ] Create Python virtual environment.
- [ ] Initialise FastAPI application.
- [ ] Add health-check endpoint.
- [ ] Configure settings and environment variables.
- [ ] Add initial backend tests.

### Database and local environment

- [ ] Set up PostgreSQL.
- [ ] Configure SQLAlchemy.
- [ ] Configure Alembic migrations.
- [ ] Add Docker Compose for local services if appropriate.
- [ ] Verify frontend, backend, and database can run together.

> [!IMPORTANT]
> **Acceptance criteria:** The application starts locally, the frontend can
> reach the backend health endpoint, and the backend can connect to PostgreSQL.

## Phase 2 — Authentication and Authorization

- [ ] Design the user model.
- [ ] Implement registration.
- [ ] Implement password hashing.
- [ ] Implement login and logout/session handling.
- [ ] Add protected backend routes.
- [ ] Add frontend authentication screens.
- [ ] Add frontend route protection.
- [ ] Enforce resource ownership on backend endpoints.
- [ ] Test invalid credentials and unauthorized access.

> [!IMPORTANT]
> **Acceptance criteria:** A user can register and sign in, and protected
> resources cannot be accessed by unauthorised users.

## Phase 3 — API Project Management

- [ ] Design the API project model.
- [ ] Implement create/list/view/update/delete endpoints.
- [ ] Associate projects with their owner.
- [ ] Build project list UI.
- [ ] Build create/edit project UI.
- [ ] Build project overview page.
- [ ] Add validation and ownership tests.

> [!IMPORTANT]
> **Acceptance criteria:** Authenticated users can manage their own API
> projects.

## Phase 4 — OpenAPI Specification Management

- [ ] Define supported OpenAPI 3.x versions.
- [ ] Implement JSON and YAML upload.
- [ ] Enforce file-size and content validation.
- [ ] Parse specification metadata.
- [ ] Extract paths and operations.
- [ ] Extract parameters, request bodies, schemas, and responses.
- [ ] Store specification versions and metadata.
- [ ] Display operations in the frontend.
- [ ] Add valid, invalid, and edge-case parser tests.

> [!IMPORTANT]
> **Acceptance criteria:** A user can upload a valid specification and inspect
> its parsed operations.

## Phase 5 — Automated Test Case Generation

- [ ] Define the test case data model.
- [ ] Design a generator interface.
- [ ] Generate valid positive cases from examples and schemas.
- [ ] Generate missing-required-field cases.
- [ ] Generate invalid-type and format cases.
- [ ] Generate boundary cases from defined constraints.
- [ ] Store generated test cases.
- [ ] Build test case list and detail views.
- [ ] Allow users to edit, enable, disable, and delete cases.
- [ ] Add generator unit tests.

> [!IMPORTANT]
> **Acceptance criteria:** The system generates explainable draft tests from a
> specification, and users can review and manage them.

## Phase 6 — API Test Execution Engine

- [ ] Define test run and test result models.
- [ ] Implement HTTP request construction.
- [ ] Implement HTTPX execution.
- [ ] Add request timeout and response-size limits.
- [ ] Implement status-code assertions.
- [ ] Implement response schema and other configured assertions.
- [ ] Record duration and execution outcome.
- [ ] Redact secrets from logs and stored data.
- [ ] Add destination validation and SSRF protections.
- [ ] Build run initiation and result views.
- [ ] Add execution service tests using controlled test APIs.

> [!IMPORTANT]
> **Acceptance criteria:** Users can execute selected tests safely and inspect
> persisted results.

## Phase 7 — Regression Testing

- [ ] Define run comparison rules.
- [ ] Match comparable tests across runs.
- [ ] Identify pass-to-fail and fail-to-pass changes.
- [ ] Compare configured response assertions.
- [ ] Show added, removed, and changed tests where identifiable.
- [ ] Build comparison UI.
- [ ] Add regression comparison tests.

> [!IMPORTANT]
> **Acceptance criteria:** Users can compare compatible runs and understand
> which test outcomes changed.

## Phase 8 — Dashboard and Reporting

- [ ] Show project summary.
- [ ] Show recent test runs.
- [ ] Show pass/fail/error counts.
- [ ] Show run history.
- [ ] Add filters and search where useful.
- [ ] Provide a readable test report.
- [ ] Consider report export.

> [!IMPORTANT]
> **Acceptance criteria:** Users can understand project test health and
> navigate to detailed results.

## Phase 9 — Quality, Deployment, and Release

- [ ] Run frontend and backend test suites.
- [ ] Add integration tests for the main workflow.
- [ ] Review security and data-retention behaviour.
- [ ] Improve error messages and empty states.
- [ ] Document local setup and configuration.
- [ ] Prepare production environment configuration.
- [ ] Build and verify Docker images if used.
- [ ] Deploy a test/staging version.
- [ ] Tag the first usable release.

> [!IMPORTANT]
> **Acceptance criteria:** The core workflow is tested, documented, and
> deployable.

## Later / Optional Work

- [ ] Target API authentication profiles.
- [ ] Reusable environments and variables.
- [ ] Background execution and cancellation.
- [ ] Scheduled test runs.
- [ ] CLI runner.
- [ ] CI/CD integrations.
- [ ] Team collaboration and role management.
- [ ] Additional protocols or specification formats.
