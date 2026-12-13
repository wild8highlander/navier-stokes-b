/* ============================================================
   threefx/stage — a reusable Three.js stage
   ------------------------------------------------------------
   Renderer, camera, orbit controls, a three-point studio light
   rig, a procedurally generated environment map for the physical
   materials, shadows, and the post-processing chain.  Sections
   use it so that every 3D scene on the site behaves identically.
   ============================================================ */

import * as THREE from 'three';
import { OrbitControls } from '../../vendor/OrbitControls.js';
import { PostFX } from './postfx.js';

/**
 * A small equirectangular gradient environment: cold zenith, warm
 * horizon, a bright key spot and a dim floor.  Rendered through the
 * PMREM generator it gives the glass and metal materials something
 * real to reflect.
 */
function gradientEnvironment(renderer) {
  const W = 128, H = 64;
  const data = new Float32Array(W * H * 4);
  for (let y = 0; y < H; y++) {
    const v = y / (H - 1);
    const theta = v * Math.PI;
    for (let x = 0; x < W; x++) {
      const u = x / (W - 1);
      const phi = u * Math.PI * 2;
      // vertical gradient
      const up = Math.cos(theta);
      let r = 0.05 + 0.10 * Math.max(up, 0);
      let g = 0.08 + 0.16 * Math.max(up, 0);
      let b = 0.14 + 0.30 * Math.max(up, 0);
      // horizon warmth
      const horizon = Math.exp(-Math.pow((up - 0.02) * 5.5, 2));
      r += 0.20 * horizon; g += 0.12 * horizon; b += 0.05 * horizon;
      // floor
      if (up < 0) { const f = -up; r += 0.03 * f; g += 0.02 * f; b += 0.01 * f; }
      // the key light spot
      const key = Math.exp(-Math.pow((phi - 1.1) * 1.1, 2) - Math.pow((up - 0.55) * 3.0, 2));
      r += 3.4 * key; g += 3.0 * key; b += 2.6 * key;
      // a cool rim spot behind
      const rim = Math.exp(-Math.pow((phi - 4.3) * 1.4, 2) - Math.pow((up - 0.35) * 3.4, 2));
      r += 0.35 * rim; g += 0.75 * rim; b += 1.25 * rim;
      const i = (y * W + x) * 4;
      data[i] = r; data[i + 1] = g; data[i + 2] = b; data[i + 3] = 1;
    }
  }
  const tex = new THREE.DataTexture(data, W, H, THREE.RGBAFormat, THREE.FloatType);
  tex.mapping = THREE.EquirectangularReflectionMapping;
  tex.colorSpace = THREE.LinearSRGBColorSpace;
  tex.needsUpdate = true;
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const env = pmrem.fromEquirectangular(tex).texture;
  pmrem.dispose();
  tex.dispose();
  return env;
}

/**
 * Create a stage inside a container element.
 * @returns {object} the stage handle
 */
