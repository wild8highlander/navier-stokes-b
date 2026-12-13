/* ============================================================
   threefx/postfx — a small post-processing chain for Three.js
   ------------------------------------------------------------
   The repository ships no addons beyond OrbitControls, so the
   composer is written here from scratch:

     scene ──▶ HDR target (MSAA)
                │
                ├─▶ bright pass (threshold + soft knee)
                │      └─▶ separable Gaussian blur (two mip levels)
                │
                └─▶ composite: base + bloom·strength, ACES tone map,
                   vignette, film grain, linear → sRGB

   Everything is rendered in linear space; the conversion to sRGB
   happens once, in the composite shader.
   ============================================================ */

import * as THREE from 'three';

const FS_VERT = /* glsl */`
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position.xy, 0.0, 1.0);
}`;

const BRIGHT_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tDiffuse;
uniform float threshold;
uniform float knee;
void main() {
  vec3 c = texture2D(tDiffuse, vUv).rgb;
  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
  float soft = clamp(l - threshold + knee, 0.0, 2.0 * knee);
  soft = soft * soft / (4.0 * knee + 1e-5);
  float contrib = max(soft, l - threshold) / max(l, 1e-5);
  gl_FragColor = vec4(c * contrib, 1.0);
}`;

const BLUR_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tDiffuse;
uniform vec2 direction;
void main() {
  vec3 sum = texture2D(tDiffuse, vUv).rgb * 0.2270270270;
  vec2 o1 = direction * 1.3846153846;
  vec2 o2 = direction * 3.2307692308;
  sum += (texture2D(tDiffuse, vUv + o1).rgb + texture2D(tDiffuse, vUv - o1).rgb) * 0.3162162162;
  sum += (texture2D(tDiffuse, vUv + o2).rgb + texture2D(tDiffuse, vUv - o2).rgb) * 0.0702702703;
  gl_FragColor = vec4(sum, 1.0);
}`;

const COMPOSITE_FRAG = /* glsl */`
precision highp float;
varying vec2 vUv;
uniform sampler2D tDiffuse;
uniform sampler2D tBloomA;
uniform sampler2D tBloomB;
uniform float strength;
uniform float vignette;
uniform float grain;
uniform float exposure;
uniform float time;

vec3 aces(vec3 x) {
  const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
  return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

vec3 toSRGB(vec3 c) {
  return mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055,
             step(vec3(0.0031308), c));
}

float hash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

void main() {
  vec3 base = texture2D(tDiffuse, vUv).rgb;
  vec3 bloom = texture2D(tBloomA, vUv).rgb * 0.65 + texture2D(tBloomB, vUv).rgb * 0.35;
  vec3 col = base + bloom * strength;
  col *= exposure;
  col = aces(col);

  vec2 d = vUv - 0.5;
  float vig = 1.0 - vignette * dot(d, d) * 2.4;
  col *= clamp(vig, 0.0, 1.0);

  col = toSRGB(col);
  col += (hash(vUv * 1024.0 + time) - 0.5) * grain;
  gl_FragColor = vec4(col, 1.0);
}`;

function fullscreenMesh(material) {
  const geo = new THREE.PlaneGeometry(2, 2);
  const mesh = new THREE.Mesh(geo, material);
  mesh.frustumCulled = false;
  return mesh;
}

