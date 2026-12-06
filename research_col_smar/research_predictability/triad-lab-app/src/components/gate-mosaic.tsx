/**
 * The gate battery as a mosaic (advisor point 13): 41 cells in a grid by
 * groups L / B / E. During a run the cells light up in sequence (the worker
 * posts one gate at a time); the result is stamped — PASS n / FAIL n /
 * SKIP n / INFO n inside a verification seal. A click expands the cell into
 * a detail strip: the value and the declared band and the tier.
 */

import { useState, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";
import { paletteOf } from "@/lib/palette.ts";
import type { Gate } from "@/lib/gates.ts";

const GROUPS: Array<{ id: string; title: string; match: (id: string) => boolean; hint: string }> = [
  { id: "L", title: "registered laws & plumbing", match: (id) => id.startsWith("L"), hint: "L01–L29: the closed forms, the detector, the stack, the ML wiring" },
  { id: "B", title: "the b-protocol", match: (id) => id.startsWith("B"), hint: "B1–B5: the constant, the rotation, the identities, the chain, the barrier" },
  { id: "E", title: "empirical (honest skips)", match: (id) => id.startsWith("E"), hint: "E01–E06: real archives, not attachable in the browser — SKIP with the reason" },
];

function shortLabel(id: string): string {
  return id.length <= 3 ? id : id;
}

export function GateMosaic({
  gates,
  running,
  stamp,
  elapsed,
}: {
  gates: Gate[];
  running: boolean;
  stamp: string | null;
  elapsed: number | null;
}): ReactNode {
  const ui = useUi();
  const p = paletteOf(ui.theme);
  const [openId, setOpenId] = useState<string | null>(null);
  const byId = new Map(gates.map((g) => [g.id, g]));
  const open = openId ? byId.get(openId) : null;
  const lastIndex = gates.length - 1;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-4">
        {GROUPS.map((grp) => {
          const ids = gates.length > 0 ? gates.filter((g) => grp.match(g.id)).map((g) => g.id) : [];
          return (
            <div key={grp.id} className="min-w-0">
              <p className="mb-1.5 font-mono text-[11px] text-subtle" title={grp.hint}>
                <span className="text-fg">{grp.id}</span> · {grp.title}
              </p>
              <div className="flex flex-wrap gap-1.5" role="group" aria-label={`Gates ${grp.id}`}>
                {ids.length === 0 ? (
                  <span className="font-mono text-[11px] text-subtle">—</span>
                ) : (
                  ids.map((id) => {
                    const g = byId.get(id);
                    const idx = g ? gates.indexOf(g) : -1;
                    const lit = idx >= 0 && idx <= lastIndex;
                    return (
                      <button
                        key={id}
                        type="button"
                        className="gate-cell"
                        data-status={g?.status ?? "PENDING"}
                        data-lit={gates.length > 0 ? (lit ? "true" : "false") : "true"}
                        data-just-lit={running && idx === lastIndex ? "true" : "false"}
                        onClick={() => setOpenId(openId === id ? null : id)}
                        aria-expanded={openId === id}
                        title={g ? `${id} · ${g.status} — ${g.title}` : id}
                      >
                        {shortLabel(id)}
                      </button>
                    );
                  })
                )}
              </div>
            </div>
          );
        })}
        {stamp && !running ? (
          <div className="stamp ml-auto" role="status" aria-label={`Battery result: ${stamp}`}>
            <span className="text-sm font-semibold tracking-wide">{stamp}</span>
            {elapsed !== null ? <span className="text-[11px] opacity-80">{(elapsed / 1000).toFixed(2)} s in-browser · bands declared before the run</span> : null}
          </div>
        ) : null}
      </div>

      {/* the legend: shape + color, never color alone (point 12 discipline) */}
      <div className="flex flex-wrap items-center gap-x-4 gap-y-1 font-mono text-[11px] text-subtle">
        <span className="inline-flex items-center gap-1.5">
          <span className="gate-cell" data-status="PASS" style={{ width: "1.4rem", height: "1.4rem", fontSize: 9 }}>A</span> PASS
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="gate-cell" data-status="SKIP" style={{ width: "1.4rem", height: "1.4rem", fontSize: 9 }}>A</span> SKIP (dashed)
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="gate-cell" data-status="INFO" style={{ width: "1.4rem", height: "1.4rem", fontSize: 9 }}>A</span> INFO
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="gate-cell" data-status="FAIL" style={{ width: "1.4rem", height: "1.4rem", fontSize: 9 }}>A</span> FAIL
        </span>
      </div>

      {open ? (
        <div className="card-raised rise p-4">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <p className="font-mono text-sm text-fg">
              {open.id} · <span className="text-muted">{open.tier}</span>
            </p>
            <p className={`font-mono text-sm ${open.status === "PASS" ? "text-pass" : open.status === "FAIL" ? "text-fail" : open.status === "SKIP" ? "text-subtle" : "text-muted"}`}>
              {open.status}
            </p>
          </div>
          <p className="mt-1.5 text-sm leading-relaxed text-muted">{open.title}</p>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <div className="well px-3 py-2">
              <p className="text-[11px] font-mono text-subtle">value</p>
              <p className="mt-1 break-all font-mono text-xs text-fg tnum">{open.value}</p>
            </div>
            <div className="well px-3 py-2">
              <p className="text-[11px] font-mono text-subtle">band (declared)</p>
              <p className="mt-1 break-all font-mono text-xs text-fg">{open.band}</p>
            </div>
          </div>
          <p className="mt-3 text-xs leading-relaxed text-subtle">
            The band was fixed before any run and is never edited after one; the same gate runs in the node:test
            suite on every commit. PASS color: {p.pass}.
          </p>
        </div>
      ) : null}
    </div>
  );
}
