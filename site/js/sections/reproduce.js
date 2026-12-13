/* ============================================================
   reproduce — commands, targets, CI gates and timings
   ============================================================ */

import { el } from '../util.js';
import { t } from '../i18n.js';
import { sectionHead, card, grid, tile, codeBlock, dataTable, badge } from '../ui.js';

const TARGETS = [
  ['install', 'Create the environment (conda or pip)', '—'],
  ['test', 'Run the pytest layer on the verification tree', '≈ 20 s'],
  ['verify-python', 'The aggregate runner over every Python suite', '≈ 30 s'],
  ['verify-lean', 'Build the Lean 4 core and print the axiom audit', '≈ 4 min'],
  ['verify-all', 'Every verification suite under one contract', '≈ 60 s'],
  ['verify-repo', 'The whole-tree audit — five evidence groups', '< 1 min'],
  ['verify-manifest', 'Check the tree against MANIFEST.json', '≈ 25 s'],
  ['manifest', 'Regenerate MANIFEST.json after legitimate changes', '≈ 25 s'],
  ['plots', 'Regenerate the publication plots at 300 dpi', '≈ 3 min'],
  ['help', 'List every target', '—']
];

const CI = [
  ['ruff lint', 'Style and import hygiene on the whole tree'],
  ['pytest · Python 3.11', 'The cross-layer test suite'],
  ['pytest · Python 3.12', 'The same suite on the reference interpreter'],
  ['aggregate verification smoke', 'Every Python suite under the output contract'],
  ["monolith CI preset", 'The self-contained 22-task verifier'],
  ['whole-tree audit', 'Five evidence groups, structure to Makefile hygiene'],
  ['research-lab smoke', 'The dynamics laboratory runs'],
  ['docs-hygiene README gate', 'Every directory keeps its README']
];

const TIMINGS = [
  ['L1–L4 (fast mode)', '8 s'],
  ['L5 (3D Taylor–Green)', '10–20 min'],
  ['monolith CI preset', '≈ 100 s'],
  ['aggregate runner, all suites', '≈ 30 s'],
  ['NSB-96 extra laboratories', '≈ 10 min'],
  ['P3 buoyancy', '≈ 15 min'],
  ['full run_all.sh chain', '≈ 40 min'],
  ['whole-tree audit', '< 1 min']
];

export function renderReproduce(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§10', title: t('repro.title'), lead: t('repro.lead') }));

  /* ---- requirements ---- */
  wrap.append(grid([
    tile({ k: 'Python', v: '3.11+', sub: 'reference interpreter 3.12', accent: 'var(--cyan)' }),
    tile({ k: 'packages', v: 'numpy · scipy · matplotlib · mpmath', sub: 'the monolith needs only the stdlib', accent: 'var(--teal)' }),
    tile({ k: 'Lean 4', v: 'v4.14', sub: 'with Mathlib v4.14.0 — optional tier', accent: 'var(--violet)' }),
    tile({ k: 'determinism', v: 'fixed seeds', sub: 'idempotent — safe to interrupt and rerun', accent: 'var(--amber)' })
  ], 'grid--kpi'));

  /* ---- commands ---- */
  const cmds = el('section', {});
  cmds.append(sectionHead({ title: t('repro.targets') }));
  cmds.append(el('div', { class: 'split' },
    card([
      el('div', { class: 'card__kicker' }, '1 — ' + t('repro.install')),
      codeBlock('conda env create -f environment.yml\n# or\nmake install')
    ]),
    card([
      el('div', { class: 'card__kicker' }, '2 — ' + t('repro.levels')),
      codeBlock([
        '# ' + t('repro.levelsFast'),
        'NSE3D_SKIP=1 python3 verification/scripts/python_levels/verify_all.py',
        '',
        '# ' + t('repro.levelsFull'),
        'python3 verification/scripts/python_levels/verify_all.py'
      ].join('\n'))
    ])
  ));
  cmds.append(el('div', { class: 'split mt-4' },
    card([
      el('div', { class: 'card__kicker' }, '3 — ' + t('repro.aggregate')),
      codeBlock([
        'make verify-python        # ' + t('repro.aggregate'),
        'make verify-repo          # ' + t('repro.repo'),
        'make verify-manifest      # ' + t('repro.manifest')
      ].join('\n'))
    ]),
    card([
      el('div', { class: 'card__kicker' }, '4 — ' + t('repro.labs')),
      codeBlock([
        'python3 research_col_smar/tools/nsb_extra_research.py --run all',
        'bash research_col_smar/tools/nsb_lab.sh',
        'python3 research_col_smar/code/python/run_all.py   # ' + t('repro.constants')
      ].join('\n'))
    ])
  ));
  cmds.append(el('div', { class: 'split mt-4' },
    card([
      el('div', { class: 'card__kicker' }, '5 — ' + t('repro.monolith')),
      codeBlock('python3 verification/verify_ns_full.py --ci')
    ]),
    card([
      el('div', { class: 'card__kicker' }, '6 — ' + t('repro.formal')),
      codeBlock('cd verification/lean4 && lake build\nlake env lean Tests/AxiomAudit.lean')
    ])
  ));
  wrap.append(cmds);

  /* ---- make targets ---- */
  const targets = el('section', {});
  targets.append(sectionHead({ title: t('repro.targets') }));
  targets.append(dataTable({
    cols: [
      { key: 't', label: t('th.target'), cls: 'lab' },
      { key: 'd', label: t('th.does') },
      { key: 'time', label: t('repro.times'), cls: 'num' }
    ],
    rows: TARGETS.map(x => ({ t: x[0], d: x[1], time: x[2] }))
  }));
  wrap.append(targets);

  /* ---- CI gates ---- */
  const ci = el('section', {});
  ci.append(sectionHead({ title: t('repro.ci'), lead: t('repro.ciLead') }));
  const ciGrid = el('div', { class: 'grid grid--3' });
  CI.forEach((c, i) => {
    ciGrid.append(el('div', { class: 'tile', style: { '--tile-accent': 'var(--teal)' } },
      el('div', { class: 'tile__k' }, 'gate ' + (i + 1)),
      el('div', { class: 'tile__v', style: { fontSize: '1rem' } }, c[0]),
      el('div', { class: 'tile__sub', style: { marginTop: '4px' } }, c[1])
    ));
  });
  ci.append(ciGrid);
  ci.append(el('div', { class: 'row mt-4' },
    badge('win', '8 / 8 PASS'),
    el('a', { class: 'btn btn--sm btn--plain', href: 'https://github.com/wild8highlander/navier-stokes-b/actions/workflows/ci.yml', target: '_blank', rel: 'noopener' }, 'ci.yml')
  ));
  wrap.append(ci);

  /* ---- timings ---- */
  const times = el('section', {});
  times.append(sectionHead({ title: t('repro.times') }));
  times.append(dataTable({
    cols: [
      { key: 't', label: t('th.stage') },
      { key: 'd', label: t('repro.times'), cls: 'num' }
    ],
    rows: TIMINGS.map(x => ({ t: x[0], d: x[1] }))
  }));
  times.append(el('div', { class: 'callout mt-4' }, el('p', {
    html: 'Rerunning any program on a fixed platform must reproduce the pinned values in <code>data/results/</code> to the stated tolerances. If it does not, that is treated as a bug — <a href="https://github.com/wild8highlander/navier-stokes-b/issues/new?template=verification_request.yml" target="_blank" rel="noopener">open a verification request</a>.'
  })));
  wrap.append(times);

  view.append(wrap);
}