export class PostFX {
  constructor(renderer, opts = {}) {
    this.renderer = renderer;
    this.enabled = opts.enabled !== false;
    this.strength = opts.strength ?? 0.85;
    this.threshold = opts.threshold ?? 0.72;
    this.knee = opts.knee ?? 0.35;
    this.vignette = opts.vignette ?? 0.55;
    this.grain = opts.grain ?? 0.018;
    this.exposure = opts.exposure ?? 1.0;

    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.scene = new THREE.Scene();

    const rtOpts = {
      type: THREE.HalfFloatType,
      minFilter: THREE.LinearFilter,
      magFilter: THREE.LinearFilter,
      depthBuffer: true,
      stencilBuffer: false
    };
    this.sceneRT = new THREE.WebGLRenderTarget(2, 2, rtOpts);
    this.sceneRT.samples = 4;
    this.brightRT = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, depthBuffer: false });
    this.blurA = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, depthBuffer: false });
    this.blurB = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, depthBuffer: false });
    this.blurC = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, depthBuffer: false });
    this.blurD = new THREE.WebGLRenderTarget(2, 2, { type: THREE.HalfFloatType, depthBuffer: false });

    this.brightMat = new THREE.ShaderMaterial({
      uniforms: {
        tDiffuse: { value: null },
        threshold: { value: this.threshold },
        knee: { value: this.knee }
      },
      vertexShader: FS_VERT, fragmentShader: BRIGHT_FRAG, depthTest: false, depthWrite: false
    });
    this.blurMat = new THREE.ShaderMaterial({
      uniforms: { tDiffuse: { value: null }, direction: { value: new THREE.Vector2() } },
      vertexShader: FS_VERT, fragmentShader: BLUR_FRAG, depthTest: false, depthWrite: false
    });
    this.compositeMat = new THREE.ShaderMaterial({
      uniforms: {
        tDiffuse: { value: null },
        tBloomA: { value: null },
        tBloomB: { value: null },
        strength: { value: this.strength },
        vignette: { value: this.vignette },
        grain: { value: this.grain },
        exposure: { value: this.exposure },
        time: { value: 0 }
      },
      vertexShader: FS_VERT, fragmentShader: COMPOSITE_FRAG, depthTest: false, depthWrite: false
    });

    this.quad = fullscreenMesh(this.brightMat);
    this.scene.add(this.quad);
    this.size = new THREE.Vector2(2, 2);
  }

  setSize(width, height, pixelRatio = 1) {
    const w = Math.max(2, Math.floor(width * pixelRatio));
    const h = Math.max(2, Math.floor(height * pixelRatio));
    this.size.set(w, h);
    this.sceneRT.setSize(w, h);
    const hw = Math.max(2, Math.floor(w / 2));
    const hh = Math.max(2, Math.floor(h / 2));
    this.brightRT.setSize(hw, hh);
    this.blurA.setSize(hw, hh);
    this.blurB.setSize(hw, hh);
    const qw = Math.max(2, Math.floor(w / 4));
    const qh = Math.max(2, Math.floor(h / 4));
    this.blurC.setSize(qw, qh);
    this.blurD.setSize(qw, qh);
  }

  _pass(material, target) {
    this.quad.material = material;
    this.renderer.setRenderTarget(target);
    this.renderer.clear();
    this.renderer.render(this.scene, this.camera);
  }

  _blur(source, tmpA, tmpB, radius) {
    const w = tmpA.width, h = tmpA.height;
    this.blurMat.uniforms.tDiffuse.value = source.texture;
    this.blurMat.uniforms.direction.value.set(radius / w, 0);
    this._pass(this.blurMat, tmpA);
    this.blurMat.uniforms.tDiffuse.value = tmpA.texture;
    this.blurMat.uniforms.direction.value.set(0, radius / h);
    this._pass(this.blurMat, tmpB);
    return tmpB.texture;
  }

  render(scene, camera, elapsed = 0) {
    const r = this.renderer;
    if (!this.enabled) {
      r.setRenderTarget(null);
      r.render(scene, camera);
      return;
    }
    r.setRenderTarget(this.sceneRT);
    r.clear();
    r.render(scene, camera);

    // bright pass → half resolution
    this.brightMat.uniforms.tDiffuse.value = this.sceneRT.texture;
    this.brightMat.uniforms.threshold.value = this.threshold;
    this.brightMat.uniforms.knee.value = this.knee;
    this._pass(this.brightMat, this.brightRT);

    // two blur levels
    const a = this._blur(this.brightRT, this.blurA, this.blurB, 1.0);
    this.blurMat.uniforms.tDiffuse.value = a;
    this.blurMat.uniforms.direction.value.set(1.0 / this.blurC.width, 0);
    this._pass(this.blurMat, this.blurC);
    this.blurMat.uniforms.tDiffuse.value = this.blurC.texture;
    this.blurMat.uniforms.direction.value.set(0, 1.0 / this.blurC.height);
    this._pass(this.blurMat, this.blurD);

    this.compositeMat.uniforms.tDiffuse.value = this.sceneRT.texture;
    this.compositeMat.uniforms.tBloomA.value = this.blurB.texture;
    this.compositeMat.uniforms.tBloomB.value = this.blurD.texture;
    this.compositeMat.uniforms.strength.value = this.strength;
    this.compositeMat.uniforms.vignette.value = this.vignette;
    this.compositeMat.uniforms.grain.value = this.grain;
    this.compositeMat.uniforms.exposure.value = this.exposure;
    this.compositeMat.uniforms.time.value = elapsed;
    this._pass(this.compositeMat, null);
  }

  dispose() {
    [this.sceneRT, this.brightRT, this.blurA, this.blurB, this.blurC, this.blurD]
      .forEach(rt => rt.dispose());
    this.brightMat.dispose();
    this.blurMat.dispose();
    this.compositeMat.dispose();
    this.quad.geometry.dispose();
  }
}
