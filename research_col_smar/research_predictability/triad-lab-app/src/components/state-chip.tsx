/**
 * Honest states as a signature aesthetic (advisor point 12): the statuses of
 * the chain are drawn — a shape and a color each, never color alone — and a
 * refusal renders as a "ghost" plot: the admissible boundary curve, hatched,
 * with the reason. The law going silent becomes legible, not empty.
 */

import type { ReactNode } from "react";
import { paletteOf, type ThemeName } from "@/lib/palette.ts";

export type ChainStatusLike = "OK" | "INADMISSIBLE" | "NO_BREATHING" | "ILL_POSED" | "SKIP" | "INFO" | "PASS" | "FAIL";

/** Distinct glyph per status: shape first, color second. */
function StatusGlyph({ status, color }: { status: ChainStatusLike; color: string }): ReactNode {
  const s = 12;
  const common = { width: s, height: s, viewBox: "0 0 12 12", "aria-hidden": true as const };
  switch (status) {
    case "OK":
    case "PASS":
      return (
        <svg {...common}>
          <circle cx="6" cy="6" r="5.2" fill="none" stroke={color} strokeWidth="1.4" />
          <path d="M3.4 6.2 L5.2 8 L8.8 4.2" fill="none" stroke={color} strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    case "INADMISSIBLE":
    case "FAIL":
      return (
        <svg {...common}>
          <path d="M3.8 0.8 H8.2 L11.2 3.8 V8.2 L8.2 11.2 H3.8 L0.8 8.2 V3.8 Z" fill="none" stroke={color} strokeWidth="1.4" />
          <path d="M2.6 9.4 L9.4 2.6" stroke={color} strokeWidth="1.5" strokeLinecap="round" />
        </svg>
      );
    case "NO_BREATHING":
      return (
        <svg {...common}>
          <circle cx="6" cy="6" r="5.2" fill="none" stroke={color} strokeWidth="1.4" strokeDasharray="2.2 2" />
          <path d="M1.5 8.5 C3 6.8 4.5 6.8 6 8.5 C7.5 10.2 9 10.2 10.5 8.5" fill="none" stroke={color} strokeWidth="1.2" />
        </svg>
      );
    case "ILL_POSED":
      return (
        <svg {...common}>
          <path d="M2 9 C3 3 5 3 6 6 C7 9 9 9 10 3" fill="none" stroke={color} strokeWidth="1.4" strokeLinecap="round" />
        </svg>
      );
    case "SKIP":
      return (
        <svg {...common}>
          <rect x="1" y="1" width="10" height="10" rx="2" fill="none" stroke={color} strokeWidth="1.3" strokeDasharray="2.6 2.2" />
        </svg>
      );
    default: // INFO
      return (
        <svg {...common}>
          <circle cx="6" cy="6" r="5.2" fill="none" stroke={color} strokeWidth="1.3" />
          <path d="M6 5.2 V9" stroke={color} strokeWidth="1.5" strokeLinecap="round" />
          <circle cx="6" cy="3.2" r="0.9" fill={color} />
        </svg>
      );
  }
}

const VOICE: Record<ChainStatusLike, { role: "pass" | "warn" | "muted" | "subtle" }> = {
  OK: { role: "pass" },
  PASS: { role: "pass" },
  INADMISSIBLE: { role: "warn" },
  FAIL: { role: "warn" },
  ILL_POSED: { role: "warn" },
  NO_BREATHING: { role: "muted" },
  SKIP: { role: "subtle" },
  INFO: { role: "muted" },
};

/**
 * The status chip: glyph + label + (optional) reason. `title` carries the
 * long reason for the tooltip; the visible text stays one line.
 */
export function StatusChip({
  status,
  reason,
  theme,
  compact = false,
}: {
  status: ChainStatusLike;
  reason?: string;
  theme: ThemeName;
  compact?: boolean;
}): ReactNode {
  const p = paletteOf(theme);
  const role = VOICE[status].role;
  const color = role === "pass" ? p.pass : role === "warn" ? p.fail : role === "subtle" ? p.subtle : p.muted;
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-md px-2 py-0.5 font-mono text-xs"
      style={{
        color,
        boxShadow: `inset 0 0 0 1px color-mix(in srgb, ${color} 45%, transparent)`,
        background: `color-mix(in srgb, ${color} 8%, transparent)`,
      }}
      title={reason || status}
    >
      <StatusGlyph status={status} color={color} />
      {compact ? null : <span>{status}</span>}
      {reason && !compact ? (
        <span className="hidden max-w-28 truncate text-[11px] opacity-80 sm:inline" aria-hidden>
          {reason}
        </span>
      ) : null}
    </span>
  );
}

/**
 * The ghost overlay for refused plots: a hatched veil over the frozen
 * admissible-boundary curve plus the short refusal reason. Drawn INSIDE the
 * plot well, so the shape of the refusal is visible (point 12).
 */
export function GhostOverlay({ reason, hint }: { reason: string; hint?: string }): ReactNode {
  return (
    <div className="pointer-events-none absolute inset-0 z-10 flex items-end justify-center rounded-md">
      <div className="ghost-overlay" />
      <div
        className="card-raised pointer-events-auto mb-3 flex max-w-[92%] items-start gap-2 px-3 py-2"
        style={{ boxShadow: "var(--shadow-e2)" }}
      >
        <StatusGlyphInline status="INADMISSIBLE" />
        <div className="min-w-0">
          <p className="font-mono text-xs text-fg">{reason}</p>
          {hint ? <p className="mt-0.5 text-[11px] leading-snug text-muted">{hint}</p> : null}
        </div>
      </div>
    </div>
  );
}

function StatusGlyphInline({ status }: { status: ChainStatusLike }): ReactNode {
  return (
    <span className="mt-0.5 shrink-0" aria-hidden>
      <StatusGlyph status={status} color="var(--color-fail)" />
    </span>
  );
}
