# Architecture

## Contents

1. [Overview](#1-overview)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Main Backend Components](#3-main-backend-components)
4. [Frontend Structure](#4-frontend-structure)
5. [Initial Folder Structure](#5-initial-folder-structure)
6. [Data Flow](#6-data-flow)
7. [Database Overview](#7-database-overview)
8. [Security and Execution Boundaries](#8-security-and-execution-boundaries)
9. [Deployment Direction](#9-deployment-direction)

---

## 1. Overview

The application uses a separated frontend/backend architecture. The frontend
provides the user interface. The backend exposes application APIs and
coordinates specification parsing, test generation, test execution, persistence,
and regression comparison.

> [!IMPORTANT]
> **Initial technology proposal — confirm before implementation.**

| Layer | Technology | Responsibility |
|-------|------------|----------------|
| Frontend | Next.js + TypeScript | Web application and user interface |
| Styling | Tailwind CSS | Layout and visual styling |
| Backend | Python + FastAPI | REST API and application services |
| Database | PostgreSQL | Persistent application data |
| ORM / migrations | SQLAlchemy + Alembic | Data access and schema migrations |
| HTTP client | HTTPX | Sending requests to target APIs |
| Specification parsing | OpenAPI-compatible Python tooling | Read and validate OpenAPI documents |
| Local services | Docker Compose | Reproducible development environment |

Technology choices are proposals, not irreversible commitments. Verify library
compatibility and maintenance before adding dependencies.

## 2. High-Level Architecture

```mermaid
flowchart TD
    Browser([Browser]) --> FE[Next.js Frontend]
    FE -- HTTPS / REST --> API[FastAPI Backend]

    subgraph Backend[FastAPI Backend services]
        API --> PTA[Project & Test APIs]
        API --> SPEC[Specification Services]
        API --> AUTH[Authentication Services]
        SPEC --> PARSER[OpenAPI Parser]
        SPEC --> GEN[Test Case Generator]
        PTA --> EXEC[Test Execution Service]
        GEN --> EXEC
        PTA --> REG[Regression Service]
    end

    EXEC -- HTTPX requests --> TARGET[(Target APIs)]
    Backend --> DB[(PostgreSQL)]
```

> [!NOTE]
> A background worker and queue may be introduced when execution duration or
> concurrency makes request/response execution unsuitable. Do **not** add Celery
> or Redis until there is a concrete need.

## 3. Main Backend Components

| Component | Responsibilities |
|-----------|------------------|
| **API Layer** | Defines HTTP routes and request/response schemas · performs authentication and authorization dependencies · validates incoming requests · delegates business logic to services. |
| **Authentication Service** | Handles registration, login, and token/session lifecycle · hashes passwords using a suitable password-hashing algorithm · enforces ownership and access controls. |
| **Project Service** | Manages API projects and target configuration · ensures project data is scoped to its owner. |
| **Specification Service** | Accepts JSON/YAML uploads · enforces file-size and file-type limits · validates and parses OpenAPI 3.x documents · stores specification metadata and version information. |
| **Test Generation Service** | Converts operations and schema constraints into test definitions · produces explainable test inputs and expected checks · avoids unsafe assumptions when a schema does not provide enough information. |
| **Execution Service** | Builds and sends HTTP requests · applies timeouts and execution limits · evaluates response assertions · persists run and result records · redacts secrets from logs and stored output where appropriate. |
| **Regression Service** | Matches comparable tests between runs · compares outcomes and configured assertions · produces a structured change summary. |

## 4. Frontend Structure

The frontend should be organised **by feature** rather than placing all
application logic in one directory.

| Feature area | Purpose |
|--------------|---------|
| Authentication | Sign-in, registration, session handling |
| Dashboard | Recent runs and overall health |
| API projects | Project list, details, settings |
| Specifications | Upload and operation browsing |
| Test cases | Review, edit, enable/disable |
| Test runs | Execution and result inspection |
| Regression comparisons | Run-to-run diffs |
| Shared UI components | Reusable building blocks |

Use typed API client functions so backend contracts are not duplicated
throughout page components.

## 5. Initial Folder Structure

```text
api-testing-platform/
├── frontend/
│   ├── app/
│   ├── components/
│   │   ├── ui/
│   │   └── layout/
│   ├── features/
│   │   ├── auth/
│   │   ├── projects/
│   │   ├── specifications/
│   │   ├── test-cases/
│   │   ├── test-runs/
│   │   └── regressions/
│   ├── lib/
│   ├── types/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── specifications/
│   │   │   ├── generation/
│   │   │   ├── execution/
│   │   │   └── regression/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── RULES.md
│   ├── DESIGN.md
│   ├── TASK.md
│   └── MEMORY.md
│
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

> [!TIP]
> This is a starting structure. Create directories when their implementation is
> needed; avoid empty abstractions.

## 6. Data Flow

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend
    participant BE as Backend
    participant GEN as Generation Service
    participant EXEC as Execution Service
    participant T as Target API
    participant DB as PostgreSQL

    User->>FE: Create project
    FE->>BE: POST project
    BE->>DB: Save project
    User->>FE: Upload OpenAPI document
    FE->>BE: Upload spec
    BE->>BE: Validate & parse
    BE-->>FE: Parsed operations
    BE->>GEN: Generate draft test cases
    User->>FE: Review & save selected cases
    FE->>BE: Start run
    BE->>EXEC: Execute enabled cases
    EXEC->>T: HTTP requests
    T-->>EXEC: Responses
    EXEC->>DB: Store run & results
    User->>FE: Compare two runs
    BE-->>FE: Regression change summary
```

1. A user creates a project in the frontend.
2. The frontend calls the backend project API.
3. The user uploads an OpenAPI document.
4. The backend validates and parses the document.
5. The parsed operations are made available to the user.
6. The generation service creates draft test cases.
7. The user reviews and saves selected cases.
8. The execution service sends requests to the configured target API.
9. The backend stores the run and its results.
10. The regression service compares compatible runs and returns a change summary.

## 7. Database Overview

Detailed schema design belongs in a later `DATABASE.md`. Expected initial
entities and relationships:

```mermaid
erDiagram
    USER ||--o{ API_PROJECT : owns
    API_PROJECT ||--o{ API_SPECIFICATION : has
    API_SPECIFICATION ||--o{ API_OPERATION : "defines (optional)"
    API_PROJECT ||--o{ TEST_CASE : contains
    API_PROJECT ||--o{ TEST_RUN : has
    TEST_RUN ||--o{ TEST_RESULT : produces
    TEST_CASE ||--o{ TEST_RESULT : "is executed as"
    API_PROJECT ||--o{ ENVIRONMENT : "uses (later)"
```

| Entity | Notes |
|--------|-------|
| Users | Account and credentials |
| API Projects | Owned by a user |
| API Specifications | Versioned per project |
| API Operations | *Optional* — may initially be derived from stored specification data |
| Test Cases | Generated or manual |
| Test Runs | One execution of a set of test cases |
| Test Results | One result per test case per run |
| Environments / API Credentials | When target authentication is implemented |

Use migrations to manage schema changes.

## 8. Security and Execution Boundaries

> [!WARNING]
> Testing arbitrary URLs can create **server-side request forgery (SSRF)**
> risks. The execution service must validate destinations and restrict access to
> localhost, private, link-local, and cloud metadata addresses by default.
> Revalidate resolved IP addresses and redirect destinations to reduce
> DNS-rebinding and redirect bypass risks.

Other safeguards:

- Require users to confirm they are authorised to test target systems.
- Apply request, response-size, timeout, and concurrency limits.
- Do not execute uploaded code or scripts.
- Store secrets securely and redact them from logs.
- Validate uploads and never trust file extensions alone.
- Apply authentication and ownership checks to every protected resource.

## 9. Deployment Direction

For local development, use separate frontend and backend processes with
PostgreSQL, or Docker Compose to run them together. Production deployment
details will be decided after the local application is stable.
