# Product Requirements Document (PRD)

> [!NOTE]
> **Working name:** API Testing & Regression Platform\
> **Product type:** Web-based developer tool\
> **Status:** Initial product definition (subject to revision)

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
workflow. It does **not** attempt to replace a full commercial API management or
performance-testing platform.

## 2. Problem Statement

Developers often write and maintain API tests manually. This can be
time-consuming, tests may not cover important input variations, and changes to
an API can introduce regressions that are difficult to notice.

Existing workflows may also leave test definitions, execution results, and
regression comparisons spread across scripts, CI logs, and separate tools.

The product aims to bring **specification import, test generation, execution,
result history, and regression comparison** into one application.

## 3. Product Goals

| # | Goal |
|---|------|
| 1 | Allow users to create projects for APIs they want to test. |
| 2 | Import and inspect OpenAPI 3.x specifications. |
| 3 | Generate useful initial test cases from paths, operations, parameters, request bodies, and response definitions. |
| 4 | Allow users to review and manage generated test cases before execution. |
| 5 | Execute tests against a configured target API. |
| 6 | Persist test runs and their results. |
| 7 | Compare runs and highlight newly failing or changed tests. |
| 8 | Present results in a clear dashboard. |

### Success Indicators

- [ ] A user can create a project and import a valid OpenAPI document.
- [ ] The application can list the operations found in the document.
- [ ] Generated test cases can be reviewed, saved, and executed.
- [ ] Each execution produces traceable results.
- [ ] A user can compare two runs and identify changed outcomes.

## 4. Target Users

| Priority | Persona | Needs |
|----------|---------|-------|
| **Primary** | Software Developers | Build or maintain REST APIs and need a repeatable way to validate endpoints. |
| **Secondary** | QA Engineers and Testers | Check API behaviour, maintain test coverage, and review regressions. |
| **Later** | Small Development Teams | Shared projects, role-based access, scheduled runs, and CI/CD integration. *Not required for the first release.* |

## 5. Core Features

### 5.1 User Authentication

- Register and sign in.
- Sign out.
- Protect user-specific projects and data.
- Keep authorization checks on the backend.

### 5.2 API Project Management

- Create, view, edit, and delete API projects.
- Store a project name, description, and target base URL.
- Associate specifications, test cases, and test runs with a project.

### 5.3 OpenAPI Specification Management

- Upload OpenAPI 3.x JSON or YAML files.
- Validate the document and show understandable parsing errors.
- Extract paths, HTTP methods, parameters, request-body schemas, and documented responses.
- Display the discovered operations.
- Keep track of the imported specification version.

### 5.4 Test Case Generation

Generate an initial set of specification-driven test cases, such as:

| Case type | Description |
|-----------|-------------|
| Valid request | Uses available example or schema-derived values. |
| Missing required | Omits a required parameter or field. |
| Invalid type / format | Sends a value of the wrong type or format. |
| Boundary / limit | Exercises defined constraints (min/max, length, etc.). |
| Unsupported input | Sends invalid input where meaningful. |

> [!IMPORTANT]
> Generated tests must be **reviewable and editable before execution**. The
> system must distinguish generated cases from manually created cases.

### 5.5 Test Case Management

- View test cases by project and operation.
- Edit, enable, disable, and delete test cases.
- Store request method, path, headers, parameters, body, and expected checks.
- Allow users to add manual test cases.

### 5.6 Test Execution

- Execute enabled test cases against the configured target API.
- Support common HTTP methods.
- Record status code, response body (subject to configured storage limits), response headers, duration, and assertion outcomes.
- Apply connection and request timeouts.
- Show `Passed`, `Failed`, `Error`, and `Skipped` outcomes.
- Provide safe handling of secrets and sensitive response data.

### 5.7 Regression Comparison

- Compare two test runs for the same project and compatible test cases.
- Identify tests that changed from **pass → fail**, **fail → pass**, or remained unchanged.
- Highlight status-code, assertion, and selected response differences.

> [!NOTE]
> Do not label every response-body difference as a regression automatically;
> comparison rules should be configurable and transparent.

### 5.8 Dashboard and Reports

- Show recent runs and overall results.
- Summarise passed, failed, errored, and skipped tests.
- Show run history and regression comparisons.
- Allow users to inspect individual test results.

## 6. Functional Requirements

Priority uses MoSCoW: **Must** · **Should** · **Could** · **Later**.

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | Users can register, sign in, and sign out. | Must |
| FR-02 | Users can create and manage API projects. | Must |
| FR-03 | Users can upload OpenAPI 3.x JSON/YAML specifications. | Must |
| FR-04 | The system validates and parses uploaded specifications. | Must |
| FR-05 | The system lists operations discovered in a specification. | Must |
| FR-06 | The system generates specification-driven test cases. | Must |
| FR-07 | Users can review and manage test cases. | Must |
| FR-08 | The system executes enabled tests against a target API. | Must |
| FR-09 | The system stores test runs and individual results. | Must |
| FR-10 | Users can compare two compatible test runs. | Must |
| FR-11 | Users can inspect run summaries and individual results. | Must |
| FR-12 | Users can create manual test cases. | Should |
| FR-13 | Users can export a test report. | Could |
| FR-14 | The system supports scheduled execution. | Later |
| FR-15 | The system integrates with CI/CD pipelines. | Later |

## 7. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| **Security** | Enforce authentication and project-level authorization; protect credentials; validate uploaded files and user input. |
| **Reliability** | Handle malformed specifications, unreachable APIs, timeouts, and unexpected responses without crashing the application. |
| **Performance** | Keep normal UI interactions responsive and provide clear progress feedback for longer test runs. |
| **Maintainability** | Separate parsing, generation, execution, persistence, and presentation responsibilities. |
| **Usability** | Present actionable validation and execution errors. |
| **Portability** | Support local development and reproducible deployment using documented environment configuration and Docker. |
| **Data integrity** | Associate every result with its project, test case, and execution run. |

## 8. Scope and Limitations

| In scope (initial release) | Out of scope (initially) |
|----------------------------|--------------------------|
| REST API testing | Load and stress testing |
| OpenAPI 3.x JSON and YAML import | Browser/UI testing |
| Specification-driven test generation | GraphQL and gRPC testing |
| Manual test case editing | Full API mocking |
| Synchronous or background execution as implementation needs dictate | Automatic production traffic replay |
| Test history and run comparison | AI/LLM-generated tests |
| Single-user ownership model | Multi-tenant enterprise administration |
| | Advanced CI/CD orchestration |

## 9. Assumptions and Constraints

- Users provide an API specification and a reachable target API.
- Users are authorised to test the target API.
- The first release prioritises **correctness and safety** over high-volume execution.
- Generated cases are suggestions derived from specification data; users remain responsible for reviewing them.
- Authentication mechanisms for target APIs will be introduced incrementally.

> [!CAUTION]
> Secrets must not be committed to source control or exposed in logs.

## 10. Future Enhancements

- API authentication profiles and reusable environments.
- More advanced schema-based data generation.
- Response contract and semantic comparison options.
- Scheduled test runs.
- CI/CD integrations and command-line runner.
- Team collaboration and role-based access.
- Additional API formats and protocols.
