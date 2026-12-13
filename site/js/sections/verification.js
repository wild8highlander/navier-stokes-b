/* ============================================================
   verification — the framework: tiers, matrix, chain, Lean core
   ============================================================ */

import { el, sci } from '../util.js';
import { t } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { VERIFICATION } from '../data/verification.js';
import { sectionHead, card, grid, tile, badge, dataTable, codeBlock, accordion, btn } from '../ui.js';
import { themeColor, line, bar } from '../charts.js';

const TIERS = [
  { id: 'formal', en: 'Formal (Tier 1)', ru: 'Формальный (уровень 1)',
    tool: 'Lean 4 v4.14 + Mathlib v4.14.0',
    what: { en: '352 theorems in fifteen modules, 0 `sorry`, 0 project axioms; the axiom base of 128 core theorems is printed by the audit file; the marked 3D gap is closed in Weak3D.lean.',
             ru: '352 теоремы в пятнадцати модулях, 0 `sorry`, 0 проектных аксиом; база аксиом 128 ключевых теорем печатается аудит-файлом; помеченный 3D-пробел закрыт в Weak3D.lean.' },
    link: 'verification/lean4/' },
  { id: 'computational', en: 'Computational (Tier 2)', ru: 'Вычислительный (уровень 2)',
    tool: 'Python (mpmath 50 digits) · Julia (stdlib-only, own FFT)',
    what: { en: 'The L1–L5 chain re-derived from first principles; the Julia chain adds L7, the Smagorinsky–Kolmogorov master relation at 50 digits.',
             ru: 'Цепочка L1–L5, перевыведенная с нуля; цепочка Julia добавляет L7 — мастер-соотношение Смагоринского–Колмогорова на 50 цифр.' },
    link: 'verification/scripts/' },
  { id: 'monolith', en: 'The monolith', ru: 'Монолит',
    tool: 'One stdlib-only file · 22 tasks · two passes',
    what: { en: 'Its own PNG/GIF/SVG/PDF renderer, with a Python mirror of the same contract in Julia.',
             ru: 'Собственный рендерер PNG/GIF/SVG/PDF и зеркало того же контракта на Julia.' },
    link: 'verification/verify_ns_full.py' },
  { id: 'physics', en: 'Physics runs', ru: 'Физические прогоны',
    tool: 'P1–P6 · JSON protocols · deterministic seeds',
    what: { en: 'Microphysics, convergence, buoyancy, ensemble, droplets, universality — every run pinned to a file.',
             ru: 'Микрофизика, сходимость, плавучесть, ансамбль, капли, универсальность — каждый прогон закреплён в файле.' },
    link: 'verification/code/' },
  { id: 'integrity', en: 'Integrity (whole tree)', ru: 'Целостность (всё дерево)',
    tool: 'verify_repo.py · five evidence groups',
    what: { en: 'Structure, trust base, Lean core, a live L1–L4 run and Makefile hygiene — re-derived in one deterministic command.',
             ru: 'Структура, база доверия, ядро Lean, живой прогон L1–L4 и гигиена Makefile — воспроизводится одной командой.' },
    link: 'verification/tools/audit/' },
  { id: 'cross', en: 'Cross-layer tests', ru: 'Межслойные тесты',
    tool: 'pytest · seconds · every push',
    what: { en: 'Lean structure plus numerical consistency; toolchain-locked tests auto-skip when the toolchain is absent.',
             ru: 'Структура Lean плюс числовая согласованность; тесты, требующие инструментария, авто-пропускаются при его отсутствии.' },
    link: 'verification/tests/' },
  { id: 'dynamics', en: 'Research lab (dynamics)', ru: 'Исследовательская лаборатория',
    tool: '3D pseudo-spectral NSE solver · BKM monitors',
    what: { en: 'dt/N extrapolation protocols and a b-rotation audit, with an EN/RU switchable interface.',
             ru: 'Протоколы экстраполяции по dt/N и аудит b-поворота, с переключаемым интерфейсом EN/RU.' },
    link: 'research_lab/' }
];

