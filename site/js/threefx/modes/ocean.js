/* ============================================================
   threefx/modes/ocean — the real-sea scene
   · GPU Gerstner surface: the component set is sampled from the
     JONSWAP spectrum (physics/ocean.js) and evaluated in the vertex
     shader with analytic trochoid normals; foam comes from the
     crest-compression Jacobian (J = 1 − Σ Q·k·A·sin φ < 0 at crests)
   · capillary–gravity ripple patch: an FFT field with the exact
     dispersion ω² = g·k + (σ/ρ)·k³ — Shift/click drops seeds
   · a plane beach with the Saint-Venant run-up front (Rusanov +
     Audusse, physics/ocean.js ShallowWater1D)
   · internal solitons: the density interface is the REAL KdV solver
     (physics/kdv.js) — two solitons colliding, Zabusky–Kruskal
   ============================================================ */

import * as THREE from 'three';
import { jonswapComponents, RippleSolver, ShallowWater1D, G, SURFACE_TENSION } from '../../physics/ocean.js';
import { KdV } from '../../physics/kdv.js';
import { clamp } from '../../util.js';

const OCEAN_SIZE = 84;          /* metres of the visible sea */
const SEG = 128;
/* vertical exaggeration of the rendered surface (standard practice in
   ocean visualization; the HUD prints the REAL Hs/Tp of the spectrum) */
const EXAG = 2.2;

