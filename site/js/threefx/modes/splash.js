/* ============================================================
   threefx/modes/splash — droplet impact on a thin film
   The physics is the Cossali/Yarin model of physics/splash.js:
   K = We·Oh^−0.4 vs K_c = 2100 + 5880 (h/D)^1.44 decides splashing,
   the crown radius grows ~ √(D·U·t), the rim decelerates and goes
   Rayleigh–Taylor unstable (cusp count from the fastest mode), the
   Worthington jet fires after the Rayleigh crater-collapse time.
   Rendering: a thin film disc, the falling drop, a lathe crown with
   cusp displacement, ejecta particles, expanding ripple rings.
   ============================================================ */

import * as THREE from 'three';
import { SplashModel } from '../../physics/splash.js';

export function createSplashMode(scene, env) {
  const { state, hud } = env;

  const group = new THREE.Group();
  group.visible = false;
  scene.add(group);

  const model = new SplashModel({ D: 3, U: 2.5, hf: 0.8, dropHeight: 40, slowMo: 0.22 });

  /* thin film */
  const film = new THREE.Mesh(
    new THREE.CircleGeometry(7, 72),
    new THREE.MeshStandardMaterial({
      color: 0x0d4a66, roughness: 0.15, metalness: 0.55,
      transparent: true, opacity: 0.92
    })
  );
  film.rotation.x = -Math.PI / 2;
  film.position.y = -0.9;
  group.add(film);

  /* ripple rings */
  const ringMeshes = [];
  for (let i = 0; i < 7; i++) {
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.96, 1, 64),
      new THREE.MeshBasicMaterial({
        color: 0x9fe8ff, transparent: true, opacity: 0.4,
        side: THREE.DoubleSide, depthWrite: false
      })
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = -0.88;
    ring.visible = false;
    group.add(ring);
    ringMeshes.push(ring);
  }

  /* falling drop */
  const drop = new THREE.Mesh(
    new THREE.SphereGeometry(0.34, 32, 24),
    new THREE.MeshStandardMaterial({
      color: 0x66d9e8, roughness: 0.1, metalness: 0.3,
      transparent: true, opacity: 0.9
    })
  );
  group.add(drop);

  /* crown: lathe rebuilt every few frames */
  const crownGeo = new THREE.CylinderGeometry(0.5, 0.5, 0.05, 48, 1, true);
  const crown = new THREE.Mesh(crownGeo, new THREE.MeshStandardMaterial({
    color: 0x7fd6e8, roughness: 0.12, metalness: 0.4,
    transparent: true, opacity: 0.88, side: THREE.DoubleSide
  }));
  crown.visible = false;
  group.add(crown);

  /* ejecta particles */
  const MAXP = 1800;
  const pPos = new Float32Array(MAXP * 3);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.09, color: 0xbfefff, transparent: true, opacity: 0.9,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const parts = new THREE.Points(pGeo, pMat);
  group.add(parts);

  /* Worthington jet column */
  const jet = new THREE.Mesh(
    new THREE.CylinderGeometry(0.06, 0.10, 1, 24, 1, true),
    new THREE.MeshStandardMaterial({
      color: 0x8fd6e8, roughness: 0.15, metalness: 0.35,
      transparent: true, opacity: 0.85, side: THREE.DoubleSide
    })
  );
  jet.visible = false;
  group.add(jet);

  /* HUD */
  const hudEl = hud('splash');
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
  mk('we', 'We');
  mk('k', 'K = We·Oh⁻⁰·⁴');
  mk('kc', 'K_c (Cossali)');
  mk('verdict', 'verdict');
  mk('phase', 'phase');
  mk('drops', 'secondary drops');

  function rebuildCrown() {
    const prof = model.crownProfile();
    const pts = prof.map(([r, y]) => new THREE.Vector2(Math.max(0.02, r * 9), Math.max(0.01, y * 9)));
    pts.push(new THREE.Vector2(Math.max(0.02, prof[prof.length - 1][0] * 9), 0.01));
    const g = new THREE.LatheGeometry(pts, 56);
    crown.geometry.dispose();
    crown.geometry = g;
    /* cusp displacement via vertex jitter along the rim */
    const pos = g.attributes.position;
    const cusps = model.cusps;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i);
      if (y > 0.02 && Math.hypot(x, z) > 0.2) {
        const phi = Math.atan2(z, x);
        let s = 0;
        for (const cp of cusps) {
          const dphi = Math.atan2(Math.sin(phi - cp.phi), Math.cos(phi - cp.phi));
          s += Math.cos(dphi * 2) * cp.s;
        }
        pos.setY(i, y * (1 + 0.22 * s / cusps.length * 2));
      }
    }
    pos.needsUpdate = true;
    g.computeVertexNormals();
  }

  let frame = 0;

  const handle = {
    id: 'splash',
    icon: '<path d="M12 3v6"/><circle cx="12" cy="4" r="1.4"/><path d="M4 15c2.6 0 2.6-2 5.2-2s2.6 2 5.2 2 2.6-2 5.2-2"/><path d="M5 19c2.3 0 2.3-1.6 4.6-1.6s2.3 1.6 4.6 1.6 2.3-1.6 4.6-1.6"/>',
    framing: { dist: 8, height: 2.6 },
    group,
    update(h) {
      model.step(h);
      frame++;

      /* drop position */
      if (model.phase === 'fall') {
        const remain = model.fallT - model.simT;
        drop.visible = true;
        drop.position.set(0, Math.max(0.02, remain * model.U * model.slowMo * 9 * 0.06), 0);
      } else {
        drop.visible = false;
      }

      /* crown */
      if (model.crownH > 0.0005) {
        crown.visible = true;
        if (frame % 3 === 0) rebuildCrown();
        crown.position.y = -0.88;
      } else {
        crown.visible = false;
      }

      /* jet */
      if (model.jetDone && model.jetH > 0 && model.jetV > -0.5) {
        jet.visible = true;
        const hh = Math.max(0.05, model.jetH * 9);
        jet.scale.set(1, hh, 1);
        jet.position.y = -0.88 + hh / 2;
      } else {
        jet.visible = false;
      }

      /* rings */
      model.rings.forEach((ring, i) => {
        const m = ringMeshes[i];
        m.visible = true;
        const rr = Math.max(0.05, ring.r * 9);
        m.scale.set(rr, rr, 1);
        m.material.opacity = Math.max(0, 0.4 - (model.t - ring.born) * 0.5);
      });
      for (let i = model.rings.length; i < ringMeshes.length; i++) {
        ringMeshes[i].visible = false;
      }

      /* particles */
      for (let i = 0; i < MAXP; i++) {
        if (i < model.particles.length) {
          const p = model.particles[i];
          pPos[i * 3] = p.x * 9;
          pPos[i * 3 + 1] = -0.88 + p.y * 9;
          pPos[i * 3 + 2] = p.z * 9;
        } else {
          pPos[i * 3 + 1] = -60;
        }
      }
      pGeo.attributes.position.needsUpdate = true;

      /* HUD */
      const r = model.readout();
      rows.we.textContent = r.We.toFixed(0);
      rows.k.textContent = r.K.toFixed(0);
      rows.kc.textContent = r.Kc.toFixed(0);
      rows.verdict.textContent = r.splash ? 'SPLASH' : 'deposit';
      rows.verdict.style.color = r.splash ? 'var(--teal)' : 'var(--amber)';
      rows.phase.textContent = r.phase;
      rows.drops.textContent = String(r.particles);
    },
    dispose() {
      film.geometry.dispose(); film.material.dispose();
      ringMeshes.forEach(m => { m.geometry.dispose(); m.material.dispose(); });
      drop.geometry.dispose(); drop.material.dispose();
      crown.geometry.dispose(); crown.material.dispose();
      pGeo.dispose(); pMat.dispose();
      jet.geometry.dispose(); jet.material.dispose();
    }
  };

  return handle;
}
