/* ============================================================
   overview — the front page of the programme
   ============================================================ */

import { el } from '../util.js';
import { t, pick } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { VERIFICATION } from '../data/verification.js';
import { FLOW, MODULES } from '../data/architecture.js';
import { sectionHead, card, grid, tile, btn, callout } from '../ui.js';

export function renderOverview(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-7)' } });

  /* ---------------- hero ---------------- */
  const hero = el('section', { class: 'hero' });
  const heroGrid = el('div', { class: 'hero__grid' });

  const left = el('div', {});
  left.append(el('div', { class: 'hero__eyebrow' }, el('span', { class: 'badge__dot' }), t('hero.eyebrow')));
  left.append(el('h1', { html: t('hero.title') }));
  left.append(el('p', { class: 'hero__lead', html: t('hero.lead') }));

  const formulas = el('div', { class: 'hero__formula' });
  [
    ['hero.formula1', 'hero.formula1note'],
    ['hero.formula2', 'hero.formula2note'],
    ['hero.formula3', 'hero.formula3note']
  ].forEach(([k, n]) => {
    formulas.append(el('div', { class: 'fx' }, t(k), el('small', {}, t(n))));
  });
  left.append(formulas);

  left.append(el('div', { class: 'row' },
    btn(t('hero.ctaLab'), '#/lab3d', { icon: true }),
    btn(t('hero.ctaPaper'), '#/papers', { cls: 'btn btn--ghost' }),
    btn(t('hero.ctaVerify'), '#/verification', { cls: 'btn btn--plain' })
  ));

  const badges = el('div', { class: 'hero__badges' });
  [
    ['WIN 67 · DRAW 7 · LOSS 2', 'var(--teal)'],
    ['Lean 4 · 0 sorry', 'var(--violet)'],
    ['P1–P7 executed', 'var(--cyan)'],
    ['8 language editions', 'var(--amber)'],
    ['MIT/own renderer · 0 dependencies', 'var(--muted)']
  ].forEach(([txt, col]) => {
    const b = el('span', { class: 'chip', style: { color: col } }, txt);
    badges.append(b);
  });
  left.append(badges);

  const art = el('div', { class: 'hero__art' });
  art.append(el('img', {
    src: 'assets/brand/logo_animated.svg',
    alt: 'navier-stokes-b — animated mark',
    width: 320, height: 320, loading: 'eager'
  }));

  heroGrid.append(left, art);
  hero.append(heroGrid);
  hero.append(el('div', { class: 'hero__banner' },
    el('img', { src: 'assets/brand/hero_animated.svg', alt: 'the b-correction, the proof chain and the executed programme', loading: 'lazy' })
  ));
  wrap.append(hero);

  /* ---------------- KPI tiles ---------------- */
  const kpis = grid([
    tile({ k: 'b', v: CONSTANTS.b_float.toFixed(10), sub: '1 / (4π + 2√3)', accent: 'var(--teal)' }),
    tile({ k: 'θ_b', v: CONSTANTS.theta_b_deg.toFixed(6) + '°', sub: 'arcsin(b) — 3.576501°', accent: 'var(--cyan)' }),
    tile({ k: 'C_s (C_K = 1.5)', v: '0.17326596', sub: 'vs Lilly 0.17326 — Δ 6·10⁻⁶', accent: 'var(--violet)' }),
    tile({ k: t('ov.kpi.title') + ' · labs', v: '67 / 7 / 2', sub: 'WIN · DRAW · LOSS, NSB-96', accent: 'var(--amber)' }),
    tile({ k: 'P1–P7', v: '7 / 7', sub: 'pre-registered and executed', accent: 'var(--lime)' }),
    tile({ k: 'Lean 4 theorems', v: String(VERIFICATION.lean.total_theorems), sub: '0 sorry · 0 project axioms', accent: 'var(--rose)' })
  ], 'grid--kpi');
  wrap.append(kpis);

  /* ---------------- the claim ---------------- */
  const claim = el('section', {});
  claim.append(sectionHead({ kicker: '§1–§2', title: t('ov.claim.title'), lead: t('ov.claim.lead') }));
  claim.append(grid([
    card([
      el('div', { class: 'card__kicker' }, '01'),
      el('h3', {}, t('ov.claim1.h')),
      el('p', {}, t('ov.claim1.p'))
    ]),
    card([
      el('div', { class: 'card__kicker' }, '02'),
      el('h3', {}, t('ov.claim2.h')),
      el('p', {}, t('ov.claim2.p'))
    ]),
    card([
      el('div', { class: 'card__kicker' }, '03'),
      el('h3', {}, t('ov.claim3.h')),
      el('p', {}, t('ov.claim3.p'))
    ]),
    card([
      el('div', { class: 'card__kicker' }, '04'),
      el('h3', {}, t('ov.claim4.h')),
      el('p', {}, t('ov.claim4.p'))
    ])
  ], 'grid--2'));
  wrap.append(claim);

  /* ---------------- pipeline ---------------- */
  const pipe = el('section', {});
  pipe.append(sectionHead({ kicker: '§8', title: t('ov.pipeline.title'), lead: t('ov.pipeline.lead') }));
  const flow = el('div', { class: 'flowmap' });
  FLOW.forEach((stage, si) => {
    const row = el('div', { class: 'flowmap__row' });
    const node = el('div', { class: 'flow-node', style: { borderColor: 'color-mix(in srgb, var(--accent) 40%, var(--line))' } },
      el('strong', {}, stage.node.code),
      el('span', {}, pick(stage.node))
    );
    row.append(node);
    stage.to.forEach(tn => {
      row.append(el('div', { class: 'flow-node' }, el('strong', {}, tn.code), el('span', {}, pick(tn))));
    });
    flow.append(row);
    if (si < FLOW.length - 1) flow.append(el('div', { class: 'flow-arrow' }, '↓'));
  });
  pipe.append(flow);
  wrap.append(pipe);

  /* ---------------- reading paths ---------------- */
  const read = el('section', {});
  read.append(sectionHead({ kicker: '§9', title: t('ov.read.title'), lead: t('ov.read.lead') }));
  const readGrid = grid([
    card([el('h3', {}, t('ov.read1.h')), el('p', {}, t('ov.read1.p')),
      el('div', { class: 'chip-row' }, el('span', { class: 'chip' }, '~120 KB · 15 pages'))]),
    card([el('h3', {}, t('ov.read2.h')), el('p', {}, t('ov.read2.p')),
      el('div', { class: 'chip-row' }, el('span', { class: 'chip' }, '~2.3 MB · full paper'))]),
    card([el('h3', {}, t('ov.read3.h')), el('p', {}, t('ov.read3.p')),
      el('div', { class: 'chip-row' }, el('span', { class: 'chip' }, 'RU/EN · PDF/DOCX'))]),
    card([el('h3', {}, t('ov.read4.h')), el('p', {}, t('ov.read4.p')),
      el('div', { class: 'chip-row' }, el('span', { class: 'chip' }, '13 labs · φ-audit'))])
  ], 'grid--2');
  read.append(readGrid);
  read.append(el('div', { class: 'row mt-4' },
    btn(t('nav.papers'), '#/papers', { cls: 'btn btn--ghost' }),
    btn(t('nav.reproduce'), '#/reproduce', { cls: 'btn btn--plain' })
  ));
  wrap.append(read);

  /* ---------------- principles ---------------- */
  const pr = el('section', {});
  pr.append(sectionHead({ kicker: '§13', title: t('ov.principles.title') }));
  pr.append(grid([
    card([el('h4', {}, t('ov.p1.h')), el('p', {}, t('ov.p1.p'))]),
    card([el('h4', {}, t('ov.p2.h')), el('p', {}, t('ov.p2.p'))]),
    card([el('h4', {}, t('ov.p3.h')), el('p', {}, t('ov.p3.p'))]),
    card([el('h4', {}, t('ov.p4.h')), el('p', {}, t('ov.p4.p'))])
  ], 'grid--2'));
  wrap.append(pr);

  /* ---------------- module index ---------------- */
  const mods = el('section', {});
  mods.append(sectionHead({ kicker: '§8', title: t('arch.modules') }));
  mods.append(grid(MODULES.map(m => card([
    el('div', { class: 'card__kicker' }, m.code),
    el('h4', {}, pick(m.d)),
    el('p', { class: 'small' }, m.d.en),
    el('div', { class: 'chip-row' }, el('span', { class: 'chip' }, m.link))
  ])), 'grid--3'));
  wrap.append(mods);

  wrap.append(callout(el('div', {},
    el('p', { html: '<strong>' + t('common.source') + ':</strong> ' + t('footer.built') + ' — <a href="https://github.com/wild8highlander/navier-stokes-b">github.com/wild8highlander/navier-stokes-b</a>' })
  )));

  view.append(wrap);
}