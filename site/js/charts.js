/* ============================================================
   charts — a small, dependency-free canvas chart engine
   Line / area / bar / stacked bar, log axes, HiDPI aware,
   theme-aware colours read live from the CSS custom properties.
   ============================================================ */

import { sci } from './util.js';

const PALETTE = ['--teal', '--cyan', '--violet', '--amber', '--rose', '--lime', '--blue'];

export function themeColor(name, fallback = '#2dd4bf') {
  if (!name) return fallback;
  const raw = name.startsWith('--') ? name : `--${name}`;
  const v = getComputedStyle(document.documentElement).getPropertyValue(raw).trim();
  return v || fallback;
}

export function palette(i) { return themeColor(PALETTE[i % PALETTE.length]); }

function niceTicks(lo, hi, count = 5) {
  if (!(hi > lo)) { hi = lo + 1; }
  const span = hi - lo;
  const raw = span / count;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / mag;
  const step = (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * mag;
  const start = Math.ceil(lo / step) * step;
  const out = [];
  for (let v = start; v <= hi + step * 1e-9; v += step) out.push(Number(v.toPrecision(12)));
  return out;
}

function logTicks(lo, hi) {
  const out = [];
  const a = Math.floor(Math.log10(lo));
  const b = Math.ceil(Math.log10(hi));
  for (let e = a; e <= b; e++) {
    for (const m of [1, 2, 5]) {
      const v = m * Math.pow(10, e);
      if (v >= lo * 0.999 && v <= hi * 1.001) out.push(v);
    }
  }
  return out.length >= 3 ? out : niceTicks(lo, hi, 4);
}

/** Attach a HiDPI canvas with a logical size and a redraw callback. */
function prepare(canvas, height) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
  const width = canvas.clientWidth || canvas.parentElement?.clientWidth || 600;
  const h = height || canvas.clientHeight || 260;
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(h * dpr);
  canvas.style.height = h + 'px';
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, width, h);
  return { ctx, w: width, h };
}

function cssVar(name, fallback) {
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}

/**
 * Line / area chart.
 * series: [{ name, color, data:[[x,y],...], fill?:bool, dash?:[..], width?:n }]
 */
