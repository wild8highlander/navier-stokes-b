/* ============================================================
   architecture — tree explorer, modules, dependency flow, services
   ============================================================ */

import { el } from '../util.js';
import { t, pick } from '../i18n.js';
import { TREE, ROOT_FILES, FLOW, MODULES, SERVICES } from '../data/architecture.js';
import { sectionHead, card, grid, tile, badge } from '../ui.js';

export function renderArchitecture(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§8', title: t('arch.title'), lead: t('arch.lead') }));

  /* ---- headline counts ---- */
  const totalFiles = TREE.reduce((a, d) => a + d.files, 0) + ROOT_FILES.length;
  wrap.append(grid([
    tile({ k: t('arch.counts') + ' · files', v: totalFiles.toLocaleString('en-US'), sub: 'in the working tree', accent: 'var(--cyan)' }),
    tile({ k: 'top-level directories', v: String(TREE.length), sub: 'each with its own README', accent: 'var(--teal)' }),
    tile({ k: 'modules', v: String(MODULES.length), sub: 'separated by role, not file type', accent: 'var(--violet)' }),
    tile({ k: 'Lean modules', v: '15', sub: '352 theorems · 0 sorry', accent: 'var(--amber)' }),
    tile({ k: 'language editions', v: '8', sub: 'one laboratory, eight ports', accent: 'var(--lime)' })
  ], 'grid--kpi'));

  /* ---- tree explorer ---- */
  const treeSection = el('section', {});
  treeSection.append(sectionHead({ title: t('arch.tree'), lead: t('arch.treeLead') }));

  const tree = el('div', { class: 'tree' });
  const root = el('details', { open: true });
  root.append(el('summary', { class: 'tree__row' },
    el('span', { class: 'tree__toggle' }, '▾'),
    el('span', { class: 'tree__icon' }, '▣'),
    el('strong', {}, 'navier-stokes-b/'),
    el('span', { class: 'tree__meta' }, totalFiles.toLocaleString('en-US') + ' ' + t('arch.filesLabel'))
  ));
  const rootList = el('ul');

  ROOT_FILES.forEach(f => {
    rootList.append(el('li', {},
      el('div', { class: 'tree__row' },
        el('span', { class: 'tree__toggle', hidden: true }, ''),
        el('span', { class: 'tree__icon', style: { color: 'var(--dim)' } }, '·'),
        el('span', {}, f.name),
        el('span', { class: 'tree__desc' }, pick(f))
      )
    ));
  });

  TREE.forEach(d => {
    const det = el('details', { open: d.name === 'verification' || d.name === 'data' });
    det.append(el('summary', { class: 'tree__row' },
      el('span', { class: 'tree__toggle' }, '▸'),
      el('span', { class: 'tree__icon' }, '▤'),
      el('strong', {}, d.name + '/'),
      el('span', { class: 'tree__desc' }, pick(d)),
      el('span', { class: 'tree__meta' }, d.files + ' ' + t('arch.filesLabel'))
    ));
    const list = el('ul');
    list.append(el('li', {}, el('div', { class: 'tree__row' },
      el('span', { class: 'tree__toggle', hidden: true }, ''),
      el('span', { style: { color: 'var(--accent)' } }, '📄'),
      el('span', {}, 'README.md'),
      el('span', { class: 'tree__desc' }, t('arch.dirReadme'))
    )));
    det.append(list);
    rootList.append(el('li', {}, det));
  });

  root.append(rootList);
  tree.append(root);
  treeSection.append(el('div', { class: 'card' }, tree));
  wrap.append(treeSection);

  /* ---- modules ---- */
  const modSection = el('section', {});
  modSection.append(sectionHead({ title: t('arch.modules') }));
  modSection.append(grid(MODULES.map(m => card([
    el('div', { class: 'card__kicker' }, m.code),
    el('h3', { style: { fontSize: 'var(--fs-md)' } }, pick(m.d)),
    el('p', { class: 'small' }, m.d.en),
    el('div', { class: 'row' },
      el('a', { class: 'btn btn--sm btn--plain', href: 'https://github.com/wild8highlander/navier-stokes-b/tree/main/' + m.link, target: '_blank', rel: 'noopener' }, m.link)
    )
  ])), 'grid--3'));
  wrap.append(modSection);

  /* ---- flow ---- */
  const flowSection = el('section', {});
  flowSection.append(sectionHead({ title: t('arch.flow') }));
  const flow = el('div', { class: 'flowmap' });
  FLOW.forEach((stage, si) => {
    const row = el('div', { class: 'flowmap__row' });
    row.append(el('div', { class: 'flow-node', style: { borderColor: 'color-mix(in srgb, var(--accent) 45%, var(--line))' } },
      el('strong', {}, stage.node.code),
      el('span', {}, pick(stage.node))
    ));
    stage.to.forEach(tn => {
      row.append(el('div', { class: 'flow-node' }, el('strong', {}, tn.code), el('span', {}, pick(tn))));
    });
    flow.append(row);
    if (si < FLOW.length - 1) flow.append(el('div', { class: 'flow-arrow' }, '↓'));
  });
  flowSection.append(flow);
  wrap.append(flowSection);

  /* ---- services ---- */
  const svc = el('section', {});
  svc.append(sectionHead({ title: t('arch.services'), lead: t('arch.servicesLead') }));
  svc.append(grid(SERVICES.map(s => card([el('p', { class: 'small' }, pick(s))])), 'grid--2'));
  wrap.append(svc);

  view.append(wrap);
}