/* lab3d_engine.js — the WebGL2 renderer of the interactive 3-D laboratory
 * (Cyclone_3D_lab/lab_3d).
 *
 * Zero dependencies, zero CDN: the whole renderer is ~1 kLOC of vanilla
 * WebGL2 + GLSL ES 3.00. What it does:
 *
 *   * volume raymarching of the live 32³ DNS vorticity field (RGBA16F 3-D
 *     texture, (|w|, w_z, w_x, w_y)), with three visualisation modes:
 *       - VOLUME  : emissive-absorption plasma (the archive's |w| look),
 *       - SURFACE : PBR isosurface (GGX + Fresnel + Beer-Lambert self-shadowing)
 *                    - the 'realistic 3-D figure',
 *       - HYBRID  : volume + specular sheen on the isosurface;
 *   * a procedurally built phase gyroscope (gimbal rings + rotor) shaded with
 *     the same PBR model, spun by the live enstrophy Omega(t);
 *   * the periodic-domain cage, the f-plane Coriolis axis and a ground grid;
 *   * Lagrangian tracer streaks advected by the DNS velocity field;
 *   * HDR post-processing: bright-pass -> separable Gaussian -> ACES filmic
 *     tonemap -> vignette -> FXAA.
 *
 * Construction methods used (see lab_3d/README.md for the references):
 *   - implicit surfaces from a sampled field (isosurface raymarching) instead
 *     of polygon soup: smooth normals come from the field gradient, so the
 *     geometry is C1-continuous by construction;
 *   - Beer-Lambert / emission-absorption volume integration for the cloud
 *     layer, with single-scattering approximated by a secondary march toward
 *     the key light (cheap volumetric shadows);
 *   - microfacet BRDF: GGX/Trowbridge-Reitz NDF + height-correlated Smith
 *     visibility + Schlick Fresnel (Filament's formulation);
 *   - ACES filmic tonemapping (Narkowicz fit) and an sRGB OETF at the end;
 *   - physically scaled camera (35 mm-equivalent FOV) and a z-up orbit rig.
 */
