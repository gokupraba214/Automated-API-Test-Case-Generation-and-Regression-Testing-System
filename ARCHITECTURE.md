# Architecture

## 1. Overview

The application uses a separated frontend/backend architecture. The
frontend provides the user interface. The backend exposes application
APIs and coordinates specification parsing, test generation, test
execution, persistence, and regression comparison.

**Initial technology proposal (confirm before implementation):**

  -----------------------------------------------------------------------
  Layer                   Technology              Responsibility
  ----------------------- ----------------------- -----------------------
  Frontend                Next.js + TypeScript    Web application and
                                                  user interface

  Styling                 Tailwind CSS            Layout and visual
                                                  styling

  Backend                 Python + FastAPI        REST API and
                                                  application services

  Database                PostgreSQL              Persistent application
                                                  data

  ORM / migrations        SQLAlchemy + Alembic    Data access and schema
                                                  migrations

  HTTP client             HTTPX                   Sending requests to
                                                  target APIs

  Specification parsing   OpenAPI-compatible      Read and validate
                          Python tooling          OpenAPI documents

  Local services          Docker Compose          Reproducible
                                                  development environment
  -----------------------------------------------------------------------

Technology choices are proposals, not irreversible commitments. Verify
library compatibility and maintenance before adding dependencies.

## 2. High-Level Architecture

``` text
                 Browser
                    |
                    v
           Next.js Frontend
                    |
              HTTPS / REST
                    |
                    v
              FastAPI Backend
                    |
       +------------+-------------+
       |            |             |
       v            v             v
  Project &     Specification   Authentication
  Test APIs       Services        Services
       |            |
       |       +----+-------+
       |       |            |
       |       v            v
       |   Test Case     OpenAPI
       |   Generator      Parser
       |       |
       +-------+------------------+
                    |
                    v
             Test Execution
                Service
                    |
             HTTPX requests
                    |
                    v
              Target API(s)

                    |
                    v
                PostgreSQL
```

A background worker and queue may be introduced when execution duration
or concurrency makes request/response execution unsuitable. Do not add
Celery or Redis until there is a concrete need.

## 3. Main Backend Components

### API Layer

-   Defines HTTP routes and request/response schemas.
-   Performs authentication and authorization dependencies.
-   Validates incoming application requests.
-   Delegates business logic to services.

### Authentication Service

-   Handles registration, login, and token/session lifecycle.
-   Hashes passwords using a suitable password-hashing algorithm.
-   Enforces ownership and access controls.

### Project Service

-   Manages API projects and target configuration.
-   Ensures project data is scoped to its owner.

### Specification Service

-   Accepts JSON/YAML uploads.
-   Enforces file-size and file-type limits.
-   Validates and parses OpenAPI 3.x documents.
-   Stores specification metadata and version information.

### Test Generation Service

-   Converts operations and schema constraints into test definitions.
-   Produces explainable test inputs and expected checks.
-   Avoids unsafe assumptions when a schema does not provide enough
    information.

### Execution Service

-   Builds and sends HTTP requests.
-   Applies timeouts and execution limits.
-   Evaluates response assertions.
-   Persists run and result records.
-   Redacts secrets from logs and stored output where appropriate.

### Regression Service

-   Matches comparable tests between runs.
-   Compares outcomes and configured assertions.
-   Produces a structured change summary.

## 4. Frontend Structure

The frontend should be organised by feature rather than placing all
application logic in one directory.

Suggested areas:

-   Authentication
-   Dashboard
-   API projects
-   Specifications
-   Test cases
-   Test runs
-   Regression comparisons
-   Shared UI components

Use typed API client functions so backend contracts are not duplicated
throughout page components.

## 5. Initial Folder Structure

``` text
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

This is a starting structure. Create directories when their
implementation is needed; avoid empty abstractions.

## 6. Data Flow

1.  A user creates a project in the frontend.
2.  The frontend calls the backend project API.
3.  The user uploads an OpenAPI document.
4.  The backend validates and parses the document.
5.  The parsed operations are made available to the user.
6.  The generation service creates draft test cases.
7.  The user reviews and saves selected cases.
8.  The execution service sends requests to the configured target API.
9.  The backend stores the run and its results.
10. The regression service compares compatible runs and returns a change
    summary.

## 7. Database Overview

Detailed schema design belongs in a later `DATABASE.md`. Expected
initial entities include:

-   Users
-   API Projects
-   API Specifications
-   API Operations (optional; may initially be derived from stored
    specification data)
-   Test Cases
-   Test Runs
-   Test Results
-   Environments or API Credentials (when target authentication is
    implemented)

Use migrations to manage schema changes.

## 8. Security and Execution Boundaries

Testing arbitrary URLs can create server-side request forgery (SSRF)
risks. The execution service must validate destinations and restrict
access to localhost, private, link-local, and cloud metadata addresses
by default. Revalidate resolved IP addresses and redirect destinations
to reduce DNS-rebinding and redirect bypass risks.

Other safeguards:

-   Require users to confirm they are authorised to test target systems.
-   Apply request, response-size, timeout, and concurrency limits.
-   Do not execute uploaded code or scripts.
-   Store secrets securely and redact them from logs.
-   Validate uploads and never trust file extensions alone.
-   Apply authentication and ownership checks to every protected
    resource.

## 9. Deployment Direction

For local development, use separate frontend and backend processes with
PostgreSQL, or Docker Compose to run them together. Production
deployment details will be decided after the local application is
stable.
