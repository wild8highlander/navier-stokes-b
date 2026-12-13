/* ============================================================
   constant — b, θ_b, the dial and the master relation
   ============================================================ */

import { el, sci } from '../util.js';
import { t, pick } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { sectionHead, card, grid, tile, btn, dataTable, slider, panel } from '../ui.js';
import { line, palette, themeColor, registerChart } from '../charts.js';

const B = CONSTANTS.b_float;
const THETA_B = CONSTANTS.theta_b_rad;

/* ---------------- the dial ---------------- */

function drawDial(canvas, theta, opts = {}) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
  const size = canvas.clientWidth || 220;
  canvas.width = Math.round(size * dpr);
  canvas.height = Math.round(size * dpr);
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, size, size);

  const cx = size / 2, cy = size / 2;
  const R = size * 0.36;

  const teal = themeColor('--teal');
  const cyan = themeColor('--cyan');
  const violet = themeColor('--violet');
  const amber = themeColor('--amber');
  const dim = themeColor('--dim');
  const line = themeColor('--line');
  const text = themeColor('--text');

  // unit circle
  ctx.strokeStyle = line;
  ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();

  // axes
  ctx.strokeStyle = line;
  ctx.lineWidth = 1;
  ctx.setLineDash([3, 4]);
  ctx.beginPath();
  ctx.moveTo(cx - R - 8, cy); ctx.lineTo(cx + R + 8, cy);
  ctx.moveTo(cx, cy - R - 8); ctx.lineTo(cx, cy + R + 8);
  ctx.stroke();
  ctx.setLineDash([]);

  // the vector: u at a fixed angle, vorticity axis along z (out of plane)
  const uAngle = -Math.PI * 0.62;
  const ux = cx + R * Math.cos(uAngle), uy = cy + R * Math.sin(uAngle);

  // Rodrigues decomposition in the plane: u = u∥ + u⊥
  // Here the rotation is about ω̂; in the drawn plane we show the (u⊥, ω̂×u⊥) basis.
  const perpAng = uAngle + Math.PI / 2;

  // u⊥ component (in-plane, perpendicular to u)
  const px = cx + R * 0.92 * Math.cos(perpAng), py = cy + R * 0.92 * Math.sin(perpAng);
  // ω̂ × u⊥ is perpendicular to the plane — drawn as a short "out of plane" tick
  ctx.strokeStyle = violet;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(px, py, 5.5, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(px, py - 13); ctx.lineTo(px, py - 6);
  ctx.moveTo(px - 3, py - 10); ctx.lineTo(px, py - 13); ctx.lineTo(px + 3, py - 10);
  ctx.stroke();

  // rotated vector u'
  const ang2 = uAngle + theta;
  const rx = cx + R * Math.cos(ang2), ry = cy + R * Math.sin(ang2);

  // arc between u and u'
  ctx.strokeStyle = amber;
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.arc(cx, cy, R * 0.72, uAngle, ang2, theta < 0);
  ctx.stroke();

  // original vector
  ctx.strokeStyle = dim;
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(ux, uy); ctx.stroke();

  // rotated vector
  ctx.strokeStyle = teal;
  ctx.lineWidth = 2.6;
  ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(rx, ry); ctx.stroke();

  // arrowheads
  const head = (x, y, a, col) => {
    ctx.fillStyle = col;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x - 11 * Math.cos(a - 0.42), y - 11 * Math.sin(a - 0.42));
    ctx.lineTo(x - 11 * Math.cos(a + 0.42), y - 11 * Math.sin(a + 0.42));
    ctx.closePath(); ctx.fill();
  };
  head(ux, uy, uAngle, dim);
  head(rx, ry, ang2, teal);

  // b marker on the arc
  const bm = uAngle + THETA_B;
  const bx = cx + R * 0.72 * Math.cos(bm), by = cy + R * 0.72 * Math.sin(bm);
  ctx.fillStyle = cyan;
  ctx.beginPath(); ctx.arc(bx, by, 4, 0, Math.PI * 2); ctx.fill();

  // labels
  ctx.fillStyle = text;
  ctx.font = '11px ui-monospace, monospace';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText('u', ux + 7, uy);
  ctx.fillStyle = teal;
  ctx.fillText('u′', rx + 7, ry);
  ctx.fillStyle = violet;
  ctx.fillText('ω̂ × u⊥', px + 9, py);
  ctx.fillStyle = dim;
  ctx.textAlign = 'center';
  ctx.fillText('ω̂ ⟂ page', cx, cy - R - 18);

  if (opts.thetaLabel) {
    ctx.fillStyle = amber;
    ctx.fillText(opts.thetaLabel, cx, cy + R + 20);
  }
}

/* ---------------- section ---------------- */

