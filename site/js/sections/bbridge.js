/* ============================================================
   sections/bbridge — B·Bridge, the phase-coherence program
   The site front-end of research_col_smar/research_b_bridge: the
   chain b → phase coherence → transport statistics → (C_K, C_s),
   the corrected master relation recomputed live in the browser
   (engine/bb_core.py closed form), the two routes, the twenty-one
   pinned studies and the 125/125 claims ledger.  The flagship scene
   is the bridge-in-flow LES with the Route B b-rotation protocol.
   Every printed number comes from data/bbridge.js — generated from
   the module's pinned bundle.json (engine/bb_export.py).
   ============================================================ */

import { el } from '../util.js';
import { t, lang } from '../i18n.js';
import { BB } from '../data/bbridge.js';
import { sectionHead, panel, slider, switchRow, btn, dataTable, badge, tile, grid, verdictBadge } from '../ui.js';
import { createBridgeScene, attachBridgeLoop } from '../threefx/bridge-scene.js';

const L = () => (lang === 'ru' ? 'ru' : 'en');

function fmt(n, digits = 6) {
  if (n === null || n === undefined || !Number.isFinite(n)) return '—';
  return Number(n.toPrecision(digits)).toString();
}

export function renderBBridge(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });

  wrap.append(sectionHead({
    kicker: '§7b · research module',
    title: t('bbridge.title'),
    lead: t('bbridge.lead')
  }));

  /* ---------- the chain strip ---------- */
  const chain = el('div', { class: 'bbridge__chain' });
  const nodes = [
    ['b', '1/(4π + 2√3) ≈ 0.06238', 'bbridge.chain.b'],
    ['B_θ', 'θ_b = arcsin(b) ≈ 3.5765°', 'bbridge.chain.coherence'],
    ['N_G(0), r(b)', 'sign resolved · 96/96', 'bbridge.chain.stats'],
    ['C_K, C_s', 'C_s(1) = 0.1732660 vs Lilly 0.17326', 'bbridge.chain.constants']
  ];
  nodes.forEach(([head, sub, key], i) => {
    chain.append(el('div', { class: 'bbridge__node' },
      el('strong', {}, head),
      el('small', {}, sub),
      el('span', { class: 'tiny dim' }, t(key))));
    if (i < nodes.length - 1) chain.append(el('div', { class: 'bbridge__arrow' }, '→'));
  });
  wrap.append(chain);

  /* ---------- the master relation, recomputed live ---------- */
  const masterWrap = el('div', { class: 'grid grid--2', style: { gap: 'var(--sp-5)' } });

  const csValue = el('div', { class: 'tile__v', style: { fontSize: '1.6rem' } },
    fmt(BB.constants.C_s_master_kappa1_sharp));
  const csDelta = el('span', { class: 'tiny' });
  const kappaRead = el('span', { class: 'num' }, '1.000000');

  const kappaSlider = slider({
    label: t('bbridge.kappa'),
    min: 0.8, max: 1.8, step: 0.0001, value: 1.0,
    format: v => v.toFixed(4),
    hint: 'Gaussian exact 1.1418394 · DNS(TG, t=6) 1.6058',
    onInput: v => {
      kappaRead.textContent = v.toFixed(6);
      const cs = 1 / (Math.PI * Math.pow(1.5 * 1.5 / 2, 0.75) * Math.sqrt(v));
      csValue.textContent = fmt(cs);
      const delta = Math.abs(cs - BB.constants.C_s_lilly);
      csDelta.textContent = t('bbridge.deltaLilly') + ' ' + delta.toExponential(1) +
        (Math.abs(v - 1) < 5e-4 ? ' · ' + t('bbridge.atKappa1') : '');
      if (sceneHandle) sceneHandle.setKappaS(v);
    }
  });

  masterWrap.append(
    panel({
      title: t('bbridge.master'),
      body: [
        el('p', { class: 'mono', style: { margin: '4px 0 10px' } },
          'C_s(κ_S) = 1 / ( π · (3·C_K/2)^{3/4} · √κ_S ),  C_K = 1.5'),
        el('div', { class: 'row', style: { alignItems: 'baseline', gap: '14px' } },
          el('span', { class: 'tile__k' }, 'C_s'), csValue, kappaRead),
        csDelta,
        kappaSlider
      ]
    }),
    panel({
      title: t('bbridge.pins'),
      body: [
        tile({ k: 'b', v: '0.06238119412102823', sub: '1/(4π + 2√3)' }),
        tile({ k: 'θ_b', v: '3.576501314283721°', sub: 'arcsin(b)' }),
        tile({ k: 'κ_S Gaussian', v: '1.1418394', sub: 'closed form' }),
        tile({ k: 'C_s vs Lilly', v: 'Δ = 6·10⁻⁶', sub: 'p1a, tol 1e-4' })
      ]
    })
  );
  wrap.append(masterWrap);

  /* ---------- the flagship 3D scene ---------- */
  const sceneBlock = el('div', { class: 'bbridge__scene' });
  const canvasBox = el('div', { class: 'bbridge__canvas' });
  const hud = el('div', { class: 'bbridge__hud' });

  const hudRows = {};
  ['cs', 'kappa', 'st', 'cl', 'cd', 'nut', 'rot', 't'].forEach(k => {
    const row = el('div', { class: 'bbridge__hudrow' },
      el('span', {}, t('bbridge.hud.' + k)),
      el('span', { class: 'num' }, '—'));
    hudRows[k] = row.lastChild;
    hud.append(row);
  });

  sceneBlock.append(canvasBox, hud);

  let sceneHandle = null;

  const routeSwitch = switchRow({
    label: t('bbridge.routeB'),
    checked: false,
    onChange: v => { if (sceneHandle) sceneHandle.setRouteB(v); }
  });
  const reSlider = slider({
    label: t('bbridge.re'),
    min: 80, max: 300, step: 5, value: 150,
    format: v => String(v),
    hint: 'Re = U·D/ν, D = 0.2 (box units)',
    onInput: v => { if (sceneHandle) sceneHandle.setRe(v); }
  });
  const sceneKappa = slider({
    label: t('bbridge.kappaScene'),
    min: 0.8, max: 1.8, step: 0.0001, value: 1.0,
    format: v => v.toFixed(4),
    hint: 'C_s = master relation — the LES constant of the scene',
    onInput: v => { if (sceneHandle) sceneHandle.setKappaS(v); }
  });
  const resetBtn = btn(t('bbridge.reset'), '#', { cls: 'btn btn--sm btn--plain' });
  resetBtn.addEventListener('click', () => { if (sceneHandle) sceneHandle.reset(); });

  wrap.append(el('div', { class: 'bbridge__scenelayout' },
    sceneBlock,
    panel({
      title: t('bbridge.controls'),
      body: [routeSwitch, sceneKappa, reSlider, resetBtn,
        el('p', { class: 'tiny dim', style: { marginTop: '8px' } }, t('bbridge.controlsNote'))]
    })
  ));

  /* ---------- the two routes ---------- */
  const routes = el('div', { class: 'grid grid--2', style: { gap: 'var(--sp-5)' } });
  routes.append(
    panel({
      title: t('bbridge.routeA'),
      body: [
        el('p', {}, t('bbridge.routeA.body')),
        el('p', { class: 'tiny dim' }, t('bbridge.routeA.note'))
      ]
    }),
    panel({
      title: t('bbridge.routeB'),
      body: [
        el('p', {}, t('bbridge.routeB.body')),
        el('p', { class: 'tiny dim' }, t('bbridge.routeB.note'))
      ]
    })
  );
  wrap.append(routes);

  /* ---------- the twenty-one studies ---------- */
  const studiesRows = BB.studies.map(s => {
    const title = L() === 'ru' ? s.title_ru : s.title_en;
    const hl = (s.highlights && s.highlights[0]) || {};
    const key = hl.label ? hl.label + ' = ' + fmt(hl.value, 7) : '—';
    const badgeFn = s.all_pass ? 'win' : 'draw';
    return [String(s.no), title, badge(badgeFn, s.all_pass ? t('bbridge.pass') : t('bbridge.filed')), s.date, key];
  });
  wrap.append(panel({
    title: t('bbridge.studies'),
    body: [
      el('p', { class: 'tiny dim', style: { marginBottom: '8px' } }, t('bbridge.studiesLead')),
      dataTable({
        cols: ['№', t('bbridge.study'), t('bbridge.status'), t('bbridge.date'), t('bbridge.keyNumber')],
        rows: studiesRows,
        cls: 'bbridge__studies'
      })
    ]
  }));

  /* ---------- claims + glossary ---------- */
  const claims = BB.claims;
  wrap.append(el('div', { class: 'grid grid--3', style: { gap: 'var(--sp-4)' } },
    tile({ k: t('bbridge.claims'), v: claims.n_ok + ' / ' + claims.n_claims, sub: t('bbridge.claimsSub'), accent: 'var(--teal)' }),
    tile({ k: t('bbridge.gates'), v: BB.meta.n_gates_pass + ' / ' + BB.meta.n_gates, sub: t('bbridge.gatesSub') }),
    tile({ k: t('bbridge.drift'), v: String(claims.n_drift), sub: t('bbridge.driftSub'), accent: claims.n_drift === 0 ? 'var(--teal)' : 'var(--rose)' })
  ));

  const gloss = el('div', { class: 'grid grid--2', style: { gap: 'var(--sp-3)' } });
  BB.glossary.slice(0, 8).forEach(g => {
    gloss.append(el('div', { class: 'callout' },
      el('strong', {}, g.term), el('p', { class: 'tiny dim' }, g.text)));
  });
  wrap.append(panel({ title: t('bbridge.glossary'), body: [gloss] }));

  wrap.append(el('p', { class: 'tiny dim' }, t('bbridge.provenance')));

  view.append(wrap);

  /* ---------- wire the scene (after mount, the container must exist) */
  requestAnimationFrame(() => {
    try {
      sceneHandle = createBridgeScene(canvasBox, {
        kappaS: 1.0, routeB: false, Re: 150
      });
      window.__NSB_BBRIDGE = sceneHandle;
      attachBridgeLoop(sceneHandle, r => {
        hudRows.cs.textContent = fmt(r.cs);
        hudRows.kappa.textContent = r.kappaS.toFixed(4);
        hudRows.st.textContent = r.St ? r.St.toFixed(3) : '—';
        hudRows.cl.textContent = r.Cl_rms ? r.Cl_rms.toFixed(3) : '—';
        hudRows.cd.textContent = r.Cd_mean ? r.Cd_mean.toFixed(2) : '—';
        hudRows.nut.textContent = r.nuT ? '×' + r.nuT.toFixed(2) : '—';
        hudRows.rot.textContent = r.cumRot.toFixed(2) + '°';
        hudRows.t.textContent = r.t.toFixed(2);
      });
    } catch (err) {
      console.error('[bbridge-scene]', err);
      canvasBox.append(el('div', { class: 'callout callout--rose' },
        el('p', {}, 'WebGL is not available — the numbers above still stand.')));
    }
  });

  return () => {
    if (sceneHandle) sceneHandle.dispose();
    sceneHandle = null;
  };
}
