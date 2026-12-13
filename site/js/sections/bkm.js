/* ============================================================
   sections/bkm — the BKM monitor
   ------------------------------------------------------------
   The browser runs the repository's own protocol: a pseudo-spectral
   Taylor–Green vortex with the Leray projection, the 2/3 rule and
   the continuous b-rotation of Rodrigues form.  The integral
   I = ∫₀ᵀ ‖ω‖_∞ dt is accumulated live and compared with the
   pinned values of the L5 protocol (N = 48).
   ============================================================ */

import * as THREE from 'three';
import { el, sci, clamp } from '../util.js';
import { t } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { sectionHead, panel, slider, switchRow, selectRow, badge, tile, dataTable, callout } from '../ui.js';
import { line, themeColor } from '../charts.js';
import { Solver3D } from '../physics/spectral.js';
import { PALETTES, ramp } from '../threefx/stage.js';

const B = CONSTANTS.b_float;
const THETA_B = CONSTANTS.theta_b_rad;

/** The pinned values of the L5 protocol (data/results/…, verification/lean4). */
export const L5 = {
  N: 48, nu: 0.01, T: 6.0, dt: 0.004,
  I_true: 9.356022252080862,
  I_b: 9.675769193470341,
  factor: 0.9669538478031019,
  omegaMax: 1.9999999999999991,
  dE: 1.4448374718867285e-09
};

function paletteColor(stops, v, lo, hi) {
  const t01 = clamp((v - lo) / Math.max(hi - lo, 1e-12), 0, 1);
  const [r, g, b] = ramp(stops, t01);
  return [r * 255, g * 255, b * 255];
}

