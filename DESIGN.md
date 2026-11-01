# UI/UX Design System

## 1. Design Direction

The product should feel like a professional developer tool: focused,
information-dense without being cluttered, predictable, and easy to
navigate.

The interface should prioritise API operations, test execution status,
result inspection, and regression visibility.

## 2. Design Principles

-   **Clarity:** Make the current project, operation, and test-run
    context obvious.
-   **Consistency:** Reuse components and interaction patterns.
-   **Feedback:** Show progress, success, warnings, and errors clearly.
-   **Efficiency:** Keep common actions easy to reach.
-   **Readable data:** Present endpoints, JSON, status codes, and
    execution details in structured layouts.
-   **Responsive behaviour:** Support desktop first while remaining
    usable on tablets and smaller screens.
-   **Accessibility:** Use sufficient contrast, visible focus states,
    semantic controls, and keyboard-accessible interactions.

## 3. Visual Direction

**Proposed direction:** Dark-first developer dashboard with a restrained
neutral palette and one primary accent colour.

The palette is a starting proposal and can be adjusted after the first
dashboard prototype.

### Colour Palette

  Role               Proposed value   Usage
  ------------------ ---------------- ----------------------------------
  App background     `#0B1020`        Main page background
  Surface            `#111827`        Sidebar and panels
  Elevated surface   `#1F2937`        Cards, menus, dialogs
  Border             `#374151`        Dividers and outlines
  Primary text       `#F9FAFB`        Main content
  Secondary text     `#9CA3AF`        Supporting information
  Primary accent     `#6366F1`        Main actions and selected states
  Success            `#22C55E`        Passed tests
  Warning            `#F59E0B`        Warnings and pending states
  Error              `#EF4444`        Failed tests and errors
  Info               `#38BDF8`        Informational states

Do not rely on colour alone to communicate status. Include text labels
or icons.

## 4. Typography

-   Use a clean sans-serif typeface for interface text.
-   Use a monospaced typeface for code, JSON, headers, endpoint paths,
    and response payloads.
-   Establish a consistent hierarchy for page titles, section headings,
    labels, and helper text.
-   Keep body text comfortable to read.
-   Avoid excessive font weights and decorative typography.

Suggested families:

-   UI: Inter or a system sans-serif stack.
-   Code: JetBrains Mono or a system monospace stack.

## 5. Layout and Spacing

-   Use a consistent spacing scale based on 4px increments.
-   Use a persistent navigation sidebar on desktop.
-   Keep page content within a readable maximum width where appropriate.
-   Use cards and panels to group related information.
-   Use tables for test cases, operations, and execution history.
-   Allow code and JSON panels to scroll without breaking the page
    layout.

## 6. Core UI Components

### Navigation

-   Application sidebar
-   Project selector
-   Breadcrumbs
-   User/account menu

### Project Management

-   Project cards or project table
-   Create/edit project dialog
-   Project overview header

### Specification Management

-   Upload area
-   Specification version list
-   OpenAPI operation list
-   HTTP method labels
-   Endpoint path display

### Test Case Management

-   Test case table
-   Test type and status labels
-   Test case editor
-   Request configuration panel
-   Expected assertion editor

### Execution

-   Run tests action
-   Execution progress indicator
-   Result summary
-   Individual result details
-   Request/response inspector

### Regression

-   Run comparison selector
-   Change summary
-   Before/after result panels
-   Changed assertion indicators

### Feedback

-   Toast notifications
-   Confirmation dialogs
-   Empty states
-   Loading skeletons
-   Inline validation messages
-   Error states

## 7. Status Labels

Use consistent labels throughout the application:

  Status    Meaning
  --------- ---------------------------------------
  Passed    All configured checks passed
  Failed    One or more configured checks failed
  Error     Execution could not complete normally
  Skipped   Test was not executed
  Running   Test is currently executing
  Pending   Test is waiting to execute

## 8. Interaction Standards

-   Confirm destructive actions such as deleting projects or test cases.
-   Disable actions when prerequisites are missing and explain why.
-   Show loading feedback for operations that take time.
-   Preserve user input when validation fails where practical.
-   Make tables searchable or filterable when their size warrants it.
-   Provide copy actions for endpoint paths and useful diagnostic
    details.

## 9. Responsive Design

-   Desktop: full sidebar and detailed multi-column views.
-   Tablet: compact navigation and fewer simultaneous columns.
-   Mobile: stacked panels, horizontally scrollable data tables where
    necessary, and accessible action menus.

## 10. Design Scope

The first UI milestone should include:

1.  Authentication screens.
2.  Main application shell.
3.  Dashboard.
4.  API project list and project details.
5.  Specification upload and operation list.

Detailed test execution and regression views can be designed when those
features are implemented.
