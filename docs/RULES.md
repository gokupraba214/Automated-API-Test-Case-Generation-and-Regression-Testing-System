# Development Rules

## Contents

1. [General Principles](#1-general-principles)
2. [Technology Standards](#2-technology-standards)
3. [Naming Conventions](#3-naming-conventions)
4. [API Development Standards](#4-api-development-standards)
5. [Test Execution Safety Rules](#5-test-execution-safety-rules)
6. [Error Handling and Logging](#6-error-handling-and-logging)
7. [Git and Commit Standards](#7-git-and-commit-standards)
8. [Code Review Checklist](#8-code-review-checklist)
9. [AI-Assisted Development Rules](#9-ai-assisted-development-rules)

---

## 1. General Principles

1. Prefer simple, readable, maintainable solutions.
2. Build only what is required by the current task.
3. Keep business logic out of route handlers and UI components where practical.
4. Separate concerns between frontend, backend, database, and testing services.
5. Validate inputs at system boundaries.
6. Handle errors explicitly; do not silently ignore failures.
7. Never commit credentials, tokens, private keys, or real environment files.
8. Update relevant documentation when behaviour or architecture changes.
9. Add tests for important business logic and bug fixes.
10. Avoid premature abstraction and unnecessary dependencies.

## 2. Technology Standards

<table>
<tr><th>Frontend</th><th>Backend</th><th>Database</th></tr>
<tr valign="top">
<td>

- Use Next.js with TypeScript.
- Prefer function components and hooks.
- Define explicit types for API data and component props.
- Keep reusable UI components in the shared component area.
- Keep feature-specific logic inside its feature directory.
- Use a consistent API client rather than scattering raw `fetch` calls.
- Handle loading, empty, success, and error states.
- Do not put secrets in client-side environment variables.

</td>
<td>

- Use FastAPI with Python type hints.
- Use Pydantic schemas for request and response validation.
- Keep route handlers thin; delegate business logic to services.
- Use SQLAlchemy for database access and Alembic for migrations.
- Use HTTPX for outbound API requests.
- Use environment variables for configuration.
- Return consistent HTTP status codes and error structures.
- Do not expose stack traces or internal secrets to clients.

</td>
<td>

- Use PostgreSQL.
- Use clear, consistent `snake_case` names.
- Define primary keys, foreign keys, uniqueness, and indexes deliberately.
- Add timestamps where useful (`created_at`, `updated_at`).
- Use migrations for every schema change.
- Avoid storing duplicate derived data unless there is a clear reason.
- Consider deletion and retention behaviour for test runs and response data.

</td>
</tr>
</table>

## 3. Naming Conventions

| Item | Convention | Example |
|------|------------|---------|
| Python files | `snake_case` | `test_execution.py` |
| Python functions | `snake_case` | `create_project()` |
| Python classes | `PascalCase` | `TestRunService` |
| TypeScript variables | `camelCase` | `projectId` |
| React components | `PascalCase` | `ProjectCard.tsx` |
| Database tables/columns | `snake_case` | `test_results` |
| Environment variables | `UPPER_SNAKE_CASE` | `DATABASE_URL` |
| Constants | `UPPER_SNAKE_CASE` | `DEFAULT_TIMEOUT` |

Use names that communicate intent. Avoid unexplained abbreviations.

## 4. API Development Standards

- Use resource-oriented REST endpoints.
- Version the public API when a stable contract is introduced (for example, `/api/v1`).
- Use plural resource names where appropriate.
- Validate path, query, and body inputs.
- Return consistent error responses.
- Document important request and response schemas.
- Enforce ownership and authorization on protected resources.
- Avoid returning sensitive fields.

## 5. Test Execution Safety Rules

> [!WARNING]
> These rules protect both users and third-party systems. They are mandatory for
> the execution engine.

| Area | Rule |
|------|------|
| Authorisation | Only test systems the user is authorised to test. |
| Timeouts | Apply a default request timeout and configurable upper limit. |
| Limits | Limit response size and the number of requests per run. |
| Destinations | Restrict private, loopback, link-local, and metadata destinations by default. |
| DNS / redirects | Re-check destination IPs after DNS resolution and redirects. Do not follow redirects to blocked destinations. |
| Uploaded content | Never execute scripts or code contained in an uploaded specification. |
| Secrets | Redact authorization headers, cookies, tokens, and configured secrets. |
| Logging | Avoid logging full sensitive request or response bodies. |
| Cancellation | Provide a clear way to cancel long-running executions when supported. |

## 6. Error Handling and Logging

- Use structured logs with useful context such as project ID, run ID, and operation ID.
- Never log passwords, access tokens, API keys, or unredacted secrets.
- Distinguish **validation failures**, **network errors**, **timeouts**, **assertion failures**, and **internal errors**.
- Give users actionable error messages without exposing internal implementation details.
- Preserve enough diagnostic information for debugging.

## 7. Git and Commit Standards

Use descriptive commit messages. Suggested format:

| Prefix | Example |
|--------|---------|
| `feat:` | `feat: add OpenAPI specification upload` |
| `fix:` | `fix: handle invalid YAML specification` |
| `refactor:` | `refactor: separate test execution service` |
| `docs:` | `docs: update architecture decisions` |
| `test:` | `test: add boundary-value generator tests` |
| `chore:` | `chore: configure development environment` |

Recommended branch naming:

| Branch | Purpose |
|--------|---------|
| `main` | Stable branch |
| `develop` | Integration branch, if needed |
| `feature/<short-description>` | New features |
| `fix/<short-description>` | Bug fixes |

> [!IMPORTANT]
> Do not commit directly to `main` for substantial features.

## 8. Code Review Checklist

Before considering a task complete:

- [ ] Does the implementation meet the task acceptance criteria?
- [ ] Are inputs validated?
- [ ] Are errors handled?
- [ ] Are authorization and security checks present?
- [ ] Are tests added or updated?
- [ ] Is the code readable and consistent?
- [ ] Is documentation updated where necessary?
- [ ] Does the application still run?

## 9. AI-Assisted Development Rules

When using an AI coding assistant:

1. Read the relevant project documents before making changes.
2. Inspect existing code before proposing replacements.
3. Do not overwrite working files without understanding their purpose.
4. Make focused changes rather than unrelated large refactors.
5. Explain important dependencies and architectural decisions.
6. Run relevant tests or clearly state when they could not be run.
7. Update `MEMORY.md` and `TASK.md` after meaningful milestones.
8. Never claim a feature is complete without verifying it.
