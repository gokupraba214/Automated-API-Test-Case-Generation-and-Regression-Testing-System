"use client";

import { useEffect, useState } from "react";

import { fetchHealth, type HealthResponse } from "@/lib/api/health";

type HealthState =
  { kind: "loading" } | { kind: "online"; health: HealthResponse } | { kind: "offline" };

export function BackendHealthStatus() {
  const [state, setState] = useState<HealthState>({ kind: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    fetchHealth(controller.signal)
      .then((health) => setState({ kind: "online", health }))
      .catch(() => {
        if (!controller.signal.aborted) {
          setState({ kind: "offline" });
        }
      });
    return () => controller.abort();
  }, []);

  return (
    <section
      aria-labelledby="backend-status-heading"
      className="rounded-lg border border-border bg-elevated p-4"
    >
      <h2 id="backend-status-heading" className="text-sm text-text-secondary">
        Backend status
      </h2>
      <p className="mt-2 flex items-center gap-2 text-lg font-medium" role="status">
        {state.kind === "loading" && (
          <>
            <span aria-hidden className="size-2 rounded-full bg-warning" />
            Checking…
          </>
        )}
        {state.kind === "online" && (
          <>
            <span aria-hidden className="size-2 rounded-full bg-success" />
            Online
            <span className="font-mono text-sm text-text-secondary">v{state.health.version}</span>
          </>
        )}
        {state.kind === "offline" && (
          <>
            <span aria-hidden className="size-2 rounded-full bg-error" />
            Unreachable
          </>
        )}
      </p>
    </section>
  );
}
