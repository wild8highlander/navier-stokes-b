/* ============================================================
   threefx/bridge-scene — the B·Bridge flagship scene
   A bridge over a river, grounded in the repository's own science:
   · the flow under the deck around the two piers is the REAL
     spectral penalization solver (physics/bridgeflow.js → karman.js),
     at Re = 80–300, with the Smagorinsky closure whose constant is
     the master relation C_s(κ_S) = 1/(π·(3C_K/2)^{3/4}·√κ_S)
     (protocol p1a; C_s(1) = 0.1732659…, Lilly 0.17326, Δ = 6·10⁻⁶)
   · Route B (the b-coherence channel, protocol l5): every step the
     resolved field is rotated by dt·θ_b — the cumulative angle and
     the shedding response are read out live
   · the free surface couples to the flow: the elevation field is
     Σ sines − λ·∇·u (the surface responds to the divergence of the
     flow under it, FD from the solver velocity)
   ============================================================ */

import * as THREE from 'three';
import { createStage, PALETTES, ramp } from './stage.js';
import { BridgeFlowSolver, KAPPA_S_GAUSSIAN } from '../physics/bridgeflow.js';
import { clamp } from '../util.js';

const SCALE = 30;        /* solver box [0,1]² → scene span */
const HF = 64;           /* surface grid (HF+1)² */

