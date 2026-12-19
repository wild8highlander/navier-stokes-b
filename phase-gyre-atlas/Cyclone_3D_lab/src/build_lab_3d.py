#!/usr/bin/env python3
"""Build standalone offline interactive 3D laboratory (lab_3d/index.html).

Zero CDN, zero external requests, zero build step.
Embeds real DNS metrics and time series from data/dns_summary.json.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
LAB_DIR = os.path.join(ROOT, "lab_3d")
os.makedirs(LAB_DIR, exist_ok=True)

with open(os.path.join(DATA_DIR, "dns_summary.json"), "r", encoding="utf-8") as f:
    SUMMARY = json.load(f)

# Compact embedded DNS payload for sparklines & metrics
embedded = {}
for r in SUMMARY["runs"]:
    key = f"{r['Ro']:.2f}_{r['mode']}"
    ts = r["timeseries"]
    # Subsample every 2 steps (81 points) to keep HTML compact
    embedded[key] = {
        "Ro": r["Ro"],
        "Re": r["Re"],
        "f_star": r["f_star"],
        "mode": r["mode"],
        "Omega_peak": r["Omega_peak"],
        "dOmega_pct": r["dOmega_pct"],
        "wmax_peak": r["wmax_peak"],
        "dwmax_pct": r["dwmax_pct"],
        "I_BKM": r["I_BKM"],
        "dIBKM_pct": r["dIBKM_pct"],
        "asym_peak": r["asym_peak"],
        "R_eps": r["R_eps"],
        "t": ts["t"][::2],
        "Omega": ts["Omega"][::2],
        "I_BKM_t": ts["I_BKM"][::2],
        "cyc": ts["cyc"][::2],
        "anti": ts["anti"][::2],
    }

data_json = json.dumps(embedded, ensure_ascii=False)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>3D Лаборатория: Циклон — Антициклон &amp; Фазовый гироскоп (BKM)</title>
<style>
  :root {
    --bg: #070d1a;
    --panel: #0e172a;
    --border: #1f3050;
    --text: #e6eefc;
    --muted: #8fa5c8;
    --cyclone: #ff6b4a;
    --anti: #38bdf8;
    --pulse: #34d399;
    --amber: #fbbf24;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100%; width: 100%;
    background: var(--bg); color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    overflow: hidden;
  }
  .app {
    display: grid;
    grid-template-columns: 330px 1fr;
    height: 100vh;
    width: 100vw;
  }
  @media (max-width: 820px) {
    .app { grid-template-columns: 1fr; grid-template-rows: 52vh 1fr; }
    aside { order: 2; border-right: none; border-top: 1px solid var(--border); }
    main { order: 1; }
  }
  aside {
    background: var(--panel);
    border-right: 1px solid var(--border);
    padding: 16px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .title h1 { font-size: 16px; margin: 0 0 4px; font-weight: 600; color: #f8fafc; }
  .title p { font-size: 12px; margin: 0; color: var(--muted); line-height: 1.4; }
  .group {
    border-top: 1px solid var(--border);
    padding-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }
  .group-title {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--muted);
    font-weight: 600;
  }
  .ctrl-row { display: flex; flex-direction: column; gap: 3px; }
  .ctrl-head {
    display: flex; justify-content: space-between; font-size: 12.5px;
  }
  .ctrl-head span.val { font-variant-numeric: tabular-nums; color: #bae6fd; font-weight: 600; }
  input[type=range] {
    width: 100%; accent-color: var(--anti); cursor: pointer;
  }
  .btn-row { display: flex; flex-wrap: wrap; gap: 6px; }
  button {
    background: #16233d; color: var(--text); border: 1px solid #29406b;
    border-radius: 6px; padding: 5px 9px; font-size: 12px; cursor: pointer;
    transition: background 0.15s;
  }
  button:hover { background: #1e3154; }
  button.active { background: #1e3a5f; border-color: var(--anti); color: #fff; }
  .toggles { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 12px; }
  .toggles label { display: flex; align-items: center; gap: 5px; cursor: pointer; color: #cbd5e1; }
  .metrics {
    display: grid; grid-template-columns: 1fr 1fr; gap: 7px;
  }
  .metric-box {
    background: #091122; border: 1px solid var(--border); border-radius: 7px; padding: 7px 9px;
  }
  .metric-box .k { font-size: 10.5px; color: var(--muted); }
  .metric-box .v { font-size: 14px; font-weight: 600; font-variant-numeric: tabular-nums; margin-top: 2px; }
  .spark-wrap {
    background: #091122; border: 1px solid var(--border); border-radius: 7px; padding: 8px;
  }
  .spark-label { font-size: 11px; color: var(--muted); margin-bottom: 4px; display: flex; justify-content: space-between; }
  main { position: relative; background: radial-gradient(circle at 50% 45%, #10203d 0%, #070d1a 72%); overflow: hidden; }
  canvas#scene { width: 100%; height: 100%; display: block; cursor: grab; }
  canvas#scene:active { cursor: grabbing; }
  .hud {
    position: absolute; top: 12px; left: 14px; right: 14px;
    display: flex; justify-content: space-between; align-items: flex-start; pointer-events: none;
    gap: 10px; flex-wrap: wrap;
  }
  .badge {
    background: rgba(9, 17, 34, 0.82); border: 1px solid var(--border);
    border-radius: 8px; padding: 7px 11px; font-size: 12px; color: #dbeafe;
    backdrop-filter: blur(4px);
  }
  .legend-dot {
    display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 5px; vertical-align: middle;
  }
</style>
</head>
<body>
<div class="app">
  <aside>
    <div class="title">
      <h1>Циклон — Антициклон 3D</h1>
      <p>Автономная офлайн-лаборатория вращающихся потоков (f-плоскость, Кориолис f* = 1/Ro, фазовый гироскоп БКМ).</p>
    </div>

    <div class="group">
      <div class="group-title">Режим DNS (встроенные данные)</div>
      <div class="btn-row" id="roBtns">
        <button data-ro="0.25">Ro = 0.25</button>
        <button data-ro="0.60" class="active">Ro = 0.60</button>
        <button data-ro="1.50">Ro = 1.50</button>
      </div>
      <div class="btn-row" id="modeBtns">
        <button data-mode="ctrl">ctrl</button>
        <button data-mode="const_bkm">const_bkm</button>
        <button data-mode="pulsed_bkm" class="active">pulsed_bkm</button>
      </div>
    </div>

    <div class="group">
      <div class="group-title">Параметры 3D модели</div>
      <div class="ctrl-row">
        <div class="ctrl-head"><span>Время t*</span><span class="val" id="vTime">1.40</span></div>
        <input type="range" id="sTime" min="0" max="4" step="0.05" value="1.40">
      </div>
      <div class="ctrl-row">
        <div class="ctrl-head"><span>Скорость воспроизведения</span><span class="val" id="vSpeed">1.0×</span></div>
        <input type="range" id="sSpeed" min="0" max="2.5" step="0.1" value="1.0">
      </div>
      <div class="ctrl-row">
        <div class="ctrl-head"><span>Кориолис f* (1/Ro)</span><span class="val" id="vCor">1.67</span></div>
        <input type="range" id="sCor" min="0.5" max="4.5" step="0.05" value="1.67">
      </div>
      <div class="ctrl-row">
        <div class="ctrl-head"><span>Асимметрия циклон/антициклон</span><span class="val" id="vRatio">1.22×</span></div>
        <input type="range" id="sRatio" min="0.8" max="2.2" step="0.02" value="1.22">
      </div>
      <div class="ctrl-row">
        <div class="ctrl-head"><span>Тормоз фазового гироскопа g</span><span class="val" id="vG">1.00</span></div>
        <input type="range" id="sG" min="0" max="1.5" step="0.05" value="1.00">
      </div>
      <div class="ctrl-row">
        <div class="ctrl-head"><span>Угол отклонения от оси e₂</span><span class="val" id="vAngle">35°</span></div>
        <input type="range" id="sAngle" min="0" max="90" step="1" value="35">
      </div>
      <div class="ctrl-row">
        <div class="ctrl-head"><span>Порог активации C_BKM</span><span class="val" id="vCbkm">3.2</span></div>
        <input type="range" id="sCbkm" min="1.5" max="8.0" step="0.1" value="3.2">
      </div>
    </div>

    <div class="group">
      <div class="group-title">Слои и камера</div>
      <div class="toggles">
        <label><input type="checkbox" id="tCores" checked> Ядра ζ+ / ζ−</label>
        <label><input type="checkbox" id="tStreams" checked> Потоки ветра</label>
        <label><input type="checkbox" id="tAxis" checked> Ось Кориолиса</label>
        <label><input type="checkbox" id="tCompare" checked> Сравнить с ctrl</label>
      </div>
      <div class="btn-row">
        <button id="btnPlay">Пауза</button>
        <button id="camIso">Изометрия</button>
        <button id="camTop">Вид сверху</button>
        <button id="camSide">Сбоку</button>
      </div>
    </div>

    <div class="group">
      <div class="group-title">Реальные метрики DNS</div>
      <div class="metrics">
        <div class="metric-box"><div class="k">Ω_peak</div><div class="v" id="mOmega">—</div></div>
        <div class="metric-box"><div class="k">I_BKM</div><div class="v" id="mIbkm">—</div></div>
        <div class="metric-box"><div class="k">||ω||∞ пик</div><div class="v" id="mWmax">—</div></div>
        <div class="metric-box"><div class="k">R_ε / Асимм.</div><div class="v" id="mReps">—</div></div>
      </div>
      <div class="spark-wrap">
        <div class="spark-label"><span>Энстрофия Ω(t)</span><span style="color:#ff6b4a">ctrl</span> vs <span style="color:#34d399" id="sparkModeLbl">pulsed_bkm</span></div>
        <svg id="sparkOmega" viewBox="0 0 280 68" width="100%" height="68"></svg>
      </div>
      <div class="spark-wrap">
        <div class="spark-label"><span>Интеграл БКМ I_BKM(t)</span><span>t* ∈ [0, 4]</span></div>
        <svg id="sparkIbkm" viewBox="0 0 280 68" width="100%" height="68"></svg>
      </div>
    </div>
  </aside>

  <main>
    <canvas id="scene"></canvas>
    <div class="hud">
      <div class="badge">
        <span class="legend-dot" style="background:var(--cyclone)"></span>Циклон (ζ &gt; 0, CCW) &nbsp;&nbsp;
        <span class="legend-dot" style="background:var(--anti)"></span>Антициклон (ζ &lt; 0, CW)
      </div>
      <div class="badge" id="hudStatus">Потяните мышью для вращения 3D-сцены</div>
    </div>
  </main>
</div>

<script>
const DNS = __DNS_DATA__;

const state = {
  ro: "0.60",
  mode: "pulsed_bkm",
  t: 1.40,
  speed: 1.0,
  playing: true,
  coriolis: 1.67,
  ratio: 1.22,
  g: 1.0,
  angleDeg: 35,
  cbkm: 3.2,
  showCores: true,
  showStreams: true,
  showAxis: true,
  showCompare: true,
  yaw: -0.62,
  pitch: 0.48,
  dragging: false,
  lastX: 0,
  lastY: 0,
};

// DOM references
const canvas = document.getElementById("scene");
const ctx = canvas.getContext("2d");

function resize() {
  const rect = canvas.parentElement.getBoundingClientRect();
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.max(300, Math.floor(rect.width * dpr));
  canvas.height = Math.max(300, Math.floor(rect.height * dpr));
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
window.addEventListener("resize", resize);
resize();

// Controls binding
document.querySelectorAll("#roBtns button").forEach(b => {
  b.addEventListener("click", () => {
    document.querySelectorAll("#roBtns button").forEach(x => x.classList.remove("active"));
    b.classList.add("active");
    state.ro = b.dataset.ro;
    const f = (1.0 / parseFloat(state.ro));
    state.coriolis = Number(f.toFixed(2));
    document.getElementById("sCor").value = state.coriolis;
    document.getElementById("vCor").textContent = state.coriolis.toFixed(2);
    updateMetricsAndSparks();
  });
});

document.querySelectorAll("#modeBtns button").forEach(b => {
  b.addEventListener("click", () => {
    document.querySelectorAll("#modeBtns button").forEach(x => x.classList.remove("active"));
    b.classList.add("active");
    state.mode = b.dataset.mode;
    state.g = state.mode === "ctrl" ? 0.0 : 1.0;
    document.getElementById("sG").value = state.g;
    document.getElementById("vG").textContent = state.g.toFixed(2);
    updateMetricsAndSparks();
  });
});

function bindSlider(id, valId, fmt, key) {
  const el = document.getElementById(id);
  el.addEventListener("input", () => {
    state[key] = parseFloat(el.value);
    document.getElementById(valId).textContent = fmt(state[key]);
    if (key === "t") updateSparkCursor();
  });
}
bindSlider("sTime", "vTime", v => v.toFixed(2), "t");
bindSlider("sSpeed", "vSpeed", v => v.toFixed(1) + "×", "speed");
bindSlider("sCor", "vCor", v => v.toFixed(2), "coriolis");
bindSlider("sRatio", "vRatio", v => v.toFixed(2) + "×", "ratio");
bindSlider("sG", "vG", v => v.toFixed(2), "g");
bindSlider("sAngle", "vAngle", v => Math.round(v) + "°", "angleDeg");
bindSlider("sCbkm", "vCbkm", v => v.toFixed(1), "cbkm");

document.getElementById("tCores").addEventListener("change", e => state.showCores = e.target.checked);
document.getElementById("tStreams").addEventListener("change", e => state.showStreams = e.target.checked);
document.getElementById("tAxis").addEventListener("change", e => state.showAxis = e.target.checked);
document.getElementById("tCompare").addEventListener("change", e => { state.showCompare = e.target.checked; updateMetricsAndSparks(); });

document.getElementById("btnPlay").addEventListener("click", e => {
  state.playing = !state.playing;
  e.target.textContent = state.playing ? "Пауза" : "Старт";
});
document.getElementById("camIso").addEventListener("click", () => { state.yaw = -0.62; state.pitch = 0.48; });
document.getElementById("camTop").addEventListener("click", () => { state.yaw = 0.0; state.pitch = 1.42; });
document.getElementById("camSide").addEventListener("click", () => { state.yaw = 0.0; state.pitch = 0.12; });

// Drag to orbit
canvas.addEventListener("pointerdown", e => {
  state.dragging = true; state.lastX = e.clientX; state.lastY = e.clientY;
});
window.addEventListener("pointerup", () => state.dragging = false);
window.addEventListener("pointermove", e => {
  if (!state.dragging) return;
  const dx = e.clientX - state.lastX;
  const dy = e.clientY - state.lastY;
  state.lastX = e.clientX; state.lastY = e.clientY;
  state.yaw += dx * 0.008;
  state.pitch = Math.max(0.05, Math.min(1.5, state.pitch + dy * 0.008));
});

function buildPolyline(ts, vals, maxV, color, dash="") {
  const W = 280, H = 68, pad = 6;
  const pts = ts.map((t, i) => {
    const x = pad + (t / 4.0) * (W - 2 * pad);
    const y = H - pad - (vals[i] / maxV) * (H - 2 * pad);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  return `<polyline fill="none" stroke="${color}" stroke-width="2" stroke-dasharray="${dash}" points="${pts}"/>`;
}

function updateMetricsAndSparks() {
  const r = DNS[`${state.ro}_${state.mode}`];
  const rc = DNS[`${state.ro}_ctrl`];
  document.getElementById("mOmega").textContent = `${r.Omega_peak.toFixed(2)} (${r.dOmega_pct >= 0 ? "+" : ""}${r.dOmega_pct.toFixed(0)}%)`;
  document.getElementById("mIbkm").textContent = `${r.I_BKM.toFixed(1)} (${r.dIBKM_pct >= 0 ? "+" : ""}${r.dIBKM_pct.toFixed(0)}%)`;
  document.getElementById("mWmax").textContent = `${r.wmax_peak.toFixed(1)}`;
  document.getElementById("mReps").textContent = `${r.R_eps.toFixed(1)}× / ${r.asym_peak.toFixed(2)}`;
  const modeColor = state.mode === "ctrl" ? "#ff6b4a" : (state.mode === "const_bkm" ? "#38bdf8" : "#34d399");
  const lbl = document.getElementById("sparkModeLbl");
  lbl.textContent = state.mode;
  lbl.style.color = modeColor;

  const maxOm = Math.max(...rc.Omega, ...r.Omega) * 1.1;
  const maxBk = Math.max(...rc.I_BKM_t, ...r.I_BKM_t) * 1.1;
  const curX = 6 + (state.t / 4.0) * (280 - 12);

  let sOm = `<rect x="${(6 + 0.75/4*268).toFixed(1)}" y="4" width="${((2.15-0.75)/4*268).toFixed(1)}" height="60" fill="rgba(52,211,153,0.10)"/>`;
  if (state.showCompare && state.mode !== "ctrl") sOm += buildPolyline(rc.t, rc.Omega, maxOm, "#ff6b4a", "4,3");
  sOm += buildPolyline(r.t, r.Omega, maxOm, modeColor);
  sOm += `<line id="curOm" x1="${curX}" y1="2" x2="${curX}" y2="66" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="2,2"/>`;
  document.getElementById("sparkOmega").innerHTML = sOm;

  let sBk = `<rect x="${(6 + 0.75/4*268).toFixed(1)}" y="4" width="${((2.15-0.75)/4*268).toFixed(1)}" height="60" fill="rgba(52,211,153,0.10)"/>`;
  if (state.showCompare && state.mode !== "ctrl") sBk += buildPolyline(rc.t, rc.I_BKM_t, maxBk, "#ff6b4a", "4,3");
  sBk += buildPolyline(r.t, r.I_BKM_t, maxBk, modeColor);
  sBk += `<line id="curBk" x1="${curX}" y1="2" x2="${curX}" y2="66" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="2,2"/>`;
  document.getElementById("sparkIbkm").innerHTML = sBk;
}

function updateSparkCursor() {
  const curX = 6 + (state.t / 4.0) * (280 - 12);
  const c1 = document.getElementById("curOm");
  const c2 = document.getElementById("curBk");
  if (c1) { c1.setAttribute("x1", curX); c1.setAttribute("x2", curX); }
  if (c2) { c2.setAttribute("x1", curX); c2.setAttribute("x2", curX); }
}

updateMetricsAndSparks();

// Pre-seeded streamline particles around Cyclone (left) and Anticyclone (right)
const PARTICLES = [];
for (let i = 0; i < 420; i++) {
  const isCyc = i < 230;
  PARTICLES.push({
    isCyc,
    r: 0.25 + Math.random() * 1.15,
    theta: Math.random() * Math.PI * 2,
    z: -1.15 + Math.random() * 2.3,
    spd: (0.65 + Math.random() * 0.75),
  });
}

function project(x, y, z, w, h) {
  const cy = Math.cos(state.yaw), sy = Math.sin(state.yaw);
  const cp = Math.cos(state.pitch), sp = Math.sin(state.pitch);
  const x1 = x * cy - y * sy;
  const y1 = x * sy + y * cy;
  const z2 = z * cp - y1 * sp;
  const y2 = z * sp + y1 * cp;
  const scale = Math.min(w, h) * 0.24;
  const persp = 4.6 / (4.6 - y2 * 0.55);
  return { sx: w * 0.5 + x1 * scale * persp, sy: h * 0.52 - z2 * scale * persp, depth: y2, s: persp };
}

let lastFrame = performance.now();
function draw(now) {
  const dt = Math.min(0.05, (now - lastFrame) / 1000);
  lastFrame = now;
  if (state.playing && state.speed > 0) {
    state.t += dt * 0.45 * state.speed;
    if (state.t > 4.0) state.t = 0.0;
    document.getElementById("sTime").value = state.t.toFixed(2);
    document.getElementById("vTime").textContent = state.t.toFixed(2);
    updateSparkCursor();
  }
  if (!state.dragging) {
    state.yaw += dt * 0.08 * Math.max(0.2, state.speed * 0.5);
  }

  const rect = canvas.parentElement.getBoundingClientRect();
  const w = rect.width, h = rect.height;
  ctx.clearRect(0, 0, w, h);

  // Subtle base box grid at z = -1.25
  ctx.strokeStyle = "rgba(71, 107, 165, 0.25)";
  ctx.lineWidth = 1;
  for (let g = -2; g <= 2; g += 0.5) {
    const a = project(g, -1.6, -1.25, w, h);
    const b = project(g, 1.6, -1.25, w, h);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
  }
  for (let g = -1.5; g <= 1.5; g += 0.5) {
    const a = project(-2.0, g, -1.25, w, h);
    const b = project(2.0, g, -1.25, w, h);
    ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
  }

  // Active brake suppression factor
  const inWindow = (state.mode === "const_bkm") || (state.mode === "pulsed_bkm" && state.t >= 0.75 && state.t <= 2.15);
  const gActive = inWindow ? state.g : 0.0;
  const brakeFactor = 1.0 - Math.min(0.65, 0.45 * gActive * Math.max(0.3, 4.0 / (state.cbkm + 1.0)));
  const tilt = 0.26 * Math.sin(state.t * 1.1) * (1.0 / Math.max(0.8, state.coriolis * 0.6));
  const deflRad = state.angleDeg * Math.PI / 180.0 * gActive;

  // Coriolis axis
  if (state.showAxis) {
    const a0 = project(0, 0, -1.35, w, h);
    const a1 = project(0, 0, 1.45, w, h);
    ctx.strokeStyle = "rgba(186, 230, 253, 0.45)";
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(a0.sx, a0.sy); ctx.lineTo(a1.sx, a1.sy); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "#bae6fd";
    ctx.font = "11px sans-serif";
    ctx.fillText(`f* = ${state.coriolis.toFixed(2)}`, a1.sx + 6, a1.sy + 4);
  }

  // Render Vortex Core Rings (Cyclone warm amber/crimson, Anticyclone cool cyan)
  if (state.showCores) {
    const drawCore = (cx, cy, sign, colorRGB, radiusBase, intensity) => {
      for (let z = -1.1; z <= 1.1; z += 0.22) {
        const tx = cx + sign * tilt * Math.sin(z * 1.2) + Math.sin(deflRad) * 0.18 * z;
        const ty = cy + 0.12 * Math.cos(z + state.t);
        const r = radiusBase * (0.68 + 0.28 * (1 - Math.abs(z) / 1.3)) * (0.8 + 0.25 * brakeFactor);
        ctx.beginPath();
        const segs = 28;
        for (let k = 0; k <= segs; k++) {
          const ang = (k / segs) * Math.PI * 2;
          const p = project(tx + r * Math.cos(ang), ty + r * Math.sin(ang), z, w, h);
          if (k === 0) ctx.moveTo(p.sx, p.sy); else ctx.lineTo(p.sx, p.sy);
        }
        const alpha = (0.22 + 0.34 * intensity * brakeFactor) * (1 - Math.abs(z) / 1.9);
        ctx.strokeStyle = `rgba(${colorRGB}, ${alpha.toFixed(3)})`;
        ctx.lineWidth = 1.6 + intensity * 1.2 * brakeFactor;
        ctx.stroke();
      }
    };
    drawCore(-0.98, 0.0, +1, "255, 110, 72", 0.56, Math.min(1.4, state.ratio * 0.9));
    drawCore(+0.98, 0.0, -1, "56, 189, 248", 0.72, 0.85);
  }

  // Render Spiraling Wind Streamlines
  if (state.showStreams) {
    const drawItems = [];
    for (const pt of PARTICLES) {
      const sign = pt.isCyc ? +1 : -1;
      const cx = pt.isCyc ? -0.98 : +0.98;
      const spin = (pt.isCyc ? state.ratio : 1.0) * (1.2 / (pt.r + 0.35)) * brakeFactor;
      const ang = pt.theta + sign * spin * state.t * pt.spd * 1.6;
      const tx = cx + sign * tilt * Math.sin(pt.z * 1.2) + Math.sin(deflRad) * 0.16 * pt.z;
      const rNow = pt.r * (pt.isCyc ? 0.82 : 1.05) * (0.94 + 0.06 * Math.sin(state.t * 2 + pt.z));
      const x = tx + rNow * Math.cos(ang);
      const y = rNow * Math.sin(ang);
      const p0 = project(x, y, pt.z, w, h);
      const ang2 = ang - sign * 0.18;
      const p1 = project(tx + rNow * Math.cos(ang2), rNow * Math.sin(ang2), pt.z - sign * 0.04, w, h);
      drawItems.push({ p0, p1, isCyc: pt.isCyc, depth: p0.depth });
    }
    drawItems.sort((a, b) => a.depth - b.depth);
    for (const it of drawItems) {
      const alpha = Math.max(0.18, Math.min(0.85, 0.52 + it.depth * 0.15));
      ctx.strokeStyle = it.isCyc
        ? `rgba(255, 130, 74, ${alpha.toFixed(2)})`
        : `rgba(56, 189, 248, ${alpha.toFixed(2)})`;
      ctx.lineWidth = it.isCyc ? 1.5 : 1.3;
      ctx.beginPath();
      ctx.moveTo(it.p0.sx, it.p0.sy);
      ctx.lineTo(it.p1.sx, it.p1.sy);
      ctx.stroke();
    }
  }

  document.getElementById("hudStatus").textContent =
    `Ro = ${state.ro} | Режим: ${state.mode} | t* = ${state.t.toFixed(2)} | ${inWindow ? "Тормоз АКТИВЕН" : "Свободная эволюция"}`;

  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script>
</body>
</html>
"""

html_out = HTML_TEMPLATE.replace("__DNS_DATA__", data_json)
out_path = os.path.join(LAB_DIR, "index.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html_out)

print(f"Generated standalone 3D lab: {out_path} ({os.path.getsize(out_path)/1024:.1f} KB)")
