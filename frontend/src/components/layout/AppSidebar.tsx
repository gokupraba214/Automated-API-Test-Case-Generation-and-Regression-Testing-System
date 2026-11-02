const navigationItems = [
  "Dashboard",
  "Specifications",
  "Test cases",
  "Runs",
  "Regressions",
  "Settings",
] as const;

export function AppSidebar() {
  return (
    <aside className="hidden w-60 shrink-0 flex-col border-r border-border bg-surface px-4 py-6 md:flex">
      <p className="px-2 text-sm font-semibold tracking-wide">API Testing Platform</p>
      <nav aria-label="Main" className="mt-8">
        <ul className="space-y-1">
          {navigationItems.map((item) => {
            const isCurrent = item === "Dashboard";
            return (
              <li key={item}>
                <span
                  aria-current={isCurrent ? "page" : undefined}
                  aria-disabled={isCurrent ? undefined : true}
                  className={
                    isCurrent
                      ? "block rounded-md bg-elevated px-2 py-1.5 text-sm text-text-primary"
                      : "block cursor-not-allowed rounded-md px-2 py-1.5 text-sm text-text-secondary"
                  }
                >
                  {item}
                </span>
              </li>
            );
          })}
        </ul>
      </nav>
    </aside>
  );
}
