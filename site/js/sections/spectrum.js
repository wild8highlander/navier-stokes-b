/* ============================================================
   sections/spectrum — the cascade laboratory
   ------------------------------------------------------------
   A two-dimensional spectral solver: vorticity is advanced in
   Fourier space, the velocity is recovered through the Biot–Savart
   inversion and the shell spectrum E(k) is accumulated live.  The
   fitted slope of the inertial range is compared with the
   classical −3 (enstrophy cascade) and −5/3 (Kolmogorov) laws.
   ============================================================ */

import { el, sci, clamp } from '../util.js';
import { t } from '../i18n.js';
import { sectionHead, panel, slider, switchRow, badge, tile, dataTable } from '../ui.js';
import { line, themeColor } from '../charts.js';
import { Solver2D } from '../physics/spectral.js';

export function renderSpectrum(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§9 · the cascade',
    title: t('spectrum.title'),
    lead: t('spectrum.lead')
  }));

  const grid = el('div', { class: 'grid grid--2' });

  const left = el('div', { class: 'stack', style: { gap: 'var(--sp-4)' } });

  const chartSpec = el('canvas', { class: 'chart' });
  const chartE = el('canvas', { class: 'chart' });
  const legend = el('div', { class: 'legend' });

  left.append(
    el('div', { class: 'card' },
      el('h4', { class: 'card__title' }, t('spectrum.chartSpec')),
      chartSpec,
      legend
    ),
    el('div', { class: 'card' },
      el('h4', { class: 'card__title' }, t('spectrum.chartEnergy')),
      chartE
    )
  );

  const right = el('div', { class: 'stack', style: { gap: 'var(--sp-4)' } });

  const state = {
    N: 64, nu: 0.002, eps: 0.04, kForce: 4,
    running: true, stepsPerFrame: 3
  };

  let solver = null;
  let series = [];
  let energyHistory = [];
  let lastSpec = null;

  function rebuild() {
    solver = new Solver2D(state.N);
    series = [];
    energyHistory = [];
    lastSpec = null;
    draw();
  }

  const Ns = slider({
    label: t('spectrum.N'), min: 32, max: 128, step: 16, value: state.N,
    format: v => v + '²',
    onInput: v => { state.N = v; rebuild(); }
  });
  const nus = slider({
    label: 'ν', min: 0.0002, max: 0.01, step: 0.0002, value: state.nu,
    format: v => v.toExponential(2),
    onInput: v => { state.nu = v; rebuild(); }
  });
  const epss = slider({
    label: 'ε (forcing)', min: 0.005, max: 0.2, step: 0.005, value: state.eps,
    format: v => v.toFixed(3),
    onInput: v => { state.eps = v; }
  });
  const kfs = slider({
    label: 'k_force', min: 2, max: 16, step: 1, value: state.kForce,
    format: v => String(v),
    onInput: v => { state.kForce = v; rebuild(); }
  });
  const spfs = slider({
    label: t('spectrum.spf'), min: 1, max: 10, step: 1, value: state.stepsPerFrame,
    format: v => v + ' / frame',
    onInput: v => { state.stepsPerFrame = v; }
  });

  const ctl = panel({
    title: t('spectrum.panels.ctl'),
    body: [Ns, nus, epss, kfs, spfs,
      switchRow({ label: t('spectrum.running'), checked: state.running, onChange: v => { state.running = v; } })]
  });

  const tiles = el('div', { class: 'grid grid--2' });
  const tE = tile({ k: 'E(t)', v: '—', sub: t('spectrum.etSub') });
  const tZ = tile({ k: 'Z(t)', v: '—', sub: t('spectrum.zSub') });
  const tSlope = tile({ k: t('spectrum.slope'), v: '—', sub: t('spectrum.slopeSub') });
  const tPeak = tile({ k: t('spectrum.peak'), v: '—', sub: t('spectrum.peakSub') });
  tiles.append(tE, tZ, tSlope, tPeak);

  const tableHost = el('div');
  const tablePanel = panel({ title: t('spectrum.panels.shells'), body: tableHost });

  right.append(ctl, tiles, tablePanel);
  grid.append(left, right);
  wrap.append(grid);

  /* ---------- drawing ---------- */
  function fitSlope(spec) {
    // the inertial range: k_force < k < k_max/2
    const kmax = spec[spec.length - 1][0];
    const lo = state.kForce + 1, hi = Math.max(lo + 2, Math.floor(kmax / 2));
    const pts = spec.filter(p => p[0] >= lo && p[0] <= hi && p[1] > 0);
    if (pts.length < 3) return null;
    const xs = pts.map(p => Math.log10(p[0]));
    const ys = pts.map(p => Math.log10(p[1]));
    const n = xs.length;
    const mx = xs.reduce((a, b) => a + b, 0) / n;
    const my = ys.reduce((a, b) => a + b, 0) / n;
    let sxy = 0, sxx = 0;
    for (let i = 0; i < n; i++) { sxy += (xs[i] - mx) * (ys[i] - my); sxx += (xs[i] - mx) ** 2; }
    const slope = sxx > 0 ? sxy / sxx : 0;
    const intercept = my - slope * mx;
    const ys2 = ys.map(y => slope * (xs[Math.min(1, 0)] || 0) + intercept);
    return { slope, intercept, lo, hi, n };
  }

  function draw() {
    if (!solver || !lastSpec) return;
    const spec = lastSpec.spectrum;
    const fit = fitSlope(spec);

    const seriesOut = [{ name: 'E(k)', data: spec, color: themeColor('--cyan'), width: 2, fill: true }];
    if (fit) {
      const model = [];
      for (let k = fit.lo; k <= fit.hi; k++) model.push([k, Math.pow(10, fit.intercept) * Math.pow(k, fit.slope)]);
      seriesOut.push({ name: t('spectrum.fit'), data: model, color: themeColor('--amber'), width: 1.5, dash: [5, 4] });
    }
    line(chartSpec, {
      series: seriesOut,
      logX: true, logY: true,
      height: 250,
      xTickFormat: v => String(Math.round(v)),
      yTickFormat: v => v.toExponential(0),
      xLabel: 'k', yLabel: 'E(k)'
    });
    if (legend) {
      legend.innerHTML = '';
      seriesOut.forEach((s, i) => {
        const item = el('span', { class: 'legend-item' });
        const sw = el('span', { class: 'legend-swatch' });
        sw.style.background = s.color;
        item.append(sw, document.createTextNode(s.name));
        legend.append(item);
      });
    }

    line(chartE, {
      series: [{ name: 'E(t)', data: energyHistory, color: themeColor('--teal'), width: 2, fill: true }],
      height: 190,
      xTickFormat: v => v.toFixed(1),
      yTickFormat: v => sci(v, 1),
      xLabel: 't', yLabel: 'E'
    });

    const E = lastSpec.E;
    const Z = spec.reduce((a, p) => a + p[1] * p[0] * p[0], 0);
    tE.querySelector('.tile__v').textContent = E.toExponential(4);
    tZ.querySelector('.tile__v').textContent = Z.toExponential(4);
    tSlope.querySelector('.tile__v').textContent = fit ? fit.slope.toFixed(3) : '—';
    tSlope.querySelector('.tile__sub').textContent = fit
      ? t('spectrum.slopeRange').replace('{lo}', fit.lo).replace('{hi}', fit.hi)
      : t('spectrum.slopeSub');
    let peak = spec[0];
    spec.forEach(p => { if (p[1] > peak[1]) peak = p; });
    tPeak.querySelector('.tile__v').textContent = 'k = ' + peak[0];
    tPeak.querySelector('.tile__sub').textContent = 'E = ' + peak[1].toExponential(3);

    // the shell table
    const rows = spec.filter(p => p[0] > 0 && p[0] % 4 === 0).map(p => ({
      k: p[0],
      E: sci(p[1]),
      share: (E > 0 ? p[1] / E * 100 : 0).toFixed(2) + '%'
    }));
    tableHost.innerHTML = '';
    tableHost.append(dataTable({
      cols: [
        { label: 'k', key: 'k' },
        { label: 'E(k)', key: 'E' },
        { label: t('spectrum.share'), key: 'share' }
      ],
      rows,
      cls: 'data--compact'
    }));
  }

  rebuild();

  let raf = 0;
  function frame() {
    raf = requestAnimationFrame(frame);
    if (!state.running || !solver) return;
    for (let k = 0; k < state.stepsPerFrame; k++) {
      lastSpec = solver.step(0.004, state.nu, state.eps, state.kForce);
    }
    energyHistory.push([lastSpec.t, lastSpec.E]);
    if (energyHistory.length > 600) energyHistory.shift();
    draw();
  }
  raf = requestAnimationFrame(frame);

  view.append(wrap);

  return () => cancelAnimationFrame(raf);
}