export function renderConstant(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });

  wrap.append(sectionHead({
    kicker: '§2 · §5',
    title: t('const.title'),
    lead: t('const.lead')
  }));

  /* ---- derivation chain ---- */
  const chain = el('section', {});
  chain.append(sectionHead({ title: t('const.chain.title'), lead: t('const.chain.lead') }));
  const steps = [
    ['Kirchhoff', 'Система Кирхгоффа', 'Point-vortex dynamics fixes the internal shear split between translation and rotation.'],
    ['b = 1/(4π+2√3)', 'Константа b', 'The share of that shear carried by rotation about the vortex axis, in closed form.'],
    ['Rodrigues', 'Поворот Родригеса', 'u′ = u∥ + √(1−sin²φ)·u⊥ + sinφ·(ω̂×u⊥) realizes it without touching the equations.'],
    ['Leray', 'Проекция Лерэ', 'The gradient part of the rotation is absorbed by pressure — the signed energy injection is exactly zero.'],
    ['Regularity', 'Регулярность', 'The BKM blow-up criterion is reduced under the b-protocol and the argument closes analytically.']
  ];
  const chainGrid = el('div', { class: 'flowmap' });
  const row = el('div', { class: 'flowmap__row' });
  steps.forEach((s, i) => {
    row.append(el('div', { class: 'flow-node' },
      el('strong', {}, s[0]),
      el('span', { class: 'tiny dim' }, langIsRu() ? s[1] : s[1]),
      el('span', { class: 'tiny muted' }, s[2])
    ));
    if (i < steps.length - 1) row.append(el('div', { class: 'flow-arrow' }, '→'));
  });
  chainGrid.append(row);
  chain.append(chainGrid);
  wrap.append(chain);

  /* ---- the dial ---- */
  const dialSection = el('section', {});
  dialSection.append(sectionHead({ title: t('const.dial.title'), lead: t('const.dial.lead') }));

  const dialCard = card();
  const dialWrap = el('div', { class: 'dial-card' });
  const canvasWrap = el('div', { class: 'dial-wrap' });
  const canvas = el('canvas', { width: 220, height: 220, 'aria-label': 'b dial' });
  canvasWrap.append(canvas);
  canvasWrap.append(el('div', { class: 'dial-readout', id: 'dialReadout' }, ''));

  const dialPanelBody = el('div', { class: 'stack' });
  const out = {};

  const angleSlider = slider({
    label: t('const.dial.angle'),
    min: 0, max: Math.PI / 2, step: 0.0005, value: THETA_B,
    format: v => (v * 180 / Math.PI).toFixed(4) + '°',
    onInput: v => update(v)
  });

  const readout = el('div', { class: 'grid grid--4', style: { gap: '10px' } });
  const mk = (key, label, color) => {
    const v = el('div', { class: 'tile__v', style: { fontSize: '1rem', color } }, '—');
    readout.append(el('div', { class: 'tile', style: { padding: '10px 12px' } },
      el('div', { class: 'tile__k' }, label), v));
    return v;
  };
  out.norm = mk('norm', t('const.dial.norm'), 'var(--teal)');
  out.det = mk('det', t('const.dial.det'), 'var(--cyan)');
  out.spec = mk('spec', t('const.dial.spectrum'), 'var(--violet)');
  out.energy = mk('energy', t('const.dial.energy'), 'var(--amber)');

  dialPanelBody.append(angleSlider);
  dialPanelBody.append(readout);
  dialPanelBody.append(el('div', { class: 'row' },
    el('button', { class: 'btn btn--sm btn--ghost', type: 'button', onclick: () => { angleSlider.setValue(THETA_B); update(THETA_B); } },
      t('const.dial.atB') + ' → ' + (THETA_B * 180 / Math.PI).toFixed(6) + '°')
  ));

  dialWrap.append(dialPanelBody);
  dialCard.append(dialWrap);
  dialSection.append(dialCard);

  function update(theta) {
    drawDial(canvas, theta, { thetaLabel: 'θ = ' + (theta * 180 / Math.PI).toFixed(4) + '°' });
    const c = Math.cos(theta), s = Math.sin(theta);
    // rotation about z for a sample vector in the plane
    const ux = 0.6, uy = -0.8;
    const rx = ux * c - uy * s, ry = ux * s + uy * c;
    const n0 = Math.hypot(ux, uy), n1 = Math.hypot(rx, ry);
    out.norm.textContent = sci(n1 - n0, 3);
    out.det.textContent = sci(c * c + s * s - 1, 3);
    const tr = 2 * c, im = 2 * s;             // trace and imaginary part of e^{iθ}
    const specDev = Math.max(Math.abs(tr - 2), Math.abs(Math.abs(im) - 2 * Math.abs(s)));
    out.spec.textContent = sci(specDev, 3);
    // energy of the rotation: |u'|² − |u|²
    const dE = (rx * rx + ry * ry) - (ux * ux + uy * uy);
    out.energy.textContent = sci(dE / (n0 * n0), 3);
  }
  update(THETA_B);

  const onResize = () => drawDial(canvas, Number(angleSlider.input.value));
  window.addEventListener('resize', onResize);

  wrap.append(dialSection);

  /* ---- master relation ---- */
  const master = el('section', {});
  master.append(sectionHead({ title: t('const.master.title'), lead: t('const.master.lead') }));

  const mGrid = el('div', { class: 'split' });

  const mLeft = el('div', { class: 'stack' });
  const ckSlider = slider({
    label: t('const.master.ck'),
    min: 0.5, max: 3.0, step: 0.001, value: CONSTANTS.C_K_exp,
    format: v => v.toFixed(4),
    onInput: () => updateMaster()
  });
  const mOut = el('div', { class: 'grid grid--3' });
  const mk2 = (label, color) => {
    const v = el('div', { class: 'tile__v', style: { fontSize: '1.05rem', color } }, '—');
    mOut.append(el('div', { class: 'tile', style: { padding: '12px 14px' } },
      el('div', { class: 'tile__k' }, label), v));
    return v;
  };
  const csOut = mk2(t('const.master.cs'), 'var(--violet)');
  const lillyOut = mk2(t('const.master.lilly'), 'var(--amber)');
  const deltaOut = mk2(t('const.master.delta'), 'var(--teal)');

  mLeft.append(card([
    el('div', { class: 'hero__formula', style: { margin: '0 0 18px' } },
      el('div', { class: 'fx' }, 'C_s = 1 / ( π · (3·C_K / 2)^(3/4) )',
        el('small', {}, t('const.master.exponent') + ': −3/4, exact'))
    ),
    ckSlider,
    mOut
  ]));

  const chartCard = el('div', { class: 'chart' });
  const cHead = el('div', { class: 'chart__head' },
    el('div', { class: 'chart__title' }, 'C_s(C_K)'),
    el('div', { class: 'chart__sub' }, 'log–log · the −3/4 exponent law')
  );
  const cCanvas = el('canvas', { height: 300 });
  const cLegend = el('div', { class: 'chart__legend' });
  chartCard.append(cHead, cCanvas, cLegend);
  mGrid.append(mLeft, chartCard);
  master.append(mGrid);

  function csOf(CK) { return 1 / (Math.PI * Math.pow(1.5 * CK, 0.75)); }

  function updateMaster() {
    const CK = Number(ckSlider.input.value);
    const cs = csOf(CK);
    const lilly = 0.17326;
    const delta = Math.abs(cs - lilly);
    csOut.textContent = cs.toFixed(9);
    lillyOut.textContent = lilly.toFixed(9);
    deltaOut.textContent = sci(delta, 3);
    drawMaster(CK);
  }

  function drawMaster(CK) {
    const pts = [];
    for (let i = 0; i <= 60; i++) {
      const x = 0.6 + (3.0 - 0.6) * (i / 60);
      pts.push([x, csOf(x)]);
    }
    line(cCanvas, {
      series: [{ name: 'C_s(C_K)', data: pts, color: themeColor('--violet'), width: 2.4, fill: true }],
      logX: true, logY: true,
      xLabel: 'C_K', yLabel: 'C_s',
      xTickFormat: v => v.toFixed(1),
      yTickFormat: v => v.toFixed(3),
      height: 300,
      legendEl: cLegend,
      annotation: 'C_K = 1.50 (experiment) → C_s = 0.17327 vs Lilly 0.17326'
    });
  }
  updateMaster();

  wrap.append(master);

  /* ---- precision table ---- */
  const digits = el('section', {});
  digits.append(sectionHead({ title: t('const.digits.title'), lead: t('const.digits.lead') }));
  const rows = [
    ['b = 1/(4π + 2√3)', CONSTANTS.b_str],
    ['θ_b (rad)', CONSTANTS.theta_b_rad_str],
    ['θ_b (deg)', CONSTANTS.theta_b_deg_str],
    ['cos θ_b = √(1 − b²)', CONSTANTS.cos_theta_b_str],
    ['ln(1 + b)', CONSTANTS.ln1pb_str],
    ['C_s (C_K = 1.5)', CONSTANTS.cs_CK_1p5],
    ['Klein closure', CONSTANTS.klein_closure]
  ];
  digits.append(dataTable({
    cols: [
      { key: 'k', label: t('common.test') },
      { key: 'v', label: t('common.value'), cls: 'num' }
    ],
    rows: rows.map(r => ({ k: r[0], v: r[1] })),
    caption: t('const.digitsCaption')
  }));
  wrap.append(digits);

  /* ---- related constants ---- */
  const rel = el('section', {});
  rel.append(sectionHead({ title: t('const.master.related') }));
  rel.append(grid([
    tile({ k: t('const.related.klein'), v: Number(CONSTANTS.klein_closure).toFixed(12), sub: 'the auxiliary bridge in the proof chain', accent: 'var(--violet)' }),
    tile({ k: t('const.related.ln'), v: Number(CONSTANTS.ln1pb).toFixed(15), sub: 'ln(1 + b)', accent: 'var(--cyan)' }),
    tile({ k: t('const.related.cos'), v: Number(CONSTANTS.cos_theta_b).toFixed(15), sub: '√(1 − b²)', accent: 'var(--teal)' }),
    tile({ k: 'C_K · C_s', v: '1.50 × 0.17327', sub: 'rigidly coupled — two faces of one physics', accent: 'var(--amber)' })
  ], 'grid--kpi'));
  wrap.append(rel);

  view.append(wrap);

  return () => window.removeEventListener('resize', onResize);
}

function langIsRu() { return document.documentElement.lang === 'ru'; }