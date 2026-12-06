/**
 * The gates panel, generation 3: the self-verification battery as a mosaic
 * of 41 cells (L / B / E groups) that light up in sequence during the run.
 * The run happens on a Web Worker (advisor point 14) — the main thread only
 * receives one message per gate; if the platform has no module workers the
 * panel falls back to the chunked main-thread run. The result is stamped.
 * Bands are declared before any run and never edited after one.
 */

import { useEffect, useRef, useState, type ReactNode } from "react";
import { GateMosaic } from "@/components/gate-mosaic.tsx";
import { StatusChip } from "@/components/state-chip.tsx";
import { useUi } from "@/components/ui-context.tsx";
import { summarize, type Gate } from "@/lib/gates.ts";

type WorkerMessage =
  | { type: "gate"; index: number; gate: Gate }
  | { type: "done"; elapsed: number; summary: string }
  | { type: "error"; message: string };

export function GatesPanel({ batterySignal = 0 }: { batterySignal?: number }): ReactNode {
  const ui = useUi();
  const [gates, setGates] = useState<Gate[]>([]);
  const [running, setRunning] = useState(false);
  const [elapsed, setElapsed] = useState<number | null>(null);
  const [viaWorker, setViaWorker] = useState<boolean | null>(null);
  const cancelled = useRef(false);
  const workerRef = useRef<Worker | null>(null);
  const t0Ref = useRef(0);

  const stop = () => {
    cancelled.current = true;
    workerRef.current?.terminate();
    workerRef.current = null;
    setRunning(false);
  };

  const run = () => {
    cancelled.current = false;
    setRunning(true);
    setGates([]);
    setElapsed(null);
    t0Ref.current = performance.now();

    // the worker path: one message per gate, the main thread never blocks
    try {
      const worker = new Worker(new URL("../workers/gates.worker.ts", import.meta.url), { type: "module" });
      workerRef.current = worker;
      setViaWorker(true);
      worker.onmessage = (e: MessageEvent<WorkerMessage>) => {
        const m = e.data;
        if (m.type === "gate") {
          setGates((prev) => {
            const next = prev.slice();
            next[m.index] = m.gate;
            return next;
          });
        } else if (m.type === "done") {
          setElapsed(m.elapsed);
          setRunning(false);
          worker.terminate();
          workerRef.current = null;
        } else if (m.type === "error") {
          console.error("gate worker:", m.message);
          setRunning(false);
          worker.terminate();
          workerRef.current = null;
        }
      };
      worker.onerror = () => {
        worker.terminate();
        workerRef.current = null;
        void runOnMainThread();
      };
      worker.postMessage({ type: "run" });
      return;
    } catch {
      // no module workers: the honest fallback
    }
    void runOnMainThread();
  };

  const runOnMainThread = async () => {
    setViaWorker(false);
    const { GATE_RUNNERS } = await import("@/lib/gates.ts");
    const out: Gate[] = [];
    for (let i = 0; i < GATE_RUNNERS.length; i++) {
      if (cancelled.current) break;
      // yield to the event loop between gates so the mosaic fills live
      await new Promise((resolve) => setTimeout(resolve, 0));
      out.push(GATE_RUNNERS[i]!());
      setGates([...out]);
    }
    setElapsed(performance.now() - t0Ref.current);
    setRunning(false);
  };

  // the command palette can start a run remotely
  useEffect(() => {
    if (batterySignal > 0 && !running) run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [batterySignal]);

  useEffect(() => {
    return () => {
      cancelled.current = true;
      workerRef.current?.terminate();
      workerRef.current = null;
    };
  }, []);

  const summary = gates.length > 0 ? summarize(gates) : null;

  return (
    <div className="space-y-4 rise">
      <section className="card p-4 sm:p-5">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="font-display text-xl text-fg">The self-verification battery</h2>
            <p className="mt-1 max-w-2xl text-sm leading-relaxed text-muted">
              41 registry entries: the registered laws L01–L29, the protocol gates B1–B5 and the empirical E01–E06.
              The bands were declared before any run and are never edited after one. A gate that cannot be computed
              in the browser does not pretend: it reports SKIP with the reason.
            </p>
          </div>
          <div className="flex items-center gap-3">
            {running ? (
              <button type="button" onClick={stop} className="rounded-md bg-surface-2 px-3 py-2 text-sm text-fg">
                Stop
              </button>
            ) : (
              <button type="button" onClick={run} className="rounded-md bg-accent px-3 py-2 text-sm text-accent-ink transition-transform hover:-translate-y-px">
                {gates.length > 0 ? "Re-run the battery" : "Run the battery"}
              </button>
            )}
            {summary ? (
              <span className="font-mono text-sm text-fg tnum">
                {summary}
                {elapsed !== null && !running ? ` · ${(elapsed / 1000).toFixed(2)} s` : ""}
              </span>
            ) : null}
          </div>
        </div>

        <div className="mt-5">
          <GateMosaic
            gates={gates}
            running={running}
            stamp={summary}
            elapsed={elapsed}
          />
        </div>

        {gates.length === 0 ? (
          <p className="mt-4 text-sm text-muted">
            Press "Run the battery" to compute every gate live in the browser: closed forms against quadratures,
            anchors against pinned digits, the Kirchhoff dynamics against the straight line, the detector against
            noise, the protocol against its own identities. Roughly two to four seconds, on a worker thread.
          </p>
        ) : (
          <details className="mt-4">
            <summary className="cursor-pointer font-mono text-xs text-subtle">the full table (gate · tier · value · band)</summary>
            <div className="mt-2 overflow-x-auto">
              <table className="w-full min-w-[760px] text-sm">
                <thead>
                  <tr className="text-left text-xs text-subtle">
                    <th className="py-2 pr-3">gate</th>
                    <th className="py-2 pr-3">tier</th>
                    <th className="py-2 pr-3">status</th>
                    <th className="py-2 pr-3">what it establishes</th>
                    <th className="py-2 pr-3">value</th>
                    <th className="py-2 pr-3">band (declared)</th>
                  </tr>
                </thead>
                <tbody>
                  {gates.map((gt) => (
                    <tr key={gt.id} className="border-t border-line/60 align-top">
                      <td className="py-2 pr-3 font-mono text-fg">{gt.id}</td>
                      <td className="py-2 pr-3 text-xs text-subtle">{gt.tier}</td>
                      <td className="py-2 pr-3">
                        <StatusChip status={gt.status} theme={ui.theme} compact />
                      </td>
                      <td className="py-2 pr-3 text-muted">{gt.title}</td>
                      <td className="tnum py-2 pr-3 font-mono text-xs text-fg">{gt.value}</td>
                      <td className="py-2 pr-3 text-xs text-subtle">{gt.band}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        )}
      </section>

      <section className="card p-4 sm:p-5">
        <h3 className="font-display text-lg text-fg">Reading the statuses</h3>
        <ul className="mt-2 space-y-2 text-sm leading-relaxed text-muted">
          <li>
            <span className="font-mono text-pass">PASS</span> — the value sits inside the declared band. The band was
            fixed before the run; nothing is tuned afterwards.
          </li>
          <li>
            <span className="font-mono text-subtle">SKIP</span> — the gate cannot be computed here (external
            archives, real data). The reason is printed; pretending is forbidden.
          </li>
          <li>
            <span className="font-mono text-muted">INFO</span> — a recorded observation without a verdict (the
            TRX-13 sign change, the unknown-phase interval).
          </li>
          <li>
            <span className="font-mono text-fail">FAIL</span> — a law moved outside its band. In this build the
            battery ships with zero FAILs; the same battery runs in node:test on every commit.
          </li>
          <li className="text-xs text-subtle">
            run path: {viaWorker === null ? "—" : viaWorker ? "Web Worker (the main thread stays at 120 fps)" : "main thread, chunked (this platform has no module workers)"}
          </li>
        </ul>
      </section>
    </div>
  );
}
