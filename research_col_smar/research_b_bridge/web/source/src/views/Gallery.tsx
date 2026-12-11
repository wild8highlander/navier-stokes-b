/**
 * Gallery.tsx - the figures of the module.
 *
 * Every figure is served from the repository's assets folder in both
 * languages; the captions are the titles the repository's figure script
 * writes into the images. The six animations of the repository are shown as
 * they are - they are GIFs and they move.
 */

import { useEffect, useMemo, useState } from 'react';
import { Card, Segmented } from '../ui/controls';
import { useI18n } from '../i18n';
import { useAppState } from '../app/store';

export interface Panel {
  en: string;
  ru: string;
}

export interface Figure {
  stem: string;
  n: number;
  kind: 'figure' | 'gif';
  panels: Panel[];
}

export const FIGURES: Figure[] = [
  {
    stem: 'fig1_selection_rules',
    n: 1,
    kind: 'figure',
    panels: [
      { en: '(a) Germano numerator: odd response, linear in s (probe-window fits)', ru: '(а) Числитель Германо: нечётный отклик, линеен по s (фиты по пробному окну)' },
      { en: '(b) kappa_S: even, b-shielded (Route A)', ru: '(б) kappa_S: чётна, экранировка на O(s) (маршрут A)' },
    ],
  },
  {
    stem: 'fig2_universality_curve',
    n: 2,
    kind: 'figure',
    panels: [
      { en: 'The universality curve of the coherence parameter (four protocol fields)', ru: 'Кривая универсальности параметра когерентности (четыре поля протокола)' },
    ],
  },
  {
    stem: 'fig3_separation_theorem',
    n: 3,
    kind: 'figure',
    panels: [
      { en: 'The separation theorem: Route A is b-shielded, Route B is b-active', ru: 'Теорема разделения: маршрут A экранирован, маршрут B активен' },
    ],
  },
  {
    stem: 'fig4_dns_ensemble',
    n: 4,
    kind: 'figure',
    panels: [
      { en: '(a) forward base numerator and the coherence channel', ru: '(а) форвард-база числителя и канал когерентности' },
      { en: '(b) the b-shift relative to the base at Delta = 4dx', ru: '(б) b-сдвиг относительно базы при Delta = 4dx' },
    ],
  },
  {
    stem: 'fig5_dns_linear_collapse',
    n: 5,
    kind: 'figure',
    panels: [
      { en: '(a) Germano carrier collapses onto the linear response', ru: '(а) носитель Германо схлопывается на линейный отклик' },
      { en: '(b) triad carrier collapses onto the linear response', ru: '(б) носитель триада схлопывается на линейный отклик' },
    ],
  },
  {
    stem: 'fig6_curve_position_dns',
    n: 6,
    kind: 'figure',
    panels: [
      { en: '(a) Smagorinsky constant: Route B measured vs Route A prior', ru: '(а) константа Смагоринского: маршрут B измерен против маршрута A' },
      { en: '(b) Kolmogorov constant implied by the pair', ru: '(б) константа Колмогорова, подразумеваемая парой' },
    ],
  },
  {
    stem: 'fig7_filter_scaling',
    n: 7,
    kind: 'figure',
    panels: [
      { en: '(a) Route B grows with the filter width; Route A stays put', ru: '(а) маршрут B растёт с шириной фильтра; маршрут A стоит на месте' },
      { en: '(b) the consistency gap closes monotonically with Delta', ru: '(б) разрыв согласованности монотонно закрывается с Delta' },
    ],
  },
  {
    stem: 'fig8_dynamic_b_procedure',
    n: 8,
    kind: 'figure',
    panels: [
      { en: '(a) the dynamic constant: backscatter detection on 21/24', ru: '(а) динамическая константа: обнаружение backscatter на 21 из 24' },
      { en: '(b) the b-response is linear and O(10) the base (T-6B)', ru: '(б) b-отклик линеен и имеет порядок O(10) от базы (T-6B)' },
    ],
  },
  {
    stem: 'fig9_ensemble_robustness',
    n: 9,
    kind: 'figure',
    panels: [
      { en: '(a) the manufactured constant across 16 realizations', ru: '(а) изготовленная константа по 16 реализациям' },
      { en: '(b) the w3-turnover coefficient across 16 realizations', ru: '(б) коэффициент разворота w3 по 16 реализациям' },
    ],
  },
  {
    stem: 'fig10_multistream',
    n: 10,
    kind: 'figure',
    panels: [
      { en: '(a) the forward base across four forcing streams', ru: '(а) форвард-база по четырём потокам принуждения' },
      { en: '(b) the b-shift and Reynolds number per stream', ru: '(б) b-сдвиг и число Рейнольдса по потокам' },
    ],
  },
  {
    stem: 'fig11_viscosity_ladder',
    n: 11,
    kind: 'figure',
    panels: [
      { en: '(a) the trade-off: resolution up, Reynolds down', ru: '(а) компромисс: разрешение вверх, Рейнольдс вниз' },
      { en: '(b) the spectrum and the coherence base along the ladder', ru: '(б) спектр и когерентная база вдоль лестницы' },
    ],
  },
  {
    stem: 'fig12_error_budget',
    n: 12,
    kind: 'figure',
    panels: [
      { en: '(a) the honest interval is about 5x wider than the naive one', ru: '(а) честный интервал примерно в 5 раз шире наивного' },
      { en: '(b) which quantities are statistically resolved?', ru: '(б) какие величины статистически разрешены?' },
    ],
  },
  {
    stem: 'fig13_b_response_axis',
    n: 13,
    kind: 'figure',
    panels: [
      { en: '(a) the coherence channel stays O(1) across the filter family', ru: '(а) канал когерентности остаётся O(1) на всей оси фильтров' },
      { en: '(b) base and channel per filter width', ru: '(б) база и канал по ширине фильтра' },
    ],
  },
  {
    stem: 'fig14_ci_closure',
    n: 14,
    kind: 'figure',
    panels: [
      { en: '(a) ten forcing streams: N_G(0) with its two intervals', ru: '(а) десять потоков принуждения: N_G(0) с двумя интервалами' },
      { en: '(b) the interval half-width closes onto the pooled mean', ru: '(б) полуширина интервала закрывается на пулевое среднее' },
    ],
  },
  {
    stem: 'gif1_dns_vorticity',
    n: 1,
    kind: 'gif',
    panels: [
      { en: 'P4 DNS - vorticity |omega|, mid-plane z = L/2 (seed 424242, snapshot 1/24)', ru: 'P4 DNS - вихрь |omega|, средняя плоскость z = L/2 (seed 424242, снимок 1/24)' },
    ],
  },
  {
    stem: 'gif2_b_rotation',
    n: 2,
    kind: 'gif',
    panels: [
      { en: 'B_theta on a DNS snapshot: the rotation sweeps s, with the Germano numerator along the sweep', ru: 'B_theta на DNS-снимке: вращение проходит по s, рядом числитель Германо вдоль развёртки' },
    ],
  },
  {
    stem: 'gif3_filter_blur',
    n: 3,
    kind: 'gif',
    panels: [
      { en: 'The Gaussian test filter widens, with kappa_S(Delta) measured by the p5e family', ru: 'Гауссов тест-фильтр расширяется, рядом kappa_S(Delta), измеренная семейством p5e' },
    ],
  },
  {
    stem: 'gif4_universality_curve',
    n: 4,
    kind: 'gif',
    panels: [
      { en: 'The universality curve builds up: C_s(s) = sqrt(B(s)) (gaussian r0, p3c)', ru: 'Кривая универсальности строится: C_s(s) = sqrt(B(s)) (gaussian r0, p3c)' },
    ],
  },
  {
    stem: 'gif5_ensemble_buildup',
    n: 5,
    kind: 'gif',
    panels: [
      { en: 'The ensemble builds up: c_s^inj / C_s,A across 16 realizations (p7g)', ru: 'Ансамбль строится: c_s^inj / C_s,A на 16 реализациях (p7g)' },
    ],
  },
  {
    stem: 'gif6_dynamic_procedure',
    n: 6,
    kind: 'gif',
    panels: [
      { en: 'The dynamic procedure responds linearly: C_dyn^2(s) against the insertion theorem (p6f)', ru: 'Динамическая процедура отвечает линейно: C_dyn^2(s) против теоремы вставки (p6f)' },
    ],
  },
];

