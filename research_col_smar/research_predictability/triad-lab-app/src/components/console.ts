/**
 * The shared console state: one declaration of the triad, its breathing
 * and the protocol switch; every panel reads the same derived quantities
 * so no two panels can disagree about a number.
 */

import type { Barrier } from "@/lib/bridge.ts";
import type { ChainResult, OmegaRange } from "@/lib/chain.ts";
import type { CycleMoments, CycleQuadrature, CycleRange } from "@/lib/cycle.ts";
import type { BreathSource, Breathing } from "@/lib/state.ts";

export type ConsoleParams = {
  a: number;
  gamma: number;
  ea: number;
  eg: number;
  psi: number;
  sigma: number;
  nu: number;
  ell: number;
  source: BreathSource;
  bOn: boolean;
};

export type ConsoleState = ConsoleParams & {
  breathing: Breathing;
  chain: ChainResult;
  moments: CycleMoments | null;
  quadrature: CycleQuadrature | null;
  range: CycleRange | null;
  interval: OmegaRange | null;
  barrierRaw: Barrier | null;
  barrierB: Barrier | null;
  barrier: Barrier | null;
  regime: string;
};

export type PanelProps = {
  state: ConsoleState;
  setParams: (patch: Partial<ConsoleParams>) => void;
};
