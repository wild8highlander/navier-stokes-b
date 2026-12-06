import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { addPeakNoise, detectTriad, syntheticSnapshot, vorticityFromUV } from "./detect.ts";
import { TriadState } from "./state.ts";
import { DECLARED_SEED } from "./rng.ts";

describe("the snapshot detector", () => {
  const xy: Array<[number, number]> = [
    [50, 60],
    [80, 60],
    [65, 86],
  ];
  const gamma = [1.0, 1.0, -0.6];

  function match(st: TriadState): number[] {
    return xy.map((p) => {
      let bi = 0;
      let bd = Infinity;
      st.xy.forEach((q, i) => {
        const d = Math.hypot(q[0]! - p[0]!, q[1]! - p[1]!);
        if (d < bd) {
          bd = d;
          bi = i;
        }
      });
      return bi;
    });
  }

  it("finds the clean triad: centers, circulations, side, signs (L07)", () => {
    const res = detectTriad(syntheticSnapshot(xy, gamma));
    assert.equal(res.ok, true);
    const st = res.state!;
    const perm = match(st);
    const cen = Math.max(...perm.map((p, i) => Math.hypot(st.xy[p]![0]! - xy[i]![0]!, st.xy[p]![1]! - xy[i]![1]!)));
    assert.ok(cen <= 0.5);
    const gam = Math.max(...perm.map((p, i) => Math.abs(st.gamma[p]! - gamma[i]!) / Math.abs(gamma[i]!)));
    assert.ok(gam <= 0.03);
    const sides = [0, 1, 2].map((i) => Math.hypot(xy[i]![0]! - xy[(i + 1) % 3]![0]!, xy[i]![1]! - xy[(i + 1) % 3]![1]!));
    const aTrue = sides.reduce((s, v) => s + v, 0) / 3;
    assert.ok(Math.abs(st.a - aTrue) / aTrue <= 0.01);
    assert.equal(st.signPattern, "++-");
  });

  it("survives 2% peak noise on five declared seeds (L17)", () => {
    const noisyXy: Array<[number, number]> = [
      [50.37, 60.81],
      [80.64, 59.52],
      [65.23, 86.17],
    ];
    const sides = [0, 1, 2].map((i) =>
      Math.hypot(noisyXy[i]![0]! - noisyXy[(i + 1) % 3]![0]!, noisyXy[i]![1]! - noisyXy[(i + 1) % 3]![1]!),
    );
    const aTrue = sides.reduce((s, v) => s + v, 0) / 3;
    let fails = 0;
    for (let seed = DECLARED_SEED; seed < DECLARED_SEED + 5; seed++) {
      const snap = addPeakNoise(syntheticSnapshot(noisyXy, gamma), 0.02, seed);
      const res = detectTriad(snap);
      if (!res.ok || !res.state || res.state.signPattern !== "++-") {
        fails++;
        continue;
      }
      const st = res.state;
      const perm = noisyXy.map((p) => {
        let bi = 0;
        let bd = Infinity;
        st.xy.forEach((q, i) => {
          const d = Math.hypot(q[0]! - p[0]!, q[1]! - p[1]!);
          if (d < bd) {
            bd = d;
            bi = i;
          }
        });
        return bi;
      });
      const gam = Math.max(...perm.map((p, i) => Math.abs(st.gamma[p]! - gamma[i]!) / Math.abs(gamma[i]!)));
      assert.ok(gam <= 0.06);
      assert.ok(Math.abs(st.a - aTrue) / aTrue <= 0.02);
    }
    assert.equal(fails, 0);
  });

  it("refuses a field with too few extrema", () => {
    const flat = syntheticSnapshot(
      [
        [80, 80],
        [80, 80],
        [80, 80],
      ],
      [1, 1, 1],
    );
    const res = detectTriad(flat);
    assert.equal(res.ok, false);
  });

  it("computes vorticity from velocity fields (the honest input)", () => {
    // a solid-body rotation u = -Omega*y/2, v = Omega*x/2 has constant zeta = Omega
    const rows = 32;
    const cols = 32;
    const dx = 1;
    const omega = 0.5;
    const u = new Float64Array(rows * cols);
    const v = new Float64Array(rows * cols);
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const y = r - rows / 2;
        const x = c - cols / 2;
        u[r * cols + c] = (-omega * y) / 2;
        v[r * cols + c] = (omega * x) / 2;
      }
    }
    const zeta = vorticityFromUV(u, v, rows, cols, dx);
    // interior average close to Omega (boundary cells degrade)
    let acc = 0;
    let n = 0;
    for (let r = 2; r < rows - 2; r++) {
      for (let c = 2; c < cols - 2; c++) {
        acc += zeta[r * cols + c]!;
        n++;
      }
    }
    assert.ok(Math.abs(acc / n - omega) < 1e-9);
  });
});
