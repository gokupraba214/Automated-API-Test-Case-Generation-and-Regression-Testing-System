import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { parseEnv } from "node:util";

import type { NextConfig } from "next";

const DEFAULT_BACKEND_URL = "http://localhost:8000";

// Precedence: process environment and frontend/.env* (loaded by Next.js before this file),
// then the repository-root .env documented in .env.example, then the default.
function resolveBackendUrl(): string {
  const fromProcess = process.env.BACKEND_URL?.trim();
  if (fromProcess) {
    return fromProcess;
  }
  const rootEnvPath = path.resolve(process.cwd(), "..", ".env");
  if (existsSync(rootEnvPath)) {
    const fromRootEnv = parseEnv(readFileSync(rootEnvPath, "utf8")).BACKEND_URL?.trim();
    if (fromRootEnv) {
      return fromRootEnv;
    }
  }
  return DEFAULT_BACKEND_URL;
}

const backendUrl = resolveBackendUrl().replace(/\/+$/, "");

const nextConfig: NextConfig = {
  agentRules: false,
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  // Same-origin API access: the browser calls /api/* and Next.js proxies it to FastAPI (ADR-003).
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${backendUrl}/api/:path*` }];
  },
};

export default nextConfig;
