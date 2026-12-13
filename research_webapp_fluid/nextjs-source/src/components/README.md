# Shared React components

Application-level React components shared across the Next.js App Router
tree (`src/app`). Everything in here is client-safe: files carry the
`"use client"` directive when they use hooks or browser APIs, so they can
be imported from server components such as `src/app/layout.tsx`.

- `ui/` — shadcn-style UI primitives (toast surface and friends).

Keep components dependency-light and lockfile-stable: a new import must
resolve to a package already listed in `package.json`, otherwise the CI
typecheck gate (`npx tsc --noEmit`) turns red.
