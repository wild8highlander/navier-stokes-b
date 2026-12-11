// charts.js - a dependency-free SVG chart layer for the b-bridge explorer.
// Everything is drawn with plain SVG: no external library, no network, works
// from file:// as well as from a static server.

const NS = "http://www.w3.org/2000/svg";

function svgEl(tag, attrs = {}, parent = null) {
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined) continue;
    node.setAttribute(k, String(v));
  }
  if (parent) parent.appendChild(node);
  return node;
}

function niceTicks(lo, hi, count = 6) {
  if (!(hi > lo)) return [lo];
  const span = hi - lo;
  const step0 = span / Math.max(1, count);
  const mag = Math.pow(10, Math.floor(Math.log10(step0)));
  const norm = step0 / mag;
  const step = (norm >= 5 ? 10 : norm >= 2 ? 5 : norm >= 1 ? 2 : 1) * mag;
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-12; v += step) {
    out.push(Math.abs(v) < 1e-12 ? 0 : v);
  }
  return out;
}

function fmt(v, digits = 3) {
  if (v === null || v === undefined || Number.isNaN(v)) return "-";
  const a = Math.abs(v);
  if (a !== 0 && (a < 1e-3 || a >= 1e5)) return v.toExponential(2);
  return Number(v.toFixed(digits)).toString();
}

/**
 * spec = {
 *   type: "line" | "scatter" | "bar",
 *   series: [{name, color, points: [[x,y] | [x,y,err]], dash, width, fill}],
 *   xLabel, yLabel, xDomain, yDomain, xTicks, yTicks, logX, logY,
 *   zeroLine: bool, bands: [{x0,x1,color}], vlines: [{x,label}],
 *   height, marker: {x, label}
 * }
 */
/**
 * Ticks for a logarithmic axis: the decades inside the domain, plus the
 * 2x and 5x steps when the domain spans less than two decades.
 */
function logTicks(lo, hi) {
  const out = [];
  const e0 = Math.floor(Math.log10(lo));
  const e1 = Math.ceil(Math.log10(hi));
  const decades = e1 - e0;
  const mults = decades > 2 ? [1] : [1, 2, 5];
  for (let e = e0; e <= e1; e++) {
    for (const m of mults) {
      const v = m * Math.pow(10, e);
      if (v >= lo * 0.999 && v <= hi * 1.001) out.push(v);
    }
  }
  return out;
}