const EDITIONS = [
  { name: 'Julia', lang: 'reference', note: '6 200-line standalone bundle: own FFT, PNG, PDF, GIF encoders, TUI, 20 real flows', test: 'Julia 1.10.9, `--selftest` PASS' },
  { name: 'Python', lang: 'numpy vectorised', note: 'In-house FFT, full suite, PDF articles, GIF flows', test: 'selftest 12/12 PASS' },
  { name: 'C99', lang: 'zero dependencies', note: 'Own stored-deflate PNG, pthread-free, menu', test: 'selftest 10/10 PASS' },
  { name: 'C++17', lang: 'std::thread FFT', note: 'RAII, own PNG/GIF', test: 'selftest 10/10 PASS' },
  { name: 'Rust', lang: 'pure std', note: 'Scope-parallel FFT, no `unsafe` in the physics', test: 'selftest 10/10 PASS' },
  { name: 'Go', lang: 'goroutine FFT', note: 'stdlib `image/png` with real DEFLATE', test: 'selftest 10/10 PASS' },
  { name: 'PHP', lang: 'no extensions', note: 'GID-encoded PNG via `gzcompress` or stored blocks', test: 'selftest 8/8 PASS' },
  { name: 'Web', lang: 'single file', note: 'Web-Worker pseudo-spectral solver, viridis canvas, six UI languages', test: 'headless Chromium: 2-D + 3-D runs PASS' }
];

