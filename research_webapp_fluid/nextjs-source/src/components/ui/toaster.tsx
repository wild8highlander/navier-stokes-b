"use client";

// Restored 2026-12-13: the whole components/ui directory had gone missing
// from the tree, so `import { Toaster } from "@/components/ui/toaster"` in
// src/app/layout.tsx failed `tsc --noEmit` (module not found, exit code 2)
// and the CI typecheck step had to run masked with `continue-on-error`.
// This file is built on dependencies the app already ships — sonner for the
// toast runtime and next-themes for light/dark/system awareness — so no
// package.json change is involved and Dependabot's lockfile updates stay
// untouched.

import { useTheme } from "next-themes";
import { Toaster as Sonner, type ToasterProps } from "sonner";
import type { CSSProperties } from "react";

const Toaster = ({ ...props }: ToasterProps) => {
  const { theme = "system" } = useTheme();

  return (
    <Sonner
      theme={theme as ToasterProps["theme"]}
      className="toaster group"
      style={
        {
          "--normal-bg": "var(--popover)",
          "--normal-text": "var(--popover-foreground)",
          "--normal-border": "var(--border)",
        } as CSSProperties
      }
      {...props}
    />
  );
};

export { Toaster };
