/* ============================================================
   sections/manifest — the repository index
   ------------------------------------------------------------
   The pinned MANIFEST.json of the tree: 2 263 files with their
   size and the first twelve digits of their SHA-256.  Here the
   tree is drawn as a treemap, counted by directory and by
   extension, and searched file by file.
   ============================================================ */

import { el, bytes, group, sci } from '../util.js';
import { t } from '../i18n.js';
import { MANIFEST_INDEX } from '../data/manifest-index.js';
import { sectionHead, panel, badge, tile, dataTable, callout } from '../ui.js';
import { bar } from '../charts.js';

const TOP = ['.github', 'assets', 'data', 'manuscript', 'papers', 'nsb-lab-multilang',
  'nsb-lab-research', 'nsb_kit', 'research_col_smar', 'research_webapp_fluid',
  'verification', 'site', 'tools'];

/* ---------- tree statistics ---------- */

function buildStats() {
  const byTop = new Map();
  const byExt = new Map();
  const byDir = new Map();
  let total = 0;
  for (const [path, size] of MANIFEST_INDEX) {
    total += size || 0;
    const parts = path.split('/');
    const top = parts.length > 1 ? parts[0] : '(root)';
    byTop.set(top, (byTop.get(top) || 0) + (size || 0));
    const ext = (path.match(/\.([A-Za-z0-9_+-]+)$/) || [, '(none)'])[1].toLowerCase();
    byExt.set(ext, (byExt.get(ext) || 0) + 1);
    const dir = parts.slice(0, -1).join('/') || '(root)';
    if (!byDir.has(dir)) byDir.set(dir, []);
    byDir.get(dir).push([path, size]);
  }
  return { byTop, byExt, byDir, total };
}

/* ---------- a squarified treemap ---------- */

function treemap(items, x, y, w, h) {
  // items: [{label, value, color}] → [{label, value, x, y, w, h}]
  const out = [];
  let rest = items.filter(i => i.value > 0);
  if (!rest.length) return out;
  const total = rest.reduce((a, i) => a + i.value, 0);
  let cx = x, cy = y, cw = w, ch = h;
  let idx = 0;
  while (idx < rest.length) {
    const horizontal = cw >= ch;
    const side = horizontal ? ch : cw;
    let rowSum = 0;
    let row = [];
    while (idx < rest.length) {
      const v = rest[idx].value;
      const nextSum = rowSum + v;
      // the aspect ratio of the row if it were added
      const area = (v / total) * w * h;
      const len = area / side;
      const ratio = len / side;
      if (row.length && ratio > 1.9) break;
      row.push(rest[idx]);
      rowSum = nextSum;
      idx++;
    }
    const rowArea = (rowSum / total) * w * h;
    const rowLen = rowArea / side;
    let offset = 0;
    row.forEach(item => {
      const frac = item.value / rowSum;
      const len = rowLen * frac;
      if (horizontal) {
        out.push({ label: item.label, value: item.value, x: cx, y: cy + offset, w: len, h: rowLen });
      } else {
        out.push({ label: item.label, value: item.value, x: cx + offset, y: cy, w: rowLen, h: len });
      }
      offset += len;
    });
    if (horizontal) { cx += rowLen; cw -= rowLen; }
    else { cy += rowLen; ch -= rowLen; }
  }
  return out;
}