export function renderVerification(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§11 · §13', title: t('ver.title'), lead: t('ver.lead') }));

  /* ---- tiers ---- */
  const tiers = el('section', {});
  tiers.append(sectionHead({ title: t('ver.tiers') }));
  tiers.append(dataTable({
    cols: [
      { key: 'tier', label: t('ver.tiers') },
      { key: 'tool', label: t('th.toolchain'), cls: 'small' },
      { key: 'what', label: t('th.establishes'), cls: 'small muted' },
      { key: 'link', label: t('common.source'), render: r => el('a', { href: 'https://github.com/wild8highlander/navier-stokes-b/tree/main/' + r.link, target: '_blank', rel: 'noopener' }, r.link) }
    ],
    rows: TIERS.map(x => ({
      tier: document.documentElement.lang === 'ru' ? x.ru : x.en,
      tool: x.tool,
      what: document.documentElement.lang === 'ru' ? x.what.ru : x.what.en,
      link: x.link
    }))
  }));
  wrap.append(tiers);

  /* ---- coverage matrix ---- */
  const matrixSection = el('section', {});
  matrixSection.append(sectionHead({ title: t('ver.matrix.title'), lead: t('ver.matrix.lead') }));

  const matrix = el('div', { class: 'table-wrap' });
  const table = el('table', { class: 'data' });
  const levels = ['L1', 'L2', 'L3', 'L4', 'L5'];
  const tools = [
    { name: 'Lean 4', cells: ['full', 'full', 'full', 'full', 'full'] },
    { name: 'Python', cells: ['full', 'full', 'full', 'full', 'full'] },
    { name: 'Julia', cells: ['full', 'full', 'full', 'full', 'full'] },
    { name: 'Monolith', cells: ['full', 'full', 'full', 'full', 'full'] },
    { name: 'Auditor', cells: ['part', 'full', 'full', 'full', 'none'] },
    { name: 'pytest', cells: ['part', 'part', 'part', 'part', 'none'] }
  ];
  const thead = el('thead');
  const htr = el('tr');
  htr.append(el('th', {}, 'toolchain'));
  levels.forEach(l => htr.append(el('th', { class: 'center' }, l)));
  htr.append(el('th', {}, 'L7'));
  thead.append(htr);
  table.append(thead);
  const tb = el('tbody');
  tools.forEach(tw => {
    const tr = el('tr');
    tr.append(el('td', { class: 'lab' }, tw.name));
    tw.cells.forEach(c => tr.append(el('td', { class: 'center' },
      el('span', { class: 'matrix__cell ' + (c === 'full' ? 'is-full' : c === 'part' ? 'is-part' : 'is-none'), style: { margin: '0 auto', maxWidth: '38px' } }, '●')
    )));
    tr.append(el('td', { class: 'center' },
      el('span', { class: 'matrix__cell ' + (tw.name === 'Julia' || tw.name === 'Monolith' ? 'is-full' : 'is-none'), style: { margin: '0 auto', maxWidth: '38px' } }, '●')
    ));
    tb.append(tr);
  });
  table.append(tb);
  matrix.append(table);
  matrixSection.append(matrix);
  matrixSection.append(el('div', { class: 'chart mt-4' },
    el('div', { class: 'chart__head' },
      el('div', { class: 'chart__title' }, t('ver.matrix.title')),
      el('div', { class: 'chart__sub' }, '● full · partial · absent')
    ),
    el('img', { src: 'assets/figures/fig_verification_matrix.png', alt: 'verification coverage matrix', loading: 'lazy', style: { width: '100%', borderRadius: 'var(--r-md)' } })
  ));
  wrap.append(matrixSection);

  /* ---- the chain L1–L5 ---- */
  const chain = el('section', {});
  chain.append(sectionHead({ title: t('ver.levels.title') }));
  const ks = CONSTANTS.ks || {};
  const rows = [];

  const l1 = VERIFICATION.baseline.l1 || {};
  rows.push({ lvl: 'L1', what: 'exact constants from the closed forms (mpmath, 50 digits) + float64 cross-check',
    res: '0.0', note: 'all identities exact; sin θ_b − b = 0 by construction' });

  const l2 = ks.l2 || {};
  rows.push({ lvl: 'L2', what: 'rotation algebra: RᵀR = I, det R = 1, ‖u′‖ = ‖u‖, spectrum {1, e^(±iθ_b)}',
    res: sci(Math.max(...Object.values(l2).map(Number).filter(Number.isFinite)), 3),
    note: 'residuals ≤ 4.5×10⁻¹⁶ over 10⁵ vectors' });

  const l3 = ks.l3 || {};
  const order = l3['измеренный порядок RK4 (ожидается≈4)'];
  rows.push({ lvl: 'L3', what: 'Kirchhoff point-vortex system: Hamiltonicity, RK4 order, isometry of the flow',
    res: order ? Number(order).toFixed(4) : '—', note: 'RK4 order measured 4.0008; H-drift → 0 as dt⁴' });

  const l4 = ks.l4 || {};
  const energy = l4['энергия при повороте: |E′−E|/E'];
  rows.push({ lvl: 'L4', what: '2D NSE: ω′ = cos θ_b·ω identity, energy preservation, div u′ = −b·ω, max principle',
    res: energy ? sci(Number(energy), 3) : '—', note: 'residuals ≤ 7.1×10⁻¹⁴; energy error 2.2×10⁻¹⁶' });

  const l5 = VERIFICATION.baseline.l5 || {};
  rows.push({ lvl: 'L5', what: '3D Taylor–Green (N = 48, ν = 0.01, T = 6): BKM integral, true NSE vs continuous b-rotation',
    res: l5.true_nse ? sci(l5.max_dE_per_rotation, 3) : '—',
    note: 'I_BKM = ' + (l5.true_nse ? l5.true_nse.I_BKM.toFixed(4) : '—') + ' (NSE) / ' +
          (l5.b_rotation ? l5.b_rotation.I_BKM.toFixed(4) : '—') + ' (b-rotation); |ΔE|/rotation 1.4×10⁻⁹' });

  chain.append(dataTable({
    cols: [
      { key: 'lvl', label: t('common.lab'), cls: 'lab' },
      { key: 'what', label: 'what it establishes' },
      { key: 'res', label: 'worst residual', cls: 'num' },
      { key: 'note', label: 'recorded note', cls: 'small muted' }
    ],
    rows
  }));
  wrap.append(chain);

  /* ---- Lean core ---- */
  const lean = VERIFICATION.lean || { modules: [] };
  const leanSection = el('section', {});
  leanSection.append(sectionHead({ title: t('ver.lean.title'), lead: t('ver.lean.lead') }));
  leanSection.append(grid([
    tile({ k: t('ver.modules'), v: String(lean.modules.filter(m => !m.file.startsWith('Axiom') && m.file !== 'lakefile.lean').length), sub: 'Lean 4 source files', accent: 'var(--violet)' }),
    tile({ k: t('ver.theorems'), v: String(lean.total_theorems), sub: 'theorem and lemma declarations', accent: 'var(--teal)' }),
    tile({ k: t('ver.sorry'), v: String(lean.total_sorry), sub: 'across the whole core', accent: 'var(--rose)' }),
    tile({ k: 'lines', v: group(lean.total_lines), sub: 'lines of Lean 4', accent: 'var(--cyan)' })
  ], 'grid--kpi'));
  leanSection.append(el('div', { class: 'mt-4' }, dataTable({
    cols: [
      { key: 'file', label: t('th.module'), cls: 'lab' },
      { key: 'lines', label: t('th.lines'), cls: 'num' },
      { key: 'theorems', label: t('th.theorems'), cls: 'num' },
      { key: 'sorry', label: t('th.sorry'), cls: 'num' }
    ],
    rows: lean.modules.filter(m => m.file !== 'lakefile.lean')
  })));
  wrap.append(leanSection);

  /* ---- output contract ---- */
  const contract = el('section', {});
  contract.append(sectionHead({ title: t('ver.contract.title'), lead: t('ver.contract.lead') }));
  contract.append(grid([
    card([
      el('div', { class: 'card__kicker' }, t('ver.contractBanner')),
      codeBlock([
        '════════════════════════════════════════════════════',
        ' NSB VERIFIER · <section> · <language>',
        '════════════════════════════════════════════════════',
        '  [compute] b = 1/(4π + 2√3)  →  0.062381194121028227546…',
        '  [PASS]  RᵀR = I            max|RᵀR − I| = 4.44e-16',
        '  [PASS]  det R = 1          det R − 1   = −2.22e-16',
        '  [PASS]  ‖u′‖ = ‖u‖         max rel.dev  = 1.78e-15',
        'JSON: {"section": 5, "language": "python",',
        '       "values": {"I_BKM": 9.356022252080862},',
        '       "all_passed": true}'
      ].join('\n'))
    ]),
    card([
      el('div', { class: 'card__kicker' }, t('ver.contractCard')),
      el('p', { class: 'small' }, 'The Python chain, the Julia chain and the monolith each print the same verdict line. The cross-layer pytest suite binds the layers and fails CI on any disagreement; the formal tier mirrors the contract with lemma names, and its trust base is public and enumerable.'),
      el('div', { class: 'row' },
        btn('verification/README.md', 'https://github.com/wild8highlander/navier-stokes-b/blob/main/verification/README.md', { cls: 'btn btn--plain btn--sm', external: true }),
        btn('AxiomAudit.lean', 'https://github.com/wild8highlander/navier-stokes-b/blob/main/verification/lean4/Tests/AxiomAudit.lean', { cls: 'btn btn--plain btn--sm', external: true })
      )
    ])
  ], 'grid--2'));
  wrap.append(contract);

  /* ---- whole-tree integrity ---- */
  const audit = el('section', {});
  audit.append(sectionHead({ title: t('ver.audit.title'), lead: t('ver.audit.lead') }));
  audit.append(grid([
    card([
      el('div', { class: 'card__kicker' }, t('ver.auditGroups')),
      el('ul', { class: 'small' },
        el('li', {}, 'structure — the tree matches the declared layout'),
        el('li', {}, 'trust base — the axiom audit enumerates what the proofs rely on'),
        el('li', {}, 'Lean core — zero `sorry`, zero project axioms'),
        el('li', {}, 'live run — an actual L1–L4 execution, not a cached verdict'),
        el('li', {}, 'Makefile hygiene — every target documented and callable')
      )
    ]),
    card([
      el('div', { class: 'card__kicker' }, t('ver.auditCmd')),
      codeBlock('make verify-repo     # whole-tree audit\nmake verify-manifest  # sha256 of every file\nmake verify-all      # every suite\nmake help            # all targets')
    ])
  ], 'grid--2'));
  wrap.append(audit);

  /* ---- eight editions ---- */
  const langs = el('section', {});
  langs.append(sectionHead({ title: t('ver.langs.title'), lead: t('ver.langs.lead') }));
  langs.append(dataTable({
    cols: [
      { key: 'name', label: 'edition', cls: 'lab' },
      { key: 'lang', label: 'highlight' },
      { key: 'note', label: 'what it ships', cls: 'small muted' },
      { key: 'test', label: t('common.verdict'), cls: 'small' }
    ],
    rows: EDITIONS
  }));
  langs.append(el('div', { class: 'callout mt-4' }, el('p', {
    html: 'The cross-language physics agreement is measurable: the Taylor–Green run at <code>N=16, ν=0.02, T=0.6</code> gives <code>sup|ω|(T) = 1.7795</code> and <code>dλ/dt = −0.416</code> (R² = 1.00) <strong>identically</strong> in Python, C, C++, Rust, Go and PHP.'
  })));
  wrap.append(langs);

  view.append(wrap);
}

function group(n) {
  return Number(n).toLocaleString('en-US').replace(/,/g, '\u2009');
}