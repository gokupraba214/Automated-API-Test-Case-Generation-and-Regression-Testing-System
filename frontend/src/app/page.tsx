import { BackendHealthStatus } from "@/features/dashboard/BackendHealthStatus";

const summaryCards = ["Passed", "Failed", "Errors", "Skipped"] as const;

export default function DashboardPage() {
  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <p className="mt-1 text-sm text-text-secondary">
          Import an OpenAPI specification, generate tests, run them, and catch regressions.
        </p>
      </header>

      <BackendHealthStatus />

      <section aria-labelledby="summary-heading">
        <h2 id="summary-heading" className="sr-only">
          Test summary
        </h2>
        <ul className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {summaryCards.map((label) => (
            <li key={label} className="rounded-lg border border-border bg-surface p-4">
              <p className="text-sm text-text-secondary">{label}</p>
              <p className="mt-2 font-mono text-2xl">—</p>
            </li>
          ))}
        </ul>
      </section>

      <section className="rounded-lg border border-dashed border-border p-8 text-center">
        <p className="font-medium">No projects yet</p>
        <p className="mt-1 text-sm text-text-secondary">
          Projects, specifications, and test runs will appear here in later phases.
        </p>
      </section>
    </div>
  );
}
