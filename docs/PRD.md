# Product Requirements Document (PRD)

> [!NOTE]
> **Working name:** API Testing & Regression Platform\
> **Product type:** Web-based developer tool\
> **Status:** Revised product definition (subject to revision)\
> **Deployment:** Self-hosted, local-first ([ADR-001](DECISIONS.md#adr-001-self-hosted-local-first-deployment))

## Contents

1. [Product Overview](#1-product-overview)
2. [Problem Statement](#2-problem-statement)
3. [Product Goals](#3-product-goals)
4. [Target Users](#4-target-users)
5. [Core Features](#5-core-features)
6. [Functional Requirements](#6-functional-requirements)
7. [Non-Functional Requirements](#7-non-functional-requirements)
8. [Scope and Limitations](#8-scope-and-limitations)
9. [Assumptions and Constraints](#9-assumptions-and-constraints)
10. [Future Enhancements](#10-future-enhancements)

---

## 1. Product Overview

The API Testing & Regression Platform helps developers validate REST APIs by
importing an OpenAPI specification, generating test cases, executing requests
against a target API, and comparing test runs to identify regressions.

```mermaid
flowchart LR
    A[Import OpenAPI spec] --> B[Generate test cases]
    B --> C[Review & edit]
    C --> D[Execute against target API]
    D --> E[Store run results]
    E --> F[Compare runs / detect regressions]
```

The initial release focuses on a dependable specification-driven testing
workflow. It is **self-hosted**: users run it on their own machine or server with
Docker Compose, which makes testing local and internal APIs straightforward. It
does **not** attempt to replace a full commercial API management or
performance-testing platform.

> [!TIP]
> Architectural decisions referenced as `ADR-NNN` are recorded in
> [DECISIONS.md](DECISIONS.md).

## 2. Problem Statement

Developers often write and maintain API tests manually. This can be
time-consuming, tests may not cover important input variations, and changes to
an API can introduce regressions that are difficult to notice.

Existing workflows may also leave test definitions, execution results, and
regression comparisons spread across scripts, CI logs, and separate tools.

The product aims to bring **specification import, test generation, execution,
result history, and regression comparison** into one application.

## 3. Product Goals

| #   | Goal                                                                                                             |
| --- | ---------------------------------------------------------------------------------------------------------------- |
| 1   | Allow users to create projects for APIs they want to test.                                                       |
| 2   | Import and inspect OpenAPI 3.x specifications.                                                                   |
| 3   | Generate useful initial test cases from paths, operations, parameters, request bodies, and response definitions. |
| 4   | Allow users to review and manage generated test cases before execution.                                          |
| 5   | Execute tests safely in the background against a configured target API, with progress and cancellation.          |
| 6   | Persist test runs and their results.                                                                             |
| 7   | Compare runs and highlight newly failing or changed tests.                                                       |
| 8   | Present results in a clear dashboard.                                                                            |

### Success Indicators

- [ ] A user can create a project and import a valid OpenAPI document.
- [ ] The application can list the operations found in the document.
- [ ] Generated test cases can be reviewed, saved, and executed.
- [ ] Each execution produces traceable results.
- [ ] A user can compare two runs and identify changed outcomes.

## 4. Target Users

| Priority      | Persona                  | Needs                                                                                                            |
| ------------- | ------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| **Primary**   | Software Developers      | Build or maintain REST APIs and need a repeatable way to validate endpoints.                                     |
| **Secondary** | QA Engineers and Testers | Check API behaviour, maintain test coverage, and review regressions.                                             |
| **Later**     | Small Development Teams  | Shared projects, role-based access, scheduled runs, and CI/CD integration. _Not required for the first release._ |

## 5. Core Features

### 5.1 User Authentication

- Register and sign in. Registration can be disabled by the instance operator.
- Sign out.
- Protect user-specific projects and data.
- Keep authorization checks on the backend.
- Use secure, revocable cookie sessions (ADR-003).

### 5.2 API Project Management

- Create, view, edit, and delete API projects.
- Store a project name, description, and target base URL.
- Require the owner to confirm they are authorised to test the target before the first run.
- Configure per-project safety settings: request timeout and whether state-changing requests are allowed (ADR-007).
- Associate specifications, test cases, and test runs with a project.

### 5.2a Target API Authentication

- Configure an optional **Bearer token** and **custom headers** (for example `X-API-Key`) per project.
- Store values encrypted; never display them again after saving (masked only).
- Apply credentials to every request unless a test case uses `auth_mode = none`.
- Redact credentials from stored results and logs.
- OAuth flows, cookie authentication, and multiple environments are out of scope (ADR-005).

### 5.3 OpenAPI Specification Management

- Upload OpenAPI **3.0.x or 3.1.x** single-file JSON or YAML documents. Swagger 2.0 is rejected with guidance.
- Resolve local `$ref`s only; external and remote references are rejected and never fetched (ADR-008).
- Validate the document and show understandable parsing errors.
- Extract paths, HTTP methods, parameters, request-body schemas, documented responses, and security requirements.
- Display the discovered operations.
- Keep every uploaded version; the newest becomes active. Duplicate uploads are rejected.
- Show what changed between versions (added, changed, removed operations).
- Mark affected test cases as **stale** and let the user review, edit, or regenerate them (ADR-009).

### 5.4 Test Case Generation

Generate an initial set of specification-driven test cases, such as:

| Case type             | Description                                             |
| --------------------- | ------------------------------------------------------- |
| Valid request         | Uses available example or schema-derived values.        |
| Missing required      | Omits a required parameter or field.                    |
| Invalid type / format | Sends a value of the wrong type or format.              |
| Boundary / limit      | Exercises defined constraints (min/max, length, etc.).  |
| Unsupported input     | Sends invalid input where meaningful.                   |
| Unauthenticated       | Omits credentials when the operation declares security. |

Each generated case records **why** it was generated and what it expects
(ADR-011). Cases that need a value the specification does not provide (for
example a path parameter without an example) are marked **needs input** and stay
disabled until completed. Generated `DELETE` cases start disabled.

> [!IMPORTANT]
> Generated tests must be **reviewable and editable before execution**. The
> system must distinguish generated cases from manually created cases.

### 5.5 Test Case Management

- View test cases by project and operation.
- Edit, enable, disable, and delete test cases.
- Store request method, path, headers, parameters, body, and assertions.
- Allow users to add manual test cases.
- Show stale and needs-input states clearly.
- Regenerate generated cases on demand without duplicating or overwriting manual cases.

### 5.6 Test Execution

- Start a run of enabled test cases; the run executes **in the background** (ADR-004).
- Show live progress (completed / total and counts per outcome).
- Allow the user to **cancel** a running run.
- Support common HTTP methods.
- Apply target authentication (§5.2a).
- Enforce the outbound network policy: localhost and private networks are blocked unless the operator enables them (ADR-006).
- Skip state-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`) unless the project allows them, and require confirmation when they are included (ADR-007).
- Record status code, response body (subject to storage limits), response headers, duration, and assertion outcomes.
- Apply connection and request timeouts and response size limits (ADR-013).
- Show `Passed`, `Failed`, `Error`, and `Skipped` outcomes with reasons.
- Store an immutable snapshot of each executed request and its assertions.

### 5.7 Regression Comparison

- Compare two runs of the same project.
- Match tests by stable test case identity, using stored snapshots (ADR-010).
- Classify each test as **regression**, **fixed**, **still failing**, **unchanged**, **added**, **removed**, or **skipped**.
- Flag tests whose definition changed between the two runs, so API changes can be told apart from test edits.
- Highlight status-code and assertion differences; show response-body differences for information.

> [!NOTE]
> Response-body differences alone are never labelled as regressions.

### 5.8 Dashboard and Reports

- Show recent runs and overall results.
- Summarise passed, failed, errored, and skipped tests.
- Show run history and regression comparisons.
- Allow users to inspect individual test results.

## 6. Functional Requirements

Priority uses MoSCoW: **Must** · **Should** · **Could** · **Later**.

| ID    | Requirement                                                                                    | Priority |
| ----- | ---------------------------------------------------------------------------------------------- | -------- |
| FR-01 | Users can register, sign in, and sign out.                                                     | Must     |
| FR-02 | Users can create and manage API projects.                                                      | Must     |
| FR-03 | Users can upload OpenAPI 3.x JSON/YAML specifications.                                         | Must     |
| FR-04 | The system validates and parses uploaded specifications.                                       | Must     |
| FR-05 | The system lists operations discovered in a specification.                                     | Must     |
| FR-06 | The system generates specification-driven test cases.                                          | Must     |
| FR-07 | Users can review and manage test cases.                                                        | Must     |
| FR-08 | The system executes enabled tests against a target API.                                        | Must     |
| FR-09 | The system stores test runs and individual results.                                            | Must     |
| FR-10 | Users can compare two compatible test runs.                                                    | Must     |
| FR-11 | Users can inspect run summaries and individual results.                                        | Must     |
| FR-12 | Users can create manual test cases.                                                            | Should   |
| FR-13 | Users can export a test report.                                                                | Could    |
| FR-14 | The system supports scheduled execution.                                                       | Later    |
| FR-15 | The system integrates with CI/CD pipelines.                                                    | Later    |
| FR-16 | Users can configure Bearer token and custom header authentication for a target API.            | Must     |
| FR-17 | Test runs execute in the background with progress tracking and cancellation.                   | Must     |
| FR-18 | The system versions specifications and flags stale test cases after a re-import.               | Must     |
| FR-19 | The system enforces an outbound network policy and requires target authorisation confirmation. | Must     |
| FR-20 | The system safeguards state-changing requests with a project setting and run confirmation.     | Must     |
| FR-21 | Results store immutable request and assertion snapshots used for comparison.                   | Must     |

## 7. Non-Functional Requirements

| Category            | Requirement                                                                                                                                                                                                       |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Security**        | Enforce authentication and project-level authorization; encrypt target credentials at rest; validate uploaded files and user input; block SSRF to restricted destinations by default.                             |
| **Reliability**     | Handle malformed specifications, unreachable APIs, timeouts, and unexpected responses without crashing the application.                                                                                           |
| **Performance**     | Keep normal UI interactions responsive. Runs execute in the background; progress updates at least every ~2 seconds. Default limits: 500 tests per run, 10 s request timeout (max 60 s), 1 MB response read limit. |
| **Maintainability** | Separate parsing, generation, execution, persistence, and presentation responsibilities.                                                                                                                          |
| **Usability**       | Present actionable validation and execution errors.                                                                                                                                                               |
| **Portability**     | Self-hosted with Docker Compose (PostgreSQL, backend, frontend); no other infrastructure required. Configuration through documented environment variables.                                                        |
| **Quality**         | Linting, formatting, type checks, and tests run in pre-commit and CI (ADR-014).                                                                                                                                   |
| **Data integrity**  | Associate every result with its project, test case, and execution run.                                                                                                                                            |

## 8. Scope and Limitations

| In scope (initial release)                          | Out of scope (initially)                           |
| --------------------------------------------------- | -------------------------------------------------- |
| Self-hosted deployment with Docker Compose          | Hosted / SaaS multi-tenant mode                    |
| REST API testing                                    | Load and stress testing                            |
| OpenAPI 3.0.x / 3.1.x single-file JSON and YAML     | Swagger 2.0, external/remote `$ref`s               |
| Specification versioning and stale test detection   | Browser/UI testing                                 |
| Specification-driven test generation                | GraphQL and gRPC testing                           |
| Manual test case editing                            | Full API mocking                                   |
| Background execution with progress and cancellation | Parallel requests within a run                     |
| Bearer token and custom header target auth          | OAuth flows, multiple environments, variables      |
|                                                     | Request chaining / data dependencies between tests |
| Test history and run comparison                     | Automatic production traffic replay                |
| Single-user project ownership                       | Team collaboration and roles                       |
|                                                     | AI/LLM-generated tests                             |
|                                                     | Scheduled runs, CLI runner, CI/CD integration      |
|                                                     | Automatic data-retention policies                  |

## 9. Assumptions and Constraints

- Users provide an API specification and a reachable target API.
- Users are authorised to test the target API and confirm this per project.
- The instance operator decides whether localhost and private networks may be tested.
- The first release prioritises **correctness and safety** over high-volume execution.
- Generated cases are suggestions derived from specification data; users remain responsible for reviewing them.
- Target authentication starts with Bearer tokens and custom headers; other mechanisms come later.

> [!CAUTION]
> Secrets must not be committed to source control or exposed in logs.

## 10. Future Enhancements

- OAuth and other target authentication mechanisms; reusable environments and variables.
- Request chaining and test data setup/teardown.
- Parallel execution within a run; live updates via SSE/WebSockets.
- More advanced schema-based data generation.
- Response contract and semantic comparison options.
- Scheduled test runs.
- CI/CD integrations and command-line runner.
- Team collaboration and role-based access.
- Additional API formats and protocols.
