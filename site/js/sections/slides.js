/* ============================================================
   sections/slides — the presentation mode
   ------------------------------------------------------------
   Thirteen slides that summarise the whole programme.  The deck
   takes over the viewport, is driven from the keyboard, and
   carries the speaker notes of the author.
   ============================================================ */

import { el, group, sci } from '../util.js';
import { t } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { sectionHead, panel, badge, tile, callout, btn } from '../ui.js';
import { FLOWS } from '../data/flows.js';
import { VERIFICATION } from '../data/verification.js';

const B = CONSTANTS.b_float;

function cycleValue() { return (4 * Math.PI + 2 * Math.sqrt(3)).toFixed(9); }

function slides() {
  return [
    {
      kicker: t('slides.s1.kicker'),
      title: t('slides.s1.title'),
      bullets: [t('slides.s1.b1'), t('slides.s1.b2'), t('slides.s1.b3')],
      tiles: [
        { k: t('slides.tile.b'), v: B.toPrecision(8) },
        { k: t('slides.tile.lean'), v: '0 sorry' },
        { k: t('slides.tile.win'), v: '67 WIN' }
      ],
      notes: t('slides.s1.note')
    },
    {
      kicker: t('slides.s2.kicker'),
      title: t('slides.s2.title'),
      bullets: [t('slides.s2.b1'), t('slides.s2.b2'), t('slides.s2.b3')],
      notes: t('slides.s2.note')
    },
    {
      kicker: t('slides.s3.kicker'),
      title: t('slides.s3.title'),
      bullets: [t('slides.s3.b1'), t('slides.s3.b2'), t('slides.s3.b3'), t('slides.s3.b4')],
      tiles: [
        { k: 'P = 4π + 2√3', v: cycleValue() },
        { k: 'θ_b', v: CONSTANTS.theta_b_deg + '°' },
        { k: '|PSL(2,7)|', v: '168' }
      ],
      notes: t('slides.s3.note')
    },
    {
      kicker: t('slides.s4.kicker'),
      title: t('slides.s4.title'),
      bullets: [t('slides.s4.b1'), t('slides.s4.b2'), t('slides.s4.b3')],
      notes: t('slides.s4.note')
    },
    {
      kicker: t('slides.s5.kicker'),
      title: t('slides.s5.title'),
      bullets: [t('slides.s5.b1'), t('slides.s5.b2'), t('slides.s5.b3')],
      notes: t('slides.s5.note')
    },
    {
      kicker: t('slides.s6.kicker'),
      title: t('slides.s6.title'),
      bullets: [t('slides.s6.b1'), t('slides.s6.b2'), t('slides.s6.b3')],
      tiles: [
        { k: t('slides.tile.labs'), v: '13' },
        { k: t('slides.tile.checks'), v: '76' },
        { k: t('slides.tile.win'), v: '67 / 7 / 2' }
      ],
      notes: t('slides.s6.note')
    },
    {
      kicker: t('slides.s7.kicker'),
      title: t('slides.s7.title'),
      bullets: [t('slides.s7.b1'), t('slides.s7.b2'), t('slides.s7.b3')],
      tiles: [
        { k: t('slides.tile.modules'), v: String(VERIFICATION.lean.modules.length) },
        { k: t('slides.tile.theorems'), v: String(VERIFICATION.lean.theorems || 353) },
        { k: t('slides.tile.sorry'), v: '0' }
      ],
      notes: t('slides.s7.note')
    },
    {
      kicker: t('slides.s8.kicker'),
      title: t('slides.s8.title'),
      bullets: [t('slides.s8.b1'), t('slides.s8.b2'), t('slides.s8.b3')],
      notes: t('slides.s8.note')
    },
    {
      kicker: t('slides.s9.kicker'),
      title: t('slides.s9.title'),
      bullets: [t('slides.s9.b1'), t('slides.s9.b2'), t('slides.s9.b3')],
      tiles: [
        { k: 'I_BKM (NSE)', v: '9.3560' },
        { k: 'I_BKM (b)', v: '9.6758' },
        { k: 'N = 48³', v: 'ν = 0.01' }
      ],
      notes: t('slides.s9.note')
    },
    {
      kicker: t('slides.s10.kicker'),
      title: t('slides.s10.title'),
      bullets: [t('slides.s10.b1'), t('slides.s10.b2'), t('slides.s10.b3')],
      tiles: [
        { k: 'C_s(1.5)', v: '0.17326596' },
        { k: 'Lilly', v: '0.17326' },
        { k: 'Δ', v: '6·10⁻⁶' }
      ],
      notes: t('slides.s10.note')
    },
    {
      kicker: t('slides.s11.kicker'),
      title: t('slides.s11.title'),
      bullets: [t('slides.s11.b1'), t('slides.s11.b2'), t('slides.s11.b3')],
      tiles: [
        { k: t('slides.tile.flows'), v: String(FLOWS.length) },
        { k: 'Re span', v: '10¹²' },
        { k: t('slides.tile.medium'), v: 'air · water · gas' }
      ],
      notes: t('slides.s11.note')
    },
    {
      kicker: t('slides.s12.kicker'),
      title: t('slides.s12.title'),
      bullets: [t('slides.s12.b1'), t('slides.s12.b2'), t('slides.s12.b3')],
      notes: t('slides.s12.note')
    },
    {
      kicker: t('slides.s13.kicker'),
      title: t('slides.s13.title'),
      bullets: [t('slides.s13.b1'), t('slides.s13.b2'), t('slides.s13.b3')],
      notes: t('slides.s13.note')
    }
  ];
}