export function createBridgeScene(container, opts = {}) {
  const stage = createStage(container, {
    fov: 40,
    position: [17, 10, 19],
    target: [0, 0.4, 0],
    bloom: true,
    bloomStrength: 0.6,
    ground: false
  });
  const { scene, camera, renderer } = stage;

  const solver = new BridgeFlowSolver({
    N: 128,
    Re: opts.Re || 150,
    kappaS: opts.kappaS ?? 1.0,
    routeB: opts.routeB ?? false
  });

  /* ---------------- water ---------------- */
  const surfGeo = new THREE.PlaneGeometry(SCALE, SCALE, HF, HF);
  surfGeo.rotateX(-Math.PI / 2);
  const surfPos = surfGeo.attributes.position;
  const surfCol = new Float32Array(surfPos.count * 3);
  surfGeo.setAttribute('color', new THREE.BufferAttribute(surfCol, 3));
  const surfMat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.16, metalness: 0.6,
    transparent: true, opacity: 0.93, side: THREE.DoubleSide
  });
  const surface = new THREE.Mesh(surfGeo, surfMat);
  scene.add(surface);

  /* ---------------- piers + deck ---------------- */
  const pierMat = new THREE.MeshStandardMaterial({
    color: 0x8ea3c4, roughness: 0.35, metalness: 0.65
  });
  const pierGeo = new THREE.CylinderGeometry(1.15, 1.35, 4.4, 36);
  for (const dy of [-0.11, 0.11]) {
    const pier = new THREE.Mesh(pierGeo, pierMat);
    pier.position.set(0.30 * SCALE - SCALE / 2, 0.4, -(dy * SCALE));
    pier.castShadow = true;
    scene.add(pier);
  }
  const deck = new THREE.Mesh(
    new THREE.BoxGeometry(2.6, 0.55, SCALE * 0.98),
    new THREE.MeshStandardMaterial({
      color: 0x31415f, roughness: 0.55, metalness: 0.5,
      emissive: 0x101a2c, emissiveIntensity: 0.6
    })
  );
  deck.position.set(0.30 * SCALE - SCALE / 2, 2.6, 0);
  deck.castShadow = true;
  scene.add(deck);
  for (let i = -2; i <= 2; i++) {
    const lamp = new THREE.Mesh(
      new THREE.SphereGeometry(0.09, 12, 12),
      new THREE.MeshBasicMaterial({ color: 0xffd9a0 })
    );
    lamp.position.set(0.30 * SCALE - SCALE / 2 + 1.0, 2.15, i * SCALE / 5.2);
    scene.add(lamp);
    const glow = new THREE.PointLight(0xffc37a, 6, 7, 2);
    glow.position.copy(lamp.position);
    scene.add(glow);
  }

  /* ---------------- vorticity heat plane (under water) -------------- */
  const heatData = new Uint8Array(solver.N * solver.N * 4);
  const heatTex = new THREE.DataTexture(heatData, solver.N, solver.N, THREE.RGBAFormat);
  heatTex.magFilter = THREE.LinearFilter;
  heatTex.minFilter = THREE.LinearFilter;
  heatTex.needsUpdate = true;
  const heatPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(SCALE, SCALE),
    new THREE.MeshBasicMaterial({
      map: heatTex, transparent: true, opacity: 0.5,
      blending: THREE.AdditiveBlending, depthWrite: false
    })
  );
  heatPlane.rotation.x = -Math.PI / 2;
  heatPlane.position.y = -1.9;
  scene.add(heatPlane);

  /* ---------------- tracers ---------------- */
  const MAXP = 1600;
  const pPos = new Float32Array(MAXP * 3);
  const pCol = new Float32Array(MAXP * 3);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  pGeo.setAttribute('color', new THREE.BufferAttribute(pCol, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.14, vertexColors: true, transparent: true, opacity: 0.85,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const tracers = new THREE.Points(pGeo, pMat);
  scene.add(tracers);
  for (let i = 0; i < MAXP; i++) {
    pPos[i * 3] = Math.random() * SCALE - SCALE / 2;
    pPos[i * 3 + 1] = -1.2;
    pPos[i * 3 + 2] = Math.random() * SCALE - SCALE / 2;
  }

  const stops = PALETTES.turbo;
  const state = {
    routeB: solver.routeB,
    kappaS: solver.kappaS,
    stepsPerFrame: 2
  };

  const handle = {
    stage,
    solver,
    state,
    KAPPA_S_GAUSSIAN,
    _surfGeo: surfGeo, _surfPos: surfPos, _surfCol: surfCol,
    _heatData: heatData, _heatTex: heatTex,
    _pGeo: pGeo, _pPos: pPos, _pCol: pCol,
    setKappaS(v) { state.kappaS = v; solver.setKappaS(v); },
    setRouteB(on) { state.routeB = !!on; solver.setRouteB(on); },
    setRe(re) { solver.base.nu = solver.base.baseU * solver.base.D / re; },
    reset() {
      const fresh = new BridgeFlowSolver({
        N: 128, Re: opts.Re || 150, kappaS: state.kappaS, routeB: state.routeB
      });
      solver.base = fresh.base;
      solver.cs = fresh.cs;
      solver.steps = 0;
      solver.cumRotation = 0;
      solver._nuTacc = 0; solver._nuTn = 0; solver.nuTshare = 0;
    },
    readout() {
      return {
        cs: solver.cs,
        kappaS: solver.kappaS,
        St: solver.stats().St,
        Cl_rms: solver.stats().Cl_rms,
        Cd_mean: solver.stats().Cd_mean,
        nuT: solver.nuTshare,
        cumRot: solver.cumRotation,
        routeB: state.routeB,
        t: solver.base.t,
        thetaB: solver.thetaB,
        f: solver.force()
      };
    },
    dispose() {
      stage.dispose();
      surfGeo.dispose(); surfMat.dispose();
      pierGeo.dispose(); pierMat.dispose();
      heatTex.dispose(); heatPlane.geometry.dispose(); heatPlane.material.dispose();
      pGeo.dispose(); pMat.dispose();
    }
  };

  return handle;
}

/**
 * Attach the animation to a stage handle.
 * @returns {Function} detach
 */
export function attachBridgeLoop(handle, onHud) {
  const { solver } = handle;
  const stops = PALETTES.turbo;
  let frame = 0;
  const un = stage_onFrame(handle, (dt, t) => {
    frame++;
    let steps = handle.state.stepsPerFrame;
    while (steps--) solver.step(0.0015);

    /* vorticity texture every 2nd frame */
    if (frame % 2 === 0) {
      const w = solver.vorticity();
      let wmax = 1e-6;
      for (let i = 0; i < w.length; i++) wmax = Math.max(wmax, Math.abs(w[i]));
      const data = handle._heatData;
      for (let i = 0; i < w.length; i++) {
        const c = ramp(stops, clamp(Math.abs(w[i]) / (wmax * 0.65), 0, 1));
        data[i * 4] = c[0] * 255;
        data[i * 4 + 1] = c[1] * 255;
        data[i * 4 + 2] = c[2] * 255;
        data[i * 4 + 3] = 210;
      }
      handle._heatTex.needsUpdate = true;
    }

    /* tracers */
    const pPos = handle._pPos, pCol = handle._pCol;
    const NMAX = pPos.length / 3;
    for (let i = 0; i < NMAX; i++) {
      let x = pPos[i * 3], z = pPos[i * 3 + 2];
      const v = solver.velAt((x + SCALE / 2) / SCALE, (z + SCALE / 2) / SCALE);
      x += v.x * dt * 6;
      z += v.y * dt * 6;
      if (x > SCALE / 2) x -= SCALE;
      pPos[i * 3] = x;
      pPos[i * 3 + 2] = clamp(z, -SCALE / 2, SCALE / 2);
      const s = clamp(Math.abs(v.x) / 2, 0, 1);
      if (handle.state.routeB) {
        pCol[i * 3] = 0.55 + s * 0.3; pCol[i * 3 + 1] = 0.35 + s * 0.2; pCol[i * 3 + 2] = 0.95;
      } else {
        pCol[i * 3] = 0.25 + s * 0.3; pCol[i * 3 + 1] = 0.75; pCol[i * 3 + 2] = 0.85 + s * 0.1;
      }
    }
    handle._pGeo.attributes.position.needsUpdate = true;
    handle._pGeo.attributes.color.needsUpdate = true;

    /* free surface: Σ sines − λ·∇·u */
    const pos = handle._surfPos;
    const HF1 = HF + 1;
    for (let j = 0; j < HF1; j++) {
      for (let i = 0; i < HF1; i++) {
        const idx = j * HF1 + i;
        const x = pos.getX(idx);
        const z = pos.getZ(idx);
        const bx = (x + SCALE / 2) / SCALE;
        const bz = (z + SCALE / 2) / SCALE;
        const v0 = solver.velAt(bx, bz);
        const v1 = solver.velAt((bx + 0.008) % 1, bz);
        const v2 = solver.velAt(bx, (bz + 0.008) % 1);
        const dvx = (v1.x - v0.x) / 0.008;
        const dvz = (v2.y - v0.y) / 0.008;
        const wake = -(dvx + dvz) * 0.05;
        const waves =
          0.10 * Math.sin(0.5 * x + t * 1.1) +
          0.07 * Math.sin(0.8 * z - t * 0.9 + 1.7) +
          0.05 * Math.sin(0.9 * (x + z) + t * 1.6);
        pos.setY(idx, waves + clamp(wake, -0.8, 0.8));
        const hh = pos.getY(idx);
        const c = ramp(stops, clamp(hh * 0.8 + 0.45, 0, 1));
        handle._surfCol[idx * 3] = c[0] * 0.7 + 0.12;
        handle._surfCol[idx * 3 + 1] = c[1] * 0.7 + 0.30;
        handle._surfCol[idx * 3 + 2] = c[2] * 0.7 + 0.45;
      }
    }
    pos.needsUpdate = true;
    handle._surfGeo.attributes.color.needsUpdate = true;
    if (frame % 2 === 0) handle._surfGeo.computeVertexNormals();

    if (onHud && frame % 12 === 0) onHud(handle.readout());
  });
  return un;

  function stage_onFrame(h, fn) { return h.stage.onFrame(fn); }
}
