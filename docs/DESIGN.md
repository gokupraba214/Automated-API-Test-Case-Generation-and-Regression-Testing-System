# UI/UX Design System

## Contents

1. [Design Direction](#1-design-direction)
2. [Design Principles](#2-design-principles)
3. [Visual Direction](#3-visual-direction)
4. [Typography](#4-typography)
5. [Layout and Spacing](#5-layout-and-spacing)
6. [Core UI Components](#6-core-ui-components)
7. [Status Labels](#7-status-labels)
8. [Interaction Standards](#8-interaction-standards)
9. [Responsive Design](#9-responsive-design)
10. [Design Scope](#10-design-scope)

---

## 1. Design Direction

The product should feel like a **professional developer tool**: focused,
information-dense without being cluttered, predictable, and easy to navigate.

The interface should prioritise API operations, test execution status, result
inspection, and regression visibility.

## 2. Design Principles

| Principle                | Guideline                                                                                               |
| ------------------------ | ------------------------------------------------------------------------------------------------------- |
| **Clarity**              | Make the current project, operation, and test-run context obvious.                                      |
| **Consistency**          | Reuse components and interaction patterns.                                                              |
| **Feedback**             | Show progress, success, warnings, and errors clearly.                                                   |
| **Efficiency**           | Keep common actions easy to reach.                                                                      |
| **Readable data**        | Present endpoints, JSON, status codes, and execution details in structured layouts.                     |
| **Responsive behaviour** | Support desktop first while remaining usable on tablets and smaller screens.                            |
| **Accessibility**        | Use sufficient contrast, visible focus states, semantic controls, and keyboard-accessible interactions. |

## 3. Visual Direction

**Proposed direction:** Dark-first developer dashboard with a restrained neutral
palette and one primary accent colour.

> [!NOTE]
> The palette is a starting proposal and can be adjusted after the first
> dashboard prototype.

### Colour Palette

|                         Swatch                          | Role             | Proposed value | Usage                            |
| :-----------------------------------------------------: | ---------------- | -------------- | -------------------------------- |
| ![0B1020](https://placehold.co/16x16/0B1020/0B1020.png) | App background   | `#0B1020`      | Main page background             |
| ![111827](https://placehold.co/16x16/111827/111827.png) | Surface          | `#111827`      | Sidebar and panels               |
| ![1F2937](https://placehold.co/16x16/1F2937/1F2937.png) | Elevated surface | `#1F2937`      | Cards, menus, dialogs            |
| ![374151](https://placehold.co/16x16/374151/374151.png) | Border           | `#374151`      | Dividers and outlines            |
| ![F9FAFB](https://placehold.co/16x16/F9FAFB/F9FAFB.png) | Primary text     | `#F9FAFB`      | Main content                     |
| ![9CA3AF](https://placehold.co/16x16/9CA3AF/9CA3AF.png) | Secondary text   | `#9CA3AF`      | Supporting information           |
| ![6366F1](https://placehold.co/16x16/6366F1/6366F1.png) | Primary accent   | `#6366F1`      | Main actions and selected states |
| ![22C55E](https://placehold.co/16x16/22C55E/22C55E.png) | Success          | `#22C55E`      | Passed tests                     |
| ![F59E0B](https://placehold.co/16x16/F59E0B/F59E0B.png) | Warning          | `#F59E0B`      | Warnings and pending states      |
| ![EF4444](https://placehold.co/16x16/EF4444/EF4444.png) | Error            | `#EF4444`      | Failed tests and errors          |
| ![38BDF8](https://placehold.co/16x16/38BDF8/38BDF8.png) | Info             | `#38BDF8`      | Informational states             |

> [!IMPORTANT]
> Do not rely on colour alone to communicate status. Include text labels or
> icons.

## 4. Typography

| Use                                           | Suggested family                           |
| --------------------------------------------- | ------------------------------------------ |
| UI text                                       | Inter or a system sans-serif stack         |
| Code, JSON, headers, endpoint paths, payloads | JetBrains Mono or a system monospace stack |

- Use a clean sans-serif typeface for interface text.
- Use a monospaced typeface for code, JSON, headers, endpoint paths, and response payloads.
- Establish a consistent hierarchy for page titles, section headings, labels, and helper text.
- Keep body text comfortable to read.
- Avoid excessive font weights and decorative typography.

## 5. Layout and Spacing

- Use a consistent spacing scale based on **4px** increments.
- Use a persistent navigation sidebar on desktop.
- Keep page content within a readable maximum width where appropriate.
- Use cards and panels to group related information.
- Use tables for test cases, operations, and execution history.
- Allow code and JSON panels to scroll without breaking the page layout.

Indicative desktop shell:

```text
┌──────────────┬───────────────────────────────────────────────┐
│  Logo        │  Breadcrumbs                      User menu   │
│              ├───────────────────────────────────────────────┤
│  Project ▾   │                                               │
│              │   Page title                    [ Primary ]   │
│  Dashboard   │                                               │
│  Specs       │   ┌─────────┐ ┌─────────┐ ┌─────────┐         │
│  Test cases  │   │ Passed  │ │ Failed  │ │ Errors  │         │
│  Runs        │   └─────────┘ └─────────┘ └─────────┘         │
│  Regressions │                                               │
│              │   Table / detail panels                       │
│  Settings    │                                               │
└──────────────┴───────────────────────────────────────────────┘
```

## 6. Core UI Components

| Area                         | Components                                                                                                                                                                                     |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Navigation**               | Application sidebar · Project selector · Breadcrumbs · User/account menu                                                                                                                       |
| **Project Management**       | Project cards or project table · Create/edit project dialog · Project overview header                                                                                                          |
| **Specification Management** | Upload area · Specification version list · Version change summary · OpenAPI operation list · HTTP method labels · Endpoint path display                                                        |
| **Test Case Management**     | Test case table · Test type and status labels · Test case editor · Request configuration panel · Expected assertion editor                                                                     |
| **Execution**                | Run tests action · State-changing confirmation dialog · Progress bar with counters · Cancel action · Result summary · Individual result details · Request/response inspector (redacted values) |
| **Project Safety & Auth**    | Target authorisation confirmation · Safety settings · Bearer token / custom header editor (masked, write-only) · Blocked-destination error with guidance                                       |
| **Regression**               | Run comparison selector · Change summary · Before/after result panels · Changed assertion indicators                                                                                           |
| **Feedback**                 | Toast notifications · Confirmation dialogs · Empty states · Loading skeletons · Inline validation messages · Error states                                                                      |

## 7. Status Labels

Use consistent labels throughout the application (ADR-012).

**Result outcomes**

| Status      | Colour                                                            | Meaning                                                                                |
| ----------- | ----------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| **Passed**  | ![22C55E](https://placehold.co/16x16/22C55E/22C55E.png) Success   | All assertions passed                                                                  |
| **Failed**  | ![EF4444](https://placehold.co/16x16/EF4444/EF4444.png) Error     | One or more assertions failed                                                          |
| **Error**   | ![EF4444](https://placehold.co/16x16/EF4444/EF4444.png) Error     | Request could not complete (timeout, network, blocked destination, response too large) |
| **Skipped** | ![9CA3AF](https://placehold.co/16x16/9CA3AF/9CA3AF.png) Secondary | Not executed; always show the reason                                                   |
| **Pending** | ![F59E0B](https://placehold.co/16x16/F59E0B/F59E0B.png) Warning   | In an active run, no result yet                                                        |

**Run statuses**

| Status        | Colour                                                            | Meaning                                          |
| ------------- | ----------------------------------------------------------------- | ------------------------------------------------ |
| **Queued**    | ![F59E0B](https://placehold.co/16x16/F59E0B/F59E0B.png) Warning   | Waiting for the worker                           |
| **Running**   | ![38BDF8](https://placehold.co/16x16/38BDF8/38BDF8.png) Info      | Executing; show progress                         |
| **Completed** | ![22C55E](https://placehold.co/16x16/22C55E/22C55E.png) Success   | All cases finished                               |
| **Cancelled** | ![9CA3AF](https://placehold.co/16x16/9CA3AF/9CA3AF.png) Secondary | Stopped by the user                              |
| **Failed**    | ![EF4444](https://placehold.co/16x16/EF4444/EF4444.png) Error     | Run could not complete (for example interrupted) |

**Test case badges:** `Generated` / `Manual`, `Stale`, `Needs input`,
`Disabled`, and the HTTP method (state-changing methods use a warning style).

**Comparison labels:** `Regression`, `Fixed`, `Still failing`, `Unchanged`,
`Added`, `Removed`, `Skipped`, plus a `Definition changed` flag.

## 8. Interaction Standards

- Confirm destructive actions such as deleting projects or test cases.
- Disable actions when prerequisites are missing and explain why.
- Show loading feedback for operations that take time.
- Preserve user input when validation fails where practical.
- Make tables searchable or filterable when their size warrants it.
- Provide copy actions for endpoint paths and useful diagnostic details.

## 9. Responsive Design

| Breakpoint  | Behaviour                                                                                         |
| ----------- | ------------------------------------------------------------------------------------------------- |
| **Desktop** | Full sidebar and detailed multi-column views.                                                     |
| **Tablet**  | Compact navigation and fewer simultaneous columns.                                                |
| **Mobile**  | Stacked panels, horizontally scrollable data tables where necessary, and accessible action menus. |

## 10. Design Scope

The first UI milestone should include:

- [ ] Authentication screens.
- [ ] Main application shell.
- [ ] Dashboard.
- [ ] API project list and project details.
- [ ] Specification upload and operation list.

Detailed test execution and regression views can be designed when those features
are implemented.
