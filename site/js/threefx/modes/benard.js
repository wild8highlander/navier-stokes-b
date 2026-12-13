/* ============================================================
   threefx/modes/benard — 3D Rayleigh–Bénard-type convection
   The physics is the REAL spectral Boussinesq solver
   (physics/benard3d.js): the full temperature field is transported,
   plumes rise, mix the cell and the stratification decays.
   Rendering: a glass box, particle tracers coloured by temperature,
   hot floor / cool ceiling glow. HUD: mixing %, w max, Ra, Pr, t.
   ============================================================ */

import * as THREE from 'three';
import { BenardSolver } from '../../physics/benard3d.js';
import { clamp } from '../../util.js';

/* physical box 2π × 2π × 1 → scene 7 × 7 × 2.4 */
const SX = 7, SZ = 7, SY = 2.4;

export function createBenardMode(scene, env) {
  const { state, hud } = env;

  const group = new THREE.Group();
  group.visible = false;
  scene.add(group);

  const solver = new BenardSolver({ N: 16, Ra: 1e4, Pr: 0.7 });

  /* glass box */
  const boxEdges = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(SX, SY, SZ)),
    new THREE.LineBasicMaterial({ color: 0x3d5a8f, transparent: true, opacity: 0.7 })
  );
  boxEdges.position.y = 0;
  group.add(boxEdges);

  /* hot floor / cool ceiling */
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(SX, SZ),
    new THREE.MeshStandardMaterial({
      color: 0x30150a, emissive: 0xb4501e, emissiveIntensity: 1.1, roughness: 0.5
    })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -SY / 2;
  group.add(floor);
  const ceiling = new THREE.Mesh(
    new THREE.PlaneGeometry(SX, SZ),
    new THREE.MeshStandardMaterial({
      color: 0x0a1830, emissive: 0x1d4ed8, emissiveIntensity: 0.5, roughness: 0.6
    })
  );
  ceiling.rotation.x = Math.PI / 2;
  ceiling.position.y = SY / 2;
  group.add(ceiling);

  /* tracer particles coloured by temperature */
  const MAXP = 3600;
  const pPos = new Float32Array(MAXP * 3);
  const pCol = new Float32Array(MAXP * 3);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  pGeo.setAttribute('color', new THREE.BufferAttribute(pCol, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.085, vertexColors: true, transparent: true, opacity: 0.95,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const tracers = new THREE.Points(pGeo, pMat);
  group.add(tracers);
  for (let i = 0; i < MAXP; i++) {
    pPos[i * 3] = Math.random() * 2 * Math.PI;
    pPos[i * 3 + 1] = Math.random();
    pPos[i * 3 + 2] = Math.random() * 2 * Math.PI;
  }

  /* HUD */
  const hudEl = hud('benard');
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
  mk('mix', 'mixing fraction');
  mk('w', 'max w');
  mk('ra', 'Ra / Pr');
  mk('t', 'diffusive times');
  mk('grid', 'grid');
  mk('note', 'model');

  let skip = 0;
  const HOT = new THREE.Color(0xff8a3c), COLD = new THREE.Color(0x3aa0ff), MID = new THREE.Color(0x24425e);
  const tmp = new THREE.Color();

  const handle = {
    id: 'benard',
    icon: '<path d="M4 18h16M6 18V8l6-4 6 4v10M9 18v-6M12 18v-4M15 18v-5"/>',
    framing: { dist: 11, height: 4.4 },
    group,
    update(h) {
      /* the solver is heavy: advance on a budget (2 steps every 2 frames) */
      skip++;
      if (skip % 2 === 0) {
        solver.advance(h * 2, { maxSteps: 3, dtMax: 0.001 });
      }
      /* advect + colour tracers */
      const out = [0, 0, 0];
      for (let i = 0; i < MAXP; i++) {
        let x = pPos[i * 3], y = pPos[i * 3 + 1], z = pPos[i * 3 + 2];
        solver.velAt(x, y, z, out);
        x = (x + out[0] * h * 0.5) % (2 * Math.PI);
        z = (z + out[2] * h * 0.5) % (2 * Math.PI);
        y = clamp(y + out[1] * h * 0.5, 0.005, 0.995);
        if (x < 0) x += 2 * Math.PI;
        if (z < 0) z += 2 * Math.PI;
        pPos[i * 3] = x; pPos[i * 3 + 1] = y; pPos[i * 3 + 2] = z;
        const T = solver.tempAt(x, y, z);
        if (T > 0.55) tmp.lerpColors(MID, HOT, clamp((T - 0.55) / 0.5, 0, 1));
        else tmp.lerpColors(COLD, MID, clamp(T / 0.55, 0, 1));
        pCol[i * 3] = tmp.r; pCol[i * 3 + 1] = tmp.g; pCol[i * 3 + 2] = tmp.b;
      }
      pGeo.attributes.position.needsUpdate = true;
      pGeo.attributes.color.needsUpdate = true;

      /* HUD */
      const d = solver.diagnostics();
      rows.mix.textContent = (d.mixing * 100).toFixed(1) + ' %';
      rows.w.textContent = d.wmax.toFixed(3);
      rows.ra.textContent = '1e4 / 0.7';
      rows.t.textContent = solver.t.toFixed(2);
      rows.grid.textContent = '16³ spectral';
      rows.note.textContent = 'Boussinesq, periodic';
    },
    dispose() {
      boxEdges.geometry.dispose(); boxEdges.material.dispose();
      floor.geometry.dispose(); floor.material.dispose();
      ceiling.geometry.dispose(); ceiling.material.dispose();
      pGeo.dispose(); pMat.dispose();
    }
  };

  return handle;
}
