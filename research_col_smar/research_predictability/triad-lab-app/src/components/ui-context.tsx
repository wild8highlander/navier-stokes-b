/**
 * The shared UI context: theme, colorblind mode, poster mode, the master
 * formula's hover focus and the tab navigator. Every drawing component
 * resolves its colors through it so the tokens stay single-sourced and the
 * formula can highlight sliders and curves across panels (advisor points
 * 4, 7, 12, 15).
 */

import { createContext, useContext } from "react";
import type { ThemeName } from "@/lib/palette.ts";

export type UiSettings = {
  theme: ThemeName;
  setTheme: (t: ThemeName) => void;
  colorblind: boolean;
  setColorblind: (v: boolean) => void;
  poster: boolean;
  setPoster: (v: boolean) => void;
  /** The hovered term of the master formula: "ea" | "eg" | "psi" | "cosThetaB" | null. */
  focus: string | null;
  setFocus: (f: string | null) => void;
  navigate: (tab: string) => void;
};

export const UiContext = createContext<UiSettings | null>(null);

export function useUi(): UiSettings {
  const ctx = useContext(UiContext);
  if (!ctx) {
    throw new Error("useUi must be used inside <UiContext.Provider>");
  }
  return ctx;
}
