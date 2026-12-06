import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { VerticalStack, demoStack } from "./stack.ts";
import { evaluate } from "./chain.ts";
import { TriadState } from "./state.ts";
import { kUnified } from "./laws.ts";

describe("the vertical stack", () => {
  it("matches vortices between levels by minimal displacement with signs", () => {
    const s = demoStack();
    assert.equal(s.levels.length, 3);
    assert.deepEqual(s.p, [850, 500, 250]);
    // the matched levels keep the sign pattern of the reference (bottom) level
    for (const l of s.levels) {
      assert.equal(l.state.signPattern, "++-");
    }
  });

  it("closes the chain at every level of the demo stack (L10)", () => {
    const s = demoStack();
    const rows = s.chain();
    assert.ok(rows.every((r) => r.status === "OK"));
    const sm = s.smoothness(64);
    assert.equal(sm.ok, true);
    assert.ok((sm.maxDlnK ?? Infinity) <= 0.05);
  });

  it("refuses a level outside the admissible domain", () => {
    const rows = demoStack(1.05).chain();
    assert.equal(rows.at(-1)!.status, "INADMISSIBLE");
  });

  it("computes the twist and tilt between neighbouring levels", () => {
    const rows = demoStack().twistAndTilt();
    assert.equal(rows.length, 2);
    for (const r of rows) {
      assert.ok(r.twistDwDlnP !== null && Number.isFinite(r.twistDwDlnP));
      assert.ok(r.tiltLen >= 0);
    }
  });

  it("keeps the resolution-invariant slope stable and cuts the jump (L19)", () => {
    const s = demoStack();
    const k32 = s.kSlopeMax(32);
    const k64 = s.kSlopeMax(64);
    const k128 = s.kSlopeMax(128);
    assert.ok(k64 <= 1.1 * k32);
    assert.ok(k128 <= 1.1 * k64);
    assert.ok(k128 <= 0.5);
    const jump = demoStack(0.3, true).kSlopeMax(128);
    assert.ok(jump > 0.5);
  });

  it("interpolates smoothly in ln p between levels", () => {
    const s = demoStack();
    const mid = s.at(600);
    assert.equal(mid.state.levelHpa, 600);
    assert.ok(mid.state.a > 1.0 && mid.state.a < 1.15);
    const fine = s.fine(16);
    assert.equal(fine.length, 16);
    // monotone pressure from the bottom up
    for (let i = 1; i < fine.length; i++) {
      assert.ok(fine[i]!.state.levelHpa! < fine[i - 1]!.state.levelHpa!);
    }
  });

  it("keeps the breathing correction N-independent on interpolated levels", () => {
    const s = demoStack();
    const l = s.at(600);
    const expected = kUnified(l.breathing.ea, l.breathing.eg, l.breathing.psi);
    // the chain evaluated at the interpolated level carries the interpolated breathing
    const interpolated = evaluate(l.state.gammaTot, l.state.a, l.breathing, 0);
    assert.ok(Math.abs(interpolated.K! - expected) < 1e-12);
    // the recorded 500 hPa level keeps its own declared breathing
    const level500 = s.chain().find((_, i) => s.p[i] === 500)!;
    assert.ok(level500.K !== interpolated.K);
  });

  it("throws on a single-level stack", () => {
    const st = TriadState.equilateral(1, [1, 1, -0.6]);
    assert.throws(
      () =>
        new VerticalStack([
          { state: new TriadState(st.xy.map((p) => [...p] as [number, number]), [...st.gamma], 850), breathing: { ea: 0.3, eg: 0.2, psi: 0.3, source: "declared" } },
        ]),
    );
  });
});
