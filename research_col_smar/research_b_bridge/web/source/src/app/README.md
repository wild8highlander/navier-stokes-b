# App State and Command Palette

- `store.ts` — the application state: a tiny dependency-free external store
  shared through `useSyncExternalStore`, holding the theme, the interface
  language, the active view and the command palette.
- `commands.ts` — the command palette index: every page, study, document and
  figure of the laboratory is reachable from the palette, opened with
  Ctrl/Cmd+K.

The views consume this store; nothing else lives here.
