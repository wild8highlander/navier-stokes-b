/**
 * The motion system (advisor point 14): one declaration of durations and
 * easings (already in CSS custom properties from tokens.json), a
 * reduced-motion hook, and the view-transition helper for panel switches.
 */

import { useEffect, useState } from "react";

/** Live prefers-reduced-motion state (re-subscribes if the user flips it). */
export function useReducedMotion(): boolean {
  const [reduce, setReduce] = useState(() =>
    typeof window === "undefined" ? false : window.matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    const on = () => setReduce(mq.matches);
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, []);
  return reduce;
}

/** Duration tokens in ms for JS-driven animations (mirrors tokens.motion). */
export const DUR = { fast: 120, med: 220, slow: 420, curveMorph: 180 } as const;

/**
 * The tokens' ease-out-soft, cubic-bezier(0.22, 1, 0.36, 1), evaluated by
 * Newton on the x-parametrization; three iterations are plenty for 180 ms
 * moves. Used by JS animators (curve morphing, the hero digit reveal).
 */
export function cubicEase(u: number): number {
  const x1 = 0.22, y1 = 1.0, x2 = 0.36, y2 = 1.0;
  const bez = (t: number, a: number, c: number) =>
    3 * a * (1 - t) ** 2 * t + 3 * c * (1 - t) * t * t + t ** 3;
  let t = Math.min(1, Math.max(0, u));
  for (let i = 0; i < 3; i++) {
    const x = bez(t, x1, x2);
    const dx = (bez(Math.min(1, t + 1e-4), x1, x2) - x) / 1e-4;
    if (Math.abs(dx) < 1e-6) break;
    t -= (x - u) / dx;
    t = Math.min(1, Math.max(0, t));
  }
  return bez(t, y1, y2);
}

/**
 * Run `go()` inside a View Transition when the platform and the user both
 * allow it; otherwise it is a plain state update. Advisor point 14: smooth
 * panel changes without ever hijacking reduced-motion users.
 */
export function withViewTransition(go: () => void, reduce: boolean): void {
  const doc = document as Document & { startViewTransition?: (cb: () => void) => unknown };
  if (!reduce && typeof doc.startViewTransition === "function") {
    doc.startViewTransition(go);
  } else {
    go();
  }
}
