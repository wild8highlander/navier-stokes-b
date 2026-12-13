/* ============================================================
   sections/atlas — one algorithm, eight languages
   ------------------------------------------------------------
   The laboratory exists in eight editions.  The table of the same
   initial condition — the Taylor–Green vortex — is shown side by
   side, with the real source lines extracted from each edition.
   ============================================================ */

import { el, group } from '../util.js';
import { t } from '../i18n.js';
import { ATLAS } from '../data/atlas.js';
import { sectionHead, panel, badge, tile, dataTable, callout } from '../ui.js';
import { codeBlock } from '../ui.js';

const KEYWORDS = {
  julia: ['function', 'end', 'for', 'in', 'return', 'const', 'let', 'if', 'else', 'while', 'struct', 'module', 'using', 'import', 'begin', 'nothing', 'true', 'false', 'do', 'break', 'continue', 'macro', 'export'],
  python: ['def', 'return', 'for', 'in', 'if', 'elif', 'else', 'while', 'import', 'from', 'as', 'class', 'lambda', 'None', 'True', 'False', 'with', 'try', 'except', 'raise', 'global', 'pass', 'break', 'continue', 'yield', 'and', 'or', 'not'],
  c: ['static', 'void', 'int', 'double', 'float', 'char', 'long', 'short', 'unsigned', 'signed', 'struct', 'return', 'for', 'while', 'if', 'else', 'switch', 'case', 'break', 'continue', 'sizeof', 'typedef', 'const', 'malloc', 'free', 'NULL', 'inline'],
  cpp: ['static', 'void', 'int', 'double', 'float', 'auto', 'const', 'return', 'for', 'while', 'if', 'else', 'struct', 'class', 'using', 'namespace', 'template', 'typename', 'std', 'vector', 'size_t', 'new', 'delete', 'true', 'false', 'inline', 'nullptr'],
  rust: ['fn', 'let', 'mut', 'return', 'for', 'in', 'while', 'if', 'else', 'match', 'struct', 'impl', 'pub', 'use', 'mod', 'let', 'vec', 'Vec', 'const', 'static', 'true', 'false', 'usize', 'f64', 'i32', 'as'],
  go: ['func', 'return', 'for', 'range', 'if', 'else', 'var', 'const', 'type', 'struct', 'package', 'import', 'nil', 'true', 'false', 'make', 'new', 'len', 'float64', 'int', 'defer', 'go', 'switch', 'case'],
  php: ['function', 'return', 'for', 'foreach', 'as', 'if', 'else', 'while', 'class', 'public', 'private', 'static', 'const', 'true', 'false', 'null', 'array', 'echo', 'new', 'use', 'namespace', 'break', 'continue'],
  web: ['function', 'return', 'for', 'var', 'let', 'const', 'if', 'else', 'while', 'new', 'self', 'null', 'true', 'false', 'Math', 'Float32Array', 'Float64Array', 'Int32Array', 'performance', 'postMessage']
};

const LINE_COMMENT = { python: '#', php: '#', julia: '#', rust: '//', go: '//', c: '//', cpp: '//', web: '//' };

function escapeHtml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

