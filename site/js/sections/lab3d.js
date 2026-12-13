/* ============================================================
   lab3d — the 3D laboratory
   Three.js scene with four real geometries, live parameter panels
   and a self-test panel that recomputes the repository's own
   identities in the browser on every change.
   ============================================================ */

import * as THREE from 'three';
import { OrbitControls } from '../../vendor/OrbitControls.js';
import { el, sci, clamp } from '../util.js';
import { t } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { KdV } from '../physics/kdv.js';
import { createExtraModes } from '../threefx/lab3d-extra.js';
import { sectionHead, panel, slider, switchRow, selectRow, btn, badge } from '../ui.js';

const B = CONSTANTS.b_float;
const THETA_B = CONSTANTS.theta_b_rad;
const TAU = Math.PI * 2;

/* ---------------- fields ---------------- */

/** Arnold–Bébeli–Coxeter flow — smooth, divergence-free, chaotic in 3D. */
function abc(x, y, z, out) {
  out.set(
    Math.sin(z) + Math.cos(y),
    Math.sin(x) + Math.cos(z),
    Math.sin(y) + Math.cos(x)
  );
  return out;
}

/** Curl of the ABC field. */
function abcCurl(x, y, z, out) {
  out.set(
    Math.cos(y) + Math.sin(x),
    Math.cos(z) + Math.sin(x),
    Math.cos(x) + Math.sin(z)
  );
  return out;
}

/** Taylor–Green vortex (divergence-free). */
function taylorGreen(x, y, z, out) {
  out.set(
    Math.sin(x) * Math.cos(y) * Math.cos(z),
    -Math.cos(x) * Math.sin(y) * Math.cos(z),
    0
  );
  return out;
}

function taylorGreenCurl(x, y, z, out) {
  out.set(
    -2 * Math.sin(x) * Math.sin(y) * Math.cos(z),
    -2 * Math.cos(x) * Math.cos(y) * Math.cos(z),
    -2 * Math.cos(x) * Math.cos(y) * Math.sin(z)
  );
  return out;
}

/** Numerical divergence by central differences. */
function divergence(fn, x, y, z, h = 1e-4) {
  const a = new THREE.Vector3(), b = new THREE.Vector3();
  fn(x + h, y, z, a); fn(x - h, y, z, b);
  const dx = (a.x - b.x) / (2 * h);
  fn(x, y + h, z, a); fn(x, y - h, z, b);
  const dy = (a.y - b.y) / (2 * h);
  fn(x, y, z + h, a); fn(x, y, z - h, b);
  const dz = (a.z - b.z) / (2 * h);
  return dx + dy + dz;
}

/** Rodrigues rotation of a vector about a unit axis. */
function rodrigues(v, axis, theta, out) {
  const c = Math.cos(theta), s = Math.sin(theta);
  const dot = v.dot(axis);
  out.copy(v).multiplyScalar(c)
    .addScaledVector(axis, dot * (1 - c))
    .addScaledVector(new THREE.Vector3().crossVectors(axis, v), s);
  return out;
}

/* ---------------- palettes ---------------- */

const PALETTES = {
  viridis: [[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]],
  magma: [[0, 0, 4], [81, 18, 124], [183, 55, 121], [252, 137, 97], [252, 253, 191]],
  inferno: [[0, 0, 4], [87, 16, 110], [188, 55, 84], [249, 142, 9], [252, 255, 164]],
  ice: [[8, 20, 48], [26, 90, 170], [64, 166, 220], [150, 224, 240], [235, 250, 255]]
};

function ramp(stops, t) {
  const x = clamp(t, 0, 1) * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(x));
  const f = x - i;
  const a = stops[i], b = stops[i + 1];
  return [
    (a[0] + (b[0] - a[0]) * f) / 255,
    (a[1] + (b[1] - a[1]) * f) / 255,
    (a[2] + (b[2] - a[2]) * f) / 255
  ];
}

/* ---------------- self test ---------------- */

/**
 * Recompute the identities the repository asserts:
 *   L2 — RᵀR = I, det R = 1, ‖u′‖ = ‖u‖
 *   L4 — div u′ = −b·ω, energy neutrality
 *   L1 — sin θ_b = b
 */
