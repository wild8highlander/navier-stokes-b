/* ============================================================
   threefx/modes/channel — synthetic turbulent channel, Re_τ = 180
   The physics is physics/channel.js: the Spalding/log-law mean
   profile (u+ = 1/0.41·ln(y+) + 5.2) plus a divergence-free
   Synthetic Eddy Method calibrated to the Moser–Kim–Mansour (1999)
   Reynolds-stress fits.
   Rendering: half-channel box, streaky tracer particles tinted by
   the local streamwise rms, the mean-profile curve on a side plane.
   HUD: Re_τ, u+ centre, u'x+ peak, eddy count, ν = 1/Re_τ.
   ============================================================ */

import * as THREE from 'three';
import { ChannelFlow } from '../../physics/channel.js';
import { clamp } from '../../util.js';

/* half-channel y ∈ [0,1] → scene height 2.6; box 2π×2π → 9×9 */
const SX = 9, SZ = 9, SY = 2.6;

export function createChannelMode(scene, env) {
  const { PALETTES, state, hud } = env;

  const group = new THREE.Group();
  group.visible = false;
  scene.add(group);

  const flow = new ChannelFlow({ ReTau: 180, nEddies: 320, seed: 7 });

  /* walls */
  const wall = new THREE.Mesh(
    new THREE.PlaneGeometry(SX, SZ),
    new THREE.MeshStandardMaterial({ color: 0x14203a, roughness: 0.85, metalness: 0.25 })
  );
  wall.rotation.x = -Math.PI / 2;
  wall.position.y = -SY / 2;
  group.add(wall);
  const symmetry = new THREE.Mesh(
    new THREE.PlaneGeometry(SX, SZ),
    new THREE.MeshBasicMaterial({
      color: 0x2dd4bf, transparent: true, opacity: 0.06, side: THREE.DoubleSide
    })
  );
  symmetry.rotation.x = -Math.PI / 2;
  symmetry.position.y = SY / 2;
  group.add(symmetry);

  /* streaky tracers */
  const MAXP = 2200;
  const pPos = new Float32Array(MAXP * 3);
  const pCol = new Float32Array(MAXP * 3);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  pGeo.setAttribute('color', new THREE.BufferAttribute(pCol, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.075, vertexColors: true, transparent: true, opacity: 0.9,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const tracers = new THREE.Points(pGeo, pMat);
  group.add(tracers);
  for (let i = 0; i < MAXP; i++) {
    pPos[i * 3] = Math.random() * 2 * Math.PI;
    pPos[i * 3 + 1] = 0.01 + Math.random() * 0.98;
    pPos[i * 3 + 2] = Math.random() * 2 * Math.PI;
  }

  /* mean profile curve on a side plane */
  const prof = flow.profiles(40);
  const curvePts = [];
  for (let i = 0; i < 40; i++) {
    curvePts.push(new THREE.Vector3(
      -SX / 2 + 0.4 + prof.uPlus[i] / 19 * 4.4,
      -SY / 2 + (prof.yPlus[i] / 180) * SY,
      -SZ / 2 - 0.15
    ));
  }
  const curve = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(curvePts),
    new THREE.LineBasicMaterial({ color: 0xfbbf4c })
  );
  group.add(curve);

  /* HUD */
  const hudEl = hud('channel');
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
  mk('ret', 'Re_τ');
  mk('uc', 'u+ centre');
  mk('upeak', "u'x+ peak");
  mk('eddies', 'SEM eddies');
  mk('nu', 'ν+ = 1/Re_τ');
  mk('note', 'profile');

  const stops = PALETTES[state.palette] || PALETTES.ice;
  const tmp = [0, 0, 0];

  const handle = {
    id: 'channel',
    icon: '<path d="M3 8h18M3 12h18M3 16h18"/><path d="M7 8v8M12 8v8M17 8v8"/>',
    framing: { dist: 12, height: 3.6 },
    group,
    update(h, t) {
      flow.step(h);
      const out = tmp;
      for (let i = 0; i < MAXP; i++) {
        let x = pPos[i * 3], y = pPos[i * 3 + 1], z = pPos[i * 3 + 2];
        flow.velocityAt(x, y, z, out);
        x = (x + (out[0] - flow.meanU(y)) * h * 0.55) % (2 * Math.PI);
        if (x < 0) x += 2 * Math.PI;
        z = (z + out[2] * h * 0.55) % (2 * Math.PI);
        if (z < 0) z += 2 * Math.PI;
        y = clamp(y + out[1] * h * 0.55, 0.005, 0.995);
        pPos[i * 3] = x; pPos[i * 3 + 1] = y; pPos[i * 3 + 2] = z;
        /* tint by streakiness (local u'x rms) */
        const s = flow.streakFactor(y);
        const col = [
          stops[1][0] / 255 + s * 0.5,
          stops[2][1] / 255 + s * 0.25,
          stops[1][2] / 255 + s * 0.1
        ];
        pCol[i * 3] = clamp(col[0], 0.2, 1);
        pCol[i * 3 + 1] = clamp(col[1], 0.2, 1);
        pCol[i * 3 + 2] = clamp(col[2], 0.2, 1);
      }
      pGeo.attributes.position.needsUpdate = true;
      pGeo.attributes.color.needsUpdate = true;

      /* HUD */
      rows.ret.textContent = '180';
      rows.uc.textContent = flow.meanPlus(180).toFixed(2);
      rows.upeak.textContent = flow.rmsAt(0.067).x.toFixed(2) + ' @ y+≈12';
      rows.eddies.textContent = String(flow.nEddies);
      rows.nu.textContent = (1 / 180).toExponential(2);
      rows.note.textContent = 'log law + SEM (MKM99)';
    },
    dispose() {
      wall.geometry.dispose(); wall.material.dispose();
      symmetry.geometry.dispose(); symmetry.material.dispose();
      pGeo.dispose(); pMat.dispose();
      curve.geometry.dispose(); curve.material.dispose();
    }
  };

  return handle;
}