export function line(canvas, opts) {
  const {
    series = [], xLabel = '', yLabel = '', logY = false, logX = false,
    yMin, yMax, xMin, xMax, height = 280, markers = false,
    xTickFormat = v => sci(v, 0), yTickFormat = v => sci(v, 0),
    xTickCount = 6, yTickCount = 5, zeroLine = false, bands = [],
    legendEl = null, annotation = null
  } = opts;

  const { ctx, w, h } = prepare(canvas, height);
  const pad = { l: 62, r: 16, t: 14, b: 42 };
  const pw = Math.max(10, w - pad.l - pad.r);
  const ph = Math.max(10, h - pad.t - pad.b);

  const all = series.flatMap(s => s.data);
  if (!all.length) return;

  const tx = logX ? Math.log10 : (v => v);
  const ty = logY ? Math.log10 : (v => v);

  let x0 = xMin ?? Math.min(...all.map(p => p[0]));
  let x1 = xMax ?? Math.max(...all.map(p => p[0]));
  let y0 = yMin, y1 = yMax;
  if (logY) {
    const ys = all.map(p => p[1]).filter(v => v > 0);
    y0 = y0 ?? Math.min(...ys); y1 = y1 ?? Math.max(...ys);
  } else {
    y0 = y0 ?? Math.min(...all.map(p => p[1]));
    y1 = y1 ?? Math.max(...all.map(p => p[1]));
  }
  if (x0 === x1) { x0 -= 1; x1 += 1; }
  if (y0 === y1) { y0 -= 0.5; y1 += 0.5; }
  const padY = (y1 - y0) * 0.12;
  if (!logY && yMin === undefined) y0 -= padY;
  if (!logY && yMax === undefined) y1 += padY;
  if (logY) { y0 = Math.max(y0, 1e-18); y1 = Math.min(y1, 1e18); }

  const X = v => pad.l + ((tx(v) - tx(x0)) / (tx(x1) - tx(x0))) * pw;
  const Y = v => pad.t + ph - ((ty(v) - ty(y0)) / (ty(y1) - ty(y0))) * ph;

  const grid = cssVar('--grid-line', 'rgba(120,165,220,.08)');
  const axis = cssVar('--line', '#1d2c46');
  const muted = cssVar('--dim', '#6d82a6');
  const text = cssVar('--text-2', '#b6c8e4');

  // grid + axes
  ctx.lineWidth = 1;
  ctx.font = '10px ui-monospace, monospace';
  ctx.textAlign = 'right';
  ctx.textBaseline = 'middle';

  const yt = logY ? logTicks(y0, y1) : niceTicks(y0, y1, yTickCount);
  yt.forEach(v => {
    const y = Y(v);
    if (y < pad.t - 1 || y > pad.t + ph + 1) return;
    ctx.strokeStyle = grid;
    ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(pad.l + pw, y); ctx.stroke();
    ctx.fillStyle = muted;
    ctx.fillText(yTickFormat(v), pad.l - 8, y);
  });

  const xt = niceTicks(x0, x1, xTickCount);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  xt.forEach(v => {
    const x = X(v);
    if (x < pad.l - 1 || x > pad.l + pw + 1) return;
    ctx.strokeStyle = grid;
    ctx.beginPath(); ctx.moveTo(x, pad.t); ctx.lineTo(x, pad.t + ph); ctx.stroke();
    ctx.fillStyle = muted;
    ctx.fillText(xTickFormat(v), x, pad.t + ph + 8);
  });

  ctx.strokeStyle = axis;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(pad.l, pad.t); ctx.lineTo(pad.l, pad.t + ph); ctx.lineTo(pad.l + pw, pad.t + ph);
  ctx.stroke();

  if (zeroLine && y0 < 0 && y1 > 0) {
    ctx.strokeStyle = cssVar('--line-strong', '#2b3f60');
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(pad.l, Y(0)); ctx.lineTo(pad.l + pw, Y(0)); ctx.stroke();
    ctx.setLineDash([]);
  }

  // bands (confidence / reference ranges): [{from,to,color,label}]
  bands.forEach(b => {
    ctx.fillStyle = b.color || 'rgba(45,212,191,.08)';
    const xa = X(b.from), xb = X(b.to);
    ctx.fillRect(Math.min(xa, xb), pad.t, Math.abs(xb - xa), ph);
  });

  // series
  series.forEach((s, i) => {
    const color = s.color || palette(i);
    const pts = s.data.filter(p => p[1] !== null && p[1] !== undefined && (!logY || p[1] > 0));
    if (!pts.length) return;

    if (s.fill) {
      const grad = ctx.createLinearGradient(0, pad.t, 0, pad.t + ph);
      grad.addColorStop(0, color + '38');
      grad.addColorStop(1, color + '00');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(X(pts[0][0]), pad.t + ph);
      pts.forEach(p => ctx.lineTo(X(p[0]), Y(p[1])));
      ctx.lineTo(X(pts[pts.length - 1][0]), pad.t + ph);
      ctx.closePath(); ctx.fill();
    }

    ctx.strokeStyle = color;
    ctx.lineWidth = s.width || 2;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    if (s.dash) ctx.setLineDash(s.dash);
    ctx.beginPath();
    pts.forEach((p, k) => {
      const x = X(p[0]), y = Y(p[1]);
      k === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.setLineDash([]);

    if (markers && pts.length <= 40) {
      ctx.fillStyle = color;
      pts.forEach(p => { ctx.beginPath(); ctx.arc(X(p[0]), Y(p[1]), 3, 0, Math.PI * 2); ctx.fill(); });
    }

    if (s.pointLabel) {
      ctx.fillStyle = text;
      ctx.font = '10px ui-monospace, monospace';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      const last = pts[pts.length - 1];
      ctx.fillText(s.pointLabel, Math.min(X(last[0]) + 6, pad.l + pw - 40), Y(last[1]));
    }
  });

  if (annotation) {
    ctx.fillStyle = cssVar('--muted', '#8ba1c4');
    ctx.font = '10px ui-sans-serif, system-ui, sans-serif';
    ctx.textAlign = 'right'; ctx.textBaseline = 'top';
    ctx.fillText(annotation, pad.l + pw, pad.t);
  }

  // axis labels
  ctx.fillStyle = muted;
  ctx.font = '10px ui-sans-serif, system-ui, sans-serif';
  if (xLabel) { ctx.textAlign = 'center'; ctx.textBaseline = 'bottom'; ctx.fillText(xLabel, pad.l + pw / 2, h - 4); }
  if (yLabel) {
    ctx.save();
    ctx.translate(12, pad.t + ph / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.textAlign = 'center'; ctx.textBaseline = 'top';
    ctx.fillText(yLabel, 0, 0);
    ctx.restore();
  }

  if (legendEl) {
    legendEl.innerHTML = '';
    series.forEach((s, i) => {
      const item = document.createElement('span');
      item.className = 'legend-item';
      const sw = document.createElement('span');
      sw.className = 'legend-swatch';
      sw.style.background = s.color || palette(i);
      item.append(sw, document.createTextNode(s.name || ''));
      legendEl.append(item);
    });
  }
}

/**
 * Bar chart. categories: string[]; series: [{name, color, data:[number]}]
 */
export function bar(canvas, opts) {
  const {
    categories = [], series = [], stacked = false, horizontal = false,
    height = 260, valueFormat = v => String(v), legendEl = null, labelFormat = null
  } = opts;

  const { ctx, w, h } = prepare(canvas, height);
  const pad = horizontal
    ? { l: 150, r: 40, t: 10, b: 26 }
    : { l: 56, r: 12, t: 14, b: 52 };
  const pw = Math.max(10, w - pad.l - pad.r);
  const ph = Math.max(10, h - pad.t - pad.b);

  const totals = categories.map((_, i) => series.reduce((a, s) => a + (s.data[i] || 0), 0));
  const max = Math.max(...totals, ...series.flatMap(s => s.data.map(v => Math.abs(v))), 1);

  const muted = cssVar('--dim', '#6d82a6');
  const grid = cssVar('--grid-line', 'rgba(120,165,220,.08)');

  if (!horizontal) {
    const yt = niceTicks(0, max, 4);
    ctx.font = '10px ui-monospace, monospace';
    ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
    yt.forEach(v => {
      const y = pad.t + ph - (v / max) * ph;
      ctx.strokeStyle = grid;
      ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(pad.l + pw, y); ctx.stroke();
      ctx.fillStyle = muted;
      ctx.fillText(valueFormat(v), pad.l - 8, y);
    });
  }

  const slot = (horizontal ? ph : pw) / Math.max(1, categories.length);
  const barPad = Math.min(10, slot * 0.22);

  categories.forEach((cat, ci) => {
    if (horizontal) {
      let acc = 0;
      const yTop = pad.t + ci * slot + barPad;
      const bh = Math.max(3, slot - barPad * 2);
      series.forEach((s, si) => {
        const v = Math.abs(s.data[ci] || 0);
        const len = (v / max) * pw;
        ctx.fillStyle = s.color || palette(si);
        const x = pad.l + (acc / max) * pw;
        const bw = stacked ? len : len / series.length;
        ctx.beginPath();
        const rx = Math.min(x + (stacked ? 0 : (len / series.length) * si), x + bw);
        roundRect(ctx, rx, yTop, Math.max(1, bw), bh, 3);
        ctx.fill();
        if (stacked) acc += v;
      });
      ctx.fillStyle = muted;
      ctx.font = '10px ui-sans-serif, system-ui, sans-serif';
      ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
      ctx.fillText(String(cat), pad.l - 8, yTop + bh / 2);
    } else {
      const x = pad.l + ci * slot + barPad;
      const bw = Math.max(3, slot - barPad * 2);
      let acc = 0;
      series.forEach((s, si) => {
        const v = Math.abs(s.data[ci] || 0);
        const bh = (v / max) * ph;
        ctx.fillStyle = s.color || palette(si);
        const bwSeg = stacked ? bw : bw / series.length;
        const bx = stacked ? x : x + (bw / series.length) * si;
        const by = stacked ? pad.t + ph - acc - bh : pad.t + ph - bh;
        roundRect(ctx, bx, by, Math.max(1, bwSeg), Math.max(1, bh), 3);
        ctx.fill();
        if (stacked) acc += bh;
      });
      ctx.fillStyle = muted;
      ctx.font = '10px ui-sans-serif, system-ui, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'top';
      const label = labelFormat ? labelFormat(cat, ci) : String(cat);
      ctx.fillText(label, x + bw / 2, pad.t + ph + 8);
    }
  });

  if (legendEl) {
    legendEl.innerHTML = '';
    series.forEach((s, si) => {
      const item = document.createElement('span');
      item.className = 'legend-item';
      const sw = document.createElement('span');
      sw.className = 'legend-swatch';
      sw.style.background = s.color || palette(si);
      item.append(sw, document.createTextNode(s.name || ''));
      legendEl.append(item);
    });
  }
}

function roundRect(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}

/** Horizontal bar list — used for scoreboards and rank lists. */
export function barList(container, items, opts = {}) {
  const { format = v => String(v), max = null } = opts;
  const top = max ?? Math.max(...items.map(i => i.value), 1);
  container.innerHTML = '';
  items.forEach(it => {
    const row = document.createElement('div');
    row.className = 'barlist__row';
    row.innerHTML = `
      <span class="barlist__label">${it.label}</span>
      <span class="barlist__bar"><i style="width:${(it.value / top) * 100}%;background:${it.color || 'var(--accent)'}"></i></span>
      <span class="barlist__value num">${format(it.value)}</span>`;
    container.append(row);
  });
}

/** Redraw every registered chart when the theme changes. */
const registry = new Set();
export function registerChart(fn) {
  registry.add(fn);
  return () => registry.delete(fn);
}
export function redrawCharts() { registry.forEach(fn => { try { fn(); } catch { /* noop */ } }); }