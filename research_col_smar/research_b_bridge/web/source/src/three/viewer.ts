/**
 * viewer.ts - the three-dimensional laboratory.
 *
 * Two scenes share one renderer:
 *
 *   1. the turbulence volume: the real DNS field of the master track is
 *      uploaded as a 3D texture and rendered by a ray-marching shader, so the
 *      vortex structures can be rotated and inspected from every side; on top
 *      of it, streaklines are advected through the *measured* velocity field
 *      on the CPU, and orthogonal slice planes cut through the box;
 *
 *   2. the b-bridge: the geometric constant and the chain
 *      b -> theta_b -> (C_K, C_s) as a rotatable diagram with the angle
 *      theta_b drawn as a wedge between two vectors.
 *
 * The renderer is deliberately plain three.js: no post-processing chain, so
 * the scene stays fast on integrated graphics; the glow comes from additive
 * blending and soft sprites.
 */

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

export interface VolumeData {
  size: number;
  /** RGBA bytes: R vorticity, G strain, B Q-criterion, A speed */
  rgba: Uint8Array;
}

export interface VelocityData {
  size: number;
  /** xyz interleaved */
  xyz: Float32Array;
}

export type ViewerMode = "volume" | "bridge";
export type FieldChannel = "vorticity" | "strain" | "q" | "speed";

const VERTEX = /* glsl */ `
varying vec3 vWorld;
varying vec3 vLocal;
void main() {
  vLocal = position;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

const VOLUME_FRAGMENT = /* glsl */ `
precision highp float;
precision highp sampler3D;

uniform sampler3D uField;
uniform float uSteps;
uniform float uThreshold;
uniform float uDensity;
uniform float uIso;
uniform float uIsoSharp;
uniform float uMode;
uniform float uChannel;
uniform float uShade;
uniform vec3 uC0;
uniform vec3 uC1;
uniform vec3 uC2;
uniform float uOpacity;

varying vec3 vWorld;

float channelOf(vec4 s) {
  if (uChannel < 0.5) return s.r;
  if (uChannel < 1.5) return s.g;
  if (uChannel < 2.5) return abs(s.b);
  return s.a;
}

vec3 ramp(float t) {
  t = clamp(t, 0.0, 1.0);
  if (t < 0.5) return mix(uC0, uC1, t * 2.0);
  return mix(uC1, uC2, (t - 0.5) * 2.0);
}

float sampleField(vec3 p) {
  vec3 uvw = clamp(p + 0.5, 0.0, 1.0);
  return channelOf(texture(uField, uvw));
}

void main() {
  vec3 ro = cameraPosition;
  vec3 rd = normalize(vWorld - cameraPosition);
  vec3 inv = 1.0 / rd;
  vec3 t0 = (-0.5 - ro) * inv;
  vec3 t1 = (0.5 - ro) * inv;
  vec3 tmin = min(t0, t1);
  vec3 tmax = max(t0, t1);
  float tNear = max(max(tmin.x, tmin.y), tmin.z);
  float tFar = min(min(tmax.x, tmax.y), tmax.z);
  if (tFar <= tNear) discard;
  tNear = max(tNear, 0.0);
  float dt = (tFar - tNear) / uSteps;
  vec3 p = ro + rd * (tNear + 0.5 * dt);

  vec4 acc = vec4(0.0);
  for (int i = 0; i < 160; i++) {
    if (float(i) >= uSteps) break;
    float val = sampleField(p);
    float alpha;
    vec3 col;
    // the optical depth per step is proportional to the step length, so the
    // density means the same thing whatever the number of ray-march steps
    float sigma = uDensity * dt * 12.0;
    if (uMode > 0.5) {
      float d = abs(val - uIso);
      alpha = exp(-d * uIsoSharp) * sigma;
      col = ramp(clamp((val - uIso) * 6.0 + 0.5, 0.0, 1.0));
    } else {
      float t = smoothstep(uThreshold, 1.0, val);
      alpha = t * sigma;
      col = ramp(t);
    }
    if (uShade > 0.5) {
      float e = 0.012;
      float gx = sampleField(p + vec3(e, 0.0, 0.0)) - sampleField(p - vec3(e, 0.0, 0.0));
      float gy = sampleField(p + vec3(0.0, e, 0.0)) - sampleField(p - vec3(0.0, e, 0.0));
      float gz = sampleField(p + vec3(0.0, 0.0, e)) - sampleField(p - vec3(0.0, 0.0, e));
      vec3 n = normalize(vec3(gx, gy, gz) + 1e-5);
      float lambert = 0.45 + 0.55 * max(dot(n, normalize(vec3(0.4, 0.8, 0.5))), 0.0);
      col *= lambert;
    }
    alpha *= uOpacity;
    acc.rgb += (1.0 - acc.a) * col * alpha;
    acc.a += (1.0 - acc.a) * alpha;
    p += rd * dt;
  }
  if (acc.a < 0.004) discard;
  gl_FragColor = vec4(acc.rgb, acc.a);
}
`;

const SLICE_FRAGMENT = /* glsl */ `
precision highp float;
precision highp sampler3D;
uniform sampler3D uField;
uniform float uChannel;
uniform float uThreshold;
uniform vec3 uC0;
uniform vec3 uC1;
uniform vec3 uC2;
uniform float uOpacity;
uniform float uSlice;
uniform float uAxis;
varying vec2 vUv;

