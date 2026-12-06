/**
 * The gate battery on a worker thread (advisor point 14): the 41 gates and
 * the detector-heavy checks run off the main thread, one message per gate,
 * so the UI never stutters and the mosaic can light up live at 120 fps.
 * Structured clone carries the plain Gate objects; the worker is created as
 * a module worker by the gates panel via `new URL(..., import.meta.url)`.
 */

import { GATE_RUNNERS, summarize, type Gate } from "@/lib/gates.ts";

export type WorkerRequest = { type: "run" };
export type WorkerMessage =
  | { type: "gate"; index: number; gate: Gate }
  | { type: "done"; elapsed: number; summary: string }
  | { type: "error"; message: string };

self.onmessage = (event: MessageEvent<WorkerRequest>) => {
  if (event.data?.type !== "run") return;
  const t0 = performance.now();
  try {
    const gates: Gate[] = [];
    GATE_RUNNERS.forEach((run, index) => {
      const gate = run();
      gates.push(gate);
      const message: WorkerMessage = { type: "gate", index, gate };
      (self as unknown as Worker).postMessage(message);
    });
    const done: WorkerMessage = {
      type: "done",
      elapsed: performance.now() - t0,
      summary: `${summarize(gates)} · seed 20261205`,
    };
    (self as unknown as Worker).postMessage(done);
  } catch (err) {
    const message: WorkerMessage = { type: "error", message: err instanceof Error ? err.message : String(err) };
    (self as unknown as Worker).postMessage(message);
  }
};