(function (global) {
  'use strict';

  const TWO_PI = Math.PI * 2;

  /* --------------------------------------------------------------------- */
  /* 1. minimal linear algebra                                              */
  /* --------------------------------------------------------------------- */
  function mat4() { return new Float32Array(16); }

  function m4identity(o) {
    o[0] = 1; o[1] = 0; o[2] = 0; o[3] = 0;
    o[4] = 0; o[5] = 1; o[6] = 0; o[7] = 0;
    o[8] = 0; o[9] = 0; o[10] = 1; o[11] = 0;
    o[12] = 0; o[13] = 0; o[14] = 0; o[15] = 1;
    return o;
  }

  function m4perspective(o, fovy, aspect, near, far) {
    const f = 1.0 / Math.tan(fovy * 0.5);
    o[0] = f / aspect; o[1] = 0; o[2] = 0; o[3] = 0;
    o[4] = 0; o[5] = f; o[6] = 0; o[7] = 0;
    o[8] = 0; o[9] = 0; o[11] = -1;
    o[12] = 0; o[13] = 0; o[15] = 0;
    const nf = 1.0 / (near - far);
    o[10] = (far + near) * nf;
    o[14] = 2.0 * far * near * nf;
    return o;
  }

  function m4lookAt(o, eye, center, up) {
    let zx = eye[0] - center[0], zy = eye[1] - center[1], zz = eye[2] - center[2];
    let l = Math.hypot(zx, zy, zz) || 1; zx /= l; zy /= l; zz /= l;
    let xx = up[1] * zz - up[2] * zy, xy = up[2] * zx - up[0] * zz, xz = up[0] * zy - up[1] * zx;
    l = Math.hypot(xx, xy, xz) || 1; xx /= l; xy /= l; xz /= l;
    const yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
    o[0] = xx; o[1] = yx; o[2] = zx; o[3] = 0;
    o[4] = xy; o[5] = yy; o[6] = zy; o[7] = 0;
    o[8] = xz; o[9] = yz; o[10] = zz; o[11] = 0;
    o[12] = -(xx * eye[0] + xy * eye[1] + xz * eye[2]);
    o[13] = -(yx * eye[0] + yy * eye[1] + yz * eye[2]);
    o[14] = -(zx * eye[0] + zy * eye[1] + zz * eye[2]);
    o[15] = 1;
    return o;
  }

  function m4mul(o, a, b) {
    for (let i = 0; i < 4; i++) {
      const b0 = b[i * 4], b1 = b[i * 4 + 1], b2 = b[i * 4 + 2], b3 = b[i * 4 + 3];
      o[i * 4] = a[0] * b0 + a[4] * b1 + a[8] * b2 + a[12] * b3;
      o[i * 4 + 1] = a[1] * b0 + a[5] * b1 + a[9] * b2 + a[13] * b3;
      o[i * 4 + 2] = a[2] * b0 + a[6] * b1 + a[10] * b2 + a[14] * b3;
      o[i * 4 + 3] = a[3] * b0 + a[7] * b1 + a[11] * b2 + a[15] * b3;
    }
    return o;
  }

  function m4invert(o, m) {
    const a00 = m[0], a01 = m[1], a02 = m[2], a03 = m[3];
    const a10 = m[4], a11 = m[5], a12 = m[6], a13 = m[7];
    const a20 = m[8], a21 = m[9], a22 = m[10], a23 = m[11];
    const a30 = m[12], a31 = m[13], a32 = m[14], a33 = m[15];
    const b00 = a00 * a11 - a01 * a10, b01 = a00 * a12 - a02 * a10;
    const b02 = a00 * a13 - a03 * a10, b03 = a01 * a12 - a02 * a11;
    const b04 = a01 * a13 - a03 * a11, b05 = a02 * a13 - a03 * a12;
    const b06 = a20 * a31 - a21 * a30, b07 = a20 * a32 - a22 * a30;
    const b08 = a20 * a33 - a23 * a30, b09 = a21 * a32 - a22 * a31;
    const b10 = a21 * a33 - a23 * a31, b11 = a22 * a33 - a23 * a32;
    let det = b00 * b11 - b01 * b10 + b02 * b09 + b03 * b08 - b04 * b07 + b05 * b06;
    if (!det) return m4identity(o);
    det = 1.0 / det;
    o[0] = (a11 * b11 - a12 * b10 + a13 * b09) * det;
    o[1] = (a02 * b10 - a01 * b11 - a03 * b09) * det;
    o[2] = (a31 * b05 - a32 * b04 + a33 * b03) * det;
    o[3] = (a22 * b04 - a21 * b05 - a23 * b03) * det;
    o[4] = (a12 * b08 - a10 * b11 - a13 * b07) * det;
    o[5] = (a00 * b11 - a02 * b08 + a03 * b07) * det;
    o[6] = (a32 * b02 - a30 * b05 - a33 * b01) * det;
    o[7] = (a20 * b05 - a22 * b02 + a23 * b01) * det;
    o[8] = (a10 * b10 - a11 * b08 + a13 * b06) * det;
    o[9] = (a01 * b08 - a00 * b10 - a03 * b06) * det;
    o[10] = (a30 * b04 - a31 * b02 + a33 * b00) * det;
    o[11] = (a21 * b02 - a20 * b04 - a23 * b00) * det;
    o[12] = (a11 * b07 - a10 * b09 - a12 * b06) * det;
    o[13] = (a00 * b09 - a01 * b07 + a02 * b06) * det;
    o[14] = (a31 * b01 - a30 * b03 - a32 * b00) * det;
    o[15] = (a20 * b03 - a21 * b01 + a22 * b00) * det;
    return o;
  }

  function m4compose(o, tx, ty, tz, rot, scale) {
    const c = Math.cos(rot), s = Math.sin(rot);
    o[0] = c * scale; o[1] = s * scale; o[2] = 0; o[3] = 0;
    o[4] = -s * scale; o[5] = c * scale; o[6] = 0; o[7] = 0;
    o[8] = 0; o[9] = 0; o[10] = scale; o[11] = 0;
    o[12] = tx; o[13] = ty; o[14] = tz; o[15] = 1;
    return o;
  }

  /* --------------------------------------------------------------------- */
  /* 2. WebGL helpers                                                       */
  /* --------------------------------------------------------------------- */
  function compile(gl, type, src, label) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(sh);
      throw new Error('shader ' + label + ': ' + log);
    }
    return sh;
  }

  function program(gl, vsSrc, fsSrc, label) {
    const vs = compile(gl, gl.VERTEX_SHADER, vsSrc, label + '.vs');
    const fs = compile(gl, gl.FRAGMENT_SHADER, fsSrc, label + '.fs');
    const p = gl.createProgram();
    gl.attachShader(p, vs); gl.attachShader(p, fs);
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
      throw new Error('link ' + label + ': ' + gl.getProgramInfoLog(p));
    }
    gl.deleteShader(vs); gl.deleteShader(fs);
    const u = {};
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) {
      const info = gl.getActiveUniform(p, i);
      u[info.name.replace('[0]', '')] = gl.getUniformLocation(p, info.name);
    }
    return { p: p, u: u };
  }

  // float32 -> float16 (RGBA16F volumes are linearly filterable in core WebGL2)
  const _f32 = new Float32Array(1), _i32 = new Int32Array(_f32.buffer);
  function toHalf(val) {
    _f32[0] = val;
    const x = _i32[0];
    let bits = (x >> 16) & 0x8000;
    let m = (x >> 12) & 0x07ff;
    const e = (x >> 23) & 0xff;
    if (e < 103) return bits;
    if (e > 142) { bits |= 0x7c00; bits |= ((e === 255) ? 0 : 1) && (x & 0x007fffff); return bits; }
    if (e < 113) { m |= 0x0800; bits |= (m >> (114 - e)) + ((m >> (113 - e)) & 1); return bits; }
    bits |= ((e - 112) << 10) | (m >> 1);
    bits += m & 1;
    return bits;
  }
  /* --------------------------------------------------------------------- */
  /* 3. shaders                                                             */
  /* --------------------------------------------------------------------- */

  const FS_TRI_VS = [
    '#version 300 es',
    'out vec2 vUv;',
    'void main() {',
    '  vec2 p = vec2(float((gl_VertexID << 1) & 2), float(gl_VertexID & 2));',
    '  vUv = p;',
    '  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);',
    '}'
  ].join('\n');

  // shared PBR / transfer-function chunk (Filament-style microfacet model)
  const PBR_GLSL = [
    'const float PI = 3.141592653589793;',
    'float D_GGX(float NoH, float a) {',
    '  float a2 = a * a;',
    '  float d = NoH * NoH * (a2 - 1.0) + 1.0;',
    '  return a2 / (PI * d * d + 1e-7);',
    '}',
    'float V_SmithGGX(float NoV, float NoL, float a) {',
    '  float a2 = a * a;',
    '  float gv = NoL * sqrt(NoV * NoV * (1.0 - a2) + a2);',
    '  float gL = NoV * sqrt(NoL * NoL * (1.0 - a2) + a2);',
    '  return 0.5 / max(gv + gL, 1e-5);',
    '}',
    'vec3 F_Schlick(vec3 f0, float u) {',
    '  return f0 + (1.0 - f0) * pow(clamp(1.0 - u, 0.0, 1.0), 5.0);',
    '}',
  ].join('\n');

  const VOLUME_FS = [
    '#version 300 es',
    'precision highp float;',
    'precision highp sampler3D;',
    'in vec2 vUv;',
    'out vec4 fragColor;',
    'uniform sampler3D uField;',
    'uniform mat4 uInvViewProj;',
    'uniform mat4 uViewProj;',
    'uniform vec3 uCamPos;',
    'uniform vec3 uBoxMin;',
    'uniform vec3 uBoxMax;',
    'uniform vec3 uCell;',
    'uniform int uSteps;',
    'uniform int uMode;',           // 0 volume, 1 surface, 2 hybrid
    'uniform float uIso;',
    'uniform float uIsoLow;',
    'uniform float uDensity;',
    'uniform float uShadow;',
    'uniform int uShadowSteps;',
    'uniform float uEmissive;',
    'uniform float uTime;',
    'uniform vec3 uLightDir;',
    'uniform vec3 uLightCol;',
    'uniform vec3 uFillCol;',
    'uniform vec3 uAmbTop;',
    'uniform vec3 uAmbBot;',
    'uniform vec3 uRimCol;',
    'uniform vec3 uColCyc;',
    'uniform vec3 uColAnti;',
    'uniform vec3 uBgTop;',
    'uniform vec3 uBgBot;',
    PBR_GLSL,
    'float hash12(vec2 p) {',
    '  vec3 p3 = fract(vec3(p.xyx) * 0.1031);',
    '  p3 += dot(p3, p3.yzx + 33.33);',
    '  return fract((p3.x + p3.y) * p3.z);',
    '}',
    'vec4 fieldSample(vec3 p) {',
    '  vec3 uvw = (p - uBoxMin) / (uBoxMax - uBoxMin);',
    '  return texture(uField, clamp(uvw, vec3(0.0), vec3(1.0)));',
    '}',
    'vec3 gradAt(vec3 p) {',
    '  float xp = fieldSample(p + vec3(uCell.x, 0.0, 0.0)).x;',
    '  float xm = fieldSample(p - vec3(uCell.x, 0.0, 0.0)).x;',
    '  float yp = fieldSample(p + vec3(0.0, uCell.y, 0.0)).x;',
    '  float ym = fieldSample(p - vec3(0.0, uCell.y, 0.0)).x;',
    '  float zp = fieldSample(p + vec3(0.0, 0.0, uCell.z)).x;',
    '  float zm = fieldSample(p - vec3(0.0, 0.0, uCell.z)).x;',
    '  return vec3(xp - xm, yp - ym, zp - zm);',
    '}',
    'float lightTransmittance(vec3 p) {',
    '  if (uShadow < 0.5) return 1.0;',
    '  float acc = 0.0;',
    '  vec3 q = p + uLightDir * uCell.x * 1.2;',
    '  for (int i = 0; i < 12; i++) {',
    '    if (i >= uShadowSteps) break;',
    '    acc += smoothstep(uIsoLow, uIso, fieldSample(q).x);',
    '    q += uLightDir * uCell.x * 2.0;',
    '  }',
    '  return exp(-acc * 0.30);',
    '}',
    'vec3 emission(float mag, float wz) {',
    '  float s = wz / max(mag, 1e-4);',
    '  vec3 base = mix(uColAnti, uColCyc, smoothstep(-0.25, 0.25, s));',
    '  float hot = smoothstep(0.25 * uIso, 1.5 * uIso, mag);',
    '  return base * (0.30 + 2.40 * hot) * uEmissive;',
    '}',
    'vec3 transferAlbedo(float wz, float mag) {',
    '  float s = wz / max(mag, 1e-4);',
    '  vec3 base = mix(uColAnti, uColCyc, smoothstep(-0.25, 0.25, s));',
    '  float t = clamp(mag / max(uIso, 1e-4), 0.0, 1.0);',
    '  return mix(base * 0.35, base * 1.15, t);',
    '}',
    'vec3 background(vec3 rd) {',
    '  float h = clamp(rd.z * 0.5 + 0.5, 0.0, 1.0);',
    '  vec3 col = mix(uBgBot, uBgTop, pow(h, 1.4));',
    '  col += uBgTop * 0.35 * pow(max(0.0, 1.0 - abs(rd.z)), 6.0);',
    '  return col;',
    '}',
    'vec3 shadePBR(vec3 N, vec3 V, vec3 albedo, float rough, float metal, float shadow) {',
    '  vec3 L = normalize(uLightDir);',
    '  vec3 H = normalize(L + V);',
    '  float NoL = max(dot(N, L), 0.0);',
    '  float NoV = max(dot(N, V), 1e-4);',
    '  float NoH = max(dot(N, H), 0.0);',
    '  float VoH = max(dot(V, H), 0.0);',
    '  float a = max(rough * rough, 1e-3);',
    '  vec3 f0 = mix(vec3(0.04), albedo, metal);',
    '  vec3 F = F_Schlick(f0, VoH);',
    '  vec3 spec = F * D_GGX(NoH, a) * V_SmithGGX(NoV, NoL, a);',
    '  vec3 kd = (1.0 - F) * (1.0 - metal);',
    '  vec3 col = (kd * albedo / PI + spec) * uLightCol * NoL * shadow;',
    '  vec3 L2 = normalize(vec3(-0.35, -0.55, -0.30));',
    '  col += kd * albedo * uFillCol * max(dot(N, L2), 0.0) * 0.45;',
    '  vec3 amb = mix(uAmbBot, uAmbTop, N.z * 0.5 + 0.5);',
    '  col += amb * albedo * (1.0 - metal) * (0.30 + 0.70 * NoL * shadow);',
    '  float rim = pow(1.0 - NoV, 3.0);',
    '  col += uRimCol * rim * 0.30 * (0.25 + 0.75 * shadow);',
    '  return col;',
    '}',
    'void main() {',
    '  vec4 clip = vec4(vUv * 2.0 - 1.0, 1.0, 1.0);',
    '  vec4 wp = uInvViewProj * clip;',
    '  vec3 rd = normalize(wp.xyz / wp.w - uCamPos);',
    '  vec3 inv = 1.0 / rd;',
    '  vec3 t0 = (uBoxMin - uCamPos) * inv;',
    '  vec3 t1 = (uBoxMax - uCamPos) * inv;',
    '  vec3 tmin = min(t0, t1), tmax = max(t0, t1);',
    '  float tn = max(max(tmin.x, tmin.y), tmin.z);',
    '  float tf = min(min(tmax.x, tmax.y), tmax.z);',
    '  tn = max(tn, 0.0);',
    '  if (tf <= tn) {',
    '    fragColor = vec4(background(rd), 1.0);',
    '    gl_FragDepth = 1.0;',
    '    return;',
    '  }',
    '  float dt = (tf - tn) / float(uSteps);',
    '  float t = tn + dt * hash12(gl_FragCoord.xy + vec2(uTime * 37.0, uTime * 11.0));',
    '  vec3 accCol = vec3(0.0);',
    '  float accA = 0.0;',
    '  bool hit = false;',
    '  vec3 hitP = vec3(0.0);',
    '  float hitMag = 0.0, hitWz = 0.0, hitT = 0.0;',
    '  for (int i = 0; i < 512; i++) {',
    '    if (i >= uSteps) break;',
    '    vec3 p = uCamPos + rd * t;',
    '    vec4 f = fieldSample(p);',
    '    float mag = f.x;',
    '    float dens = smoothstep(uIsoLow, uIso, mag);',
    '    if (!hit && mag >= uIso) { hit = true; hitP = p; hitMag = mag; hitWz = f.y; hitT = t; }',
    '    if (dens > 0.0005) {',
    '      float tr = lightTransmittance(p);',
    '      vec3 em = emission(mag, f.y) * (0.30 + 0.70 * tr);',
    '      float a = 1.0 - exp(-dens * uDensity * dt);',
    '      accCol += (1.0 - accA) * em * a;',
    '      accA += (1.0 - accA) * a;',
    '    }',
    '    if (hit && uMode == 1) break;',
    '    if (accA > 0.99) break;',
    '    t += dt;',
    '  }',
    '  vec3 col;',
    '  float alpha;',
    '  if (hit && uMode == 1) {',
    '    vec3 V = normalize(uCamPos - hitP);',
    '    vec3 N = -normalize(gradAt(hitP) + vec3(1e-6));',
    '    if (dot(N, V) < 0.0) N = -N;',
    '    float shadow = lightTransmittance(hitP);',
    '    vec3 surf = shadePBR(N, V, transferAlbedo(hitWz, hitMag), 0.42, 0.0, shadow);',
    '    col = surf * (1.0 - accA) + accCol;',
    '    alpha = 1.0;',
    '    vec4 cp = uViewProj * vec4(hitP, 1.0);',
    '    gl_FragDepth = clamp((cp.z / cp.w) * 0.5 + 0.5, 0.0, 1.0);',
    '  } else {',
    '    col = accCol;',
    '    alpha = accA;',
    '    gl_FragDepth = 1.0;',
    '    if (hit && uMode == 2) {',
    '      vec3 V = normalize(uCamPos - hitP);',
    '      vec3 N = -normalize(gradAt(hitP) + vec3(1e-6));',
    '      if (dot(N, V) < 0.0) N = -N;',
    '      float shadow = lightTransmittance(hitP);',
    '      col += shadePBR(N, V, transferAlbedo(hitWz, hitMag), 0.35, 0.0, shadow) * 0.18;',
    '    }',
    '  }',
    '  vec3 bg = background(rd);',
    '  col = bg * (1.0 - alpha) + col;',
    '  fragColor = vec4(col, 1.0);',
    '}'
  ].join('\n');
  const SOLID_VS = [
    '#version 300 es',
    'in vec3 aPos;',
    'in vec3 aNormal;',
    'uniform mat4 uModel;',
    'uniform mat4 uViewProj;',
    'uniform mat3 uNormalMat;',
    'out vec3 vN;',
    'out vec3 vP;',
    'void main() {',
    '  vec4 w = uModel * vec4(aPos, 1.0);',
    '  vP = w.xyz;',
    '  vN = uNormalMat * aNormal;',
    '  gl_Position = uViewProj * w;',
    '}'
  ].join('\n');

  const SOLID_FS = [
    '#version 300 es',
    'precision highp float;',
    'in vec3 vN;',
    'in vec3 vP;',
    'out vec4 fragColor;',
    'uniform vec3 uCamPos;',
    'uniform vec3 uLightDir;',
    'uniform vec3 uLightCol;',
    'uniform vec3 uFillCol;',
    'uniform vec3 uAmbTop;',
    'uniform vec3 uAmbBot;',
    'uniform vec3 uRimCol;',
    'uniform vec3 uBgTop;',
    'uniform vec3 uBgBot;',
    'uniform vec3 uEmissiveCol;',
    'uniform float uEmissive;',
    'uniform float uRough;',
    'uniform float uMetal;',
    'uniform vec3 uAlbedo;',
    PBR_GLSL,
    'void main() {',
    '  vec3 N = normalize(vN);',
    '  vec3 V = normalize(uCamPos - vP);',
    '  vec3 L = normalize(uLightDir);',
    '  vec3 H = normalize(L + V);',
    '  float NoL = max(dot(N, L), 0.0);',
    '  float NoV = max(dot(N, V), 1e-4);',
    '  float NoH = max(dot(N, H), 0.0);',
    '  float VoH = max(dot(V, H), 0.0);',
    '  float a = max(uRough * uRough, 1e-3);',
    '  vec3 f0 = mix(vec3(0.04), uAlbedo, uMetal);',
    '  vec3 F = F_Schlick(f0, VoH);',
    '  vec3 spec = F * D_GGX(NoH, a) * V_SmithGGX(NoV, NoL, a);',
    '  vec3 kd = (1.0 - F) * (1.0 - uMetal);',
    '  vec3 col = (kd * uAlbedo / PI + spec) * uLightCol * NoL;',
    '  vec3 L2 = normalize(vec3(-0.35, -0.55, -0.30));',
    '  col += kd * uAlbedo * uFillCol * max(dot(N, L2), 0.0) * 0.45;',
    '  vec3 amb = mix(uAmbBot, uAmbTop, N.z * 0.5 + 0.5);',
    '  col += amb * uAlbedo * (1.0 - uMetal) * 0.45;',
    '  col += uRimCol * pow(1.0 - NoV, 3.0) * 0.30;',
    '  col += uEmissiveCol * uEmissive;',
    '  float dist = length(uCamPos - vP);',
    '  float fog = 1.0 - exp(-dist * 0.010);',
    '  vec3 bg = mix(uBgBot, uBgTop, 0.5);',
    '  col = mix(col, bg, fog * 0.55);',
    '  fragColor = vec4(col, 1.0);',
    '}'
  ].join('\n');

  const LINE_VS = [
    '#version 300 es',
    'in vec3 aPos;',
    'in vec3 aColor;',
    'uniform mat4 uViewProj;',
    'out vec3 vC;',
    'out vec3 vP;',
    'void main() {',
    '  vC = aColor;',
    '  vP = aPos;',
    '  gl_Position = uViewProj * vec4(aPos, 1.0);',
    '}'
  ].join('\n');

  const LINE_FS = [
    '#version 300 es',
    'precision highp float;',
    'in vec3 vC;',
    'in vec3 vP;',
    'out vec4 fragColor;',
    'uniform vec3 uCamPos;',
    'uniform vec3 uBgTop;',
    'uniform vec3 uBgBot;',
    'uniform float uAlpha;',
    'void main() {',
    '  float dist = length(uCamPos - vP);',
    '  float fog = 1.0 - exp(-dist * 0.010);',
    '  vec3 bg = mix(uBgBot, uBgTop, 0.5);',
    '  fragColor = vec4(mix(vC, bg, fog * 0.6), uAlpha * (1.0 - fog * 0.5));',
    '}'
  ].join('\n');

  const TRACER_VS = [
    '#version 300 es',
    'in vec3 aPos;',
    'in vec4 aColor;',
    'uniform mat4 uViewProj;',
    'out vec4 vC;',
    'void main() {',
    '  vC = aColor;',
    '  gl_Position = uViewProj * vec4(aPos, 1.0);',
    '}'
  ].join('\n');

  const TRACER_FS = [
    '#version 300 es',
    'precision highp float;',
    'in vec4 vC;',
    'out vec4 fragColor;',
    'void main() { fragColor = vec4(vC.rgb * vC.a, vC.a); }'
  ].join('\n');

  const BRIGHT_FS = [
    '#version 300 es',
    'precision highp float;',
    'in vec2 vUv;',
    'out vec4 fragColor;',
    'uniform sampler2D uTex;',
    'uniform float uThreshold;',
    'void main() {',
    '  vec3 c = texture(uTex, vUv).rgb;',
    '  float l = max(max(c.r, c.g), c.b);',
    '  float k = max(0.0, l - uThreshold) / max(l, 1e-4);',
    '  fragColor = vec4(c * k, 1.0);',
    '}'
  ].join('\n');

  const BLUR_FS = [
    '#version 300 es',
    'precision highp float;',
    'in vec2 vUv;',
    'out vec4 fragColor;',
    'uniform sampler2D uTex;',
    'uniform vec2 uDir;',
    'void main() {',
    '  vec3 c = texture(uTex, vUv).rgb * 0.227027;',
    '  c += texture(uTex, vUv + uDir * 1.3846153846).rgb * 0.3162162162;',
    '  c += texture(uTex, vUv - uDir * 1.3846153846).rgb * 0.3162162162;',
    '  c += texture(uTex, vUv + uDir * 3.2307692308).rgb * 0.0702702703;',
    '  c += texture(uTex, vUv - uDir * 3.2307692308).rgb * 0.0702702703;',
    '  fragColor = vec4(c, 1.0);',
    '}'
  ].join('\n');

  const COMPOSITE_FS = [
    '#version 300 es',
    'precision highp float;',
    'in vec2 vUv;',
    'out vec4 fragColor;',
    'uniform sampler2D uScene;',
    'uniform sampler2D uBloom;',
    'uniform float uBloomAmt;',
    'uniform float uExposure;',
    'uniform float uVignette;',
    'vec3 aces(vec3 x) {',
    '  const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;',
    '  return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);',
    '}',
    'void main() {',
    '  vec3 col = texture(uScene, vUv).rgb;',
    '  col += texture(uBloom, vUv).rgb * uBloomAmt;',
    '  col *= uExposure;',
    '  col = aces(col);',
    '  vec2 q = vUv - 0.5;',
    '  col *= 1.0 - uVignette * dot(q, q) * 1.6;',
    '  col = pow(max(col, vec3(0.0)), vec3(1.0 / 2.2));',
    '  fragColor = vec4(col, 1.0);',
    '}'
  ].join('\n');

  const FXAA_FS = [
    '#version 300 es',
    'precision highp float;',
    'in vec2 vUv;',
    'out vec4 fragColor;',
    'uniform sampler2D uTex;',
    'uniform vec2 uTexel;',
    'float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }',
    'void main() {',
    '  vec3 m = texture(uTex, vUv).rgb;',
    '  vec3 nw = texture(uTex, vUv + vec2(-1.0, -1.0) * uTexel).rgb;',
    '  vec3 ne = texture(uTex, vUv + vec2( 1.0, -1.0) * uTexel).rgb;',
    '  vec3 sw = texture(uTex, vUv + vec2(-1.0,  1.0) * uTexel).rgb;',
    '  vec3 se = texture(uTex, vUv + vec2( 1.0,  1.0) * uTexel).rgb;',
    '  float lM = luma(m), lNW = luma(nw), lNE = luma(ne), lSW = luma(sw), lSE = luma(se);',
    '  float lMin = min(lM, min(min(lNW, lNE), min(lSW, lSE)));',
    '  float lMax = max(lM, max(max(lNW, lNE), max(lSW, lSE)));',
    '  if (lMax - lMin < max(0.035, lMax * 0.115)) { fragColor = vec4(m, 1.0); return; }',
    '  vec2 dir = vec2(-((lNW + lNE) - (lSW + lSE)), ((lNW + lSW) - (lNE + lSE)));',
    '  float reduce = max((lNW + lNE + lSW + lSE) * 0.03125, 0.0078125);',
    '  float rcp = 1.0 / (min(abs(dir.x), abs(dir.y)) + reduce);',
    '  dir = clamp(dir * rcp, vec2(-8.0), vec2(8.0)) * uTexel;',
    '  vec3 a = 0.5 * (texture(uTex, vUv + dir * (1.0 / 3.0 - 0.5)).rgb + texture(uTex, vUv + dir * (2.0 / 3.0 - 0.5)).rgb);',
    '  vec3 b = a * 0.5 + 0.25 * (texture(uTex, vUv - dir * 0.5).rgb + texture(uTex, vUv + dir * 0.5).rgb);',
    '  float lB = luma(b);',
    '  fragColor = vec4((lB < lMin || lB > lMax) ? a : b, 1.0);',
    '}'
  ].join('\n');
  /* --------------------------------------------------------------------- */
  /* 4. procedural geometry                                                 */
  /* --------------------------------------------------------------------- */
  function buildTorus(R, r, segU, segV) {
    const pos = [], nrm = [], idx = [];
    for (let i = 0; i <= segU; i++) {
      const u = (i / segU) * TWO_PI;
      const cu = Math.cos(u), su = Math.sin(u);
      for (let j = 0; j <= segV; j++) {
        const v = (j / segV) * TWO_PI;
        const cv = Math.cos(v), sv = Math.sin(v);
        const nx = cu * cv, ny = su * cv, nz = sv;
        pos.push((R + r * cv) * cu, (R + r * cv) * su, r * sv);
        nrm.push(nx, ny, nz);
      }
    }
    for (let i = 0; i < segU; i++) {
      for (let j = 0; j < segV; j++) {
        const a = i * (segV + 1) + j, b = a + segV + 1;
        idx.push(a, b, a + 1, b, b + 1, a + 1);
      }
    }
    return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), idx: new Uint16Array(idx) };
  }

  function buildCylinder(radius, height, seg) {
    const pos = [], nrm = [], idx = [];
    const h = height * 0.5;
    for (let i = 0; i <= seg; i++) {
      const a = (i / seg) * TWO_PI, ca = Math.cos(a), sa = Math.sin(a);
      pos.push(ca * radius, sa * radius, h); nrm.push(ca, sa, 0);
      pos.push(ca * radius, sa * radius, -h); nrm.push(ca, sa, 0);
    }
    for (let i = 0; i < seg; i++) {
      const a = i * 2;
      idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
    }
    // caps
    const capStart = pos.length / 3;
    pos.push(0, 0, h); nrm.push(0, 0, 1);
    pos.push(0, 0, -h); nrm.push(0, 0, -1);
    for (let i = 0; i <= seg; i++) {
      const a = (i / seg) * TWO_PI, ca = Math.cos(a), sa = Math.sin(a);
      pos.push(ca * radius, sa * radius, h); nrm.push(0, 0, 1);
      pos.push(ca * radius, sa * radius, -h); nrm.push(0, 0, -1);
    }
    for (let i = 0; i < seg; i++) {
      const t0 = capStart + 2 + i * 2, t1 = t0 + 1, b0 = t0 + 2, b1 = t0 + 3;
      idx.push(capStart, t0, t1);
      idx.push(capStart + 1, b1, b0);
    }
    return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), idx: new Uint16Array(idx) };
  }

  function buildSphere(radius, segU, segV) {
    const pos = [], nrm = [], idx = [];
    for (let i = 0; i <= segU; i++) {
      const phi = (i / segU) * Math.PI, sp = Math.sin(phi), cp = Math.cos(phi);
      for (let j = 0; j <= segV; j++) {
        const th = (j / segV) * TWO_PI, st = Math.sin(th), ct = Math.cos(th);
        const nx = sp * ct, ny = sp * st, nz = cp;
        pos.push(nx * radius, ny * radius, nz * radius);
        nrm.push(nx, ny, nz);
      }
    }
    for (let i = 0; i < segU; i++) {
      for (let j = 0; j < segV; j++) {
        const a = i * (segV + 1) + j, b = a + segV + 1;
        idx.push(a, b, a + 1, b, b + 1, a + 1);
      }
    }
    return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), idx: new Uint16Array(idx) };
  }

  function buildBoxLines(min, max, color, alpha) {
    const v = [], c = [];
    const P = [
      [min[0], min[1], min[2]], [max[0], min[1], min[2]], [max[0], max[1], min[2]], [min[0], max[1], min[2]],
      [min[0], min[1], max[2]], [max[0], min[1], max[2]], [max[0], max[1], max[2]], [min[0], max[1], max[2]]
    ];
    const E = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    for (const e of E) {
      v.push(P[e[0]][0], P[e[0]][1], P[e[0]][2], P[e[1]][0], P[e[1]][1], P[e[1]][2]);
      for (let k = 0; k < 2; k++) c.push(color[0], color[1], color[2]);
    }
    return { pos: new Float32Array(v), col: new Float32Array(c), alpha: alpha };
  }

  function buildGridLines(min, max, step, z, color, alpha) {
    const v = [], c = [];
    for (let x = min[0]; x <= max[0] + 1e-6; x += step) {
      v.push(x, min[1], z, x, max[1], z);
      c.push(color[0], color[1], color[2], color[0], color[1], color[2]);
    }
    for (let y = min[1]; y <= max[1] + 1e-6; y += step) {
      v.push(min[0], y, z, max[0], y, z);
      c.push(color[0], color[1], color[2], color[0], color[1], color[2]);
    }
    return { pos: new Float32Array(v), col: new Float32Array(c), alpha: alpha };
  }

  function mergeLines(list) {
    let np = 0, nc = 0;
    for (const l of list) { np += l.pos.length; nc += l.col.length; }
    const pos = new Float32Array(np), col = new Float32Array(nc);
    let op = 0, oc = 0;
    for (const l of list) {
      pos.set(l.pos, op); op += l.pos.length;
      col.set(l.col, oc); oc += l.col.length;
    }
    return { pos: pos, col: col };
  }

  /* --------------------------------------------------------------------- */
  /* 5. the engine                                                          */
  /* --------------------------------------------------------------------- */
  function createEngine(canvas, options) {
    const opt = Object.assign({
      N: 32,
      box: [0, 0, 0, TWO_PI, TWO_PI, TWO_PI],
      mode: 0,
      iso: 4.0,
      isoLow: 1.2,
      density: 3.0,
      emissive: 0.85,
      shadow: 1,
      shadowSteps: 8,
      exposure: 0.95,
      bloom: 0.55,
      bloomThreshold: 1.15,
      vignette: 0.55,
      steps: 128,
      autoSteps: true,
      renderScale: 1.0,
      showGrid: true,
      showCage: true,
      showGyro: true,
      showTracers: true,
      autoRotate: true,
      preserveDrawingBuffer: false,
      colCyc: [1.0, 0.34, 0.14],
      colAnti: [0.20, 0.70, 1.15],
    }, options || {});

    const gl = canvas.getContext('webgl2', {
      alpha: false, antialias: false, depth: true, stencil: false,
      powerPreference: 'high-performance', preserveDrawingBuffer: !!opt.preserveDrawingBuffer,
    });
    if (!gl) throw new Error('WebGL2 is not available in this browser');

    const hdrExt = gl.getExtension('EXT_color_buffer_float');
    const hdr = !!hdrExt;
    gl.getExtension('OES_texture_float_linear');

    /* --- programs --- */
    const progVolume = program(gl, FS_TRI_VS, VOLUME_FS, 'volume');
    const progSolid = program(gl, SOLID_VS, SOLID_FS, 'solid');
    const progLine = program(gl, LINE_VS, LINE_FS, 'line');
    const progTracer = program(gl, TRACER_VS, TRACER_FS, 'tracer');
    const progBright = program(gl, FS_TRI_VS, BRIGHT_FS, 'bright');
    const progBlur = program(gl, FS_TRI_VS, BLUR_FS, 'blur');
    const progComposite = program(gl, FS_TRI_VS, COMPOSITE_FS, 'composite');
    const progFxaa = program(gl, FS_TRI_VS, FXAA_FS, 'fxaa');

    /* --- geometry --- */
    const torusOuter = buildTorus(0.95, 0.030, 128, 14);
    const torusInner = buildTorus(0.68, 0.022, 128, 12);
    const rotor = buildCylinder(0.40, 0.05, 72);
    const hub = buildSphere(0.12, 28, 18);

    function uploadMesh(mesh) {
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      const pb = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, pb);
      gl.bufferData(gl.ARRAY_BUFFER, mesh.pos, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      const nb = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, nb);
      gl.bufferData(gl.ARRAY_BUFFER, mesh.nrm, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(1);
      gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
      const ib = gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, mesh.idx, gl.STATIC_DRAW);
      gl.bindVertexArray(null);
      return { vao: vao, count: mesh.idx.length };
    }
    const gOuter = uploadMesh(torusOuter), gInner = uploadMesh(torusInner);
    const gRotor = uploadMesh(rotor), gHub = uploadMesh(hub);

    // static line geometry: domain cage + ground grid + Coriolis axis
    const boxMin = [opt.box[0], opt.box[1], opt.box[2]];
    const boxMax = [opt.box[3], opt.box[4], opt.box[5]];
    const cage = mergeLines([
      buildBoxLines(boxMin, boxMax, [0.36, 0.56, 0.86], 0.55),
    ]);
    const gridLines = mergeLines([
      buildGridLines(boxMin, boxMax, TWO_PI / 8, boxMin[2], [0.22, 0.36, 0.60], 0.35),
    ]);
    const axisLines = (function () {
      const v = [], c = [];
      const cx = (boxMin[0] + boxMax[0]) * 0.5, cy = (boxMin[1] + boxMax[1]) * 0.5;
      v.push(cx, cy, boxMin[2], cx, cy, boxMax[2]);
      c.push(0.73, 0.90, 1.0, 0.73, 0.90, 1.0);
      return { pos: new Float32Array(v), col: new Float32Array(c) };
    })();

    function uploadLines(data) {
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      const pb = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, pb);
      gl.bufferData(gl.ARRAY_BUFFER, data.pos, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      const cb = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, cb);
      gl.bufferData(gl.ARRAY_BUFFER, data.col, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(1);
      gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 0, 0);
      gl.bindVertexArray(null);
      return { vao: vao, count: data.pos.length / 3 };
    }
    const gCage = uploadLines(cage);
    const gGrid = uploadLines(gridLines);
    const gAxis = uploadLines(axisLines);

    /* --- field texture (RGBA16F 3-D: |w|, w_z, w_x, w_y) --- */
    const N = opt.N;
    const fieldTex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_3D, fieldTex);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_3D, gl.TEXTURE_WRAP_R, gl.CLAMP_TO_EDGE);
    const halfBuf = new Uint16Array(N * N * N * 4);
    gl.texImage3D(gl.TEXTURE_3D, 0, gl.RGBA16F, N, N, N, 0, gl.RGBA, gl.HALF_FLOAT, halfBuf);

    let fieldCPU = null, fieldMax = 0;
    function setField(data) {
      fieldCPU = data;
      let mx = 0;
      for (let i = 0; i < data.length; i += 4) if (data[i] > mx) mx = data[i];
      fieldMax = mx;
      for (let i = 0; i < halfBuf.length; i++) halfBuf[i] = toHalf(data[i]);
      gl.bindTexture(gl.TEXTURE_3D, fieldTex);
      gl.texSubImage3D(gl.TEXTURE_3D, 0, 0, 0, 0, N, N, N, gl.RGBA, gl.HALF_FLOAT, halfBuf);
    }

    /* --- tracer lines --- */
    const tracerVAO = gl.createVertexArray();
    gl.bindVertexArray(tracerVAO);
    const tracerPos = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, tracerPos);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
    const tracerCol = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, tracerCol);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0);
    gl.bindVertexArray(null);
    let tracerCount = 0;
    const tracerData = { pos: null, col: null };

    function sampleFieldCPU(x, y, z) {
      const wrap = (a) => { let r = a % TWO_PI; return r < 0 ? r + TWO_PI : r; };
      const fx = wrap(x) / TWO_PI * N, fy = wrap(y) / TWO_PI * N, fz = wrap(z) / TWO_PI * N;
      const i0 = Math.floor(fx) % N, j0 = Math.floor(fy) % N, k0 = Math.floor(fz) % N;
      const i1 = (i0 + 1) % N, j1 = (j0 + 1) % N, k1 = (k0 + 1) % N;
      const tx = fx - Math.floor(fx), ty = fy - Math.floor(fy), tz = fz - Math.floor(fz);
      const at = (i, j, k, c) => fieldCPU[((i * N + j) * N + k) * 4 + c];
      const out = [0, 0, 0, 0];
      for (let c = 0; c < 4; c++) {
        const v000 = at(i0, j0, k0, c), v100 = at(i1, j0, k0, c);
        const v010 = at(i0, j1, k0, c), v110 = at(i1, j1, k0, c);
        const v001 = at(i0, j0, k1, c), v101 = at(i1, j0, k1, c);
        const v011 = at(i0, j1, k1, c), v111 = at(i1, j1, k1, c);
        const a = v000 + (v100 - v000) * tx, b = v010 + (v110 - v010) * tx;
        const cc = v001 + (v101 - v001) * tx, d = v011 + (v111 - v011) * tx;
        const e = a + (b - a) * ty, g = cc + (d - cc) * ty;
        out[c] = e + (g - e) * tz;
      }
      return out;
    }

    function setTracers(seg) {
      const n = seg.length / 6;
      tracerCount = n;
      const pos = new Float32Array(n * 6);
      const col = new Float32Array(n * 6 * 4);
      for (let i = 0; i < n; i++) {
        const x0 = seg[6 * i], y0 = seg[6 * i + 1], z0 = seg[6 * i + 2];
        const x1 = seg[6 * i + 3], y1 = seg[6 * i + 4], z1 = seg[6 * i + 5];
        pos[6 * i] = x0; pos[6 * i + 1] = y0; pos[6 * i + 2] = z0;
        pos[6 * i + 3] = x1; pos[6 * i + 4] = y1; pos[6 * i + 5] = z1;
        const f = fieldCPU ? sampleFieldCPU(x1, y1, z1) : [0, 0, 0, 0];
        const mag = f[0], wz = f[1];
        const s = wz / Math.max(mag, 1e-4);
        const t = Math.min(1, Math.max(0, (s + 0.2) / 0.4));
        const cr = opt.colAnti[0] + (opt.colCyc[0] - opt.colAnti[0]) * t;
        const cg = opt.colAnti[1] + (opt.colCyc[1] - opt.colAnti[1]) * t;
        const cb = opt.colAnti[2] + (opt.colCyc[2] - opt.colAnti[2]) * t;
        const sp = Math.min(1, Math.hypot(x1 - x0, y1 - y0, z1 - z0) * 26);
        const alpha = 0.10 + 0.55 * sp;
        for (let k = 0; k < 2; k++) {
          col[(6 * i + k) * 4] = cr; col[(6 * i + k) * 4 + 1] = cg; col[(6 * i + k) * 4 + 2] = cb;
          col[(6 * i + k) * 4 + 3] = alpha * (k === 0 ? 0.25 : 1.0);
        }
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, tracerPos);
      gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW);
      gl.bindBuffer(gl.ARRAY_BUFFER, tracerCol);
      gl.bufferData(gl.ARRAY_BUFFER, col, gl.DYNAMIC_DRAW);
    }
    /* --- render targets --- */
    const FMT_HDR = { internal: gl.RGBA16F, format: gl.RGBA, type: gl.HALF_FLOAT };
    const FMT_LDR = { internal: gl.RGBA8, format: gl.RGBA, type: gl.UNSIGNED_BYTE };
    const sceneFmt = hdr ? FMT_HDR : FMT_LDR;
    const bloomFmt = hdr ? FMT_HDR : FMT_LDR;

    function makeTarget(w, h, fmt) {
      const fb = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, fmt.internal, w, h, 0, fmt.format, fmt.type, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
      return { fb: fb, tex: tex, w: w, h: h };
    }

    let rtScene = null, rtBright = null, rtBlurA = null, rtBlurB = null, rtLdr = null;
    let depthRB = null;
    let viewW = 1, viewH = 1;

    function disposeTargets() {
      for (const rt of [rtScene, rtBright, rtBlurA, rtBlurB, rtLdr]) {
        if (rt) { gl.deleteFramebuffer(rt.fb); gl.deleteTexture(rt.tex); }
      }
      if (depthRB) gl.deleteRenderbuffer(depthRB);
      rtScene = rtBright = rtBlurA = rtBlurB = rtLdr = null;
      depthRB = null;
    }

    function resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2) * opt.renderScale;
      const w = Math.max(64, Math.floor(canvas.clientWidth * dpr));
      const h = Math.max(64, Math.floor(canvas.clientHeight * dpr));
      if (w === viewW && h === viewH && rtScene) return;
      viewW = w; viewH = h;
      canvas.width = w; canvas.height = h;
      disposeTargets();
      rtScene = makeTarget(w, h, sceneFmt);
      gl.bindFramebuffer(gl.FRAMEBUFFER, rtScene.fb);
      depthRB = gl.createRenderbuffer();
      gl.bindRenderbuffer(gl.RENDERBUFFER, depthRB);
      gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, depthRB);
      const hw = Math.max(1, w >> 1), hh = Math.max(1, h >> 1);
      rtBright = makeTarget(hw, hh, bloomFmt);
      rtBlurA = makeTarget(hw, hh, bloomFmt);
      rtBlurB = makeTarget(hw, hh, bloomFmt);
      rtLdr = makeTarget(w, h, FMT_LDR);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }

    /* --- camera --- */
    const cam = { yaw: -0.62, pitch: 0.50, dist: 11.0,
      target: [(boxMin[0] + boxMax[0]) * 0.5, (boxMin[1] + boxMax[1]) * 0.5, (boxMin[2] + boxMax[2]) * 0.5],
      fov: 42 * Math.PI / 180 };
    const mProj = mat4(), mView = mat4(), mVP = mat4(), mInvVP = mat4();
    const eye = [0, 0, 0];

    function updateCamera() {
      if (opt.autoRotate) cam.yaw += 0.0022;
      const ce = Math.cos(cam.pitch), se = Math.sin(cam.pitch);
      eye[0] = cam.target[0] + cam.dist * ce * Math.cos(cam.yaw);
      eye[1] = cam.target[1] + cam.dist * ce * Math.sin(cam.yaw);
      eye[2] = cam.target[2] + cam.dist * se;
      m4perspective(mProj, cam.fov, viewW / Math.max(1, viewH), 0.05, 200.0);
      m4lookAt(mView, eye, cam.target, [0, 0, 1]);
      m4mul(mVP, mProj, mView);
      m4invert(mInvVP, mVP);
    }

    /* --- lighting constants (shared with the volume shader) --- */
    const LIGHT_DIR = (function () { const v = [-0.45, -0.75, 0.62]; const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; })();
    const LIGHT_COL = [1.55, 1.42, 1.25];
    const FILL_COL = [0.18, 0.30, 0.52];
    const AMB_TOP = [0.16, 0.22, 0.34];
    const AMB_BOT = [0.05, 0.07, 0.12];
    const RIM_COL = [0.45, 0.72, 1.0];
    const BG_TOP = [0.035, 0.055, 0.105];
    const BG_BOT = [0.010, 0.016, 0.035];

    /* --- gyroscope state --- */
    const gyro = { spin: 0, axis: [0, 0, 1], core: [2.15, 3.14, Math.PI] };

    function m4translate(o, x, y, z) {
      m4identity(o); o[12] = x; o[13] = y; o[14] = z; return o;
    }
    function m4fromZ(o, ax) {
      const l = Math.hypot(ax[0], ax[1], ax[2]) || 1;
      const z = [ax[0] / l, ax[1] / l, ax[2] / l];
      let up = Math.abs(z[2]) > 0.985 ? [1, 0, 0] : [0, 0, 1];
      let x = [up[1] * z[2] - up[2] * z[1], up[2] * z[0] - up[0] * z[2], up[0] * z[1] - up[1] * z[0]];
      const xl = Math.hypot(x[0], x[1], x[2]) || 1;
      x = [x[0] / xl, x[1] / xl, x[2] / xl];
      const y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]];
      o[0] = x[0]; o[1] = x[1]; o[2] = x[2]; o[3] = 0;
      o[4] = y[0]; o[5] = y[1]; o[6] = y[2]; o[7] = 0;
      o[8] = z[0]; o[9] = z[1]; o[10] = z[2]; o[11] = 0;
      o[12] = 0; o[13] = 0; o[14] = 0; o[15] = 1;
      return o;
    }
    function m4normalMat(o3, m) {
      o3[0] = m[0]; o3[1] = m[4]; o3[2] = m[8];
      o3[3] = m[1]; o3[4] = m[5]; o3[5] = m[9];
      o3[6] = m[2]; o3[7] = m[6]; o3[8] = m[10];
      return o3;
    }
    const mTmp = mat4(), mTmp2 = mat4(), mModel = mat4();
    const nrm3 = new Float32Array(9);

    function drawMesh(mesh, model, albedo, rough, metal, emissive, emissiveCol) {
      const pr = progSolid;
      gl.useProgram(pr.p);
      gl.uniformMatrix4fv(pr.u.uModel, false, model);
      gl.uniformMatrix4fv(pr.u.uViewProj, false, mVP);
      gl.uniformMatrix3fv(pr.u.uNormalMat, false, m4normalMat(nrm3, model));
      gl.uniform3fv(pr.u.uCamPos, eye);
      gl.uniform3fv(pr.u.uLightDir, LIGHT_DIR);
      gl.uniform3fv(pr.u.uLightCol, LIGHT_COL);
      gl.uniform3fv(pr.u.uFillCol, FILL_COL);
      gl.uniform3fv(pr.u.uAmbTop, AMB_TOP);
      gl.uniform3fv(pr.u.uAmbBot, AMB_BOT);
      gl.uniform3fv(pr.u.uRimCol, RIM_COL);
      gl.uniform3fv(pr.u.uBgTop, BG_TOP);
      gl.uniform3fv(pr.u.uBgBot, BG_BOT);
      gl.uniform3fv(pr.u.uAlbedo, albedo);
      gl.uniform3fv(pr.u.uEmissiveCol, emissiveCol || [0, 0, 0]);
      gl.uniform1f(pr.u.uRough, rough);
      gl.uniform1f(pr.u.uMetal, metal);
      gl.uniform1f(pr.u.uEmissive, emissive || 0);
      gl.bindVertexArray(mesh.vao);
      gl.drawElements(gl.TRIANGLES, mesh.count, gl.UNSIGNED_SHORT, 0);
    }

    function drawLines(mesh, alpha) {
      const pr = progLine;
      gl.useProgram(pr.p);
      gl.uniformMatrix4fv(pr.u.uViewProj, false, mVP);
      gl.uniform3fv(pr.u.uCamPos, eye);
      gl.uniform3fv(pr.u.uBgTop, BG_TOP);
      gl.uniform3fv(pr.u.uBgBot, BG_BOT);
      gl.uniform1f(pr.u.uAlpha, alpha);
      gl.bindVertexArray(mesh.vao);
      gl.drawArrays(gl.LINES, 0, mesh.count);
    }

    /* --- frame loop --- */
    const stats = { fps: 0, ms: 0, steps: opt.steps, shadowSteps: opt.shadowSteps, frames: 0 };
    let lastT = performance.now(), acc = 0, accN = 0, lastFrameT = performance.now();
    let running = false;

    function drawFullscreen() {
      gl.bindVertexArray(null);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }

    function render(now) {
      requestAnimationFrame(render);
      if (!running) return;
      resize();
      updateCamera();
      const t0 = performance.now();

      // ---- scene pass ----
      gl.bindFramebuffer(gl.FRAMEBUFFER, rtScene.fb);
      gl.viewport(0, 0, viewW, viewH);
      gl.clearColor(BG_BOT[0], BG_BOT[1], BG_BOT[2], 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

      // volume (raymarching the DNS vorticity field)
      const pv = progVolume;
      gl.useProgram(pv.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_3D, fieldTex);
      gl.uniform1i(pv.u.uField, 0);
      gl.uniformMatrix4fv(pv.u.uInvViewProj, false, mInvVP);
      gl.uniformMatrix4fv(pv.u.uViewProj, false, mVP);
      gl.uniform3fv(pv.u.uCamPos, eye);
      gl.uniform3fv(pv.u.uBoxMin, boxMin);
      gl.uniform3fv(pv.u.uBoxMax, boxMax);
      gl.uniform3f(pv.u.uCell, (boxMax[0] - boxMin[0]) / N, (boxMax[1] - boxMin[1]) / N, (boxMax[2] - boxMin[2]) / N);
      gl.uniform1i(pv.u.uSteps, Math.max(24, Math.round(opt.steps)));
      gl.uniform1i(pv.u.uMode, opt.mode | 0);
      gl.uniform1f(pv.u.uIso, opt.iso);
      gl.uniform1f(pv.u.uIsoLow, opt.isoLow);
      gl.uniform1f(pv.u.uDensity, opt.density);
      gl.uniform1f(pv.u.uShadow, opt.shadow);
      gl.uniform1i(pv.u.uShadowSteps, Math.max(0, Math.round(opt.shadowSteps)));
      gl.uniform1f(pv.u.uEmissive, opt.emissive);
      gl.uniform1f(pv.u.uTime, now * 0.001);
      gl.uniform3fv(pv.u.uLightDir, LIGHT_DIR);
      gl.uniform3fv(pv.u.uLightCol, LIGHT_COL);
      gl.uniform3fv(pv.u.uFillCol, FILL_COL);
      gl.uniform3fv(pv.u.uAmbTop, AMB_TOP);
      gl.uniform3fv(pv.u.uAmbBot, AMB_BOT);
      gl.uniform3fv(pv.u.uRimCol, RIM_COL);
      gl.uniform3fv(pv.u.uColCyc, opt.colCyc);
      gl.uniform3fv(pv.u.uColAnti, opt.colAnti);
      gl.uniform3fv(pv.u.uBgTop, BG_TOP);
      gl.uniform3fv(pv.u.uBgBot, BG_BOT);
      gl.disable(gl.BLEND);
      gl.depthMask(true);
      gl.disable(gl.DEPTH_TEST);
      drawFullscreen();

      // the phase gyroscope (drawn as an X-ray instrument inside the core)
      if (opt.showGyro) {
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        gl.disable(gl.DEPTH_TEST);
        const R = m4fromZ(mTmp, gyro.axis);
        const T = m4translate(mTmp2, gyro.core[0], gyro.core[1], gyro.core[2]);
        m4mul(mModel, T, R);
        drawMesh(gOuter, mModel, [0.72, 0.80, 0.95], 0.28, 0.85, 0.06, [0.25, 0.45, 0.8]);
        m4compose(mTmp, 0, 0, 0, Math.PI / 2, 1);
        m4mul(mTmp2, mModel, mTmp);
        drawMesh(gInner, mTmp2, [0.95, 0.62, 0.35], 0.24, 0.90, 0.05, [0.9, 0.35, 0.1]);
        m4compose(mTmp, 0, 0, 0, gyro.spin, 1);
        m4mul(mTmp2, mModel, mTmp);
        drawMesh(gRotor, mTmp2, [0.90, 0.93, 1.0], 0.16, 0.95, 0.10, [0.35, 0.55, 0.9]);
        drawMesh(gHub, mModel, [1.0, 0.85, 0.55], 0.20, 0.95, 0.35, [1.0, 0.55, 0.15]);
        gl.disable(gl.BLEND);
      }

      // cage, grid and the Coriolis axis
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      if (opt.showCage) drawLines(gCage, 0.55);
      if (opt.showGrid) drawLines(gGrid, 0.32);
      if (opt.showGrid) drawLines(gAxis, 0.75);
      gl.disable(gl.BLEND);

      // tracer streaks (additive, depth-tested against the volume)
      if (opt.showTracers && tracerCount > 0) {
        const pt = progTracer;
        gl.useProgram(pt.p);
        gl.uniformMatrix4fv(pt.u.uViewProj, false, mVP);
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.SRC_ALPHA, gl.ONE);
        gl.enable(gl.DEPTH_TEST);
        gl.depthMask(false);
        gl.bindVertexArray(tracerVAO);
        gl.drawArrays(gl.LINES, 0, tracerCount * 2);
        gl.depthMask(true);
        gl.disable(gl.DEPTH_TEST);
        gl.disable(gl.BLEND);
      }

      // ---- bloom ----
      gl.disable(gl.DEPTH_TEST);
      gl.bindFramebuffer(gl.FRAMEBUFFER, rtBright.fb);
      gl.viewport(0, 0, rtBright.w, rtBright.h);
      gl.useProgram(progBright.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, rtScene.tex);
      gl.uniform1i(progBright.u.uTex, 0);
      gl.uniform1f(progBright.u.uThreshold, opt.bloomThreshold);
      drawFullscreen();

      gl.useProgram(progBlur.p);
      gl.bindFramebuffer(gl.FRAMEBUFFER, rtBlurA.fb);
      gl.bindTexture(gl.TEXTURE_2D, rtBright.tex);
      gl.uniform1i(progBlur.u.uTex, 0);
      gl.uniform2f(progBlur.u.uDir, 1.0 / rtBright.w, 0);
      drawFullscreen();
      gl.bindFramebuffer(gl.FRAMEBUFFER, rtBlurB.fb);
      gl.bindTexture(gl.TEXTURE_2D, rtBlurA.tex);
      gl.uniform2f(progBlur.u.uDir, 0, 1.0 / rtBright.h);
      drawFullscreen();

      // ---- composite (tonemap) ----
      gl.bindFramebuffer(gl.FRAMEBUFFER, rtLdr.fb);
      gl.viewport(0, 0, rtLdr.w, rtLdr.h);
      gl.useProgram(progComposite.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, rtScene.tex);
      gl.uniform1i(progComposite.u.uScene, 0);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, rtBlurB.tex);
      gl.uniform1i(progComposite.u.uBloom, 1);
      gl.uniform1f(progComposite.u.uBloomAmt, opt.bloom);
      gl.uniform1f(progComposite.u.uExposure, opt.exposure);
      gl.uniform1f(progComposite.u.uVignette, opt.vignette);
      drawFullscreen();

      // ---- FXAA to the screen ----
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, viewW, viewH);
      gl.useProgram(progFxaa.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, rtLdr.tex);
      gl.uniform1i(progFxaa.u.uTex, 0);
      gl.uniform2f(progFxaa.u.uTexel, 1.0 / viewW, 1.0 / viewH);
      drawFullscreen();

      // ---- adaptive quality ----
      const wall = now - lastFrameT;
      lastFrameT = now;
      acc += wall; accN++;
      if (acc > 500) {
        stats.ms = acc / accN;
        stats.fps = 1000 / Math.max(stats.ms, 0.001);
        acc = 0; accN = 0;
        if (opt.autoSteps) {
          if (stats.ms > 40) {
            if (opt.steps > 48) opt.steps = Math.max(48, opt.steps - 16);
            else if (opt.shadowSteps > 0) opt.shadowSteps = Math.max(0, opt.shadowSteps - 1);
          } else if (stats.ms < 18) {
            if (opt.shadowSteps < 8) opt.shadowSteps = Math.min(8, opt.shadowSteps + 1);
            else if (opt.steps < 256) opt.steps = Math.min(256, opt.steps + 8);
          }
          stats.steps = opt.steps;
          stats.shadowSteps = opt.shadowSteps;
        }
      }
      stats.frames++;
    }

    /* --- input --- */
    let dragging = false, lastX = 0, lastY = 0;
    canvas.addEventListener('pointerdown', (e) => {
      dragging = true; lastX = e.clientX; lastY = e.clientY;
      canvas.setPointerCapture && canvas.setPointerCapture(e.pointerId);
    });
    window.addEventListener('pointerup', () => { dragging = false; });
    window.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      const dx = e.clientX - lastX, dy = e.clientY - lastY;
      lastX = e.clientX; lastY = e.clientY;
      cam.yaw += dx * 0.006;
      cam.pitch = Math.max(-1.45, Math.min(1.45, cam.pitch + dy * 0.006));
    });
    canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      cam.dist = Math.max(3.0, Math.min(40.0, cam.dist * (1 + Math.sign(e.deltaY) * 0.08)));
    }, { passive: false });

    /* --- public API --- */
    const api = {
      gl: gl,
      stats: stats,
      camera: cam,
      gyro: gyro,
      options: opt,
      setField: setField,
      sampleField: sampleFieldCPU,
      getFieldMax: function () { return fieldMax; },
      setTracers: setTracers,
      setOption: function (k, v) { opt[k] = v; },
      setCore: function (x, y, z) { gyro.core[0] = x; gyro.core[1] = y; gyro.core[2] = z; },
      setAxis: function (a) { gyro.axis[0] = a[0]; gyro.axis[1] = a[1]; gyro.axis[2] = a[2]; },
      addSpin: function (d) { gyro.spin += d; },
      cameraPreset: function (name) {
        if (name === 'iso') { cam.yaw = -0.62; cam.pitch = 0.50; cam.dist = 11.0; }
        else if (name === 'top') { cam.yaw = 0.0; cam.pitch = 1.45; cam.dist = 10.0; }
        else if (name === 'side') { cam.yaw = 0.0; cam.pitch = 0.08; cam.dist = 10.5; }
        else if (name === 'core') { cam.yaw = -0.9; cam.pitch = 0.25; cam.dist = 6.0; }
      },
      start: function () { if (!running) { running = true; requestAnimationFrame(render); } },
      stop: function () { running = false; },
    };
    requestAnimationFrame(render);
    return api;
  }

  global.NSB_LAB3D = { create: createEngine, toHalf: toHalf };

})(typeof window !== 'undefined' ? window : this);