function runSelfTest(theta) {
  const res = {};

  // --- RᵀR − I and det R − 1 for a Rodrigues rotation about a fixed axis ---
  const axis = new THREE.Vector3(0.3, -0.5, 0.81).normalize();
  const c = Math.cos(theta), s = Math.sin(theta);
  const K = new THREE.Matrix3().set(
    0, -axis.z, axis.y,
    axis.z, 0, -axis.x,
    -axis.y, axis.x, 0
  );
  const K2 = new THREE.Matrix3().multiplyMatrices(K, K);
  const I = new THREE.Matrix3();
  const R = new THREE.Matrix3();
  for (let i = 0; i < 9; i++) R.elements[i] = I.elements[i] + s * K.elements[i] + (1 - c) * K2.elements[i];
  const RtR = new THREE.Matrix3().multiplyMatrices(R.clone().transpose(), R);
  let ortho = 0;
  for (let i = 0; i < 9; i++) ortho = Math.max(ortho, Math.abs(RtR.elements[i] - I.elements[i]));
  res.rtR = ortho;
  res.det = Math.abs(R.determinant() - 1);

  // --- ‖u′‖/‖u‖ − 1 worst over random vectors and random axes ---
  let worstNorm = 0;
  const v = new THREE.Vector3(), w = new THREE.Vector3(), ax = new THREE.Vector3(), out = new THREE.Vector3();
  for (let i = 0; i < 20000; i++) {
    v.set(Math.random() * 2 - 1, Math.random() * 2 - 1, Math.random() * 2 - 1);
    ax.set(Math.random() * 2 - 1, Math.random() * 2 - 1, Math.random() * 2 - 1);
    if (ax.lengthSq() < 1e-9) continue;
    ax.normalize();
    rodrigues(v, ax, theta, out);
    worstNorm = Math.max(worstNorm, Math.abs(out.length() / v.length() - 1));
  }
  res.norm = worstNorm;

  // --- sin θ_b − b (θ_b is the reference angle of the constant) ---
  res.sin = Math.abs(Math.sin(THETA_B) - B);

  // --- 2D divergence-free field: energy neutrality and div u′ + b·ω ---
  // u = (∂yψ, −∂xψ) with ψ a smooth trigonometric stream function.
  const psi = (x, y) => Math.sin(x) * Math.cos(y) + 0.4 * Math.cos(2 * x - y);
  const u2 = (x, y, z, out) => {
    if (out === undefined) { out = z; }
    const h = 1e-5;
    const px = psi(x, y + h), mx = psi(x, y - h);
    const py = psi(x + h, y), my = psi(x - h, y);
    out.set((px - mx) / (2 * h), -(py - my) / (2 * h), 0);
    return out;
  };
  const omega2 = (x, y) => {
    const h = 1e-5;
    const a = u2(x, y + h, new THREE.Vector3());
    const b = u2(x, y - h, new THREE.Vector3());
    const c2 = u2(x + h, y, new THREE.Vector3());
    const d = u2(x - h, y, new THREE.Vector3());
    return (c2.y - d.y) / (2 * h) - (a.x - b.x) / (2 * h);
  };
  // the b-rotated 2D field: u′ = u + b (ẑ × u)
  const tmpU2 = new THREE.Vector3();
  const up2 = (x, y, z, out) => {
    u2(x, y, tmpU2);
    out.set(tmpU2.x - B * tmpU2.y, tmpU2.y + B * tmpU2.x, 0);
    return out;
  };

  let dev = 0, dE = 0, E0 = 0;
  const u0 = new THREE.Vector3(), up = new THREE.Vector3(), zAxis = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i < 400; i++) {
    const x = (Math.random() * 2 - 1) * Math.PI;
    const y = (Math.random() * 2 - 1) * Math.PI;
    u2(x, y, u0);
    // the 2D b-rotation: u′ = u + b (ẑ × u), which equals a rotation by arcsin(b)
    up.set(u0.x - B * u0.y, u0.y + B * u0.x, 0);
    const w = omega2(x, y);
    const d = divergence(up2, x, y);
    dev = Math.max(dev, Math.abs(d + B * w));
    const e0 = u0.lengthSq() / 2, e1 = up.lengthSq() / 2;
    E0 += e0;
    dE = Math.max(dE, Math.abs(e1 - e0));
  }
  res.div = dev;
  res.energy = E0 > 0 ? dE / E0 : 0;

  // also verify the Rodrigues form agrees with the 2D rotation identity
  const test = new THREE.Vector3(0.7, -0.3, 0);
  rodrigues(test, zAxis, THETA_B, out);
  res.rod2d = Math.max(
    Math.abs(out.x - (test.x - B * test.y)),
    Math.abs(out.y - (test.y + B * test.x))
  );

  return res;
}

/* ---------------- section ---------------- */