/** A small syntax highlighter — enough for the eight editions. */
export function highlight(code, langKey) {
  const kw = KEYWORDS[langKey] || [];
  const lineMark = LINE_COMMENT[langKey] || '//';
  const out = [];
  let i = 0;
  const n = code.length;
  while (i < n) {
    const ch = code[i];
    const two = code.substr(i, 2);
    if (two === '/*') {
      const j = code.indexOf('*/', i + 2);
      const end = j === -1 ? n : j + 2;
      out.push('<span class="tok-com">' + escapeHtml(code.slice(i, end)) + '</span>');
      i = end; continue;
    }
    if (ch === lineMark && !(lineMark === '/' && code[i + 1] === '/')) {
      const j = code.indexOf('\n', i);
      const end = j === -1 ? n : j;
      out.push('<span class="tok-com">' + escapeHtml(code.slice(i, end)) + '</span>');
      i = end; continue;
    }
    if (two === '//') {
      const j = code.indexOf('\n', i);
      const end = j === -1 ? n : j;
      out.push('<span class="tok-com">' + escapeHtml(code.slice(i, end)) + '</span>');
      i = end; continue;
    }
    if (ch === '"' || ch === "'") {
      let j = i + 1;
      while (j < n && code[j] !== ch) { if (code[j] === '\\') j++; j++; }
      out.push('<span class="tok-str">' + escapeHtml(code.slice(i, Math.min(j + 1, n))) + '</span>');
      i = j + 1; continue;
    }
    if (/[0-9]/.test(ch) && !/[A-Za-z_]/.test(code[i - 1] || '')) {
      let j = i;
      while (j < n && /[0-9a-fA-FxX.eE+\-]/.test(code[j])) {
        if ((code[j] === '+' || code[j] === '-') && !/[eE]/.test(code[j - 1])) break;
        j++;
      }
      out.push('<span class="tok-num">' + escapeHtml(code.slice(i, j)) + '</span>');
      i = j; continue;
    }
    if (/[A-Za-z_]/.test(ch)) {
      let j = i;
      while (j < n && /[A-Za-z0-9_]/.test(code[j])) j++;
      const word = code.slice(i, j);
      const isKw = kw.includes(word);
      const isCall = code[j] === '(';
      out.push('<span class="' + (isKw ? 'tok-kw' : isCall ? 'tok-fn' : '') + '">' + escapeHtml(word) + '</span>');
      i = j; continue;
    }
    out.push(escapeHtml(ch));
    i++;
  }
  return out.join('');
}

export function renderAtlas(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§11 · the multilingual laboratory',
    title: t('atlas.title'),
    lead: t('atlas.lead')
  }));

  const totalLines = ATLAS.reduce((a, x) => a + (x.lines || 0), 0);
  wrap.append(el('div', { class: 'grid grid--4' },
    tile({ k: t('atlas.tile.editions'), v: String(ATLAS.length), sub: t('atlas.tile.editionsSub') }),
    tile({ k: t('atlas.tile.lines'), v: group(totalLines), sub: t('atlas.tile.linesSub') }),
    tile({ k: t('atlas.tile.paths'), v: String(ATLAS.length), sub: t('atlas.tile.pathsSub') }),
    tile({ k: t('atlas.tile.same'), v: 'Taylor–Green', sub: t('atlas.tile.sameSub') })
  ));

  /* ---------- the code viewer ---------- */
  const tabs = el('div', { class: 'atlas__tabs' });
  const codeHost = el('div', { class: 'atlas__code' });
  const meta = el('div', { class: 'atlas__meta' });

  let active = ATLAS[0].key;
  function show(entry) {
    active = entry.key;
    tabs.querySelectorAll('.atlas__tab').forEach(b => b.classList.toggle('is-active', b.dataset.key === entry.key));
    codeHost.innerHTML = '';
    const pre = el('pre');
    const code = el('code');
    code.innerHTML = highlight(entry.code || '', entry.key);
    pre.append(code);
    codeHost.append(pre);
    meta.innerHTML = '';
    meta.append(
      el('span', { class: 'mono tiny' }, entry.path),
      el('span', { class: 'tiny dim' }, group(entry.lines || 0) + ' ' + t('atlas.lines')),
      entry.note ? el('span', { class: 'tiny dim' }, entry.note) : null
    );
  }

  ATLAS.forEach(entry => {
    const b = el('button', { class: 'atlas__tab', type: 'button', 'data-key': entry.key }, entry.lang);
    b.addEventListener('click', () => show(entry));
    tabs.append(b);
  });

  const codePanel = panel({
    title: t('atlas.panels.code'),
    body: [tabs, meta, codeHost]
  });
  wrap.append(codePanel);

  /* ---------- the comparison ---------- */
  const tablePanel = panel({
    title: t('atlas.panels.table'),
    body: dataTable({
      cols: [
        { label: t('atlas.col.lang'), key: 'lang' },
        { label: t('atlas.col.path'), key: 'path', render: r => el('span', { class: 'mono tiny' }, r.path) },
        { label: t('atlas.col.lines'), key: 'lines', render: r => group(r.lines || 0) },
        { label: t('atlas.col.hasCode'), key: 'code', render: r => r.code ? badge('win', t('common.yes')) : badge('muted', t('common.no')) }
      ],
      rows: ATLAS,
      cls: 'data--compact'
    })
  });
  wrap.append(tablePanel);

  wrap.append(callout(t('atlas.honesty'), 'callout--amber'));

  show(ATLAS[0]);

  view.append(wrap);

  return () => { };
}