float channelOf(vec4 s) {
  if (uChannel < 0.5) return s.r;
  if (uChannel < 1.5) return s.g;
  if (uChannel < 2.5) return abs(s.b);
  return s.a;
}
vec3 ramp(float t) {
  t = clamp(t, 0.0, 1.0);
  if (t < 0.5) return mix(uC0, uC1, t * 2.0);
  return mix(uC1, uC2, (t - 0.5) * 2.0);
}
void main() {
  vec3 uvw;
  if (uAxis < 0.5) uvw = vec3(vUv.x, vUv.y, uSlice);
  else if (uAxis < 1.5) uvw = vec3(vUv.x, uSlice, vUv.y);
  else uvw = vec3(uSlice, vUv.y, vUv.x);
  float val = channelOf(texture(uField, uvw));
  float t = smoothstep(uThreshold, 1.0, val);
  vec3 col = ramp(t);
  float a = (0.12 + 0.88 * t) * uOpacity;
  if (a < 0.01) discard;
  gl_FragColor = vec4(col, a);
}
`;

const SLICE_VERTEX = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

const PARTICLE_VERTEX = /* glsl */ `
attribute float aAge;
attribute float aSeed;
varying float vFade;
varying float vSeed;
uniform float uSize;
uniform float uPixelRatio;
void main() {
  vFade = aAge;
  vSeed = aSeed;
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_PointSize = clamp(uSize * uPixelRatio * (1.0 - 0.55 * aAge) / max(-mv.z, 0.001) * 6.0, 1.0, 18.0);
  gl_Position = projectionMatrix * mv;
}
`;

const PARTICLE_FRAGMENT = /* glsl */ `
varying float vFade;
varying float vSeed;
uniform vec3 uColor;
void main() {
  vec2 d = gl_PointCoord - 0.5;
  float r = length(d);
  if (r > 0.5) discard;
  float a = smoothstep(0.5, 0.0, r);
  a *= (1.0 - vFade);
  vec3 col = mix(uColor, vec3(1.0), 0.25 * vFade);
  gl_FragColor = vec4(col, a * 0.45);
}
`;

export interface ViewerOptions {
  channel?: FieldChannel;
  mode?: ViewerMode;
  threshold?: number;
  density?: number;
  opacity?: number;
  iso?: number;
  isoSharp?: number;
  steps?: number;
  shade?: boolean;
  particleCount?: number;
  trailLength?: number;
  advectionSpeed?: number;
  showSlices?: boolean;
  showBox?: boolean;
  slice?: number;
}

const CHANNEL_INDEX: Record<FieldChannel, number> = {
  vorticity: 0,
  strain: 1,
  q: 2,
  speed: 3,
};

export class LabViewer {
  readonly canvas: HTMLCanvasElement;
  private renderer: THREE.WebGLRenderer;
  private scene: THREE.Scene;
  private camera: THREE.PerspectiveCamera;
  private controls: OrbitControls;
  private raf = 0;
  private clock = new THREE.Clock();
  private disposed = false;
  private ro: ResizeObserver;

  private volumeMesh: THREE.Mesh;
  private volumeMat: THREE.ShaderMaterial;
  private texture: THREE.Data3DTexture | null = null;
  private slices: THREE.Mesh[] = [];
  private sliceMats: THREE.ShaderMaterial[] = [];
  private box: THREE.LineSegments;

  private streak: THREE.LineSegments;
  private streakGeom: THREE.BufferGeometry;
  private streakPos: Float32Array;
  private streakAge: Float32Array;
  private points: THREE.Points;
  private pointsGeom: THREE.BufferGeometry;
  private trail: number;
  private count: number;
  private velocity: Float32Array | null = null;
  private vSize = 1;

  private bridge: THREE.Group;
  private bridgeSpin = 0;

  private opts: Required<ViewerOptions>;
  onFrame?: (fps: number, particles: number) => void;

  constructor(container: HTMLElement, options: ViewerOptions = {}) {
    this.opts = {
      channel: options.channel ?? "vorticity",
      mode: options.mode ?? "volume",
      threshold: options.threshold ?? 0.32,
      density: options.density ?? 0.8,
      opacity: options.opacity ?? 1,
      iso: options.iso ?? 0.32,
      isoSharp: options.isoSharp ?? 26,
      steps: options.steps ?? 96,
      shade: options.shade ?? true,
      particleCount: options.particleCount ?? 2200,
      trailLength: options.trailLength ?? 6,
      advectionSpeed: options.advectionSpeed ?? 1,
      showSlices: options.showSlices ?? true,
      showBox: options.showBox ?? true,
      slice: options.slice ?? 0.5,
    };

    this.canvas = document.createElement("canvas");
    this.canvas.style.width = "100%";
    this.canvas.style.height = "100%";
    container.appendChild(this.canvas);

    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      antialias: true,
      alpha: false,
      powerPreference: "high-performance",
    });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setClearColor(0x05080e, 1);

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(42, 1, 0.01, 40);
    this.camera.position.set(1.35, 0.95, 1.75);

    this.controls = new OrbitControls(this.camera, this.canvas);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.07;
    this.controls.minDistance = 0.7;
    this.controls.maxDistance = 6;
    this.controls.target.set(0, 0, 0);

    this.volumeMat = new THREE.ShaderMaterial({
      vertexShader: VERTEX,
      fragmentShader: VOLUME_FRAGMENT,
      uniforms: {
        uField: { value: null },
        uSteps: { value: this.opts.steps },
        uThreshold: { value: this.opts.threshold },
        uDensity: { value: this.opts.density },
        uIso: { value: this.opts.iso },
        uIsoSharp: { value: this.opts.isoSharp },
        uMode: { value: 0 },
        uChannel: { value: 0 },
        uShade: { value: 1 },
        uOpacity: { value: 1 },
        uC0: { value: new THREE.Color(0x0d2b45) },
        uC1: { value: new THREE.Color(0x4fc3f7) },
        uC2: { value: new THREE.Color(0xffc94d) },
      },
      transparent: true,
      depthWrite: false,
      side: THREE.BackSide,
    });
    this.volumeMesh = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), this.volumeMat);
    this.volumeMesh.renderOrder = 1;
    this.scene.add(this.volumeMesh);

    const sliceGeom = new THREE.PlaneGeometry(1, 1);
    for (let i = 0; i < 3; i++) {
      const mat = new THREE.ShaderMaterial({
        vertexShader: SLICE_VERTEX,
        fragmentShader: SLICE_FRAGMENT,
        uniforms: {
          uField: { value: null },
          uChannel: { value: 0 },
          uThreshold: { value: this.opts.threshold },
          uOpacity: { value: 0.5 },
          uSlice: { value: 0.5 },
          uAxis: { value: i },
          uC0: { value: new THREE.Color(0x08182b) },
          uC1: { value: new THREE.Color(0x4fc3f7) },
          uC2: { value: new THREE.Color(0xffc94d) },
        },
        transparent: true,
        side: THREE.DoubleSide,
        depthWrite: false,
      });
      const mesh = new THREE.Mesh(sliceGeom, mat);
      // three orthogonal cuts through the middle of the domain
      if (i === 1) mesh.rotation.x = Math.PI / 2;
      if (i === 2) mesh.rotation.y = -Math.PI / 2;
      mesh.renderOrder = 2;
      this.slices.push(mesh);
      this.sliceMats.push(mat);
      this.scene.add(mesh);
    }

    this.box = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(1.002, 1.002, 1.002)),
      new THREE.LineBasicMaterial({ color: 0x2f4356, transparent: true, opacity: 0.85 }),
    );
    this.scene.add(this.box);

    this.count = this.opts.particleCount;
    this.trail = this.opts.trailLength;
    this.streakPos = new Float32Array(this.count * this.trail * 3);
    this.streakAge = new Float32Array(this.count * this.trail);
    this.streakGeom = new THREE.BufferGeometry();
    this.streakGeom.setAttribute("position", new THREE.BufferAttribute(this.streakPos, 3));
    this.streakGeom.setAttribute("aAge", new THREE.BufferAttribute(this.streakAge, 1));
    this.streak = new THREE.LineSegments(
      this.streakGeom,
      new THREE.LineBasicMaterial({
        color: 0x6fe3ff,
        transparent: true,
        opacity: 0.22,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      }),
    );
    this.streak.renderOrder = 3;
    this.scene.add(this.streak);

    this.pointsGeom = new THREE.BufferGeometry();
    const ppos = new Float32Array(this.count * 3);
    const page = new Float32Array(this.count);
    const pseed = new Float32Array(this.count);
    this.pointsGeom.setAttribute("position", new THREE.BufferAttribute(ppos, 3));
    this.pointsGeom.setAttribute("aAge", new THREE.BufferAttribute(page, 1));
    this.pointsGeom.setAttribute("aSeed", new THREE.BufferAttribute(pseed, 1));
    this.points = new THREE.Points(
      this.pointsGeom,
      new THREE.ShaderMaterial({
        vertexShader: PARTICLE_VERTEX,
        fragmentShader: PARTICLE_FRAGMENT,
        uniforms: {
          uSize: { value: 1.7 },
          uPixelRatio: { value: this.renderer.getPixelRatio() },
          uColor: { value: new THREE.Color(0x9ef0ff) },
        },
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
      }),
    );
    this.points.renderOrder = 4;
    this.scene.add(this.points);

    this.bridge = this.buildBridge();
    this.scene.add(this.bridge);

    this.applyOptions();
    this.resize(container);
    this.ro = new ResizeObserver(() => this.resize(container));
    this.ro.observe(container);
    this.loop();
  }

  private buildBridge(): THREE.Group {
    const group = new THREE.Group();
    const nodeGeo = new THREE.SphereGeometry(0.075, 28, 20);
    const nodes: { p: THREE.Vector3; color: number; label: string; sub: string }[] = [
      { p: new THREE.Vector3(-1.15, 0, 0), color: 0xf2b544, label: "b", sub: "1/(4pi+2sqrt3)" },
      { p: new THREE.Vector3(-0.38, 0.42, 0), color: 0x45c8f5, label: "theta_b", sub: "0.06242 rad" },
      { p: new THREE.Vector3(0.38, -0.42, 0), color: 0xa78bfa, label: "C_K", sub: "Kolmogorov" },
      { p: new THREE.Vector3(1.15, 0, 0), color: 0x4ade80, label: "C_s", sub: "Smagorinsky" },
    ];
    for (const n of nodes) {
      const mesh = new THREE.Mesh(
        nodeGeo,
        new THREE.MeshStandardMaterial({
          color: n.color,
          emissive: n.color,
          emissiveIntensity: 0.45,
          roughness: 0.35,
          metalness: 0.1,
        }),
      );
      mesh.position.copy(n.p);
      group.add(mesh);
      const sprite = makeLabel(n.label, n.sub, "#eef2f8");
      sprite.position.copy(n.p).add(new THREE.Vector3(0, 0.19, 0));
      sprite.scale.set(0.52, 0.26, 1);
      group.add(sprite);
    }
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-1.15, 0, 0),
      new THREE.Vector3(-0.38, 0.42, 0),
      new THREE.Vector3(0.38, -0.42, 0),
      new THREE.Vector3(1.15, 0, 0),
    ]);
    const tube = new THREE.Mesh(
      new THREE.TubeGeometry(curve, 90, 0.014, 10, false),
      new THREE.MeshBasicMaterial({ color: 0x2f6f8c, transparent: true, opacity: 0.7 }),
    );
    group.add(tube);
    const wedge = new THREE.Mesh(
      new THREE.RingGeometry(0.2, 0.208, 64, 1, 0, 0.0624),
      new THREE.MeshBasicMaterial({ color: 0xf2b544, side: THREE.DoubleSide }),
    );
    wedge.position.copy(nodes[0].p);
    group.add(wedge);
    const arrow = new THREE.ArrowHelper(
      new THREE.Vector3(1, 0.06, 0).normalize(),
      new THREE.Vector3(-1.15, 0, 0),
      0.5,
      0xf2b544,
      0.06,
      0.03,
    );
    group.add(arrow);
    group.add(new THREE.AmbientLight(0xffffff, 1.1));
    const point = new THREE.PointLight(0x88ccff, 1.4, 12);
    point.position.set(2, 3, 3);
    group.add(point);
    group.visible = false;
    return group;
  }

  setVolume(volume: VolumeData): void {
    if (this.texture) this.texture.dispose();
    const tex = new THREE.Data3DTexture(
      new Uint8Array(volume.rgba),
      volume.size,
      volume.size,
      volume.size,
    );
    tex.format = THREE.RGBAFormat;
    tex.type = THREE.UnsignedByteType;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.wrapS = THREE.ClampToEdgeWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.wrapR = THREE.ClampToEdgeWrapping;
    tex.unpackAlignment = 1;
    tex.needsUpdate = true;
    this.texture = tex;
    this.volumeMat.uniforms.uField.value = tex;
    for (const m of this.sliceMats) m.uniforms.uField.value = tex;
  }

  setVelocity(velocity: VelocityData): void {
    this.velocity = velocity.xyz;
    this.vSize = velocity.size;
  }

  resetParticles(): void {
    const pos = this.pointsGeom.getAttribute("position") as THREE.BufferAttribute;
    const arr = pos.array as Float32Array;
    for (let i = 0; i < this.count; i++) {
      const x = Math.random() - 0.5;
      const y = Math.random() - 0.5;
      const z = Math.random() - 0.5;
      arr[i * 3] = x;
      arr[i * 3 + 1] = y;
      arr[i * 3 + 2] = z;
      for (let t = 0; t < this.trail; t++) {
        const b = (i * this.trail + t) * 3;
        this.streakPos[b] = x;
        this.streakPos[b + 1] = y;
        this.streakPos[b + 2] = z;
        this.streakAge[i * this.trail + t] = t / this.trail;
      }
    }
    pos.needsUpdate = true;
    this.streakGeom.getAttribute("position").needsUpdate = true;
    this.streakGeom.getAttribute("aAge").needsUpdate = true;
  }

  setOption<K extends keyof ViewerOptions>(key: K, value: ViewerOptions[K]): void {
    (this.opts as Record<string, unknown>)[key as string] = value;
    this.applyOptions();
  }

  getOption<K extends keyof ViewerOptions>(key: K): ViewerOptions[K] {
    return this.opts[key];
  }

  private applyOptions(): void {
    const u = this.volumeMat.uniforms;
    u.uSteps.value = this.opts.steps;
    u.uThreshold.value = this.opts.threshold;
    u.uDensity.value = this.opts.density;
    u.uIso.value = this.opts.iso;
    u.uIsoSharp.value = this.opts.isoSharp;
    u.uChannel.value = CHANNEL_INDEX[this.opts.channel];
    u.uOpacity.value = this.opts.opacity;
    u.uShade.value = this.opts.shade ? 1 : 0;
    for (const m of this.sliceMats) {
      m.uniforms.uChannel.value = CHANNEL_INDEX[this.opts.channel];
      m.uniforms.uThreshold.value = this.opts.threshold;
      m.uniforms.uSlice.value = this.opts.slice;
    }
    for (const s of this.slices) s.visible = this.opts.showSlices;
    this.box.visible = this.opts.showBox;
    const volume = this.opts.mode === "volume";
    this.streak.visible = volume;
    this.points.visible = volume;
    this.volumeMesh.visible = volume;
    this.bridge.visible = !volume;
  }

  setMode(mode: ViewerMode): void {
    this.opts.mode = mode;
    this.applyOptions();
  }

  private resize(container: HTMLElement): void {
    const w = container.clientWidth || 640;
    const h = container.clientHeight || 420;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  private sampleVelocity(x: number, y: number, z: number, out: [number, number, number]): void {
    if (!this.velocity) {
      out[0] = 0;
      out[1] = 0;
      out[2] = 0;
      return;
    }
    const n = this.vSize;
    const fx = (x + 0.5) * n - 0.5;
    const fy = (y + 0.5) * n - 0.5;
    const fz = (z + 0.5) * n - 0.5;
    const x0 = Math.floor(fx);
    const y0 = Math.floor(fy);
    const z0 = Math.floor(fz);
    const tx = fx - x0;
    const ty = fy - y0;
    const tz = fz - z0;
    const cx0 = ((x0 % n) + n) % n;
    const cy0 = ((y0 % n) + n) % n;
    const cz0 = ((z0 % n) + n) % n;
    const cx1 = (cx0 + 1) % n;
    const cy1 = (cy0 + 1) % n;
    const cz1 = (cz0 + 1) % n;
    const v = this.velocity;
    const idx = (i: number, j: number, k: number) => ((i * n + j) * n + k) * 3;
    for (let c = 0; c < 3; c++) {
      const c000 = v[idx(cx0, cy0, cz0) + c];
      const c100 = v[idx(cx1, cy0, cz0) + c];
      const c010 = v[idx(cx0, cy1, cz0) + c];
      const c110 = v[idx(cx1, cy1, cz0) + c];
      const c001 = v[idx(cx0, cy0, cz1) + c];
      const c101 = v[idx(cx1, cy0, cz1) + c];
      const c011 = v[idx(cx0, cy1, cz1) + c];
      const c111 = v[idx(cx1, cy1, cz1) + c];
      const c00 = c000 + (c100 - c000) * tx;
      const c10 = c010 + (c110 - c010) * tx;
      const c01 = c001 + (c101 - c001) * tx;
      const c11 = c011 + (c111 - c011) * tx;
      const c0 = c00 + (c10 - c00) * ty;
      const c1 = c01 + (c11 - c01) * ty;
      out[c] = c0 + (c1 - c0) * tz;
    }
  }

  private advect(dt: number): void {
    if (!this.velocity) return;
    const pos = this.pointsGeom.getAttribute("position") as THREE.BufferAttribute;
    const arr = pos.array as Float32Array;
    const vel: [number, number, number] = [0, 0, 0];
    const step = dt * this.opts.advectionSpeed * 0.22;
    for (let i = 0; i < this.count; i++) {
      const i3 = i * 3;
      let x = arr[i3];
      let y = arr[i3 + 1];
      let z = arr[i3 + 2];
      this.sampleVelocity(x, y, z, vel);
      x += vel[0] * step;
      y += vel[1] * step;
      z += vel[2] * step;
      x -= Math.floor(x + 0.5);
      y -= Math.floor(y + 0.5);
      z -= Math.floor(z + 0.5);
      arr[i3] = x;
      arr[i3 + 1] = y;
      arr[i3 + 2] = z;
      const base = i * this.trail;
      for (let t = this.trail - 1; t > 0; t--) {
        const a = (base + t) * 3;
        const b = (base + t - 1) * 3;
        this.streakPos[a] = this.streakPos[b];
        this.streakPos[a + 1] = this.streakPos[b + 1];
        this.streakPos[a + 2] = this.streakPos[b + 2];
        this.streakAge[base + t] = t / this.trail;
      }
      this.streakPos[base * 3] = x;
      this.streakPos[base * 3 + 1] = y;
      this.streakPos[base * 3 + 2] = z;
      this.streakAge[base] = 0;
    }
    pos.needsUpdate = true;
    this.streakGeom.getAttribute("position").needsUpdate = true;
    this.streakGeom.getAttribute("aAge").needsUpdate = true;
  }

  private loop = (): void => {
    if (this.disposed) return;
    this.raf = requestAnimationFrame(this.loop);
    const dt = Math.min(this.clock.getDelta(), 0.05);
    if (this.opts.mode === "volume") {
      this.advect(dt);
    } else {
      this.bridgeSpin += dt * 0.18;
      this.bridge.rotation.y = this.bridgeSpin;
      this.bridge.rotation.x = Math.sin(this.bridgeSpin * 0.6) * 0.22;
    }
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
    if (this.onFrame) this.onFrame(this.renderer.info.render.frame, this.count);
  };

  resetCamera(): void {
    this.camera.position.set(1.35, 0.95, 1.75);
    this.controls.target.set(0, 0, 0);
    this.controls.update();
  }

  dispose(): void {
    this.disposed = true;
    cancelAnimationFrame(this.raf);
    this.ro.disconnect();
    this.controls.dispose();
    this.texture?.dispose();
    this.volumeMat.dispose();
    this.streakGeom.dispose();
    this.pointsGeom.dispose();
    this.renderer.dispose();
  }
}

function makeLabel(text: string, sub: string, color: string): THREE.Sprite {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 128;
  const ctx = canvas.getContext("2d")!;
  ctx.clearRect(0, 0, 256, 128);
  ctx.fillStyle = color;
  ctx.textAlign = "center";
  ctx.font = "600 44px Inter, system-ui, sans-serif";
  ctx.fillText(text, 128, 54);
  ctx.fillStyle = "rgba(238,242,248,0.55)";
  ctx.font = "400 22px JetBrains Mono, monospace";
  ctx.fillText(sub, 128, 92);
  const tex = new THREE.CanvasTexture(canvas);
  tex.needsUpdate = true;
  return new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true }));
}
