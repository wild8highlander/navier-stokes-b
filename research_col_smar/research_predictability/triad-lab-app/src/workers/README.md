# Web Workers

- `gates.worker.ts` — runs the 41-gate verification battery and the detector
  checks off the main thread, cell by cell, so the UI stays responsive
  during a run.

Where workers are unavailable, the app falls back to chunked main-thread
execution.
