/**
 * URL state (advisor point 15): the console is linkable. Every declared
 * parameter, the active tab, the theme and the display toggles serialize
 * into the query string; the tab also lives in the hash for deep links
 * (#gates). roundtrip: parse -> state, state -> query, debounced writes via
 * history.replaceState (no history spam while dragging a slider).
 */

import type { ConsoleParams } from "@/components/console.ts";

export type TabId = string;

export type UrlState = {
  tab: TabId;
  params: ConsoleParams;
  theme: "slate" | "paper";
  colorblind: boolean;
  poster: boolean;
};

const NUM_KEYS = ["a", "gamma", "ea", "eg", "psi", "sigma", "nu", "ell"] as const;
const DEFAULTS: ConsoleParams = {
  a: 1,
  gamma: 1,
  ea: 0.37,
  eg: 0.52,
  psi: 0.8,
  sigma: 0.05,
  nu: 0.02,
  ell: 0.8,
  source: "declared",
  bOn: true,
};

/** Read the URL into a state patch (missing keys keep the defaults). */
export function parseUrl(): UrlState {
  const q = new URLSearchParams(window.location.search);
  const hash = window.location.hash.replace(/^#\/?/, "");
  const params: ConsoleParams = { ...DEFAULTS };
  for (const k of NUM_KEYS) {
    const v = q.get(k);
    if (v !== null) {
      const n = Number(v);
      if (Number.isFinite(n)) params[k] = n;
    }
  }
  const src = q.get("source");
  if (src === "declared" || src === "gauge" || src === "measured" || src === "none") params.source = src;
  const bon = q.get("b");
  if (bon !== null) params.bOn = bon !== "0" && bon !== "false";
  const theme = q.get("theme") === "paper" ? "paper" : "slate";
  const cb = q.get("cb") === "1";
  const poster = q.get("poster") === "1";
  return { tab: hash || "chain", params, theme, colorblind: cb, poster };
}

/** Serialize the state; empty-string values (defaults) are omitted. */
export function serializeUrl(s: UrlState): string {
  const q = new URLSearchParams();
  for (const k of NUM_KEYS) {
    const v = s.params[k];
    if (v !== DEFAULTS[k]) q.set(k, trimNum(v));
  }
  if (s.params.source !== DEFAULTS.source) q.set("source", s.params.source);
  if (s.params.bOn !== DEFAULTS.bOn) q.set("b", s.params.bOn ? "1" : "0");
  if (s.theme !== "slate") q.set("theme", s.theme);
  if (s.colorblind) q.set("cb", "1");
  if (s.poster) q.set("poster", "1");
  const qs = q.toString();
  return `#/${s.tab}${qs ? `?${qs}` : ""}`;
}

function trimNum(v: number): string {
  return String(Number(v.toFixed(5)));
}

let writeTimer = 0;

/** Debounced replaceState so slider drags do not flood the session. */
export function writeUrl(s: UrlState, immediate = false): void {
  const run = () => {
    const url = `${window.location.pathname}${window.location.search}${serializeUrl(s)}`;
    window.history.replaceState(null, "", url);
  };
  if (immediate) {
    window.clearTimeout(writeTimer);
    run();
    return;
  }
  window.clearTimeout(writeTimer);
  writeTimer = window.setTimeout(run, 180);
}

/** The shareable link with the full state (used by the palette and export). */
export function stateLink(s: UrlState): string {
  return `${window.location.origin}${window.location.pathname}#${serializeUrl(s).slice(1)}`;
}