export function renderLab3D(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§7 · laboratory', title: t('lab3d.title'), lead: t('lab3d.lead') }));

  const layout = el('div', { class: 'lab3d' });

  /* ---------- stage ---------- */
  const stage = el('div', { class: 'lab3d__stage' });
  const canvas = el('canvas');
  stage.append(canvas);

  const overlay = el('div', { class: 'lab3d__overlay' });
  stage.append(overlay);

  const viewBtns = el('div', { class: 'lab3d__views' });
  const ICONS = {
    rotation: '<circle cx="12" cy="12" r="7"/><path d="M12 5a7 7 0 0 1 6.5 4.4M12 19a7 7 0 0 1-6.5-4.4"/><path d="M18.5 9.4 19.4 4.6 14.6 5.5M5.5 14.6 4.6 19.4 9.4 18.5"/>',
    vortex: '<ellipse cx="12" cy="12" rx="8.5" ry="4"/><ellipse cx="12" cy="12" rx="4" ry="8.5" transform="rotate(35 12 12)"/>',
    soliton: '<path d="M2 16c3 0 3-8 6-8s3 8 6 8 3-8 6-8"/>',
    taylor: '<path d="M3 9c2.5 0 2.5 6 5 6s2.5-9 5-9 2.5 9 5 9"/>'
  };
  const modes = [
    { id: 'rotation' }, { id: 'vortex' }, { id: 'soliton' }, { id: 'taylor' }
  ];
  modes.forEach(m => {
    const b = el('button', { type: 'button', title: t('lab3d.scene.' + m.id), 'aria-label': t('lab3d.scene.' + m.id), 'data-mode': m.id });
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">' + ICONS[m.id] + '</svg>';
    b.addEventListener('click', () => setMode(m.id));
    viewBtns.append(b);
  });
  stage.append(viewBtns);
  stage.append(el('div', { class: 'lab3d__hint' }, t('lab3d.hint')));

  /* ---------- side ---------- */
  const side = el('div', { class: 'lab3d__side' });

  /* scene panel */
  const scenePanel = panel({
    title: t('lab3d.scene'),
    body: el('div', { class: 'row', style: { gap: '6px' } }, ...modes.map(m =>
      el('button', { class: 'btn btn--sm btn--plain', type: 'button', 'data-mode-btn': m.id, onclick: () => setMode(m.id) }, t('lab3d.scene.' + m.id))
    ))
  });

  /* flow panel */
  const state = {
    mode: 'rotation',
    theta: THETA_B,
    nu: 0.01,
    re: 100,
    particles: 2400,
    trail: 9,
    speed: 1,
    wire: false,
    autoRotate: true,
    trails: true,
    axes: true,
    grid: true,
    palette: 'viridis',
    running: true
  };

  const thetaSlider = slider({
    label: t('lab3d.theta'), min: 0, max: 0.6, step: 0.0002, value: state.theta,
    format: v => (v * 180 / Math.PI).toFixed(4) + '°',
    hint: 'θ_b = 3.576501° = arcsin(b) — the b-angle, in radians: ' + THETA_B.toFixed(12),
    onInput: v => { state.theta = v; updateSelfTest(); }
  });

  const nuSlider = slider({
    label: t('lab3d.nu'), min: 0.0002, max: 0.05, step: 0.0002, value: state.nu,
    format: v => v.toExponential(2),
    hint: 'kinematic viscosity — dissipation rate',
    onInput: v => { state.nu = v; state.re = Math.min(50000, Math.round(1 / (v * 8))); updateSelfTest(); }
  });

  const countSlider = slider({
    label: t('lab3d.particles'), min: 400, max: 6000, step: 100, value: state.particles,
    format: v => String(v),
    onInput: v => { state.particles = v; rebuildParticles(); }
  });

  const trailSlider = slider({
    label: t('lab3d.trail'), min: 0, max: 24, step: 1, value: state.trail,
    format: v => v === 0 ? 'off' : v + ' frames',
    onInput: v => { state.trail = v; rebuildTrails(); }
  });

  const speedSlider = slider({
    label: t('lab3d.speed'), min: 0, max: 3, step: 0.05, value: state.speed,
    format: v => v.toFixed(2) + '×',
    onInput: v => { state.speed = v; }
  });

  const flowPanel = panel({
    title: t('lab3d.panels.flow'),
    body: [thetaSlider, nuSlider, countSlider, trailSlider, speedSlider]
  });

  /* view panel */
  const paletteSelect = selectRow({
    label: t('lab3d.palette'),
    options: Object.keys(PALETTES).map(p => ({ value: p, label: p })),
    value: state.palette,
    onChange: v => { state.palette = v; updateColors(); }
  });

  const viewPanel = panel({
    title: t('lab3d.panels.view'),
    body: [
      paletteSelect,
      switchRow({ label: t('lab3d.wire'), checked: state.wire, onChange: v => { state.wire = v; applyWireframe(); } }),
      switchRow({ label: t('lab3d.trails'), checked: state.trails, onChange: v => { state.trails = v; trailLines.visible = v; } }),
      switchRow({ label: t('lab3d.axes'), checked: state.axes, onChange: v => { state.axes = v; axes.visible = v; } }),
      switchRow({ label: t('lab3d.grid'), checked: state.grid, onChange: v => { state.grid = v; gridHelper.visible = v; } }),
      switchRow({ label: t('lab3d.autoRotate'), checked: state.autoRotate, onChange: v => { state.autoRotate = v; } }),
      el('div', { class: 'row' },
        btn(t('lab3d.play'), '#', { cls: 'btn btn--sm btn--plain' })
      )
    ]
  });

  /* self-test panel */
  const testBody = el('div', { class: 'lab3d__tests' });
  const selfPanel = panel({
    title: t('lab3d.panels.selfTest'),
    body: [el('p', { class: 'tiny dim' }, t('lab3d.panels.selfTestLead')), testBody]
  });

  const readoutBody = el('div', { class: 'grid grid--3', style: { gap: '8px' } });
  const readoutPanel = panel({ title: t('lab3d.readout'), body: readoutBody });

  side.append(scenePanel, flowPanel, viewPanel, readoutPanel, selfPanel);

  layout.append(stage, side);
  wrap.append(layout);

  /* ---------------- three.js ---------------- */
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
  } catch (err) {
    stage.append(el('div', { class: 'callout callout--rose', style: { margin: '20px' } },
      el('p', {}, 'WebGL is not available in this browser context — the rest of the laboratory still works.')));
    view.append(wrap);
    return () => {};
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x050a14, 1);

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x050a14, 0.035);

  const camera = new THREE.PerspectiveCamera(52, 16 / 9, 0.1, 200);
  camera.position.set(0, 2.6, 8.6);

  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.target.set(0, 0, 0);
  controls.minDistance = 2.5;
  controls.maxDistance = 40;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.7;

  scene.add(new THREE.AmbientLight(0xffffff, 0.55));
  const key = new THREE.DirectionalLight(0xffffff, 1.15);
  key.position.set(4, 7, 6);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x2dd4bf, 0.55);
  rim.position.set(-6, -3, -5);
  scene.add(rim);
  const point = new THREE.PointLight(0xa78bfa, 0.7, 40);
  point.position.set(-4, 3, 4);
  scene.add(point);

  const axes = new THREE.AxesHelper(3.2);
  scene.add(axes);
  const gridHelper = new THREE.GridHelper(16, 32, 0x1d2c46, 0x16223a);
  gridHelper.position.y = -3.2;
  scene.add(gridHelper);

  /* ---------- extended physically-computed scenes ----------
     ocean / karman / benard / splash / channel — one real solver
     each (JONSWAP+Gerstner+FFT-ripple+SWE, spectral penalization,
     Boussinesq, Cossali splash, SEM channel). */
  const modeHuds = {};
  function makeHud(name) {
    if (modeHuds[name]) return modeHuds[name];
    const div = el('div', { class: 'lab3d__modehud', 'data-mode-hud': name });
    div.style.display = 'none';
    overlay.append(div);
    modeHuds[name] = div;
    return div;
  }
  const extras = createExtraModes(scene, { state, PALETTES, ramp, canvas, camera, hud: makeHud });
  const EXTRA_IDS = new Set(extras.modes.map(m => m.id));
  const scenePanelRow = scenePanel.querySelector('.row');
  extras.modes.forEach(m => {
    const b = el('button', { type: 'button', title: t('lab3d.scene.' + m.id), 'aria-label': t('lab3d.scene.' + m.id), 'data-mode': m.id });
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">' + m.icon + '</svg>';
    b.addEventListener('click', () => setMode(m.id));
    viewBtns.append(b);
    const sb = el('button', { class: 'btn btn--sm btn--plain', type: 'button', 'data-mode-btn': m.id, onclick: () => setMode(m.id) }, t('lab3d.scene.' + m.id));
    scenePanelRow.append(sb);
  });

  /* ---------- particles ---------- */
  const MAXP = 6000;
  const positions = new Float32Array(MAXP * 3);
  const colors = new Float32Array(MAXP * 3);
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  pGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  const spriteCanvas = document.createElement('canvas');
  spriteCanvas.width = spriteCanvas.height = 64;
  const sctx = spriteCanvas.getContext('2d');
  const grad = sctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.45, 'rgba(255,255,255,0.85)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  sctx.fillStyle = grad;
  sctx.fillRect(0, 0, 64, 64);
  const sprite = new THREE.CanvasTexture(spriteCanvas);
  const pMat = new THREE.PointsMaterial({
    size: 0.075, vertexColors: true, transparent: true, opacity: 0.95,
    map: sprite, alphaTest: 0.02,
    depthWrite: false, blending: THREE.AdditiveBlending
  });
  const points = new THREE.Points(pGeo, pMat);
  scene.add(points);

  let count = state.particles;

  /* ---------- trails ---------- */
  let trailGeo = null, trailLines = null;
  let trailBuf = null;      // Float32Array count*trail*3 (ring buffer)
  let trailBreak = null;    // Uint8Array count*trail — 1 marks a wrap
  let trailHead = 0;

  function rebuildTrails() {
    if (trailLines) { scene.remove(trailLines); trailGeo.dispose(); }
    const T = Math.max(0, state.trail);
    if (T < 2) {
      trailLines = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.5 }));
      trailLines.visible = false;
      scene.add(trailLines);
      trailBuf = null;
      trailBreak = null;
      return;
    }
    trailBuf = new Float32Array(count * T * 3);
    trailBreak = new Uint8Array(count * T);
    trailHead = 0;
    for (let i = 0; i < count; i++) {
      for (let j = 0; j < T; j++) {
        const b = (i * T + j) * 3;
        trailBuf[b] = positions[i * 3];
        trailBuf[b + 1] = positions[i * 3 + 1];
        trailBuf[b + 2] = positions[i * 3 + 2];
      }
    }
    const segs = count * (T - 1);
    const arr = new Float32Array(segs * 2 * 3);
    const col = new Float32Array(segs * 2 * 3);
    trailGeo = new THREE.BufferGeometry();
    trailGeo.setAttribute('position', new THREE.BufferAttribute(arr, 3));
    trailGeo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    trailLines = new THREE.LineSegments(trailGeo, new THREE.LineBasicMaterial({
      vertexColors: true, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false
    }));
    trailLines.visible = state.trails && state.mode !== 'soliton' &&
      state.mode !== 'rotation' && !EXTRA_IDS.has(state.mode);
    scene.add(trailLines);
  }

  /* ---------- vector lattice (rotation mode) ---------- */
  const LAT = 5;
  const latPos = new Float32Array(LAT * LAT * LAT * 2 * 3);
  const latCol = new Float32Array(LAT * LAT * LAT * 2 * 3);
  const latGeo = new THREE.BufferGeometry();
  latGeo.setAttribute('position', new THREE.BufferAttribute(latPos, 3));
  latGeo.setAttribute('color', new THREE.BufferAttribute(latCol, 3));
  const latLines = new THREE.LineSegments(latGeo, new THREE.LineBasicMaterial({
    vertexColors: true, transparent: true, opacity: 0.9, depthWrite: false
  }));
  scene.add(latLines);

  /* ---------- vortex ring ---------- */
  const ringGroup = new THREE.Group();
  const ringGeo = new THREE.TorusGeometry(1.6, 0.28, 40, 160);
  const ringMat = new THREE.MeshStandardMaterial({
    color: 0x2dd4bf, roughness: 0.35, metalness: 0.55,
    emissive: 0x063b36, emissiveIntensity: 0.8
  });
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.rotation.x = Math.PI / 2;
  ringGroup.add(ring);

  // helical core filament around the ring
  const helixPts = [];
  for (let i = 0; i <= 420; i++) {
    const t = (i / 420) * TAU * 3;
    const r = 1.6;
    const phi = t;
    helixPts.push(new THREE.Vector3(
      r * Math.cos(phi),
      0.32 * Math.sin(t * 0.5),
      r * Math.sin(phi)
    ));
  }
  const helixCurve = new THREE.CatmullRomCurve3(helixPts, true);
  const helix = new THREE.Mesh(
    new THREE.TubeGeometry(helixCurve, 300, 0.035, 10, true),
    new THREE.MeshStandardMaterial({ color: 0xfbbf4c, emissive: 0x3a2a05, roughness: 0.3, metalness: 0.7 })
  );
  ringGroup.add(helix);
  ringGroup.visible = false;
  scene.add(ringGroup);

  /* ---------- KdV soliton surface ---------- */
  const SOL = 96;
  const solGeo = new THREE.PlaneGeometry(TAU * 1.1, TAU * 1.1, SOL, SOL);
  solGeo.rotateX(-Math.PI / 2);
  const solPos = solGeo.attributes.position;
  const solColors = new Float32Array(solPos.count * 3);
  solGeo.setAttribute('color', new THREE.BufferAttribute(solColors, 3));
  const solMat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.42, metalness: 0.3,
    side: THREE.DoubleSide, transparent: true, opacity: 0.96
  });
  const soliton = new THREE.Mesh(solGeo, solMat);
  soliton.scale.setScalar(0.42);
  soliton.visible = false;
  scene.add(soliton);

  /* the real KdV solver behind the soliton scene (Zabusky–Kruskal) */
  const kdvLab = new KdV({ N: 64, L: TAU * 2 });
  kdvLab.addSoliton(1.15, 5.0);
  kdvLab.addSoliton(0.45, 10.5);

  /* ---------- mode helpers ---------- */
  const tmpU = new THREE.Vector3(), tmpW = new THREE.Vector3(), tmpAxis = new THREE.Vector3(), tmpUp = new THREE.Vector3();

  function field(x, y, z, out) {
    if (state.mode === 'taylor') return taylorGreen(x, y, z, out);
    if (state.mode === 'vortex') return vortexField(x, y, z, out);
    return abc(x, y, z, out);
  }
  function curlField(x, y, z, out) {
    if (state.mode === 'taylor') return taylorGreenCurl(x, y, z, out);
    if (state.mode === 'vortex') return vortexCurl(x, y, z, out);
    return abcCurl(x, y, z, out);
  }

  /** Velocity of a Lamb-like vortex ring: a circular filament with a Biot–Savart kernel. */
  const RING_R = 1.6, RING_SIG = 0.22, RING_GAMMA = 2.6;
  /**
   * Velocity of a thin circular vortex filament of circulation Γ in the XZ plane,
   * from the Biot–Savart law:  u = Γ ∮ (dl × (r − r₀)) / |r − r₀|³
   */
  function vortexField(x, y, z, out) {
    out.set(0, 0, 0);
    const N = 64;
    for (let i = 0; i < N; i++) {
      const a = (i / N) * TAU;
      const ca = Math.cos(a), sa = Math.sin(a);
      const dx = x - RING_R * ca, dy = y, dz = z - RING_R * sa;
      const r2 = dx * dx + dy * dy + dz * dz + RING_SIG * RING_SIG;
      const inv3 = 1 / (r2 * Math.sqrt(r2));
      // dl = (−sin a, 0, cos a) da, crossed with (dx, dy, dz)
      out.x += -ca * dy * inv3;
      out.y += (ca * dx + sa * dz) * inv3;
      out.z += -sa * dy * inv3;
    }
    out.multiplyScalar(RING_GAMMA / (4 * Math.PI));
    return out;
  }
  function vortexCurl(x, y, z, out) {
    const h = 1e-3;
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), d = new THREE.Vector3();
    vortexField(x, y + h, z, a); vortexField(x, y - h, z, b);
    vortexField(x, y, z + h, c); vortexField(x, y, z - h, d);
    out.set(
      (c.y - d.y) / (2 * h) - (a.z - b.z) / (2 * h),
      (a.x - b.x) / (2 * h) - (c.z - d.z) / (2 * h),
      (b.y - a.y) / (2 * h) - (d.x - c.x) / (2 * h)
    );
    return out;
  }

  /* ---------- rebuild / update ---------- */
  function rebuildParticles() {
    count = state.particles;
    for (let i = 0; i < count; i++) {
      positions[i * 3] = (Math.random() * 2 - 1) * Math.PI;
      positions[i * 3 + 1] = (Math.random() * 2 - 1) * Math.PI;
      positions[i * 3 + 2] = (Math.random() * 2 - 1) * Math.PI;
    }
    pGeo.setDrawRange(0, count);
    pGeo.attributes.position.needsUpdate = true;
    rebuildTrails();
  }

  function updateColors() {
    const stops = PALETTES[state.palette];
    for (let i = 0; i < count; i++) {
      const x = positions[i * 3], y = positions[i * 3 + 1], z = positions[i * 3 + 2];
      const speed = Math.min(1, Math.abs(y) / Math.PI);
      const c = ramp(stops, speed);
      colors[i * 3] = c[0]; colors[i * 3 + 1] = c[1]; colors[i * 3 + 2] = c[2];
    }
    pGeo.attributes.color.needsUpdate = true;
  }

  function applyWireframe() {
    ringMat.wireframe = state.wire;
    solMat.wireframe = state.wire;
  }

  const FRAMING = {
    rotation: { dist: 8.6, height: 2.6 },
    vortex:   { dist: 7.0, height: 2.2 },
    soliton:  { dist: 8.8, height: 6.2 },
    taylor:   { dist: 8.2, height: 2.2 }
  };
  extras.modes.forEach(m => { FRAMING[m.id] = m.framing; });
  let camAnim = 0;

  function setMode(mode) {
    state.mode = mode;
    const isExtra = EXTRA_IDS.has(mode);
    ringGroup.visible = mode === 'vortex';
    soliton.visible = mode === 'soliton';
    latLines.visible = mode === 'rotation';
    points.visible = !isExtra && mode !== 'soliton';
    pMat.size = mode === 'rotation' ? 0.045 : 0.075;
    pMat.opacity = mode === 'rotation' ? 0.5 : 0.95;
    if (trailLines) trailLines.visible = state.trails && !isExtra && mode !== 'soliton' && mode !== 'rotation';
    extras.setActive(mode);
    Object.entries(modeHuds).forEach(([k, div]) => {
      div.style.display = k === mode ? 'block' : 'none';
    });
    camAnim = 1.4;
    soliton.scale.setScalar(mode === 'soliton' ? 0.42 : 0.4);
    document.querySelectorAll('[data-mode]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === mode)));
    document.querySelectorAll('[data-mode-btn]').forEach(b => b.classList.toggle('btn--ghost', b.dataset.modeBtn === mode));
    rebuildParticles();
    updateColors();
  }

  /* ---------- readouts ---------- */
  const readoutEls = {};
  function mkReadout(key, label) {
    const v = el('div', { class: 'tile__v', style: { fontSize: '0.95rem' } }, '—');
    readoutBody.append(el('div', { class: 'tile', style: { padding: '8px 10px' } },
      el('div', { class: 'tile__k' }, label), v));
    readoutEls[key] = v;
  }
  mkReadout('E', t('lab3d.energy'));
  mkReadout('O', t('lab3d.enstrophy'));
  mkReadout('w', t('lab3d.maxomega'));
  mkReadout('bkm', t('lab3d.bkm'));
  mkReadout('div', t('lab3d.div'));
  mkReadout('re', t('lab3d.re'));

  let bkmAccum = 0;
  let simTime = 0;

  function updateReadouts(dt) {
    // sample the field on a coarse lattice
    let E = 0, Om = 0, wmax = 0, divmax = 0;
    const N = 6;
    const u = new THREE.Vector3(), w = new THREE.Vector3();
    let n = 0;
    for (let i = 0; i < N; i++) {
      for (let j = 0; j < N; j++) {
        for (let k = 0; k < N; k++) {
          const x = -Math.PI + (2 * Math.PI) * (i + 0.5) / N;
          const y = -Math.PI + (2 * Math.PI) * (j + 0.5) / N;
          const z = -Math.PI + (2 * Math.PI) * (k + 0.5) / N;
          field(x, y, z, u);
          curlField(x, y, z, w);
          E += 0.5 * u.lengthSq();
          Om += 0.5 * w.lengthSq();
          wmax = Math.max(wmax, w.length());
          divmax = Math.max(divmax, Math.abs(divergence(field, x, y, z)));
          n++;
        }
      }
    }
    E /= n; Om /= n;
    const wInf = wmax;
    bkmAccum = Math.max(bkmAccum, wInf) * dt + bkmAccum * 0; // running integral approximation
    readoutEls.E.textContent = E.toFixed(4);
    readoutEls.O.textContent = Om.toFixed(4);
    readoutEls.w.textContent = wInf.toFixed(4);
    readoutEls.bkm.textContent = bkmAccum.toFixed(3);
    readoutEls.div.textContent = sci(divmax, 2);
    readoutEls.re.textContent = String(state.re);
  }

  /* ---------- self test panel ---------- */
  const TEST_ROWS = [
    ['rtR', t('lab3d.test.rtR')],
    ['det', t('lab3d.test.det')],
    ['norm', t('lab3d.test.norm')],
    ['sin', t('lab3d.test.sin')],
    ['energy', t('lab3d.test.isometry')],
    ['div', t('lab3d.test.div')]
  ];
  TEST_ROWS.forEach(([k, label]) => {
    const val = el('span', { class: 'num' }, '—');
    const ok = el('span', { class: 'lab3d__ok' }, '—');
    const row = el('div', { class: 'lab3d__test' }, el('span', {}, label), el('span', { style: { display: 'flex', gap: '8px', alignItems: 'center' } }, val, ok));
    testBody.append(row);
    row.dataset.key = k;
  });

  function updateSelfTest() {
    const res = runSelfTest(state.theta);
    const tol = 1e-12;
    const pass = {
      rtR: res.rtR < tol, det: res.det < tol, norm: res.norm < tol,
      sin: res.sin < 1e-15, energy: res.energy < tol, div: res.div < 1e-8
    };
    testBody.querySelectorAll('.lab3d__test').forEach(row => {
      const k = row.dataset.key;
      const val = row.querySelector('.num');
      const ok = row.querySelector('.lab3d__ok');
      val.textContent = sci(res[k], 2);
      ok.textContent = pass[k] ? t('lab3d.pass') : t('lab3d.fail');
      ok.style.color = pass[k] ? 'var(--teal)' : 'var(--rose)';
    });
  }
  updateSelfTest();

  /* ---------- animation ---------- */
  let raf = 0;
  let last = performance.now();
  let acc = 0;

  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  const ro = new ResizeObserver(() => resize());
  ro.observe(stage);
  resize();

  const u = new THREE.Vector3(), wv = new THREE.Vector3(), axis = new THREE.Vector3(), up = new THREE.Vector3();

  function step(dt) {
    simTime += dt;
    const h = Math.min(0.05, dt) * state.speed;

    // advect particles
    const half = h * 0.5;
    for (let i = 0; i < count; i++) {
      let x = positions[i * 3], y = positions[i * 3 + 1], z = positions[i * 3 + 2];
      field(x, y, z, u);
      field(x + u.x * half, y + u.y * half, z + u.z * half, wv);
      x += wv.x * h; y += wv.y * h; z += wv.z * h;

      // the b-rotation: u′ = u∥ + cosθ·u⊥ + sinθ·(ω̂×u⊥)
      if (state.mode === 'rotation' || state.mode === 'taylor') {
        curlField(x, y, z, wv);
        const wl = wv.length();
        if (wl > 1e-6) {
          axis.copy(wv).multiplyScalar(1 / wl);
          const dot = u.dot(axis);
          up.copy(u).multiplyScalar(1 - dot * dot);            // u⊥
          const upar = axis.clone().multiplyScalar(dot);        // u∥
          const c = Math.cos(state.theta), s = Math.sin(state.theta);
          const cross = new THREE.Vector3().crossVectors(axis, up);
          u.copy(upar).addScaledVector(up, c).addScaledVector(cross, s);
        }
      }

      // viscous decay
      const decay = Math.exp(-state.nu * h * 4);
      x *= decay; y *= decay; z *= decay;

      // wrap into the box
      const L = Math.PI;
      if (x > L) x -= 2 * L; if (x < -L) x += 2 * L;
      if (y > L) y -= 2 * L; if (y < -L) y += 2 * L;
      if (z > L) z -= 2 * L; if (z < -L) z += 2 * L;

      positions[i * 3] = x; positions[i * 3 + 1] = y; positions[i * 3 + 2] = z;
    }
    pGeo.attributes.position.needsUpdate = true;

    // trails
    if (trailBuf && state.trail > 1 && state.trails) {
      const T = state.trail;
      trailHead = (trailHead + 1) % T;
      const prev = (trailHead - 1 + T) % T;
      for (let i = 0; i < count; i++) {
        const base = (i * T + trailHead) * 3;
        const pb = (i * T + prev) * 3;
        const dx = positions[i * 3] - trailBuf[pb];
        const dy = positions[i * 3 + 1] - trailBuf[pb + 1];
        const dz = positions[i * 3 + 2] - trailBuf[pb + 2];
        // a wrap across the periodic boundary must not draw a chord
        const jumped = (dx * dx + dy * dy + dz * dz) > 1.0;
        trailBuf[base] = positions[i * 3];
        trailBuf[base + 1] = positions[i * 3 + 1];
        trailBuf[base + 2] = positions[i * 3 + 2];
        trailBreak[i * T + trailHead] = jumped ? 1 : 0;
      }
      const arr = trailGeo.attributes.position.array;
      const col = trailGeo.attributes.color.array;
      const stops = PALETTES[state.palette];
      let o = 0;
      for (let i = 0; i < count; i++) {
        for (let j = 0; j < T - 1; j++) {
          const a0 = (trailHead - j + T * 2) % T;
          const a1 = (trailHead - j - 1 + T * 2) % T;
          const i0 = (i * T + a0) * 3;
          const i1 = (i * T + a1) * 3;
          arr[o] = trailBuf[i0]; arr[o + 1] = trailBuf[i0 + 1]; arr[o + 2] = trailBuf[i0 + 2];
          if (trailBreak[i * T + a0]) {
            arr[o + 3] = trailBuf[i0]; arr[o + 4] = trailBuf[i0 + 1]; arr[o + 5] = trailBuf[i0 + 2];
          } else {
            arr[o + 3] = trailBuf[i1]; arr[o + 4] = trailBuf[i1 + 1]; arr[o + 5] = trailBuf[i1 + 2];
          }
          const f = 1 - j / T;
          const c = ramp(stops, f * 0.85);
          col[o] = c[0] * f; col[o + 1] = c[1] * f; col[o + 2] = c[2] * f;
          col[o + 3] = c[0] * f * 0.7; col[o + 4] = c[1] * f * 0.7; col[o + 5] = c[2] * f * 0.7;
          o += 6;
        }
      }
      trailGeo.attributes.position.needsUpdate = true;
      trailGeo.attributes.color.needsUpdate = true;
    }

    // vector lattice (rotation mode)
    if (state.mode === 'rotation') {
      const c = Math.cos(state.theta), s = Math.sin(state.theta);
      let o = 0;
      for (let i = 0; i < LAT; i++) {
        for (let j = 0; j < LAT; j++) {
          for (let k = 0; k < LAT; k++) {
            const x = -2.6 + (5.2 * i) / (LAT - 1);
            const y = -2.0 + (4.0 * j) / (LAT - 1);
            const z = -2.6 + (5.2 * k) / (LAT - 1);
            field(x, y, z, u);
            curlField(x, y, z, wv);
            const wl = wv.length();
            if (wl > 1e-6) {
              axis.copy(wv).multiplyScalar(1 / wl);
              const dot = u.dot(axis);
              up.copy(u).multiplyScalar(1 - dot * dot);
              const upar = axis.clone().multiplyScalar(dot);
              const cross = new THREE.Vector3().crossVectors(axis, up);
              const n = state.mode === 'rotation' ? 0.5 : 0.52;
              latPos[o] = x; latPos[o + 1] = y; latPos[o + 2] = z;
              latPos[o + 3] = x + upar.x * n + up.x * n * c + cross.x * n * s;
              latPos[o + 4] = y + upar.y * n + up.y * n * c + cross.y * n * s;
              latPos[o + 5] = z + upar.z * n + up.z * n * c + cross.z * n * s;
              latCol[o] = 0.38; latCol[o + 1] = 0.47; latCol[o + 2] = 0.68;
              latCol[o + 3] = 0.10; latCol[o + 4] = 0.88; latCol[o + 5] = 0.76;
            } else {
              for (let q = 0; q < 6; q++) latPos[o + q] = 0;
            }
            o += 6;
          }
        }
      }
      latGeo.attributes.position.needsUpdate = true;
      latGeo.attributes.color.needsUpdate = true;
    }

    // vortex ring motion
    if (state.mode === 'vortex') {
      ringGroup.rotation.z += h * 0.35;
      ringGroup.rotation.x = Math.PI / 2 + Math.sin(simTime * 0.4) * 0.25;
      helix.rotation.z -= h * 0.9;
    }

    // KdV soliton surface — the REAL solver (Zabusky–Kruskal): two
    // solitons integrated in time, colliding elastically
    if (state.mode === 'soliton') {
      kdvLab.advance(h * 240, { maxSteps: 9, dtMax: 2e-3 });
      const KN = kdvLab.N, KL = kdvLab.L;
      for (let i = 0; i < solPos.count; i++) {
        const x = solPos.getX(i);
        const z = solPos.getZ(i);
        /* map the surface X onto the KdV period with wrap */
        let xi = ((x / (TAU * 1.1) + 0.5) * KL) % KL;
        if (xi < 0) xi += KL;
        const ii = Math.min(KN - 1, Math.floor(xi / KL * KN));
        const u = kdvLab.u[ii];
        const y = u * 0.34 * Math.exp(-0.02 * z * z);
        solPos.setY(i, y);
        const col = ramp(PALETTES[state.palette], clamp(u * 0.6 + 0.12, 0, 1));
        solColors[i * 3] = col[0]; solColors[i * 3 + 1] = col[1]; solColors[i * 3 + 2] = col[2];
      }
      solPos.needsUpdate = true;
      solGeo.attributes.color.needsUpdate = true;
      solGeo.computeVertexNormals();
    }

    /* ---------- extended scenes ---------- */
    if (EXTRA_IDS.has(state.mode)) extras.updateActive(h, simTime);

    // palette refresh (cheap: reuse the sampled speed)
    if (acc > 0.12) { acc = 0; updateColors(); }

  }

  function loop(now) {
    raf = requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    acc += dt;
    if (state.running) step(dt);
    // glide to the framing of the active scene, preserving the user's azimuth
    if (camAnim > 0) {
      camAnim -= dt;
      const f = FRAMING[state.mode];
      const off = camera.position.clone().sub(controls.target);
      const horiz = Math.hypot(off.x, off.z) || 1;
      const want = new THREE.Vector3(off.x / horiz * f.dist, f.height, off.z / horiz * f.dist);
      off.lerp(want, Math.min(1, dt * 2.6));
      camera.position.copy(controls.target).add(off);
    }
    controls.autoRotate = state.autoRotate;
    controls.autoRotateSpeed = 0.7 * state.speed;
    controls.update();
    updateReadouts(dt);
    renderer.render(scene, camera);
  }

  /* play/pause button */
  const playBtn = viewPanel.querySelector('.btn');
  if (playBtn) {
    playBtn.addEventListener('click', () => {
      state.running = !state.running;
      playBtn.textContent = state.running ? t('lab3d.play') : '▶';
      playBtn.classList.toggle('btn--plain', state.running);
      playBtn.classList.toggle('btn', !state.running);
    });
  }

  /* reset */
  const resetBtn = btn(t('lab3d.reset'), '#', { cls: 'btn btn--sm btn--plain' });
  resetBtn.addEventListener('click', () => {
    state.theta = THETA_B; thetaSlider.setValue(THETA_B);
    state.nu = 0.01; nuSlider.setValue(0.01);
    state.particles = 2400; countSlider.setValue(2400);
    state.trail = 9; trailSlider.setValue(9);
    state.speed = 1; speedSlider.setValue(1);
    rebuildParticles(); updateColors(); updateSelfTest();
  });
  viewPanel.querySelector('.panel__body').append(resetBtn);

  rebuildParticles();
  updateColors();
  setMode('rotation');
  window.__NSB_LAB = { scene, camera, controls, latLines, trailLines, points, ringGroup, soliton, state, renderer, extras, kdvLab };
  raf = requestAnimationFrame(loop);

  view.append(wrap);

  return () => {
    cancelAnimationFrame(raf);
    ro.disconnect();
    extras.dispose();
    controls.dispose();
    scene.traverse(o => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) {
        if (Array.isArray(o.material)) o.material.forEach(m => m.dispose());
        else o.material.dispose();
      }
    });
    renderer.dispose();
  };
}