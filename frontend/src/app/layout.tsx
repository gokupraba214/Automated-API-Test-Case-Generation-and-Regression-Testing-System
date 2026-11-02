import type { Metadata } from "next";
import "./globals.css";

import { AppSidebar } from "@/components/layout/AppSidebar";

export const metadata: Metadata = {
  title: "API Testing & Regression Platform",
  description: "Import OpenAPI specifications, generate tests, run them, and catch regressions.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="flex min-h-full">
        <AppSidebar />
        <main className="flex-1 overflow-x-hidden px-8 py-6">{children}</main>
      </body>
    </html>
  );
}
