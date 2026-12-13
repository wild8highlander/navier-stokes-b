/* ============================================================
   threefx/modes/karman — flow past a cylinder, Re ≈ 100
   The physics is the REAL spectral penalization solver
   (physics/karman.js): vorticity–streamfunction NS, RK2, 2/3 rule.
   Rendering: a 3D cylinder, tracer particles advected by the solver
   velocity, and a vorticity heatmap plane (viridis) under the wake.
   HUD: Strouhal number, Cl rms, Cd mean, Re, sim time.
   ============================================================ */

import * as THREE from 'three';
import { KarmanSolver } from '../../physics/karman.js';
import { ramp } from '../stage.js';
import { clamp } from '../../util.js';

const SCALE = 13;          /* box [0,1]² → scene [−SCALE/2 … SCALE/2] */

export function createKarmanMode(scene, env) {
  const { PALETTES, state, hud } = env;

  const group = new THREE.Group();
  group.visible = false;
  scene.add(group);

  const solver = new KarmanSolver({ N: 128, Re: 100, lambda: 100 });
  const D = solver.D;

  /* cylinder mesh */
  const cyl = new THREE.Mesh(
    new THREE.CylinderGeometry(D * SCALE / 2, D * SCALE / 2, 1.1, 48),
    new THREE.MeshStandardMaterial({
      color: 0x9db4d8, roughness: 0.28, metalness: 0.75,
      emissive: 0x0a1526, emissiveIntensity: 0.6
    })
  );
  cyl.rotation.x = Math.PI / 2;
  const cx = solver.mask ? centerOf(solver.mask, solver.N) : { x: 0.32, y: 0.5 };
  cyl.position.set(cx.x * SCALE - SCALE / 2, -0.6, -(cx.y * SCALE - SCALE / 2));
  cyl.castShadow = true;
  group.add(cyl);

  /* vorticity heatmap plane */
  const texData = new Uint8Array(solver.N * solver.N * 4);
  const tex = new THREE.DataTexture(texData, solver.N, solver.N, THREE.RGBAFormat);
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  const plane = new THREE.Mesh(
    new THREE.PlaneGeometry(SCALE, SCALE),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0.85 })
  );
  plane.rotation.x = -Math.PI / 2;
  plane.position.y = -1.35;
  group.add(plane);

  /* tracers */
  const MAXP = 1500;
  const pPos = new Float32Array(MAXP * 3);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.09, color: 0x8fd8ff, transparent: true, opacity: 0.8,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const tracers = new THREE.Points(pGeo, pMat);
  group.add(tracers);
  for (let i = 0; i < MAXP; i++) {
    pPos[i * 3] = Math.random() * SCALE - SCALE / 2;
    pPos[i * 3 + 1] = -0.45 + Math.random() * 0.3;
    pPos[i * 3 + 2] = Math.random() * SCALE - SCALE / 2;
  }

  function centerOf(mask, N) {
    let sx = 0, sy = 0, m = 0;
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const c = mask[j * N + i];
        sx += c * i; sy += c * j; m += c;
      }
    }
    return { x: sx / m / N, y: sy / m / N };
  }

  /* HUD */
  const hudEl = hud('karman');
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
  mk('st', 'St');
  mk('cl', 'Cl rms');
  mk('cd', 'Cd mean');
  mk('re', 'Re = UD/ν');
  mk('t', 'flow-throughs');
  mk('note', 'body');

  let frame = 0;
  const stops = PALETTES[state.palette] || PALETTES.viridis;

  const handle = {
    id: 'karman',
    icon: '<circle cx="8" cy="12" r="3.5"/><path d="M12 8c2 1.5 2 6.5 4 8M14 6c3 2 3 10 6 12"/>',
    framing: { dist: 13.5, height: 6 },
    group,
    update(h) {
      /* budgeted solver stepping */
      let steps = 2;
      while (steps--) solver.step(0.0015);
      frame++;

      /* vorticity texture every 2nd frame */
      if (frame % 2 === 0) {
        const w = solver.vorticity();
        let wmax = 1e-6;
        for (let i = 0; i < w.length; i++) wmax = Math.max(wmax, Math.abs(w[i]));
        for (let i = 0; i < w.length; i++) {
          const c = ramp(stops, clamp(Math.abs(w[i]) / (wmax * 0.7), 0, 1));
          texData[i * 4] = c[0] * 255;
          texData[i * 4 + 1] = c[1] * 255;
          texData[i * 4 + 2] = c[2] * 255;
          texData[i * 4 + 3] = 230;
        }
        tex.needsUpdate = true;
      }

      /* tracers advected by the solver velocity */
      for (let i = 0; i < MAXP; i++) {
        let x = pPos[i * 3], z = pPos[i * 3 + 2];
        const v = solver.velAt((x + SCALE / 2) / SCALE, (z + SCALE / 2) / SCALE);
        x += v.x * h * 5.5;
        z += v.y * h * 5.5;
        if (x > SCALE / 2) { x -= SCALE; }
        pPos[i * 3] = x;
        pPos[i * 3 + 2] = clamp(z, -SCALE / 2, SCALE / 2);
      }
      pGeo.attributes.position.needsUpdate = true;

      /* HUD */
      const st = solver.stats();
      const f = solver.force();
      rows.st.textContent = st.St ? st.St.toFixed(3) : '—';
      rows.cl.textContent = st.Cl_rms ? st.Cl_rms.toFixed(3) : '—';
      rows.cd.textContent = st.Cd_mean ? st.Cd_mean.toFixed(2) : '—';
      rows.re.textContent = '100';
      rows.t.textContent = (solver.t * solver.baseU / D).toFixed(1);
      rows.note.textContent = 'penalized, λ=' + solver.lambda;
    },
    dispose() {
      cyl.geometry.dispose(); cyl.material.dispose();
      plane.geometry.dispose(); plane.material.map.dispose(); plane.material.dispose();
      pGeo.dispose(); pMat.dispose();
    }
  };

  return handle;
}
