/**
 * The theme controller (advisor point 15): the dark slate theme and the warm
 * paper theme are the same document — one attribute on <html> swaps every
 * token. The choice persists in localStorage and in the URL state.
 */

import { useEffect, useState } from "react";
import type { ThemeName } from "@/lib/palette.ts";

const KEY = "triad-lab-theme";

function initial(): ThemeName {
  if (typeof window === "undefined") return "slate";
  const stored = window.localStorage.getItem(KEY);
  if (stored === "paper" || stored === "slate") return stored;
  return "slate"; // the lab default; paper is opt-in (and print-friendly)
}

/** Apply the theme attribute; returns the current theme. */
export function applyTheme(theme: ThemeName): void {
  document.documentElement.dataset.theme = theme;
  document
    .querySelector('meta[name="theme-color"]')
    ?.setAttribute("content", theme === "paper" ? "#f5f1e8" : "#101214");
}

/** React state + side effects for the theme toggle. */
export function useTheme(): [ThemeName, (t: ThemeName) => void] {
  const [theme, setTheme] = useState<ThemeName>(initial);
  useEffect(() => {
    applyTheme(theme);
    window.localStorage.setItem(KEY, theme);
  }, [theme]);
  return [theme, setTheme];
}
