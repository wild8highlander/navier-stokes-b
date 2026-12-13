# UI primitives (shadcn-style)

Thin, dependency-light UI primitives in the shadcn/ui spirit. Only modules
that the app actually imports live here — nothing speculative.

- `toaster.tsx` — the global toast surface mounted by `src/app/layout.tsx`.
  Built on `sonner` (runtime) and `next-themes` (light/dark/system theme
  hand-off), both already in `package.json`. Restored 2026-12-13 after the
  whole `ui/` directory had gone missing, which broke
  `import { Toaster } from "@/components/ui/toaster"` and made the CI
  typecheck fail with `Cannot find module '@/components/ui/toaster'`.

Style contract: themed through the shadcn CSS variables (`--popover`,
`--border`, ...) defined in `src/app/globals.css`; no inline color literals.
