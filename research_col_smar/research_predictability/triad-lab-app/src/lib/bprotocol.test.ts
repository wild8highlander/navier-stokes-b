import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  applyMatrix,
  bBraking,
  bDivergence,
  bPropagate,
  bRotationOmega,
  determinant3,
  energyLedger,
  rodriguesMatrix,
  rodriguesRotate,
  rotationInvariants,
} from "./bprotocol.ts";
import { B_STAR, COS_THETA_B, SIN_THETA_B, THETA_B } from "./constants.ts";
import { triadToBarrier } from "./bridge.ts";
import { evaluate } from "./chain.ts";
import { NO_BREATHING } from "./state.ts";

describe("the universal b-correction protocol", () => {
  // B1
  it("is a closed form with sin(theta_b) = b exactly", () => {
    assert.equal(SIN_THETA_B - B_STAR, 0);
    assert.ok(Math.abs(B_STAR - 1 / (4 * Math.PI + 2 * Math.sqrt(3))) < 1e-18);
    assert.ok(Math.abs(B_STAR - 0.06238119412102823) < 1e-17);
    assert.ok(Math.abs(COS_THETA_B - 0.9980523967307701) < 2e-16);
    assert.ok(Math.abs(COS_THETA_B - Math.sqrt(1 - B_STAR * B_STAR)) < 2e-16);
    assert.ok(Math.abs(THETA_B - 0.062421723636155446) < 5e-18);
  });

  // B2
  it("rotates without stretching: |u'| = |u|, the split is exact", () => {
    const w: [number, number, number] = [0.3, -1.2, 0.45];
    const u: [number, number, number] = [1.7, -0.4, 2.2];
    const u2 = rodriguesRotate(u, w);
    assert.ok(Math.abs(Math.hypot(...u2) - Math.hypot(...u)) < 1e-12);
    const wn = Math.hypot(...w);
    const unit: [number, number, number] = [w[0]! / wn, w[1]! / wn, w[2]! / wn];
    const dot = u[0]! * unit[0]! + u[1]! * unit[1]! + u[2]! * unit[2]!;
    const par: [number, number, number] = [dot * unit[0]!, dot * unit[1]!, dot * unit[2]!];
    const perp: [number, number, number] = [u[0]! - par[0]!, u[1]! - par[1]!, u[2]! - par[2]!];
    const perp2: [number, number, number] = [u2[0]! - par[0]!, u2[1]! - par[1]!, u2[2]! - par[2]!];
    assert.ok(Math.abs(Math.hypot(...perp2) - Math.hypot(...perp)) < 1e-12);
    const d = perp2[0]! * perp[0]! + perp2[1]! * perp[1]! + perp2[2]! * perp[2]!;
    assert.ok(Math.abs(d / Math.hypot(...perp) ** 2 - Math.cos(THETA_B)) < 1e-12);
    // energy-neutrality at an arbitrary protocol angle as well
    const u3 = rodriguesRotate(u, w, 1.234);
    assert.ok(Math.abs(Math.hypot(...u3) - Math.hypot(...u)) < 1e-12);
  });

  it("agrees between the vector form and the matrix form; det R = 1; trace = 1+2cos", () => {
    const w: [number, number, number] = [0.3, -1.2, 0.45];
    const u: [number, number, number] = [1.7, -0.4, 2.2];
    const byVector = rodriguesRotate(u, w);
    const byMatrix = applyMatrix(rodriguesMatrix(w), u);
    assert.ok(Math.abs(byVector[0]! - byMatrix[0]!) < 1e-12);
    assert.ok(Math.abs(byVector[1]! - byMatrix[1]!) < 1e-12);
    assert.ok(Math.abs(byVector[2]! - byMatrix[2]!) < 1e-12);
    const m = rodriguesMatrix(w);
    assert.ok(Math.abs(determinant3(m) - 1) < 1e-12);
    const inv = rotationInvariants(w);
    assert.ok(Math.abs(inv.trace - (1 + 2 * Math.cos(THETA_B))) < 1e-12);
    assert.ok(Math.abs(inv.spectrumImAbs - Math.sin(THETA_B)) < 1e-12);
  });

  // B3
  it("rescales the vorticity and leaves the divergence residue", () => {
    const omega = 2.71;
    assert.ok(Math.abs(bRotationOmega(omega) - omega * COS_THETA_B) < 1e-18);
    assert.ok(Math.abs(bDivergence(omega) + B_STAR * omega) < 1e-18);
    assert.ok(bDivergence(omega) < 0);
    assert.ok(Math.abs(bBraking() - (1 - COS_THETA_B)) < 1e-18);
    assert.ok(Math.abs(bBraking() - 1.9476e-3) < 1e-6);
  });

  // B4
  it("brakes the closed chain by cos(theta_b) and refuses honestly", () => {
    const br = { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" as const };
    const chain = evaluate(1, 1, br, 0.05);
    assert.equal(chain.status, "OK");
    assert.ok(Math.abs(chain.omegaB! - chain.omegaEff! * COS_THETA_B) < 1e-18);
    assert.equal(evaluate(1, 1, NO_BREATHING, 0).omegaB, null);
    assert.equal(evaluate(1, 1, { ea: 1, eg: 0, psi: 0, source: "declared" }, 0).omegaB, null);
  });

  // B5
  it("keeps the barrier self-consistent under the protocol", () => {
    const br = { ea: 0.37, eg: 0.52, psi: 0.8, source: "declared" as const };
    const chain = evaluate(1, 1, br, 0);
    const raw = triadToBarrier(chain.omegaEff!, 1, 0.02);
    const braked = triadToBarrier(chain.omegaEff! * COS_THETA_B, 1, 0.02);
    assert.ok(Math.abs(braked.kstar - braked.kstarDirect) / braked.kstar < 1e-12);
    assert.ok(Math.abs(braked.kstar / raw.kstar - COS_THETA_B ** 0.75) < 1e-12);
    assert.ok(Math.abs(braked.eps / raw.eps - COS_THETA_B ** 3) < 1e-12);
    const prop = bPropagate(chain.omegaEff!, raw.eps, raw.kstar);
    assert.ok(Math.abs(prop.omegaB - chain.omegaEff! * COS_THETA_B) < 1e-18);
    assert.ok(Math.abs(prop.peakPiB - (4 / 9) * braked.kstar) < 1e-12);
    assert.ok(prop.cancellationDeviation < 1e-12);
  });

  it("ledger: the parallel part is untouched, the perpendicular turns by exactly theta_b", () => {
    const w: [number, number, number] = [0.3, -1.2, 0.45];
    const u: [number, number, number] = [1.7, -0.4, 2.2];
    const ledger = energyLedger(u, w);
    assert.ok(ledger.normDrift < 1e-12);
    assert.ok(Math.abs(ledger.parallelAfter - ledger.parallelBefore) < 1e-12);
    assert.ok(Math.abs(ledger.perpendicularTurn - THETA_B) < 1e-12);
    assert.ok(Math.abs(ledger.perpendicularAfter - ledger.perpendicularBefore) < 1e-12);
    assert.equal(ledger.energyInjected, 0);
    assert.ok(Math.abs(ledger.divergenceResidue(1) + B_STAR) < 1e-18);
  });
});