export function renderBKM(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§8 · the singular integral',
    title: t('bkm.title'),
    lead: t('bkm.lead')
  }));

  const grid = el('div', { class: 'grid grid--2' });

  /* ---------- the slice visualisation ---------- */
  const left = el('div', { class: 'stack', style: { gap: 'var(--sp-4)' } });
  const canvas = el('canvas', { class: 'bkm__slice', width: 256, height: 256 });
  const sliceWrap = el('div', { class: 'bkm__slicewrap' }, canvas);
  left.append(el('div', { class: 'bkm__slicepanel' },
    sliceWrap,
    el('div', { class: 'bkm__legend' },
      el('span', { class: 'tiny dim' }, '−max |ω|'),
      el('span', { class: 'bkm__ramp' }),
      el('span', { class: 'tiny dim' }, '+max |ω|')
    )
  ));

  const ctx = canvas.getContext('2d');
  const image = ctx.createImageData(canvas.width, canvas.height);

  const liveTiles = el('div', { class: 'grid grid--3' });
  const tE = tile({ k: t('bkm.e'), v: '—', sub: t('bkm.eSub') });
  const tW = tile({ k: 'ω_max', v: '—', sub: t('bkm.wSub') });
  const tI = tile({ k: 'I_BKM', v: '—', sub: t('bkm.iSub') });
  const tDiv = tile({ k: 'max|∇·u|', v: '—', sub: t('bkm.divSub') });
  const tRot = tile({ k: '|ΔE| / rotation', v: '—', sub: t('bkm.rotSub') });
  const tVel = tile({ k: 'ms / step', v: '—', sub: t('bkm.velSub') });
  liveTiles.append(tE, tW, tI, tDiv, tRot, tVel);
  left.append(liveTiles);

  /* ---------- charts ---------- */
  const chartE = el('canvas', { class: 'chart' });
  const chartW = el('canvas', { class: 'chart' });
  const chartI = el('canvas', { class: 'chart' });
  const legend = el('div', { class: 'legend' });

  const chartsWrap = el('div', { class: 'stack', style: { gap: 'var(--sp-4)' } },
    el('div', { class: 'card' },
      el('h4', { class: 'card__title' }, t('bkm.chartEnergy')),
      chartE
    ),
    el('div', { class: 'card' },
      el('h4', { class: 'card__title' }, t('bkm.chartOmega')),
      chartW
    ),
    el('div', { class: 'card' },
      el('h4', { class: 'card__title' }, t('bkm.chartBKM')),
      chartI,
      legend
    )
  );
  left.append(chartsWrap);

  /* ---------- the control column ---------- */
  const right = el('div', { class: 'stack', style: { gap: 'var(--sp-4)' } });
  const state = {
    N: 16, nu: 0.01, dt: 0.02, T: 6, useB: true,
    running: true, stepsPerFrame: 2, palette: 'viridis'
  };

  let solver = null;
  let history = { E: [], W: [], I: [] };
  let lastDiag = null;
  let stepMs = 0;
  let accumulator = 0;

  function rebuild() {
    if (solver) solver = null;
    solver = new Solver3D(state.N);
    history = { E: [], W: [], I: [] };
    lastDiag = null;
    drawSlice();
    drawCharts();
  }

  const Nslider = slider({
    label: t('bkm.N'), min: 8, max: 32, step: 4, value: state.N,
    format: v => v + '³',
    hint: t('bkm.NHint'),
    onInput: v => { state.N = v; rebuild(); }
  });
  const nuSlider = slider({
    label: 'ν', min: 0.001, max: 0.05, step: 0.001, value: state.nu,
    format: v => v.toExponential(2),
    onInput: v => { state.nu = v; rebuild(); }
  });
  const dtSlider = slider({
    label: 'dt', min: 0.002, max: 0.05, step: 0.002, value: state.dt,
    format: v => v.toFixed(3),
    onInput: v => { state.dt = v; rebuild(); }
  });
  const TSlider = slider({
    label: 'T', min: 1, max: 12, step: 0.5, value: state.T,
    format: v => v.toFixed(1),
    onInput: v => { state.T = v; }
  });
  const spfSlider = slider({
    label: t('bkm.spf'), min: 1, max: 8, step: 1, value: state.stepsPerFrame,
    format: v => v + ' / frame',
    onInput: v => { state.stepsPerFrame = v; }
  });

  const ctlPanel = panel({
    title: t('bkm.panels.protocol'),
    body: [
      Nslider, nuSlider, dtSlider, TSlider, spfSlider,
      switchRow({
        label: t('bkm.useB'), checked: state.useB,
        onChange: v => { state.useB = v; rebuild(); }
      }),
      switchRow({
        label: t('bkm.running'), checked: state.running,
        onChange: v => { state.running = v; }
      })
    ]
  });

  const protoPanel = panel({
    title: t('bkm.panels.protocolPinned'),
    body: el('div', { class: 'stack', style: { gap: '8px' } },
      el('p', { class: 'tiny dim' }, t('bkm.protocolNote')),
      dataTable({
        cols: [
          { label: t('common.test'), key: 'test' },
          { label: t('bkm.colValue'), key: 'value' },
          { label: t('bkm.colBrowser'), key: 'browser', render: r => r.browser }
        ],
        rows: [
          { test: 'I_BKM (true NSE)', value: L5.I_true.toFixed(4), browser: '—' },
          { test: 'I_BKM (b-rotation)', value: L5.I_b.toFixed(4), browser: '—' },
          { test: 'factor I_b / I_true', value: L5.factor.toFixed(6), browser: '—' },
          { test: 'max |ω|', value: L5.omegaMax.toFixed(6), browser: '—' },
          { test: 'max |ΔE| per rotation', value: sci(L5.dE), browser: '—' }
        ],
        cls: 'data--compact'
      })
    )
  });

  const comparePanel = panel({ title: t('bkm.panels.compare'), body: el('div', { id: 'bkmCompare' }) });

  right.append(ctlPanel, protoPanel, comparePanel);

  grid.append(left, right);
  wrap.append(grid);

  /* ---------- rendering ---------- */
  function drawSlice() {
    if (!solver) return;
    const N = solver.N;
    const data = image.data;
    const stops = PALETTES[state.palette] || PALETTES.viridis;
    let wmax = 1e-9;
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const idx = i + N * j;
        wmax = Math.max(wmax, Math.abs(solver.w[2][idx]));
      }
    }
    const scale = canvas.width / N;
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const idx = i + N * j;
        const v = solver.w[2][idx];
        const [r, g, b] = paletteColor(stops, v, -wmax, wmax);
        for (let yy = 0; yy < scale; yy++) {
          for (let xx = 0; xx < scale; xx++) {
            const px = (i * scale + xx) + (j * scale + yy) * canvas.width;
            data[px * 4] = r; data[px * 4 + 1] = g; data[px * 4 + 2] = b; data[px * 4 + 3] = 255;
          }
        }
      }
    }
    ctx.putImageData(image, 0, 0);
  }

  function drawCharts() {
    const common = {
      height: 190,
      xTickFormat: v => v.toFixed(1),
      yTickFormat: v => sci(v, 1),
      markers: false
    };
    line(chartE, {
      ...common,
      series: [
        { name: 'E(t)', data: history.E, color: themeColor('--teal'), width: 2, fill: true },
        { name: 'E0', data: history.E.length ? [[0, solver.E0], [history.E[history.E.length - 1][0], solver.E0]] : [], color: themeColor('--dim'), width: 1, dash: [4, 4] }
      ],
      xLabel: 't', yLabel: 'E'
    });
    line(chartW, {
      ...common,
      series: [{ name: 'ω_max(t)', data: history.W, color: themeColor('--amber'), width: 2 }],
      xLabel: 't', yLabel: '|ω|∞'
    });
    line(chartI, {
      ...common,
      series: [{ name: 'I_BKM(t)', data: history.I, color: themeColor('--violet'), width: 2, fill: true }],
      xLabel: 't', yLabel: 'I'
    });
  }

  function updateTiles(diag) {
    tE.querySelector('.tile__v').textContent = diag.E.toFixed(6);
    tE.querySelector('.tile__sub').textContent = 'E/E₀ = ' + (diag.E / solver.E0).toFixed(6);
    tW.querySelector('.tile__v').textContent = diag.wmax.toFixed(6);
    tI.querySelector('.tile__v').textContent = diag.bkm.toFixed(4);
    tDiv.querySelector('.tile__v').textContent = sci(diag.div);
    tRot.querySelector('.tile__v').textContent = sci(diag.dErot);
    tVel.querySelector('.tile__v').textContent = stepMs ? stepMs.toFixed(1) : '—';
  }

  function updateCompare() {
    const host = wrap.querySelector('#bkmCompare');
    if (!host || !solver) return;
    const d = lastDiag;
    if (!d) return;
    const rows = [
      { k: t('bkm.compare.N'), v: state.N + '³' },
      { k: t('bkm.compare.I'), v: d.bkm.toFixed(4) },
      { k: t('bkm.compare.E'), v: (d.E / solver.E0).toFixed(6) },
      { k: t('bkm.compare.wmax'), v: d.wmax.toFixed(6) },
      { k: t('bkm.compare.div'), v: sci(d.div) },
      { k: t('bkm.compare.dE'), v: sci(d.dErot) }
    ];
    host.innerHTML = '';
    rows.forEach(r => {
      host.append(el('div', { class: 'shapes__row' },
        el('span', { class: 'shapes__k' }, r.k),
        el('span', { class: 'shapes__v mono' }, r.v)
      ));
    });
    const note = host.parentElement.querySelector('.bkm__note');
    if (note) note.textContent = t('bkm.compareNote');
  }

  rebuild();

  /* ---------- the animation loop ---------- */
  let raf = 0;
  let last = performance.now();
  function frame() {
    raf = requestAnimationFrame(frame);
    const now = performance.now();
    const dtms = now - last;
    last = now;
    if (!state.running || !solver) return;
    if (solver.t >= state.T) { state.running = false; return; }

    const t0 = performance.now();
    for (let k = 0; k < state.stepsPerFrame; k++) {
      if (solver.t >= state.T) break;
      lastDiag = solver.step(state.dt, state.nu, THETA_B, state.useB);
    }
    stepMs = (performance.now() - t0) / state.stepsPerFrame;

    if (!history.E.length || lastDiag.t - history.E[history.E.length - 1][0] > 0.02) {
      history.E.push([lastDiag.t, lastDiag.E]);
      history.W.push([lastDiag.t, lastDiag.wmax]);
      history.I.push([lastDiag.t, lastDiag.bkm]);
      if (history.E.length > 900) {
        history.E.shift(); history.W.shift(); history.I.shift();
      }
      drawCharts();
    }
    drawSlice();
    updateTiles(lastDiag);
    updateCompare();
  }
  raf = requestAnimationFrame(frame);

  wrap.append(callout(t('bkm.honesty'), 'callout--amber'));

  view.append(wrap);

  return () => {
    cancelAnimationFrame(raf);
    solver = null;
  };
}
