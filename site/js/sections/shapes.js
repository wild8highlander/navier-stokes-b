/* ============================================================
   sections/shapes — the proof figures, in three dimensions
   ------------------------------------------------------------
   Four objects of the formal layer, each built from the very
   definition the repository proves:

     · the Klein quartic  x³y + y³z + z³x = 0 — ray-marched from
       the analytic polynomial, with the exact gradient as the
       normal and the correct depth written back;
     · the Lagrange screw — three helical vortices, the planar
       distance and the Kirchhoff field checked live;
     · the KdV soliton — the travelling profile (c/2)·sech², with
       the residual of u_t + 6u·u_x + u_xxx recomputed;
     · the capture cycle — the orbit of radius R whose captured
       share is exactly b, with the triad chord and the braking
       unit drawn to scale.
   ============================================================ */

import * as THREE from 'three';
import { el, sci, clamp } from '../util.js';
import { t } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { sectionHead, panel, slider, switchRow, selectRow, badge, tile } from '../ui.js';
import { createStage, particleTexture, PALETTES, rampColor } from '../threefx/stage.js';
import {
  KLEIN, SCREW, CYCLE, CHAIN, MONOGRAPH, SOLITON,
  screwResiduals, cycleResiduals, psl2_7, solitonResidual, proofFigureChecks
} from '../physics/geometry.js';

const B = CONSTANTS.b_float;
const THETA_B = CONSTANTS.theta_b_rad;

/* ---------------------------------------------------------------
   The Klein quartic — an implicit surface, ray-marched
   --------------------------------------------------------------- */

const KLEIN_VERT = /* glsl */`
varying vec3 vWorld;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

const KLEIN_FRAG = /* glsl */`
precision highp float;
varying vec3 vWorld;
out vec4 fragColor;

uniform mat4 uInvModel;
uniform mat4 uModel;
uniform mat4 uProjView;
uniform vec3 uCamObj;
uniform float uTime;
uniform float uScale;

vec3 kleinF(vec3 p) {
  return vec3(p.x*p.x*p.x*p.y + p.y*p.y*p.y*p.z + p.z*p.z*p.z*p.x);
}
vec3 kleinGrad(vec3 p) {
  return vec3(
    3.0*p.x*p.x*p.y + p.z*p.z*p.z,
    p.x*p.x*p.x + 3.0*p.y*p.y*p.z,
    p.y*p.y*p.y + 3.0*p.z*p.z*p.x
  );
}
vec2 boxHit(vec3 ro, vec3 rd) {
  vec3 inv = 1.0 / rd;
  vec3 t0 = (-vec3(1.0) - ro) * inv;
  vec3 t1 = ( vec3(1.0) - ro) * inv;
  vec3 lo = min(t0, t1), hi = max(t0, t1);
  return vec2(max(max(lo.x, lo.y), lo.z), min(min(hi.x, hi.y), hi.z));
}

