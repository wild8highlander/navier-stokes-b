/**
 * The hero scene (advisor point 5): a quiet WebGL background behind the
 * first screen — the same stack of triads, drawn as soft wireframe glass,
 * rotating slowly with a drift. No neon: the palette is the tokens', the
 * motion is a few degrees per second, and it collapses to a single still
 * frame under prefers-reduced-motion. Falls back to a calm gradient when
 * WebGL is unavailable.
 */

import { useEffect, useRef, useState, type ReactNode } from "react";
import { paletteOf, hexToRgb, type ThemeName } from "@/lib/palette.ts";
import { useReducedMotion } from "@/lib/motion.ts";

/* minimal mat4 helpers (column-major, WebGL convention) */
function mat4Perspective(fovY: number, aspect: number, near: number, far: number): Float32Array {
  const f = 1 / Math.tan(fovY / 2);
  const nf = 1 / (near - far);
  return new Float32Array([
    f / aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (far + near) * nf, -1,
    0, 0, 2 * far * near * nf, 0,
  ]);
}
function mat4Multiply(a: Float32Array, b: Float32Array): Float32Array {
  const out = new Float32Array(16);
  for (let c = 0; c < 4; c++) {
    for (let r = 0; r < 4; r++) {
      out[c * 4 + r] = a[r]! * b[c * 4]! + a[4 + r]! * b[c * 4 + 1]! + a[8 + r]! * b[c * 4 + 2]! + a[12 + r]! * b[c * 4 + 3]!;
    }
  }
  return out;
}
function mat4RotY(t: number): Float32Array {
  const c = Math.cos(t);
  const s = Math.sin(t);
  return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]);
}
function mat4RotX(t: number): Float32Array {
  const c = Math.cos(t);
  const s = Math.sin(t);
  return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]);
}
function mat4Translate(x: number, y: number, z: number): Float32Array {
  return new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]);
}

const VERT = `
attribute vec3 aPos;
attribute vec3 aCol;
uniform mat4 uMVP;
varying vec3 vCol;
void main() {
  gl_Position = uMVP * vec4(aPos, 1.0);
  vCol = aCol;
}
`;
const FRAG = `
precision mediump float;
varying vec3 vCol;
uniform float uAlpha;
void main() {
  gl_FragColor = vec4(vCol, uAlpha);
}
`;

type Geo = { pos: Float32Array; col: Float32Array; triCount: number; lineCount: number };

/** The stack of triads as one interleaved geometry: fills + line loops. */
function buildGeometry(tintLow: [number, number, number], tintHigh: [number, number, number], levels = 9): Geo {
  const pos: number[] = [];
  const col: number[] = [];
  const mix = (f: number): [number, number, number] => [
    tintLow[0]! + (tintHigh[0]! - tintLow[0]!) * f,
    tintLow[1]! + (tintHigh[1]! - tintLow[1]!) * f,
    tintLow[2]! + (tintHigh[2]! - tintLow[2]!) * f,
  ];
  // the glass fills: one triangle per level
  let triCount = 0;
  for (let i = 0; i < levels; i++) {
    const s = i / (levels - 1);
    const y = -1.15 + s * 2.3;
    const r = 0.95 - s * 0.5;
    const tint = mix(s);
    for (let k = 0; k < 3; k++) {
      const a = -Math.PI / 2 + (k * 2 * Math.PI) / 3;
      pos.push(Math.cos(a) * r, y, Math.sin(a) * r);
      col.push(...tint);
    }
    triCount += 1;
  }
  // the wireframes: three vertices per level (drawn as LINE_LOOP)
  let lineCount = 0;
  for (let i = 0; i < levels; i++) {
    const s = i / (levels - 1);
    const y = -1.15 + s * 2.3;
    const r = 0.95 - s * 0.5;
    const tint = mix(Math.min(1, s + 0.25));
    for (let k = 0; k < 3; k++) {
      const a = -Math.PI / 2 + (k * 2 * Math.PI) / 3;
      pos.push(Math.cos(a) * r, y, Math.sin(a) * r);
      col.push(...tint);
    }
    lineCount += 3;
  }
  return { pos: new Float32Array(pos), col: new Float32Array(col), triCount, lineCount };
}