export function createOceanMode(scene, env) {
  const { PALETTES, state, hud, camera } = env;

  const group = new THREE.Group();
  group.visible = false;
  scene.add(group);

  /* ---------- JONSWAP sea + GPU Gerstner surface ---------- */
  const sea = jonswapComponents({ U10: 8, fetchKm: 130, nComp: 24, seed: 11 });

  const geo = new THREE.PlaneGeometry(OCEAN_SIZE, OCEAN_SIZE, SEG, SEG);
  geo.rotateX(-Math.PI / 2);

  const NCOMP = sea.comps.length;
  const uDir = new Float32Array(NCOMP * 2);
  const uPar = new Float32Array(NCOMP * 2);
  const uPhase = new Float32Array(NCOMP);
  const uQ = new Float32Array(NCOMP);
  sea.comps.forEach((c, i) => {
    uDir[i * 2] = c.kx; uDir[i * 2 + 1] = c.kz;
    uPar[i * 2] = c.omega; uPar[i * 2 + 1] = c.A;
    uPhase[i] = c.phase; uQ[i] = c.Q;
  });

  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 },
      uN: { value: NCOMP },
      uDir: { value: uDir },
      uPar: { value: uPar },
      uPhase: { value: uPhase },
      uQ: { value: uQ },
      uSun: { value: new THREE.Vector3(0.35, 0.72, 0.28).normalize() },
      uDeep: { value: new THREE.Color(0x0a3050) },
      uShallow: { value: new THREE.Color(0x1178a0) },
      uFoam: { value: new THREE.Color(0xe8f7fb) }
    },
    vertexShader: `
      uniform float uTime; uniform int uN;
      uniform vec2 uDir[${NCOMP}]; uniform vec2 uPar[${NCOMP}];
      uniform float uPhase[${NCOMP}]; uniform float uQ[${NCOMP}];
      varying vec3 vNormal; varying float vFoam; varying float vCrest;
      varying vec3 vWorld;
      void main() {
        vec3 pos = position;
        vec2 xz = pos.xz;
        vec3 disp = vec3(0.0);
        vec3 nrm = vec3(0.0, 1.0, 0.0);
        float compress = 0.0;
        for (int i = 0; i < ${NCOMP}; i++) {
          if (i >= uN) break;
          vec2 dk = uDir[i];
          float w = uPar[i].x, A = uPar[i].y, Q = uQ[i];
          float ph = dot(dk, xz) - w * uTime + uPhase[i];
          float s = sin(ph), c = cos(ph);
          float k = length(dk);
          disp.y += A * s * ${EXAG};
          disp.xz += Q * A * dk * c * ${EXAG};
          /* analytic trochoid normal (slopes scale with the exaggeration) */
          nrm.x -= dk.x * A * c * ${EXAG};
          nrm.z -= dk.y * A * c * ${EXAG};
          nrm.y -= Q * k * A * s * ${EXAG};
          /* crest compression → foam */
          compress += Q * k * A * s;
        }
        pos += disp;
        vNormal = normalize(nrm);
        vFoam = clamp(compress * 7.0, 0.0, 1.0);
        vCrest = clamp(disp.y * 0.55 + 0.35, 0.0, 1.0);
        vWorld = (modelMatrix * vec4(pos, 1.0)).xyz;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
      }`,
    fragmentShader: `
      uniform vec3 uSun, uDeep, uShallow, uFoam;
      varying vec3 vNormal; varying float vFoam; varying float vCrest;
      varying vec3 vWorld;
      void main() {
        vec3 n = normalize(vNormal);
        vec3 viewDir = normalize(cameraPosition - vWorld);
        float fres = pow(1.0 - max(dot(n, viewDir), 0.0), 3.0);
        vec3 col = mix(uDeep, uShallow, clamp(vCrest * 1.3, 0.0, 1.0));
        float spec = pow(max(dot(reflect(-uSun, n), viewDir), 0.0), 90.0);
        col += vec3(1.0, 0.95, 0.85) * spec * 0.9;
        /* broad glitter lobe — the low-sun path across the water */
        float glit = pow(max(dot(reflect(-uSun, n), viewDir), 0.0), 14.0);
        col += vec3(1.0, 0.85, 0.62) * glit * 0.5;
        col = mix(col, uFoam, vFoam * 0.8);
        col = mix(col, vec3(0.05, 0.12, 0.20), fres * 0.12);
        gl_FragColor = vec4(col, 1.0);
      }`
  });
  const surface = new THREE.Mesh(geo, mat);
  surface.position.y = -1.35;
  group.add(surface);

  /* ---------- ripple patch (cursor drops) ---------- */
  const ripple = new RippleSolver({ N: 128, size: 26, damp: 0.5 });
  const ripGeo = new THREE.PlaneGeometry(26, 26, 127, 127);
  ripGeo.rotateX(-Math.PI / 2);
  const ripMat = new THREE.MeshBasicMaterial({
    color: 0x9fe8ff, transparent: true, opacity: 0.30,
    blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide
  });
  const ripMesh = new THREE.Mesh(ripGeo, ripMat);
  ripMesh.position.set(8, -1.3, 0);
  group.add(ripMesh);
  const RIPN = ripple.N;

  /* ---------- plane beach with the Saint-Venant run-up ---------- */
  const swe = new ShallowWater1D({ N: 192, length: 46, slope: 0.055 });
  const beachGeo = new THREE.PlaneGeometry(34, 34, 1, 1);
  const beach = new THREE.Mesh(beachGeo, new THREE.MeshStandardMaterial({
    color: 0x2a3550, roughness: 0.92, metalness: 0.08
  }));
  beach.rotation.x = -Math.PI / 2 + Math.atan(swe.slope);
  beach.position.set(30, -1.35 - 0.055 * 12, 0);
  group.add(beach);
  const lineGeo = new THREE.PlaneGeometry(1.6, 32);
  lineGeo.rotateX(-Math.PI / 2);
  const waterline = new THREE.Mesh(lineGeo, new THREE.MeshBasicMaterial({
    color: 0xbfefff, transparent: true, opacity: 0.6, depthWrite: false
  }));
  group.add(waterline);

  /* ---------- internal solitons: the real KdV solver ---------- */
  const kdv = new KdV({ N: 64, L: 4 * Math.PI });
  kdv.addSoliton(1.15, 5.0);
  kdv.addSoliton(0.45, 10.5);
  const SOL_SEG = 96, SOL_ROWS = 24;
  const solGeo = new THREE.PlaneGeometry(30, 22, SOL_SEG, SOL_ROWS);
  solGeo.rotateX(-Math.PI / 2);
  const solPos = solGeo.attributes.position;
  const solCol = new Float32Array(solPos.count * 3);
  solGeo.setAttribute('color', new THREE.BufferAttribute(solCol, 3));
  const solMat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.3, metalness: 0.5,
    transparent: true, opacity: 0.85, side: THREE.DoubleSide,
    emissive: 0x06251f, emissiveIntensity: 0.5
  });
  const internal = new THREE.Mesh(solGeo, solMat);
  internal.position.y = -3.4;
  internal.visible = false;
  group.add(internal);

  /* ---------- spray particles ---------- */
  const MAXP = 2400;
  const pPos = new Float32Array(MAXP * 3);
  const pVel = new Float32Array(MAXP * 3);
  const pLife = new Float32Array(MAXP);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  const pMat = new THREE.PointsMaterial({
    size: 0.16, color: 0xeaf9ff, transparent: true, opacity: 0.75,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const spray = new THREE.Points(pGeo, pMat);
  group.add(spray);
  let pHead = 0;
  function spawnSpray(x, y, z) {
    const i = pHead;
    pPos[i * 3] = x; pPos[i * 3 + 1] = y; pPos[i * 3 + 2] = z;
    pVel[i * 3] = (Math.random() - 0.5) * 1.8;
    pVel[i * 3 + 1] = 2.4 + Math.random() * 2.8;
    pVel[i * 3 + 2] = (Math.random() - 0.5) * 1.8;
    pLife[i] = 1.4;
    pHead = (pHead + 1) % MAXP;
  }

  /* ---------- interaction: Shift+click seeds capillary ripples ---- */
  let dropCount = 0;
  function pointerDrop(ev) {
    if (!group.visible) return;
    if (!ev.shiftKey && ev.type === 'pointermove') return;
    if (ev.type === 'pointermove' && !ev.buttons) return;
    if (!camera) return;
    const rect = env.canvas?.getBoundingClientRect?.();
    if (!rect) return;
    const nx = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
    const ny = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
    const ray = new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2(nx, ny), camera);
    const pt = new THREE.Vector3();
    const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 1.3);
    if (!ray.ray.intersectPlane(plane, pt)) return;
    const u = (pt.x - (ripMesh.position.x - 13)) / 26;
    const v = (pt.z - (ripMesh.position.z - 13)) / 26;
    if (u < 0 || u > 1 || v < 0 || v > 1) return;
    ripple.addDrop(u * 26, v * 26, 0.15, 0.22);
    dropCount++;
  }
  const onShow = () => {
    window.addEventListener('pointerdown', pointerDrop);
    window.addEventListener('pointermove', pointerDrop);
  };
  const onHide = () => {
    window.removeEventListener('pointerdown', pointerDrop);
    window.removeEventListener('pointermove', pointerDrop);
  };

  /* ---------- HUD ---------- */
  const hudEl = hud('ocean');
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
  mk('hs', 'Hs (JONSWAP)');
  mk('tp', 'Tp');
  mk('disp', 'dispersion check');
  mk('runup', 'SWE run-up');
  mk('kdv', 'KdV solitons');
  mk('drops', 'ripple drops');
  mk('vexag', 'v-scale');

  let acc = 0;
  let lastRunup = { frontX: 0, runup: 0 };

  function gerstnerSample(x, z, t) {
    let hh = 0;
    for (const c of sea.comps) {
      hh += c.A * Math.sin(c.kx * x + c.kz * z - c.omega * t + c.phase);
    }
    return hh * EXAG;
  }

  const handle = {
    id: 'ocean',
    icon: '<path d="M2 15c2.5 0 2.5-3 5-3s2.5 3 5 3 2.5-3 5-3 2.5 3 5 3"/><path d="M2 19c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2"/>',
    framing: { dist: 17, height: 7.5 },
    group,
    onShow, onHide,
    update(h, t) {
      mat.uniforms.uTime.value = t;
      /* ripple patch */
      ripple.step(h);
      const rp = ripGeo.attributes.position;
      if (ripple.height) {
        for (let j = 0; j < RIPN; j++) {
          for (let i = 0; i < RIPN; i++) {
            rp.setY(j * RIPN + i, ripple.height[j * RIPN + i] * 2.4);
          }
        }
        rp.needsUpdate = true;
      }
      /* SWE run-up (two substeps per frame) */
      for (let k = 0; k < 2; k++) lastRunup = swe.step(Math.min(h, 0.004));
      waterline.position.x = 13 + lastRunup.frontX;
      waterline.position.y = -1.33 + Math.max(0, lastRunup.runup - 0.6) * 6;
      waterline.visible = lastRunup.frontX > 0.2;
      /* internal KdV solitons */
      if (state.internalWaves) {
        internal.visible = true;
        kdv.advance(h * 2.5, { maxSteps: 12, dtMax: 2e-3 });
        for (let j = 0; j <= SOL_ROWS; j++) {
          for (let i = 0; i <= SOL_SEG; i++) {
            const idx = j * (SOL_SEG + 1) + i;
            const xi = clamp((solPos.getX(idx) + 15) / 30, 0, 0.999) * kdv.N;
            const ii = Math.floor(xi);
            const eta = kdv.u[ii] * 0.85;
            solPos.setY(idx, eta);
            const col = ramp(PALETTES[state.palette] || PALETTES.ice, clamp(eta * 0.8 + 0.3, 0, 1));
            solCol[idx * 3] = col[0]; solCol[idx * 3 + 1] = col[1]; solCol[idx * 3 + 2] = col[2];
          }
        }
        solPos.needsUpdate = true;
        solGeo.attributes.color.needsUpdate = true;
      } else {
        internal.visible = false;
      }
      /* spray */
      acc += h;
      if (acc > 0.05) {
        acc = 0;
        for (let s = 0; s < 8; s++) {
          const x = (Math.random() - 0.5) * OCEAN_SIZE * 0.7;
          const z = (Math.random() - 0.5) * OCEAN_SIZE * 0.7;
          const y = gerstnerSample(x, z, t);
          if (y > 0.85) spawnSpray(x, y - 1.15, z);
        }
        /* the run-up front kicks up its own sheet of spray */
        if (lastRunup.frontX > 0.2) {
          for (let s = 0; s < 2; s++) {
            spawnSpray(13 + lastRunup.frontX,
              -1.15 + Math.max(0, lastRunup.runup - 0.6) * 6 + 0.15,
              (Math.random() - 0.5) * 3);
          }
        }
      }
      for (let i = 0; i < MAXP; i++) {
        if (pLife[i] <= 0) continue;
        pLife[i] -= h;
        pVel[i * 3 + 1] -= G * h;
        pPos[i * 3] += pVel[i * 3] * h;
        pPos[i * 3 + 1] += pVel[i * 3 + 1] * h;
        pPos[i * 3 + 2] += pVel[i * 3 + 2] * h;
        if (pPos[i * 3 + 1] < -1.35) pLife[i] = 0;
        if (pLife[i] <= 0) pPos[i * 3 + 1] = -60;
      }
      pGeo.attributes.position.needsUpdate = true;

      /* HUD */
      rows.hs.textContent = sea.Hs.toFixed(2) + ' m';
      rows.tp.textContent = sea.Tp.toFixed(2) + ' s';
      const c0 = sea.comps[Math.floor(NCOMP / 2)];
      const w2exact = G * c0.k + SURFACE_TENSION * c0.k ** 3;
      rows.disp.textContent = 'Δ(ω²)= ' + (c0.omega ** 2 - w2exact).toExponential(1);
      rows.runup.textContent = lastRunup.frontX > 0.2
        ? (lastRunup.runup * 100).toFixed(0) + ' cm @ ' + lastRunup.frontX.toFixed(1) + ' m'
        : '—';
      rows.kdv.textContent = state.internalWaves
        ? 'A=' + kdv.maxU().toFixed(2) + ', t=' + kdv.t.toFixed(1)
        : 'off';
      rows.drops.textContent = String(dropCount);
      rows.vexag.textContent = '×' + EXAG + ' (display)';
    },
    dispose() {
      onHide();
      geo.dispose(); mat.dispose(); ripGeo.dispose(); ripMat.dispose();
      beachGeo.dispose(); lineGeo.dispose(); solGeo.dispose(); solMat.dispose();
      pGeo.dispose(); pMat.dispose();
    }
  };

  return handle;
}