void main() {
  vec3 ro = uCamObj;
  vec3 rdObj = normalize((uInvModel * vec4(vWorld, 1.0)).xyz - ro);
  vec2 bb = boxHit(ro, rdObj);
  if (bb.x > bb.y || bb.y < 0.0) discard;

  float t = max(bb.x, 0.0);
  float tEnd = bb.y;
  bool hit = false;
  vec3 p = ro + rdObj * t;

  // the closest approach of the ray to the surface is kept: a ray that
  // grazes the level set is recovered by the Newton step below
  float best = 1e9;
  vec3 pBest = p;

  for (int i = 0; i < 200; i++) {
    p = ro + rdObj * t;
    float f = kleinF(p).x;
    vec3 g = kleinGrad(p);
    float gl = length(g);
    if (gl < 1e-9) break;
    if (abs(f) < best) { best = abs(f); pBest = p; }
    if (abs(f) < 1.0e-5) { hit = true; break; }
    t += max(abs(f) / gl, 1.0e-3) * 0.26;
    if (t > tEnd) break;
  }
  if (!hit) {
    if (best > 3.0e-2) discard;
    p = pBest;
  }

  // Newton refinement on the implicit equation: the surface is then
  // exact to machine precision and the shading is free of banding.
  for (int i = 0; i < 8; i++) {
    float f = kleinF(p).x;
    vec3 g = kleinGrad(p);
    float gg = dot(g, g);
    if (gg < 1e-14) break;
    p -= g * (f / gg);
    if (abs(f) < 1.0e-7) break;
  }
  if (abs(kleinF(p).x) > 2.0e-3) discard;

  vec3 g = kleinGrad(p);
  vec3 n = normalize(g);
  vec3 vdir = normalize(ro - p);
  if (dot(n, vdir) < 0.0) n = -n;

  vec3 ldir = normalize(vec3(0.6, 0.8, 0.45));
  float diff = max(dot(n, ldir), 0.0);
  float fres = pow(1.0 - max(dot(n, vdir), 0.0), 3.0);
  vec3 h = normalize(ldir + vdir);
  float spec = pow(max(dot(n, h), 0.0), 64.0);

  float band = 0.5 + 0.5 * sin(p.x * 2.6 + p.y * 1.9 + p.z * 1.4 + uTime * 0.25);
  vec3 base = mix(vec3(0.08, 0.62, 0.60), vec3(0.48, 0.30, 0.88), band);
  vec3 col = base * (0.16 + 0.72 * diff) + vec3(0.85, 0.95, 1.0) * spec * 0.7;
  col += vec3(0.18, 0.48, 0.95) * fres * 0.75;
  col += base * 0.12;

  // write the true depth so the surface occludes correctly
  vec4 clip = uProjView * vec4(p, 1.0);
  gl_FragDepth = clamp((clip.z / clip.w) * 0.5 + 0.5, 0.0, 1.0);

  fragColor = vec4(col, 1.0);
}`;

function kleinMaterial() {
  return new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3,
    uniforms: {
      uInvModel: { value: new THREE.Matrix4() },
      uModel: { value: new THREE.Matrix4() },
      uProjView: { value: new THREE.Matrix4() },
      uCamObj: { value: new THREE.Vector3() },
      uTime: { value: 0 },
      uScale: { value: 1 }
    },
    vertexShader: KLEIN_VERT,
    fragmentShader: KLEIN_FRAG,
    side: THREE.BackSide,
    transparent: false
  });
}

/* ---------------------------------------------------------------
   Scene builders
   --------------------------------------------------------------- */

function buildKlein(state) {
  const group = new THREE.Group();
  const mat = kleinMaterial();
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), mat);
  mesh.frustumCulled = false;
  group.add(mesh);

  const wire = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(2, 2, 2)),
    new THREE.LineBasicMaterial({ color: 0x2dd4bf, transparent: true, opacity: 0.28 })
  );
  group.add(wire);

  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(1.38, 0.006, 8, 220),
    new THREE.MeshBasicMaterial({ color: 0xa78bfa, transparent: true, opacity: 0.5 })
  );
  ring.rotation.x = Math.PI / 2;
  group.add(ring);

  const inv = new THREE.Matrix4();
  const projView = new THREE.Matrix4();
  const camObj = new THREE.Vector3();

  return {
    group,
    update(dt, t) {
      mat.uniforms.uTime.value = t;
      mat.uniforms.uModel.value.copy(mesh.matrixWorld);
      inv.copy(mesh.matrixWorld).invert();
      mat.uniforms.uInvModel.value.copy(inv);
      projView.multiplyMatrices(state.camera.projectionMatrix, state.camera.matrixWorldInverse);
      projView.multiply(mesh.matrixWorld);
      mat.uniforms.uProjView.value.copy(projView);
      camObj.copy(state.camera.position);
      mesh.worldToLocal(camObj);
      mat.uniforms.uCamObj.value.copy(camObj);
      ring.rotation.z = t * 0.18;
      group.rotation.y = t * 0.09;
    },
    dispose() {
      mesh.geometry.dispose(); mat.dispose();
      wire.geometry.dispose(); wire.material.dispose();
      ring.geometry.dispose(); ring.material.dispose();
    }
  };
}

function buildScrew(state) {
  const group = new THREE.Group();
  const g = 1, a = 1.6;
  const p = state.pitch;

  const helices = [];
  const cores = [];
  for (let k = 0; k < 3; k++) {
    const pts = [];
    const period = SCREW.period(g, a);
    const turns = 1.7;
    const steps = 460;
    const span = period * turns;
    for (let i = 0; i <= steps; i++) {
      // the screw is built symmetrically around the origin so that the
      // whole braid stays inside the frame
      const tt = -span / 2 + (i / steps) * span;
      const q = SCREW.position(g, a, p, tt, k);
      pts.push(new THREE.Vector3(q.x, q.z, q.y));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const tube = new THREE.Mesh(
      new THREE.TubeGeometry(curve, 260, 0.085, 10, false),
      new THREE.MeshPhysicalMaterial({
        color: 0x2dd4bf, roughness: 0.16, metalness: 0.0,
        transparent: true, opacity: 0.42,
        clearcoat: 1, clearcoatRoughness: 0.1,
        iridescence: 0.55, iridescenceIOR: 1.4, iridescenceThicknessRange: [140, 460],
        side: THREE.DoubleSide, depthWrite: false
      })
    );
    tube.castShadow = true;
    group.add(tube);
    helices.push(curve);

    const core = new THREE.Mesh(
      new THREE.TubeGeometry(curve, 260, 0.022, 8, false),
      new THREE.MeshBasicMaterial({ color: 0xfbbf4c })
    );
    group.add(core);
    cores.push(core);
  }

  // the invariant annulus of the triad
  const annulus = new THREE.Mesh(
    new THREE.TorusGeometry(SCREW.radius(a), 0.008, 8, 200),
    new THREE.MeshBasicMaterial({ color: 0x56ccf2, transparent: true, opacity: 0.45 })
  );
  annulus.rotation.x = Math.PI / 2;
  group.add(annulus);

  // the three vortices, riding the helices
  const tex = particleTexture();
  const markers = [];
  for (let k = 0; k < 3; k++) {
    const m = new THREE.Sprite(new THREE.SpriteMaterial({
      map: tex, color: 0xfbbf4c, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
    }));
    m.scale.setScalar(0.5);
    group.add(m);
    markers.push(m);
  }

  const period = SCREW.period(g, a);
  const stateObj = { g, a, p, period };
  group.scale.setScalar(0.72);
  // the braid is tilted so that the three strands are seen apart
  group.rotation.set(0.42, 0, 0.22);

  return {
    group,
    update(dt, t) {
      annulus.rotation.z = t * SCREW.omega(g, a) * 0.35;
      const span = period * 1.7;
      for (let k = 0; k < 3; k++) {
        const tt = ((t * 0.35) % span) - span / 2 + k * 0.12;
        const q = SCREW.position(g, a, p, tt, k);
        markers[k].position.set(q.x, q.z, q.y);
      }
      group.rotation.y = 0.22 + t * 0.12;
    },
    dispose() {
      group.traverse(o => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          const ms = Array.isArray(o.material) ? o.material : [o.material];
          ms.forEach(m => { if (m.map) m.map.dispose(); m.dispose(); });
        }
      });
      tex.dispose();
    },
    stateObj
  };
}

function buildSoliton(state) {
  const group = new THREE.Group();
  const c = state.c;
  const W = 7, H = 2.4, NX = 200, NZ = 36;

  // the ribbon is built by hand: x runs along the wave, the profile
  // lifts it in y and the small extent in z gives it depth
  const geo = new THREE.BufferGeometry();
  const verts = [];
  const colors = [];
  const col = new THREE.Color();
  const push = (x, y, z) => {
    verts.push(x, y, z);
    const h = clamp(SOLITON.profile(c, x) / (c / 2), 0, 1);
    col.setHSL(0.52 - 0.42 * h, 0.75, 0.32 + 0.32 * h);
    colors.push(col.r, col.g, col.b);
  };
  for (let i = 0; i < NX; i++) {
    const x0 = -W / 2 + (W * i) / NX;
    const x1 = -W / 2 + (W * (i + 1)) / NX;
    const u0 = SOLITON.profile(c, x0) * 1.9;
    const u1 = SOLITON.profile(c, x1) * 1.9;
    for (let j = 0; j < NZ; j++) {
      const d0 = (j / NZ - 0.5) * 0.62;
      const d1 = ((j + 1) / NZ - 0.5) * 0.62;
      push(x0, u0, d0); push(x1, u1, d0); push(x1, u1, d1);
      push(x0, u0, d0); push(x1, u1, d1); push(x0, u0, d1);
    }
  }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geo.computeVertexNormals();

  const mesh = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({
    vertexColors: true, roughness: 0.22, metalness: 0.1,
    clearcoat: 0.8, clearcoatRoughness: 0.2,
    iridescence: 0.7, iridescenceIOR: 1.6, iridescenceThicknessRange: [120, 520],
    side: THREE.DoubleSide
  }));
  mesh.castShadow = true;
  group.add(mesh);

  const wire = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({
    color: 0xffffff, wireframe: true, transparent: true, opacity: 0.09
  }));
  group.add(wire);

  // the exact profile curve, drawn in front
  const curvePts = [];
  for (let i = 0; i <= 240; i++) {
    const x = -W / 2 + (W * i) / 240;
    curvePts.push(new THREE.Vector3(x, SOLITON.profile(c, x) * 1.9, 0.36));
  }
  const profile = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(curvePts),
    new THREE.LineBasicMaterial({ color: 0xfbbf4c })
  );
  group.add(profile);

  // the crest marker, travelling with speed c
  const crest = new THREE.Mesh(
    new THREE.SphereGeometry(0.1, 24, 18),
    new THREE.MeshBasicMaterial({ color: 0xfb7185 })
  );
  group.add(crest);

  const obj = { c, W, H };
  return {
    group,
    update(dt, t) {
      const x = ((t * c) % (W + 3)) - W / 2 - 1.5;
      crest.position.set(x, SOLITON.profile(c, x) * 1.9, 0.36);
      group.rotation.y = -0.34;
      group.rotation.x = 0.08;
    },
    dispose() {
      group.traverse(o => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          const ms = Array.isArray(o.material) ? o.material : [o.material];
          ms.forEach(m => m.dispose());
        }
      });
    },
    obj
  };
}

function buildCycle(state) {
  const group = new THREE.Group();
  const R = 2.0;

  const orbit = new THREE.Mesh(
    new THREE.TorusGeometry(R, 0.022, 12, 300),
    new THREE.MeshStandardMaterial({ color: 0x5d82bd, roughness: 0.32, metalness: 0.75 })
  );
  orbit.rotation.x = Math.PI / 2;
  group.add(orbit);

  // the captured arc — exactly θ_b long
  const arcPts = [];
  const steps = 64;
  for (let i = 0; i <= steps; i++) {
    const a = -THETA_B / 2 + (THETA_B * i) / steps;
    arcPts.push(new THREE.Vector3(Math.cos(a) * R, Math.sin(a) * R, 0));
  }
  const arc = new THREE.Mesh(
    new THREE.TubeGeometry(new THREE.CatmullRomCurve3(arcPts), 90, 0.075, 12, false),
    new THREE.MeshBasicMaterial({ color: 0xfbbf4c })
  );
  group.add(arc);

  // the triad
  const triad = [];
  for (let k = 0; k < 3; k++) {
    const a = Math.PI / 2 + (TAU2(k) / 3);
    triad.push(new THREE.Vector3(Math.cos(a) * R, Math.sin(a) * R, 0));
  }
  const chord = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(triad.concat([triad[0]])),
    new THREE.LineBasicMaterial({ color: 0xa78bfa, transparent: true, opacity: 0.8 })
  );
  group.add(chord);
  triad.forEach(v => {
    const s = new THREE.Mesh(
      new THREE.SphereGeometry(0.085, 20, 14),
      new THREE.MeshPhysicalMaterial({ color: 0xfb7185, roughness: 0.15, clearcoat: 1 })
    );
    s.position.copy(v);
    group.add(s);
  });

  // the radius vector, the shared origin
  const origin = new THREE.Mesh(
    new THREE.SphereGeometry(0.05, 16, 12),
    new THREE.MeshBasicMaterial({ color: 0xe9f0fb })
  );
  group.add(origin);

  // the braking unit: a unit vector, drawn to scale from the origin
  const unitPts = [
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(CYCLE.unitReal * 1.25, CYCLE.unitImag * 1.25, 0)
  ];
  const unitLine = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(unitPts),
    new THREE.LineBasicMaterial({ color: 0xfbbf4c })
  );
  group.add(unitLine);
  const unitRing = new THREE.Mesh(
    new THREE.TorusGeometry(1.25, 0.006, 8, 180),
    new THREE.MeshBasicMaterial({ color: 0xfbbf4c, transparent: true, opacity: 0.35 })
  );
  group.add(unitRing);

  // the marker at the middle of the captured arc
  const arcMark = new THREE.Mesh(
    new THREE.SphereGeometry(0.075, 20, 14),
    new THREE.MeshBasicMaterial({ color: 0xfbbf4c })
  );
  arcMark.position.set(Math.cos(0) * R, Math.sin(0) * R, 0);
  group.add(arcMark);

  const rotation = new THREE.Group();
  group.add(rotation);

  return {
    group,
    update(dt, t) {
      rotation.rotation.z = t * 0.22;
      group.rotation.x = -0.9;
    },
    dispose() {
      group.traverse(o => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          const ms = Array.isArray(o.material) ? o.material : [o.material];
          ms.forEach(m => m.dispose());
        }
      });
    }
  };
}

function TAU2(k) { return Math.PI * 2 * k; }

/* ---------------------------------------------------------------
   The section
   --------------------------------------------------------------- */

export function renderShapes(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§5 · formal layer',
    title: t('shapes.title'),
    lead: t('shapes.lead')
  }));

  const layout = el('div', { class: 'lab3d' });
  const stage = el('div', { class: 'lab3d__stage' });
  layout.append(stage);

  const side = el('div', { class: 'lab3d__side' });

  const state = {
    mode: 'klein',
    pitch: 0.45,
    c: 3,
    camera: null,
    autoRotate: true,
    bloom: true
  };

  const stageObj = createStage(stage, {
    position: [3.4, 2.1, 4.4],
    target: [0, 0, 0],
    bloom: true,
    bloomStrength: 0.9,
    ground: true,
    groundY: -2.2,
    groundRadius: 12
  });
  state.camera = stageObj.camera;

  let scene = null;
  let sceneName = '';

  const MODES = [
    { id: 'klein', icon: '<path d="M12 3c4 3 6 6 6 9s-2 6-6 9c-4-3-6-6-6-9s2-6 6-9Z"/><path d="M12 3v18M6 12h12"/>' },
    { id: 'screw', icon: '<path d="M4 18c4 0 4-12 8-12s4 12 8 12"/><path d="M4 12c4 0 4-12 8-12s4 12 8 12"/>' },
    { id: 'soliton', icon: '<path d="M2 14c4 0 4-8 8-8s4 8 8 8"/>' },
    { id: 'cycle', icon: '<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 3.2 15.2"/>' }
  ];

  function setMode(id) {
    if (scene) { stageObj.scene.remove(scene.group); scene.dispose(); }
    sceneName = id;
    state.mode = id;
    if (id === 'klein') scene = buildKlein(state);
    else if (id === 'screw') scene = buildScrew(state);
    else if (id === 'soliton') scene = buildSoliton(state);
    else scene = buildCycle(state);
    stageObj.scene.add(scene.group);
    stageObj.camera.position.set(3.4, 2.1, 4.4);
    stageObj.controls.target.set(0, 0, 0);
    stageObj.frameObject(scene.group, { padding: id === 'klein' ? 1.25 : 1.5 });
    updateReadout();
    stageBtns.forEach(b => b.classList.toggle('is-active', b.dataset.mode === id));
  }

  const stageBtns = MODES.map(m => {
    const b = el('button', { type: 'button', 'data-mode': m.id, title: t('shapes.scene.' + m.id), 'aria-label': t('shapes.scene.' + m.id) });
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round">' + m.icon + '</svg>';
    b.addEventListener('click', () => setMode(m.id));
    return b;
  });
  // the frame can be saved as a PNG straight from the renderer
  const saveBtn = el('button', {
    type: 'button', title: t('shapes.save'), 'aria-label': t('shapes.save')
  });
  saveBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v10"/><path d="m8 11 4 4 4-4"/><path d="M5 19h14"/></svg>';
  saveBtn.addEventListener('click', () => {
    const url = stageObj.snapshot();
    if (!url) return;
    const a = el('a', { href: url, download: 'navier-stokes-b-' + sceneName + '.png' });
    document.body.append(a);
    a.click();
    a.remove();
  });

  const views = el('div', { class: 'lab3d__views' }, ...stageBtns, saveBtn);
  stage.append(views);
  stage.append(el('div', { class: 'lab3d__hint' }, t('shapes.hint')));

  /* --- readout --- */
  const readout = el('div', { class: 'shapes__readout' });
  const scenePanel = panel({
    title: t('shapes.panels.scene'),
    body: el('div', { class: 'row', style: { gap: '6px', flexWrap: 'wrap' } },
      ...MODES.map(m => el('button', {
        class: 'btn btn--sm btn--plain', type: 'button', 'data-mode-btn': m.id,
        onclick: () => setMode(m.id)
      }, t('shapes.scene.' + m.id)))
    )
  });

  const pitchSlider = slider({
    label: t('shapes.pitch'), min: 0, max: 1.4, step: 0.01, value: state.pitch,
    format: v => v.toFixed(2),
    onInput: v => { state.pitch = v; if (state.mode === 'screw') setMode('screw'); }
  });
  const cSlider = slider({
    label: t('shapes.solitonC'), min: 0.5, max: 8, step: 0.1, value: state.c,
    format: v => v.toFixed(1),
    onInput: v => { state.c = v; if (state.mode === 'soliton') setMode('soliton'); }
  });

  const paramPanel = panel({
    title: t('shapes.panels.params'),
    body: [pitchSlider, cSlider]
  });

  const viewPanel = panel({
    title: t('shapes.panels.view'),
    body: [
      switchRow({
        label: t('shapes.autoRotate'), checked: state.autoRotate,
        onChange: v => { state.autoRotate = v; stageObj.setAutoRotate(v); }
      }),
      switchRow({
        label: t('shapes.bloom'), checked: state.bloom,
        onChange: v => { state.bloom = v; stageObj.setBloom(v); }
      })
    ]
  });

  const measurePanel = panel({ title: t('shapes.panels.measure'), body: readout });

  side.append(scenePanel, paramPanel, viewPanel, measurePanel);
  layout.append(side);
  wrap.append(layout);

  /* --- live measurements --- */
  function updateReadout() {
    readout.innerHTML = '';
    const rows = [];
    if (sceneName === 'klein') {
      const g = psl2_7();
      rows.push(
        ['|SL(2,7)|', String(g.slCount)],
        ['|PSL(2,7)|', String(g.pslCount)],
        ['⟨r,s⟩', String(g.generated)],
        ['ord r / s / rs', g.orderR + ' / ' + g.orderS + ' / ' + g.orderRS],
        ['vertices of {3,7}', String(g.vertices)],
        ['genus (Hurwitz)', g.genus.toFixed(6)],
        ['dim ln168/ln7', g.dimension.toFixed(6)]
      );
    } else if (sceneName === 'screw') {
      const s = screwResiduals(1, 1.6, state.pitch, 0.37);
      rows.push(
        ['ω = 3g/(2πa²)', s.omega.toFixed(9)],
        ['radius a/√3', s.radius.toFixed(9)],
        ['|d² − a²|', sci(s.distErr)],
        ['|field − rigid rotation|', sci(s.fieldErr)]
      );
    } else if (sceneName === 'soliton') {
      const r = solitonResidual(state.c, 0.05);
      rows.push(
        ['c', state.c.toFixed(2)],
        ['|u_t + 6u·u_x + u_xxx|', sci(r.kdv)],
        ['mass drift', sci(r.massDrift)],
        ['energy drift', sci(r.energyDrift)],
        ['mass = 2√c', (2 * Math.sqrt(state.c)).toFixed(9)]
      );
    } else {
      const c = cycleResiduals(B, THETA_B, 2);
      rows.push(
        ['P = 4π + 2√3', CYCLE.P.toFixed(9)],
        ['capture share', B.toPrecision(12)],
        ['|share − b|', sci(c.revShare)],
        ['|sin θ_b − b|', sci(c.sinTheta)],
        ['γ_step = −log cos θ_b', CYCLE.gammaStep(THETA_B).toExponential(6)],
        ['topology (r,c)', '2πr + √3c → (2,2)']
      );
    }
    rows.forEach(([k, v]) => {
      readout.append(el('div', { class: 'shapes__row' },
        el('span', { class: 'shapes__k' }, k),
        el('span', { class: 'shapes__v mono' }, v)
      ));
    });
  }

  /* --- the proof-figure self test --- */
  const checks = proofFigureChecks(B, THETA_B);
  const checkPanel = panel({
    title: t('shapes.panels.checks'),
    body: el('div', { class: 'stack', style: { gap: '8px' } },
      ...['cycle', 'chain', 'braking', 'screw', 'monograph', 'group'].map(key => {
        const c = checks[key];
        const ok = c.worst < 1e-9;
        return el('div', { class: 'shapes__check' },
          badge(ok ? 'win' : 'loss', ok ? t('common.pass') : t('common.fail')),
          el('span', { class: 'shapes__ck' }, t('shapes.check.' + key)),
          el('span', { class: 'mono tiny dim' }, c.worst < 1e-12 ? '0' : sci(c.worst))
        );
      })
    )
  });
  side.append(checkPanel);

  setMode('klein');
  stageObj.onFrame((dt, time) => { if (scene) scene.update(dt, time); });

  const cleanup = () => {
    if (scene) scene.dispose();
    stageObj.dispose();
  };

  wrap.append(el('div', { class: 'stack', style: { gap: 'var(--sp-4)' } },
    el('div', { class: 'grid grid--4' },
      tile({ k: t('shapes.tile.b.title'), v: '168', sub: t('shapes.tile.b.sub') }),
      tile({ k: t('shapes.tile.g.title'), v: '3', sub: t('shapes.tile.g.sub') }),
      tile({ k: t('shapes.tile.s.title'), v: 'ω = 3g/2πa²', sub: t('shapes.tile.s.sub') }),
      tile({ k: t('shapes.tile.c.title'), v: 'b = 1/(4π+2√3)', sub: t('shapes.tile.c.sub') })
    )
  ));

  view.append(wrap);

  return cleanup;
}