export function HeroScene({ theme }: { theme: ThemeName }): ReactNode {
  const reduce = useReducedMotion();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [webglFail, setWebglFail] = useState(false);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const gl = canvas.getContext("webgl", { antialias: true, alpha: true, premultipliedAlpha: true });
    if (!gl) {
      setWebglFail(true);
      return;
    }
    setWebglFail(false);
    const p = paletteOf(theme);

    const compile = (type: number, src: string) => {
      const sh = gl.createShader(type)!;
      gl.shaderSource(sh, src);
      gl.compileShader(sh);
      return sh;
    };
    const prog = gl.createProgram()!;
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(prog);
    gl.useProgram(prog);

    const tintLow = hexToRgb(theme === "paper" ? "#93aebf" : "#6f8ba0");
    const tintHigh = hexToRgb(theme === "paper" ? "#c09a63" : "#c9a26b");
    const geo = buildGeometry(tintLow, tintHigh);

    const posBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
    gl.bufferData(gl.ARRAY_BUFFER, geo.pos, gl.STATIC_DRAW);
    const colBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, colBuf);
    gl.bufferData(gl.ARRAY_BUFFER, geo.col, gl.STATIC_DRAW);

    const aPos = gl.getAttribLocation(prog, "aPos");
    const aCol = gl.getAttribLocation(prog, "aCol");
    const uMVP = gl.getUniformLocation(prog, "uMVP");
    const uAlpha = gl.getUniformLocation(prog, "uAlpha");

    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE);
    gl.clearColor(
      p.bg ? parseInt(p.bg.slice(1, 3), 16) / 255 : 0.06,
      parseInt(p.bg.slice(3, 5), 16) / 255,
      parseInt(p.bg.slice(5, 7), 16) / 255,
      0,
    );
    gl.clearColor(0, 0, 0, 0);

    const resize = () => {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const w = Math.round(canvas.clientWidth * dpr);
      const h = Math.round(canvas.clientHeight * dpr);
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w;
        canvas.height = h;
      }
    };
    resize();

    let raf = 0;
    let stopped = false;
    const t0 = performance.now();

    const draw = (now: number) => {
      if (stopped) return;
      resize();
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clear(gl.COLOR_BUFFER_BIT);
      const phase = reduce ? 1.15 : (now - t0) / 1000;
      const aspect = canvas.width / Math.max(1, canvas.height);
      const proj = mat4Perspective(0.62, aspect, 0.1, 30);
      const view = mat4Multiply(mat4Translate(0, 0.06, -5.4), mat4RotX(0.42));
      const yawGlobal = reduce ? 0.7 : 0.7 + phase * 0.02; // the slow drift
      const model = mat4RotY(yawGlobal);
      const mvp = mat4Multiply(proj, mat4Multiply(view, model));
      gl.uniformMatrix4fv(uMVP, false, mvp);

      gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
      gl.enableVertexAttribArray(aPos);
      gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, colBuf);
      gl.enableVertexAttribArray(aCol);
      gl.vertexAttribPointer(aCol, 3, gl.FLOAT, false, 0, 0);

      // glass fills
      gl.uniform1f(uAlpha, 0.08);
      gl.drawArrays(gl.TRIANGLES, 0, geo.triCount * 3);
      // wireframes, spinning slightly out of phase per level (the twist)
      gl.uniform1f(uAlpha, 0.5);
      gl.drawArrays(gl.LINE_LOOP, geo.triCount * 3, geo.lineCount);

      if (!reduce && !document.hidden) raf = requestAnimationFrame(draw);
    };
    raf = requestAnimationFrame(draw);
    const onVis = () => {
      if (!document.hidden && !reduce && !stopped) {
        cancelAnimationFrame(raf);
        raf = requestAnimationFrame(draw);
      }
    };
    document.addEventListener("visibilitychange", onVis);
    return () => {
      stopped = true;
      cancelAnimationFrame(raf);
      document.removeEventListener("visibilitychange", onVis);
    };
  }, [theme, reduce]);

  if (webglFail) {
    // the calm gradient fallback
    return (
      <div
        className="pointer-events-none absolute inset-0"
        aria-hidden
        style={{
          background:
            "radial-gradient(90% 70% at 70% 10%, color-mix(in srgb, var(--color-amber) 7%, transparent) 0%, transparent 55%), radial-gradient(80% 80% at 20% 90%, color-mix(in srgb, var(--color-raw) 9%, transparent) 0%, transparent 60%)",
        }}
      />
    );
  }

  return (
    <canvas
      ref={canvasRef}
      className="pointer-events-none absolute inset-0 h-full w-full"
      aria-hidden
      style={{ opacity: 0.9 }}
    />
  );
}
