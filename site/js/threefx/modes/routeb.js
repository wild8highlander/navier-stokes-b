/* ============================================================
   threefx/modes/routeb — Route B, the b-coherence channel (l5)
   The REAL B·Bridge protocol running in the 3D lab: the bridge-in-
   flow LES (physics/bridgeflow.js — spectral penalization + the
   Smagorinsky closure with the master-relation constant), with the
   per-step b-rotation ARMED: every step the resolved field is
   rotated by dt·θ_b (θ_b = arcsin b = 3.5765°) and re-projected.
   · heatmap: vorticity of the rotated field (turbo)
   · tracers advected by the solver velocity, colored by |u|
   · the two rounded piers match piersMask exactly
   · HUD: per-step angle dt·θ_b, cumulative angle with progress to
     the pinned l5 value 21.45900788570233° (dt = 0.004, N = 1500),
     the live isometry check ‖u′‖/‖u‖ − 1, the L4 divergence
     identity div u′ = −sin(φ)·ω, C_s(κ_S), ν_t/ν and St
   ============================================================ */

import * as THREE from 'three';
import { BridgeFlowSolver, masterCs } from '../../physics/bridgeflow.js';
import { ramp } from '../stage.js';
import { clamp } from '../../util.js';

const SCALE = 13;
/* the pinned cumulative rotation of protocol l5 */
const PIN_DEG = 21.45900788570233;
const PIN_STEPS = 1500, PIN_DT = 0.004;
const DT = 0.0015;