export function createStage(container, opts = {}) {
  const {
    fov = 42,
    near = 0.05,
    far = 800,
    position = [4.2, 2.6, 5.4],
    target = [0, 0, 0],
    bloom = true,
    bloomStrength = 0.85,
    shadows = true,
    autoRotate = false,
    dpr = 2
  } = opts;

  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: true,
    powerPreference: 'high-performance'
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, dpr));
  renderer.setClearColor(0x000000, 0);
  renderer.shadowMap.enabled = shadows;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NoToneMapping;
  container.append(renderer.domElement);
  renderer.domElement.classList.add('stage__canvas');

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x070c18, 0.012);

  const camera = new THREE.PerspectiveCamera(fov, 1, near, far);
  camera.position.set(position[0], position[1], position[2]);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.target.set(target[0], target[1], target[2]);
  controls.autoRotate = autoRotate;
  controls.autoRotateSpeed = 0.7;
  controls.minDistance = 0.6;
  controls.maxDistance = 120;

  // --- studio light rig -------------------------------------------------
  const hemi = new THREE.HemisphereLight(0x8fb6ff, 0x101a2c, 0.55);
  scene.add(hemi);

  const key = new THREE.DirectionalLight(0xffffff, 2.1);
  key.position.set(6, 9, 4);
  if (shadows) {
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.camera.near = 0.5;
    key.shadow.camera.far = 60;
    key.shadow.camera.left = -14;
    key.shadow.camera.right = 14;
    key.shadow.camera.top = 14;
    key.shadow.camera.bottom = -14;
    key.shadow.bias = -0.0012;
    key.shadow.normalBias = 0.02;
  }
  scene.add(key);

  const rim = new THREE.DirectionalLight(0x56ccf2, 1.15);
  rim.position.set(-7, 2.5, -6);
  scene.add(rim);

  const fill = new THREE.PointLight(0xfbbf4c, 22, 26, 2);
  fill.position.set(-3.5, -2.4, 4.2);
  scene.add(fill);

  // --- environment ------------------------------------------------------
  let env = null;
  try { env = gradientEnvironment(renderer); scene.environment = env; } catch { /* noop */ }

  // --- ground shadow catcher -------------------------------------------
  let ground = null;
  if (opts.ground !== false) {
    ground = new THREE.Mesh(
      new THREE.CircleGeometry(opts.groundRadius ?? 16, 96),
      new THREE.ShadowMaterial({ opacity: 0.32 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = opts.groundY ?? -2.6;
    ground.receiveShadow = true;
    scene.add(ground);
  }

  const fx = new PostFX(renderer, {
    enabled: bloom,
    strength: bloomStrength,
    threshold: 0.7,
    knee: 0.4,
    vignette: 0.5,
    grain: 0.016
  });

  // --- sizing -----------------------------------------------------------
  let width = 1, height = 1;
  function resize() {
    const rect = container.getBoundingClientRect();
    width = Math.max(1, rect.width);
    height = Math.max(1, rect.height);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    fx.setSize(width, height, renderer.getPixelRatio());
  }
  resize();

  const ro = new ResizeObserver(() => resize());
  ro.observe(container);
  window.addEventListener('resize', resize);

  // --- loop -------------------------------------------------------------
  const clock = new THREE.Clock();
  const updaters = new Set();
  let running = true;
  let visible = true;
  let frame = 0;

  function onVisible(entries) {
    visible = entries.some(e => e.isIntersecting);
  }
  const io = new IntersectionObserver(onVisible, { threshold: 0.01 });
  io.observe(container);

  const onVisibility = () => { visible = !document.hidden; };
  document.addEventListener('visibilitychange', onVisibility);

  function tick() {
    if (!running) return;
    requestAnimationFrame(tick);
    if (!visible) return;
    frame++;
    const dt = Math.min(clock.getDelta(), 0.05);
    const t = clock.elapsedTime;
    controls.update();
    updaters.forEach(fn => {
      try { fn(dt, t, frame); } catch (e) { console.error('[stage]', e); }
    });
    fx.render(scene, camera, t);
  }
  requestAnimationFrame(tick);

  /**
   * Frame an object: the camera is placed so that the bounding box of
   * the object fills the frame with the given padding.
   */
  function frameObject(object, { padding = 1.45, keepAngle = true } = {}) {
    if (!object) return;
    const box = new THREE.Box3().setFromObject(object);
    if (box.isEmpty()) return;
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const maxDim = Math.max(size.x, size.y, size.z) || 1;
    const vFov = camera.fov * Math.PI / 180;
    const hFov = 2 * Math.atan(Math.tan(vFov / 2) * camera.aspect);
    const dist = Math.max(maxDim / (2 * Math.tan(vFov / 2)), maxDim / (2 * Math.tan(hFov / 2))) * padding;
    const dir = keepAngle
      ? camera.position.clone().sub(controls.target).normalize()
      : new THREE.Vector3(0.6, 0.42, 0.68).normalize();
    controls.target.copy(center);
    camera.position.copy(center).addScaledVector(dir, dist);
    camera.near = Math.max(0.02, dist / 400);
    camera.far = Math.max(200, dist * 60);
    camera.updateProjectionMatrix();
    controls.update();
  }

  /**
   * Render one frame and return it as a PNG data URL.  The buffer is
   * read in the same task as the draw call, so the image is complete.
   */
  function snapshot() {
    fx.render(scene, camera, clock.elapsedTime);
    try { return renderer.domElement.toDataURL('image/png'); } catch { return null; }
  }

  const handle = {
    renderer, scene, camera, controls, fx, key, rim, fill, hemi, env, ground,
    frameObject, snapshot,
    get size() { return { width, height }; },
    onFrame(fn) { updaters.add(fn); return () => updaters.delete(fn); },
    setBloom(v) { fx.enabled = v; },
    setBloomStrength(v) { fx.strength = v; },
    setAutoRotate(v) { controls.autoRotate = v; },
    resize,
    dispose() {
      running = false;
      updaters.clear();
      io.disconnect();
      ro.disconnect();
      window.removeEventListener('resize', resize);
      document.removeEventListener('visibilitychange', onVisibility);
      controls.dispose();
      fx.dispose();
      scene.traverse(obj => {
        if (obj.geometry) obj.geometry.dispose();
        if (obj.material) {
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          mats.forEach(m => {
            Object.keys(m).forEach(k => {
              const v = m[k];
              if (v && v.isTexture) v.dispose();
            });
            m.dispose();
          });
        }
      });
      if (env) env.dispose();
      renderer.dispose();
      if (renderer.domElement.parentNode) renderer.domElement.parentNode.removeChild(renderer.domElement);
    }
  };
  renderer.domElement.__stage = handle;
  return handle;
}

/**
 * A soft circular sprite used for particles and points.
 */
export function particleTexture(size = 64) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.45, 'rgba(255,255,255,0.55)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/** The scientific palettes shared with the canvas charts. */
export const PALETTES = {
  viridis: [[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]],
  magma: [[0, 0, 4], [81, 18, 124], [183, 55, 121], [252, 137, 97], [252, 253, 191]],
  inferno: [[0, 0, 4], [87, 16, 110], [188, 55, 84], [249, 142, 9], [252, 255, 164]],
  ice: [[8, 20, 48], [26, 90, 170], [64, 166, 220], [150, 224, 240], [235, 250, 255]],
  turbo: [[48, 18, 59], [70, 134, 251], [27, 229, 181], [164, 252, 60], [249, 170, 39], [216, 55, 6]]
};

/** Sample a palette at t ∈ [0,1]; returns [r,g,b] in 0..1. */
export function ramp(stops, t) {
  const x = Math.max(0, Math.min(1, t)) * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(x));
  const f = x - i;
  const a = stops[i], b = stops[i + 1];
  return [
    (a[0] + (b[0] - a[0]) * f) / 255,
    (a[1] + (b[1] - a[1]) * f) / 255,
    (a[2] + (b[2] - a[2]) * f) / 255
  ];
}

/** A THREE.Color from a palette sample. */
export function rampColor(stops, t) {
  const [r, g, b] = ramp(stops, t);
  return new THREE.Color(r, g, b);
}