export function renderManifest(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§12 · the tree',
    title: t('manifest.title'),
    lead: t('manifest.lead')
  }));

  const stats = buildStats();
  const topSorted = [...stats.byTop.entries()].sort((a, b) => b[1] - a[1]);
  const extSorted = [...stats.byExt.entries()].sort((a, b) => b[1] - a[1]);
  const dirCount = stats.byDir.size;
  const extCount = stats.byExt.size;

  wrap.append(el('div', { class: 'grid grid--4' },
    tile({ k: t('manifest.tile.files'), v: group(MANIFEST_INDEX.length), sub: t('manifest.tile.filesSub') }),
    tile({ k: t('manifest.tile.size'), v: bytes(stats.total), sub: t('manifest.tile.sizeSub') }),
    tile({ k: t('manifest.tile.dirs'), v: group(dirCount), sub: t('manifest.tile.dirsSub') }),
    tile({ k: t('manifest.tile.ext'), v: group(extCount), sub: t('manifest.tile.extSub') })
  ));

  /* ---------- the treemap ---------- */
  const treeCanvas = el('canvas', { class: 'manifest__tree' });
  const treePanel = panel({
    title: t('manifest.panels.tree'),
    body: el('div', {},
      treeCanvas,
      el('p', { class: 'tiny dim' }, t('manifest.treeNote'))
    )
  });
  wrap.append(treePanel);

  function drawTree() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = treeCanvas.clientWidth || 900;
    const h = 420;
    treeCanvas.width = Math.round(w * dpr);
    treeCanvas.height = Math.round(h * dpr);
    treeCanvas.style.height = h + 'px';
    const ctx = treeCanvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const palette = ['#2dd4bf', '#56ccf2', '#a78bfa', '#fbbf4c', '#fb7185', '#a3e635',
      '#60a5fa', '#f472b6', '#2dd4bf', '#fb923c', '#c084fc', '#34d399', '#facc15'];
    const items = topSorted.map(([name, value], i) => ({
      label: name, value, color: palette[i % palette.length]
    }));
    const boxes = treemap(items, 0, 0, w, h);
    boxes.forEach(b => {
      const pad = 2;
      ctx.fillStyle = b.color + '2e';
      ctx.fillRect(b.x + pad, b.y + pad, Math.max(1, b.w - pad * 2), Math.max(1, b.h - pad * 2));
      ctx.strokeStyle = b.color + '88';
      ctx.lineWidth = 1;
      ctx.strokeRect(b.x + pad + 0.5, b.y + pad + 0.5, Math.max(1, b.w - pad * 2 - 1), Math.max(1, b.h - pad * 2 - 1));
      if (b.w > 58 && b.h > 22) {
        ctx.fillStyle = 'rgba(233,240,251,.92)';
        ctx.font = '600 11px ui-sans-serif, system-ui, sans-serif';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'top';
        ctx.fillText(b.label, b.x + 9, b.y + 8);
        if (b.h > 40) {
          ctx.fillStyle = 'rgba(233,240,251,.6)';
          ctx.font = '10px ui-monospace, monospace';
          ctx.fillText(bytes(b.value), b.x + 9, b.y + 22);
        }
      }
    });
  }
  requestAnimationFrame(drawTree);
  window.addEventListener('resize', () => requestAnimationFrame(drawTree));

  /* ---------- the counters ---------- */
  const sizeChart = el('canvas', { class: 'chart' });
  const extChart = el('canvas', { class: 'chart' });
  const charts = el('div', { class: 'grid grid--2' },
    el('div', { class: 'card' }, el('h4', { class: 'card__title' }, t('manifest.chartSize')), sizeChart),
    el('div', { class: 'card' }, el('h4', { class: 'card__title' }, t('manifest.chartExt')), extChart)
  );
  wrap.append(charts);

  function drawCharts() {
    bar(sizeChart, {
      categories: topSorted.map(e => e[0]),
      series: [{ name: 'bytes', data: topSorted.map(e => e[1]), color: 'var(--cyan)' }],
      horizontal: true,
      height: Math.max(220, topSorted.length * 24 + 50),
      valueFormat: v => bytes(v)
    });
    const topExt = extSorted.slice(0, 14);
    bar(extChart, {
      categories: topExt.map(e => e[0]),
      series: [{ name: 'files', data: topExt.map(e => e[1]), color: 'var(--violet)' }],
      horizontal: true,
      height: Math.max(220, topExt.length * 24 + 50),
      valueFormat: v => String(v)
    });
  }
  requestAnimationFrame(drawCharts);
  window.addEventListener('resize', () => requestAnimationFrame(drawCharts));

  /* ---------- the file list ---------- */
  const state = { q: '', top: 'all', ext: 'all' };
  const search = el('input', { class: 'input', type: 'search', placeholder: t('manifest.search') });
  search.addEventListener('input', () => { state.q = search.value.toLowerCase(); renderList(); });

  const topSel = el('select', { class: 'picker' });
  [{ id: 'all', label: t('manifest.filter.all') }].concat(
    topSorted.map(e => ({ id: e[0], label: e[0] }))
  ).forEach(o => {
    const opt = el('option', { value: o.id }, o.label);
    if (o.id === 'all') opt.selected = true;
    topSel.append(opt);
  });
  topSel.addEventListener('change', () => { state.top = topSel.value; renderList(); });

  const extSel = el('select', { class: 'picker' });
  [{ id: 'all', label: t('manifest.filter.all') }].concat(
    extSorted.slice(0, 40).map(e => ({ id: e[0], label: '.' + e[0] }))
  ).forEach(o => {
    const opt = el('option', { value: o.id }, o.label);
    if (o.id === 'all') opt.selected = true;
    extSel.append(opt);
  });
  extSel.addEventListener('change', () => { state.ext = extSel.value; renderList(); });

  const listHost = el('div');
  const listCount = el('p', { class: 'tiny dim' });

  const listPanel = panel({
    title: t('manifest.panels.files'),
    body: el('div', { class: 'stack', style: { gap: '12px' } },
      el('div', { class: 'row', style: { gap: '8px', flexWrap: 'wrap' } }, search, topSel, extSel),
      listCount, listHost
    )
  });
  wrap.append(listPanel);

  function renderList() {
    let rows = MANIFEST_INDEX;
    if (state.top !== 'all') rows = rows.filter(r => r[0].split('/')[0] === state.top);
    if (state.ext !== 'all') rows = rows.filter(r => (r[0].match(/\.([A-Za-z0-9_+-]+)$/) || [, ''])[1].toLowerCase() === state.ext);
    if (state.q) rows = rows.filter(r => r[0].toLowerCase().includes(state.q));
    rows = [...rows].sort((a, b) => (b[1] || 0) - (a[1] || 0));

    listCount.textContent = t('manifest.count').replace('{n}', group(rows.length)).replace('{total}', group(MANIFEST_INDEX.length));

    const shown = rows.slice(0, 300);
    listHost.innerHTML = '';
    listHost.append(dataTable({
      cols: [
        { label: t('manifest.col.path'), key: 'p', render: r => el('span', { class: 'mono tiny' }, r.p) },
        { label: t('manifest.col.size'), key: 's', render: r => bytes(r.s) },
        { label: t('manifest.col.sha'), key: 'h', render: r => el('span', { class: 'mono tiny dim' }, r.h) }
      ],
      rows: shown.map(r => ({ p: r[0], s: r[1], h: r[2] })),
      cls: 'data--compact'
    }));
    if (rows.length > shown.length) {
      listHost.append(el('p', { class: 'tiny dim' },
        t('manifest.more').replace('{n}', group(rows.length - shown.length))));
    }
  }
  renderList();

  /* ---------- the largest files ---------- */
  const biggest = [...MANIFEST_INDEX].sort((a, b) => (b[1] || 0) - (a[1] || 0)).slice(0, 15);
  wrap.append(panel({
    title: t('manifest.panels.biggest'),
    body: dataTable({
      cols: [
        { label: t('manifest.col.path'), key: 'p', render: r => el('span', { class: 'mono tiny' }, r.p) },
        { label: t('manifest.col.size'), key: 's', render: r => bytes(r.s) },
        { label: t('manifest.col.share'), key: 'sh', render: r => (r.s / stats.total * 100).toFixed(2) + '%' }
      ],
      rows: biggest.map(r => ({ p: r[0], s: r[1] })),
      cls: 'data--compact'
    })
  }));

  wrap.append(callout(t('manifest.honesty'), 'callout--amber'));

  view.append(wrap);

  return () => { };
}