/* ---------------------------------------------------------------
   The deck
   --------------------------------------------------------------- */

function openDeck(deck) {
  const overlay = el('div', { class: 'deck', id: 'deckOverlay' });
  const stage = el('div', { class: 'deck__stage' });
  const bar = el('div', { class: 'deck__bar' }, el('i'));
  const counter = el('div', { class: 'deck__counter' });
  const notes = el('div', { class: 'deck__notes' });
  const help = el('div', { class: 'deck__help' },
    el('kbd', {}, '←'), el('kbd', {}, '→'), el('span', { class: 'tiny dim' }, t('slides.nav')),
    el('kbd', {}, 'N'), el('span', { class: 'tiny dim' }, t('slides.notes')),
    el('kbd', {}, 'Esc'), el('span', { class: 'tiny dim' }, t('slides.exit'))
  );

  overlay.append(el('button', { class: 'deck__close', type: 'button', 'aria-label': t('slides.exit') }, '✕'));
  overlay.append(stage, bar, counter, notes, help);
  document.body.append(overlay);
  requestAnimationFrame(() => overlay.classList.add('is-open'));

  let index = 0;
  let showNotes = false;

  function render() {
    const s = deck[index];
    stage.innerHTML = '';
    const slide = el('article', { class: 'deck__slide' });
    slide.append(el('div', { class: 'deck__kicker' }, s.kicker));
    slide.append(el('h2', { class: 'deck__title' }, s.title));
    const ul = el('ul', { class: 'deck__bullets' });
    (s.bullets || []).forEach(b => ul.append(el('li', {}, b)));
    slide.append(ul);
    if (s.tiles) {
      const row = el('div', { class: 'deck__tiles' });
      s.tiles.forEach(tl => row.append(tile({ k: tl.k, v: tl.v })));
      slide.append(row);
    }
    stage.append(slide);
    notes.textContent = showNotes ? (s.notes || '') : '';
    notes.classList.toggle('is-visible', showNotes);
    counter.textContent = (index + 1) + ' / ' + deck.length;
    bar.firstChild.style.width = ((index + 1) / deck.length * 100) + '%';
  }

  function go(d) {
    index = Math.max(0, Math.min(deck.length - 1, index + d));
    render();
  }

  function onKey(e) {
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { e.preventDefault(); go(1); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); go(-1); }
    else if (e.key === 'Home') { index = 0; render(); }
    else if (e.key === 'End') { index = deck.length - 1; render(); }
    else if (e.key === 'Escape') close();
    else if (e.key === 'n' || e.key === 'N') { showNotes = !showNotes; render(); }
  }

  function close() {
    overlay.classList.remove('is-open');
    setTimeout(() => overlay.remove(), 240);
    document.removeEventListener('keydown', onKey);
  }

  document.addEventListener('keydown', onKey);
  overlay.querySelector('.deck__close').addEventListener('click', close);
  stage.addEventListener('click', e => {
    const rect = stage.getBoundingClientRect();
    go(e.clientX < rect.width / 2 ? -1 : 1);
  });

  render();
  return { close };
}

export function renderSlides(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§14 · presentation',
    title: t('slides.title'),
    lead: t('slides.lead')
  }));

  const deck = slides();
  let handle = null;

  const open = () => {
    handle = openDeck(deck);
    document.documentElement.classList.add('is-deck');
  };

  const startBtn = el('button', { class: 'btn btn--lg', type: 'button' }, t('slides.start'));
  startBtn.addEventListener('click', open);

  wrap.append(el('div', { class: 'slides__intro' },
    el('p', {}, t('slides.intro')),
    el('div', { class: 'row', style: { gap: '10px' } },
      startBtn,
      el('span', { class: 'tiny dim' }, t('slides.keys'))
    )
  ));

  const outline = el('ol', { class: 'slides__outline' });
  deck.forEach((s, i) => {
    const li = el('li', {});
    const b = el('button', { class: 'slides__out', type: 'button' },
      el('span', { class: 'slides__n mono' }, String(i + 1).padStart(2, '0')),
      el('span', { class: 'slides__t' }, s.title),
      el('span', { class: 'slides__k tiny dim' }, s.kicker)
    );
    b.addEventListener('click', open);
    li.append(b);
    outline.append(li);
  });
  wrap.append(panel({ title: t('slides.panels.outline'), body: outline }));

  wrap.append(callout(t('slides.honesty'), 'callout--amber'));

  view.append(wrap);

  return () => {
    if (handle) handle.close();
    document.documentElement.classList.remove('is-deck');
  };
}
