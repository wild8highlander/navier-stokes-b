/**
 * The theory-aware slider (advisor point 11): the track knows the law it
 * feeds. Forbidden domains (|ea| >= 1, eg > 1 — ILL_POSED) are hatched on the
 * track itself, special values are marked, the value has a bubble and a
 * numeric input, double-click resets the declaration, and a hover on the
 * master formula's terms highlights the matching slider here.
 */

import { useState, type ReactNode } from "react";
import { useUi } from "@/components/ui-context.tsx";

export type SliderMark = { v: number; label: string };

export type LabSliderProps = {
  label: string;
  /** Key that links this slider to a master-formula term ("ea", "eg", "psi"...). */
  paramKey?: string;
  value: number;
  min: number;
  max: number;
  digits?: number;
  step?: number;
  disabled?: boolean;
  /** Forbidden sub-ranges drawn hatched: the law refuses there (ILL_POSED). */
  forbidden?: Array<[number, number]>;
  /** Special values marked on the track (e.g. eg = 1: the sign flip). */
  marks?: SliderMark[];
  /** Double-click reset target (the recorded default of the declaration). */
  defaultValue?: number;
  voice?: "slate" | "amber";
  hint?: string;
  onChange: (v: number) => void;
};

function clampV(v: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, v));
}

export function LabSlider({
  label,
  paramKey,
  value,
  min,
  max,
  digits = 3,
  step,
  disabled,
  forbidden = [],
  marks = [],
  defaultValue,
  voice = "slate",
  hint,
  onChange,
}: LabSliderProps): ReactNode {
  const ui = useUi();
  const [bubble, setBubble] = useState(false);
  const [numText, setNumText] = useState<string | null>(null);
  const focused = paramKey !== undefined && ui.focus === paramKey;
  const span = max - min || 1;
  const pct = (clampV(value, min, max) - min) / span;

  const committed = (v: number) => onChange(clampV(v, min, max));

  return (
    <div
      className={`group relative select-none ${disabled ? "opacity-50" : ""}`}
      data-focused={focused || undefined}
      style={
        focused
          ? {
              borderRadius: "var(--radius-md)",
              boxShadow: "var(--glow-amber)",
              padding: "0.25rem 0.4rem",
              margin: "-0.25rem -0.4rem",
            }
          : { padding: "0.25rem 0.4rem", margin: "-0.25rem -0.4rem" }
      }
    >
      <div className="flex items-baseline justify-between gap-3 text-sm">
        <span className="text-muted" title={hint}>
          {label}
        </span>
        <span className="flex items-center gap-2">
          <input
            type="number"
            className="tnum w-16 rounded-md border border-line bg-surface-2 px-1.5 py-0.5 text-right font-mono text-xs text-fg focus:border-accent focus:outline-none"
            value={numText ?? value.toFixed(digits)}
            min={min}
            max={max}
            step={step ?? span / 400}
            disabled={disabled}
            aria-label={`${label}, numeric input`}
            onChange={(e) => {
              setNumText(e.target.value);
              const n = Number(e.target.value);
              if (Number.isFinite(n)) committed(n);
            }}
            onBlur={() => setNumText(null)}
          />
        </span>
      </div>

      <div
        className="relative mt-1"
        onMouseEnter={() => setBubble(true)}
        onMouseLeave={() => setBubble(false)}
        onDoubleClick={() => {
          if (disabled || defaultValue === undefined) return;
          committed(defaultValue);
        }}
        title={defaultValue !== undefined ? "double-click resets the declaration" : undefined}
      >
        {/* the value bubble above the thumb */}
        {bubble && !disabled ? (
          <span
            className="card-raised pointer-events-none absolute -top-6 z-10 -translate-x-1/2 px-1.5 py-0.5 font-mono text-[11px] text-fg"
            style={{ left: `${pct * 100}%` }}
            aria-hidden
          >
            {value.toFixed(digits)}
          </span>
        ) : null}

        {/* forbidden zones: hatched, under the native track */}
        {forbidden.map(([lo, hi], i) => {
          const l = (clampV(lo, min, max) - min) / span;
          const r = (clampV(hi, min, max) - min) / span;
          return (
            <span
              key={i}
              className="pointer-events-none absolute inset-x-0 top-1/2 z-0 h-2.5 -translate-y-1/2 rounded-sm"
              style={{
                left: `${l * 100}%`,
                width: `${(r - l) * 100}%`,
                background:
                  "repeating-linear-gradient(-45deg, color-mix(in srgb, var(--color-fail) 34%, transparent) 0 3px, transparent 3px 7px)",
                boxShadow: "inset 0 0 0 1px color-mix(in srgb, var(--color-fail) 35%, transparent)",
              }}
              aria-hidden
            />
          );
        })}

        {/* special-value marks */}
        {marks.map((m, i) => {
          const l = (clampV(m.v, min, max) - min) / span;
          return (
            <span
              key={i}
              className="pointer-events-none absolute top-1/2 z-0 h-3.5 w-0.5 -translate-y-1/2 rounded-full"
              style={{
                left: `calc(${l * 100}% - 1px)`,
                background: "var(--color-line-strong)",
              }}
              title={m.label}
              aria-hidden
            >
              <span className="sr-only">{m.label}</span>
            </span>
          );
        })}

        <input
          className="lab-range relative z-10"
          data-voice={voice}
          type="range"
          min={min}
          max={max}
          step={step ?? span / 400}
          value={clampV(value, min, max)}
          disabled={disabled}
          aria-label={label}
          aria-valuetext={value.toFixed(digits)}
          onChange={(e) => committed(Number(e.target.value))}
        />
      </div>
    </div>
  );
}