function assetOf(stem: string, kind: 'figure' | 'gif', ru: boolean): string {
  const prefix = ru ? 'figures/ru/' : 'figures/';
  return prefix + stem + (kind === 'gif' ? '.gif' : '.svg');
}

export function Gallery() {
  const { t, lang } = useI18n();
  const state = useAppState();
  const [mode, setMode] = useState<'en' | 'ru'>('en');
  const [kind, setKind] = useState<'all' | 'figure' | 'gif'>('all');
  const [open, setOpen] = useState<string | null>(null);

  useEffect(() => {
    if (!state.figure) return;
    const figure = FIGURES.find((f) => f.stem === state.figure);
    if (figure) setOpen(assetOf(figure.stem, figure.kind, mode === 'ru'));
  }, [state.figure, mode]);

  const list = useMemo(() => FIGURES.filter((f) => (kind === 'all' ? true : f.kind === kind)), [kind]);

  const caption = (f: Figure) => (mode === 'ru' ? f.panels.map((p) => p.ru) : f.panels.map((p) => p.en)).join('  ·  ');

  return (
    <div className='stack lg'>
      <div className='page-head'>
        <h1>{t('gal.title')}</h1>
        <p>{t('gal.sub')}</p>
      </div>

      <div className='row wrap'>
        <Segmented
          value={mode}
          onChange={(v) => setMode(v as 'en' | 'ru')}
          options={[
            { value: 'en', label: t('gal.english') },
            { value: 'ru', label: t('gal.russian') },
          ]}
        />
        <Segmented
          value={kind}
          onChange={(v) => setKind(v as 'all' | 'figure' | 'gif')}
          options={[
            { value: 'all', label: t('gal.all') },
            { value: 'figure', label: t('gal.figures') },
            { value: 'gif', label: t('gal.animations') },
          ]}
        />
        <span className='tiny muted'>
          {list.length} {lang === 'ru' ? 'изображений' : 'images'}
        </span>
      </div>

      <div className='grid g3'>
        {list.map((f) => {
          const src = assetOf(f.stem, f.kind, mode === 'ru');
          return (
            <button
              key={f.stem}
              className='figure-card'
              style={{ textAlign: 'left' }}
              onClick={() => setOpen(src)}
            >
              <div className={'fig' + (f.kind === 'gif' ? ' gif' : '')}>
                <img src={src} alt={f.stem} loading='lazy' />
              </div>
              <div className='cap'>
                <span className='id'>
                  fig{f.n} / {f.stem}
                </span>
                {caption(f)}
              </div>
            </button>
          );
        })}
      </div>

      {open ? (
        <div className='lightbox' onClick={() => setOpen(null)}>
          <button className='lightbox-close' onClick={() => setOpen(null)}>
            ×
          </button>
          <img src={open} alt={open} />
          <figcaption className='tiny'>{open.split('/').pop()}</figcaption>
        </div>
      ) : null}
    </div>
  );
}