function drawChart(container, spec) {
  container.innerHTML = "";
  const width = spec.width || 760;
  const height = spec.height || 340;
  const m = { top: 18, right: 18, bottom: (spec.xLabels && spec.xLabels.length) ? 62 : 42, left: 62 };
  const iw = width - m.left - m.right;
  const ih = height - m.top - m.bottom;

  const all = (spec.series || []).flatMap(s => s.points || []);
  const xs = all.map(p => p[0]).filter(v => Number.isFinite(v));
  const ys = all.map(p => p[1]).filter(v => Number.isFinite(v));
  let x0 = spec.xDomain ? spec.xDomain[0] : Math.min(...xs);
  let x1 = spec.xDomain ? spec.xDomain[1] : Math.max(...xs);
  let y0 = spec.yDomain ? spec.yDomain[0] : Math.min(...ys);
  let y1 = spec.yDomain ? spec.yDomain[1] : Math.max(...ys);
  if (!Number.isFinite(x0) || !Number.isFinite(x1)) { x0 = 0; x1 = 1; }
  if (!Number.isFinite(y0) || !Number.isFinite(y1)) { y0 = 0; y1 = 1; }
  if (x0 === x1) { x0 -= 0.5; x1 += 0.5; }
  if (y0 === y1) { y0 -= 0.5; y1 += 0.5; }
  if (spec.logY) {
    // the domain of a log axis must be built in log space: a linear pad
    // can push the lower bound to <= 0, and log10() of that is NaN.
    const pos = ys.filter(v => Number.isFinite(v) && v > 0);
    if (pos.length) {
      y0 = Math.min(...pos);
      y1 = Math.max(...pos);
      if (y0 === y1) { y0 *= 0.5; y1 *= 2; }
      if (!spec.yDomain) {
        const l0 = Math.log10(y0), l1 = Math.log10(y1);
        const pad = (l1 - l0) * 0.08;
        y0 = Math.pow(10, l0 - pad);
        y1 = Math.pow(10, l1 + pad);
      }
    }
  }
  const padY = (y1 - y0) * 0.08;
  if (!spec.yDomain && !spec.logY) { y0 -= padY; y1 += padY; }
  if (!spec.xDomain) { const padX = (x1 - x0) * 0.04; x0 -= padX; x1 += padX; }

  const lx = v => m.left + (spec.logX ? Math.log10(Math.max(v, 1e-12) / x0) / Math.log10(x1 / x0) : (v - x0) / (x1 - x0)) * iw;
  const ly = v => {
    if (spec.logY) {
      const t = Math.log10(Math.max(v, 1e-12) / y0) / Math.log10(y1 / y0);
      return m.top + ih - Math.min(1, Math.max(0, t)) * ih;
    }
    return m.top + ih - ((v - y0) / (y1 - y0)) * ih;
  };

  const svg = svgEl("svg", { class: "chart", viewBox: "0 0 " + width + " " + height,
                             preserveAspectRatio: "xMidYMid meet" }, container);

  // bands
  (spec.bands || []).forEach(b => {
    const xa = lx(b.x0), xb = lx(b.x1);
    svgEl("rect", { x: Math.min(xa, xb), y: m.top, width: Math.abs(xb - xa),
                    height: ih, class: b.class || "band", fill: b.color || null }, svg);
  });

  // y grid + ticks
  const yt = spec.yTicks || (spec.logY ? logTicks(y0, y1) : niceTicks(y0, y1, 6));
  yt.forEach(v => {
    const y = ly(v);
    if (y < m.top - 1 || y > m.top + ih + 1) return;
    svgEl("line", { x1: m.left, x2: m.left + iw, y1: y, y2: y, class: "grid-line" }, svg);
    const t = svgEl("text", { x: m.left - 8, y: y + 3.5, "text-anchor": "end" }, svg);
    t.textContent = fmt(v);
  });
  // x ticks — categorical labels take precedence over the numeric ones
  if (spec.xLabels && spec.xLabels.length) {
    spec.xLabels.forEach((lab, i) => {
      const x = lx(i + 1);
      if (x < m.left - 1 || x > m.left + iw + 1) return;
      const y = m.top + ih + 16;
      const t = svgEl("text", { x: x, y: y, "text-anchor": "end", class: "anno",
                                transform: "rotate(-32 " + x + " " + y + ")" }, svg);
      t.textContent = lab;
    });
  } else {
    const xt = spec.xTicks || niceTicks(x0, x1, 7);
    xt.forEach(v => {
      const x = lx(v);
      if (x < m.left - 1 || x > m.left + iw + 1) return;
      const t = svgEl("text", { x: x, y: m.top + ih + 18, "text-anchor": "middle" }, svg);
      t.textContent = fmt(v);
    });
  }
  // axes
  svgEl("line", { x1: m.left, x2: m.left + iw, y1: m.top + ih, y2: m.top + ih, class: "zero-line" }, svg);
  svgEl("line", { x1: m.left, x2: m.left, y1: m.top, y2: m.top + ih, class: "zero-line" }, svg);
  if (spec.zeroLine) {
    const y = ly(0);
    if (y > m.top && y < m.top + ih) {
      svgEl("line", { x1: m.left, x2: m.left + iw, y1: y, y2: y, class: "zero-line" }, svg);
    }
  }
  (spec.vlines || []).forEach(v => {
    const x = lx(v.x);
    svgEl("line", { x1: x, x2: x, y1: m.top, y2: m.top + ih, stroke: "var(--fg-mute)",
                    "stroke-width": 1, "stroke-dasharray": "3 3" }, svg);
    if (v.label) {
      const t = svgEl("text", { x: x + 4, y: m.top + 12, class: "anno" }, svg);
      t.textContent = v.label;
    }
  });

  // axes labels
  if (spec.xLabel) {
    const t = svgEl("text", { x: m.left + iw / 2, y: height - 8, "text-anchor": "middle", class: "anno" }, svg);
    t.textContent = spec.xLabel;
  }
  if (spec.yLabel) {
    const t = svgEl("text", { x: 14, y: m.top + ih / 2, "text-anchor": "middle", class: "anno",
                              transform: "rotate(-90 14 " + (m.top + ih / 2) + ")" }, svg);
    t.textContent = spec.yLabel;
  }

  // series
  (spec.series || []).forEach(s => {
    const pts = (s.points || []).filter(p => Number.isFinite(p[0]) && Number.isFinite(p[1]));
    if (!pts.length) return;
    if (spec.type === "bar") {
      const bw = Math.max(4, iw / (pts.length + 2) * 0.62);
      pts.forEach(p => {
        const yv = ly(p[1]);
        const zero = ly(Math.max(y0, 0));
        svgEl("rect", { x: lx(p[0]) - bw / 2, y: Math.min(yv, zero),
                        width: bw, height: Math.abs(zero - yv),
                        fill: s.color || "var(--accent)", opacity: 0.85 }, svg);
      });
      return;
    }
    if (spec.type === "scatter") {
      pts.forEach(p => {
        svgEl("circle", { cx: lx(p[0]), cy: ly(p[1]), r: s.r || 4.2,
                          fill: s.color || "var(--accent)", class: "dot" }, svg);
        if (p[2] !== undefined && Number.isFinite(p[2])) {
          const yTop = ly(p[1] + p[2]), yBot = ly(p[1] - p[2]);
          svgEl("line", { x1: lx(p[0]), x2: lx(p[0]), y1: yTop, y2: yBot,
                          class: "errbar", stroke: s.color || "var(--fg-mute)" }, svg);
          svgEl("line", { x1: lx(p[0]) - 3, x2: lx(p[0]) + 3, y1: yTop, y2: yTop,
                          class: "errbar", stroke: s.color || "var(--fg-mute)" }, svg);
          svgEl("line", { x1: lx(p[0]) - 3, x2: lx(p[0]) + 3, y1: yBot, y2: yBot,
                          class: "errbar", stroke: s.color || "var(--fg-mute)" }, svg);
        }
      });
      return;
    }
    const d = pts.map((p, i) => (i ? "L" : "M") + lx(p[0]).toFixed(2) + " " + ly(p[1]).toFixed(2)).join(" ");
    svgEl("path", { d, class: "series", stroke: s.color || "var(--accent)",
                    "stroke-width": s.width || 2,
                    "stroke-dasharray": s.dash || null,
                    fill: s.fill || "none", opacity: s.opacity || 1 }, svg);
    if (s.dots) {
      pts.forEach(p => svgEl("circle", { cx: lx(p[0]), cy: ly(p[1]), r: 3.2,
                                         fill: s.color || "var(--accent)" }, svg));
    }
  });

  if (spec.marker) {
    const x = lx(spec.marker.x);
    svgEl("line", { x1: x, x2: x, y1: m.top, y2: m.top + ih, stroke: "var(--warm)",
                    "stroke-width": 1.5 }, svg);
    if (spec.marker.label) {
      const t = svgEl("text", { x: x + 5, y: m.top + ih - 8, class: "anno", fill: "var(--warm)" }, svg);
      t.textContent = spec.marker.label;
    }
  }
  return svg;
}

function legend(container, items) {
  const box = document.createElement("div");
  box.className = "legend";
  items.forEach(it => {
    const s = document.createElement("span");
    s.innerHTML = '<i style="background:' + it.color + '"></i>' + it.name;
    box.appendChild(s);
  });
  container.appendChild(box);
}

// the front-end is loaded as a classic script (not an ES module), so that
// the site also works from file:// — module scripts are CORS-blocked there.
window.BBCharts = { drawChart, legend, svgEl };
