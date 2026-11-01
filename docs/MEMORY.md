# Project Memory

> [!NOTE]
> Living context file for humans and AI assistants. Update it after meaningful
> milestones and when significant decisions are made.

## 1. Project Identity

| | |
|---|---|
| **Working name** | API Testing & Regression Platform |
| **Project type** | Personal software development project |
| **Primary purpose** | Import OpenAPI specifications, generate API test cases, execute tests, retain results, and identify regressions between runs. |

This is a practical software product, not an academic FYP deliverable.
Prioritise working software and maintainable implementation over academic report
writing.

## 2. Product Scope

| In scope (initial) | Excluded (initial) |
|--------------------|--------------------|
| 1. User authentication | Load testing |
| 2. API project management | Browser testing |
| 3. OpenAPI 3.x JSON/YAML import and parsing | GraphQL / gRPC |
| 4. Specification-driven test case generation | AI-generated tests |
| 5. Test case review and management | Advanced CI/CD orchestration |
| 6. HTTP API test execution | |
| 7. Test run history and result storage | |
| 8. Regression comparison | |
| 9. Dashboard and reporting | |

## 3. Proposed Technology Stack

These choices are initial proposals and should be confirmed during setup.

| Layer | Choice |
|-------|--------|
| Frontend | Next.js + TypeScript |
| Styling | Tailwind CSS |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| HTTP client | HTTPX |
| Local environment | Docker Compose where useful |

## 4. Important Engineering Decisions

- Keep frontend and backend as separate applications.
- Keep route handlers thin and put business logic in services.
- Separate specification parsing, test generation, execution, and regression comparison.
- Generate initial tests deterministically from specification data; do not introduce AI/ML without a clear product reason.
- Let users review generated tests before execution.
- Persist test runs and individual results.
- Apply strict outbound-request safeguards to reduce SSRF risk.
- Never commit secrets or real `.env` files.
- Use database migrations for schema changes.
- Build incrementally and verify each milestone.

## 5. Current Status

**Overall status:** Planning / repository setup\
**Current phase:** Phase 1 — Project Setup

<table>
<tr><th>Completed</th><th>In progress</th><th>Not yet started</th></tr>
<tr valign="top">
<td>

- [x] Initial product direction agreed
- [x] Initial PRD prepared
- [x] Initial architecture proposal prepared
- [x] Development rules prepared
- [x] UI/UX design direction prepared
- [x] Development roadmap prepared
- [x] Initial project memory prepared
- [x] GitHub repository created

</td>
<td>

- [ ] Confirm technology stack and repository setup
- [ ] Initialise frontend and backend applications

</td>
<td>

- Authentication implementation
- API project management
- OpenAPI import and parsing
- Test case generation
- Test execution
- Regression comparison
- Dashboard and reporting

</td>
</tr>
</table>

## 6. Current Folder Structure

The intended root structure is:

```text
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

> [!TIP]
> Create implementation directories as they become necessary rather than
> creating empty folders for every future feature.

## 7. Known Open Decisions

| # | Decision | Status |
|---|----------|--------|
| 1 | Confirm exact Next.js and Python versions. | Open |
| 2 | Confirm package manager and dependency management approach. | Open |
| 3 | Decide whether authentication uses secure cookie sessions or bearer tokens. | Open |
| 4 | Decide how uploaded specification files and versions are stored. | Open |
| 5 | Decide when background execution becomes necessary. | Open |
| 6 | Define supported OpenAPI 3.x versions and reference resolution behaviour. | Open |
| 7 | Define safe target-host allowlisting and outbound network policy. | Open |
| 8 | Decide response-body retention and redaction defaults. | Open |

Record significant decisions here when they are made.

## 8. Working Agreement for AI-Assisted Development

- Read this file and the relevant project documents before making significant changes.
- Inspect the current repository before editing files.
- Do not assume a task has been completed unless verified.
- Make focused changes and explain important trade-offs.
- Run relevant checks and report their actual outcomes.
- Update `TASK.md` and this file after meaningful progress.
- Ask before making major changes to the agreed architecture or product scope.

## 9. Next Session Starting Point

- [x] Confirm the GitHub repository has been created.
- [x] Place these documents under the repository's `docs/` directory.
- [ ] Confirm the proposed technology stack.
- [ ] Initialise Next.js and FastAPI.
- [ ] Connect the backend to PostgreSQL.
- [ ] Verify the frontend-to-backend health-check flow.