export function createRouteBMode(scene, env) {
  const { PALETTES, state, hud } = env;

  const group = new THREE.Group();
  group.visible = false;
  scene.add(group);

  const solver = new BridgeFlowSolver({ N: 128, Re: 150, kappaS: 1.0, routeB: true });

  /* ---------- the two piers (rounded rects of piersMask) ---------- */
  const pierMat = new THREE.MeshStandardMaterial({
    color: 0x9db4d8, roughness: 0.3, metalness: 0.72,
    emissive: 0x0a1526, emissiveIntensity: 0.55
  });
  const pierGeo = new THREE.BoxGeometry(0.10 * SCALE, 1.1, 0.14 * SCALE);
  for (const s of [-1, 1]) {
    const pier = new THREE.Mesh(pierGeo, pierMat);
    pier.position.set(0.30 * SCALE - SCALE / 2, -0.6, -((0.5 + s * 0.11) * SCALE - SCALE / 2));
    pier.castShadow = true;
    group.add(pier);
  }

  /* ---------- vorticity heatmap plane ---------- */
  const heatData = new Uint8Array(solver.base.N * solver.base.N * 4);
  const heatTex = new THREE.DataTexture(heatData, solver.base.N, solver.base.N, THREE.RGBAFormat);
  heatTex.magFilter = THREE.LinearFilter;
  heatTex.minFilter = THREE.LinearFilter;
  heatTex.needsUpdate = true;
  const plane = new THREE.Mesh(
    new THREE.PlaneGeometry(SCALE, SCALE),
    new THREE.MeshBasicMaterial({
      map: heatTex, transparent: true, opacity: 0.8,
      blending: THREE.AdditiveBlending, depthWrite: false
    })
  );
  plane.rotation.x = -Math.PI / 2;
  plane.position.y = -1.35;
  group.add(plane);

  /* ---------- tracers, colored by speed ---------- */
  const MAXP = 3200;
  const pPos = new Float32Array(MAXP * 3);
  const pCol = new Float32Array(MAXP * 3);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  pGeo.setAttribute('color', new THREE.BufferAttribute(pCol, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.085, vertexColors: true, transparent: true, opacity: 0.85,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const tracers = new THREE.Points(pGeo, pMat);
  group.add(tracers);
  for (let i = 0; i < MAXP; i++) {
    pPos[i * 3] = Math.random() * SCALE - SCALE / 2;
    pPos[i * 3 + 1] = -0.45 + Math.random() * 0.3;
    pPos[i * 3 + 2] = Math.random() * SCALE - SCALE / 2;
  }

  /* ---------- HUD ---------- */
  const hudEl = hud('routeb');
  const rows = {};
  const mk = (k, label) => {
    const row = document.createElement('div');
    row.className = 'lab3d__test';
    const lab = document.createElement('span');
    lab.textContent = label;
    const v = document.createElement('span');
    v.className = 'num';
    v.textContent = '—';
    row.append(lab, v);
    hudEl.append(row);
    rows[k] = v;
  };
  mk('perstep', 'dθ/step = dt·θ_b');
  mk('cum', 'Σ N·dt·θ_b');
  mk('pin', 'l5 pin ' + PIN_DEG.toFixed(3) + '°');
  mk('iso', '‖u′‖/‖u‖ − 1');
  mk('l4', 'div u′ + sinφ·ω');
  mk('cs', 'C_s(κ_S=1)');
  mk('nut', '⟨ν_t⟩/ν');
  mk('st', 'St');
  mk('t', 'flow-throughs');

  const stops = PALETTES[state.palette] || PALETTES.turbo;
  let frame = 0;
  const perStepDeg = DT * solver.thetaB * 180 / Math.PI;
  const pinSteps = PIN_DEG / perStepDeg;
  const N = solver.base.N;

  /* a live sample of the rotation isometry: R(φ) is orthogonal, so
     the worst |‖u′‖/‖u‖ − 1| over the field is pure round-off */
  function isometryWorst(phi) {
    let worst = 0;
    for (let k = 0; k < 64; k++) {
      const x = 0.05 + 0.9 * Math.random(), y = 0.05 + 0.9 * Math.random();
      const v = solver.velAt(x, y);
      const l0 = Math.hypot(v.x, v.y);
      if (l0 < 1e-8) continue;
      const c = Math.cos(phi), s = Math.sin(phi);
      const unx = v.x * c - v.y * s, uny = v.x * s + v.y * c;
      worst = Math.max(worst, Math.abs(Math.hypot(unx, uny) / l0 - 1));
    }
    return worst;
  }

  /* the L4 identity on the live field: a 2D rotation of a field by φ
     changes its divergence to div u′ = div u − sinφ·ω  (per point) */
  function divIdentityWorst(phi) {
    let worst = 0;
    const h = 0.008;
    for (let k = 0; k < 48; k++) {
      const x = 0.05 + 0.9 * Math.random(), y = 0.1 + 0.8 * Math.random();
      const c = Math.cos(phi), s = Math.sin(phi);
      const rot = (px, py, out) => {
        const v = solver.velAt(px, py);
        out.x = v.x * c - v.y * s;
        out.y = v.x * s + v.y * c;
      };
      const a = { x: 0, y: 0 }, b = { x: 0, y: 0 };
      rot(x + h, y, a); rot(x - h, y, b);
      const dudx = (a.x - b.x) / (2 * h);
      rot(x, y + h, a); rot(x, y - h, b);
      const dvdy = (a.y - b.y) / (2 * h);
      const d = dudx + dvdy;
      /* vorticity of the underlying state, nearest cell */
      const i = Math.min(N - 1, Math.max(0, Math.floor(x * N)));
      const j = Math.min(N - 1, Math.max(0, Math.floor(y * N)));
      const w = solver.base.vorticity()[j * N + i];
      worst = Math.max(worst, Math.abs(d + Math.sin(phi) * w));
    }
    return worst;
  }

  const handle = {
    id: 'routeb',
    icon: '<circle cx="7" cy="8" r="2.6"/><circle cx="7" cy="16" r="2.6"/><path d="M10 6.5h4l3 3M10 17.5h4l3-3"/><path d="M14 3l3 3.5L14 9.5"/>',
    framing: { dist: 14, height: 6.5 },
    group,
    update(h) {
      let steps = 2;
      while (steps--) solver.step(DT);
      frame++;

      /* vorticity texture every 2nd frame */
      if (frame % 2 === 0) {
        const w = solver.vorticity();
        let wmax = 1e-6;
        for (let i = 0; i < w.length; i++) wmax = Math.max(wmax, Math.abs(w[i]));
        for (let i = 0; i < w.length; i++) {
          const c = ramp(stops, clamp(Math.abs(w[i]) / (wmax * 0.65), 0, 1));
          heatData[i * 4] = c[0] * 255;
          heatData[i * 4 + 1] = c[1] * 255;
          heatData[i * 4 + 2] = c[2] * 255;
          heatData[i * 4 + 3] = 225;
        }
        heatTex.needsUpdate = true;
      }

      /* tracers advected by the solver velocity, colored by |u| */
      for (let i = 0; i < MAXP; i++) {
        let x = pPos[i * 3], z = pPos[i * 3 + 2];
        const v = solver.velAt((x + SCALE / 2) / SCALE, (z + SCALE / 2) / SCALE);
        x += v.x * h * 5.5;
        z += v.y * h * 5.5;
        if (x > SCALE / 2) x -= SCALE;
        pPos[i * 3] = x;
        pPos[i * 3 + 2] = clamp(z, -SCALE / 2, SCALE / 2);
        const s = clamp(Math.abs(v.x) / 2, 0, 1);
        pCol[i * 3] = 0.5 + s * 0.35;
        pCol[i * 3 + 1] = 0.35 + s * 0.25;
        pCol[i * 3 + 2] = 0.95;
      }
      pGeo.attributes.position.needsUpdate = true;
      pGeo.attributes.color.needsUpdate = true;

      /* HUD */
      const cum = solver.cumRotation;
      rows.perstep.textContent = perStepDeg.toExponential(2) + '°';
      rows.cum.textContent = cum.toFixed(3) + '° @ ' + solver.steps + ' steps';
      rows.pin.textContent = (100 * cum / PIN_DEG).toFixed(1) + '%  (N*=' + Math.round(pinSteps) + ')';
      rows.iso.textContent = isometryWorst(DT * solver.thetaB).toExponential(1);
      rows.l4.textContent = divIdentityWorst(DT * solver.thetaB).toExponential(2);
      rows.cs.textContent = masterCs(solver.kappaS).toFixed(7);
      rows.nut.textContent = solver.nuTshare ? '×' + solver.nuTshare.toFixed(2) : '—';
      const st = solver.stats();
      rows.st.textContent = st.St ? st.St.toFixed(3) : '—';
      rows.t.textContent = (solver.base.t * solver.base.baseU / solver.base.D).toFixed(1);
    },
    dispose() {
      pierGeo.dispose(); pierMat.dispose();
      plane.geometry.dispose(); plane.material.map.dispose(); plane.material.dispose();
      pGeo.dispose(); pMat.dispose();
    }
  };

  return handle;
}
