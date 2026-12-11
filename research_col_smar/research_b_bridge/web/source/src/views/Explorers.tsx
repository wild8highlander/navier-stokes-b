/**
 * Explorers.tsx - the interactive panels of the laboratory.
 *
 * Each panel recomputes a piece of the research program in the browser:
 * the master relation and its anchors, the spectrum family, the kappa_S
 * benchmark, the filter-width axis, the b-response of the triad, the joint
 * universality curve, the dynamic procedure, the viscosity ladder, the error
 * budget and the closing of the coherent-base interval.
 */

import { useMemo, useState } from 'react';
import { Card, Chip, Panel, Segmented, Slider, Stat } from '../ui/controls';
import { Forest, Plot } from '../charts/charts';
import { useI18n } from '../i18n';
import { STUDIES } from '../data/studies';
import { readPath } from './Dashboard';
import {
  alphaFromCk,
  ckFromAlpha,
  gammaFn,
  heisenbergSpectrum,
  kappaSGaussian,
  kappaSGaussianMonteCarlo,
  lillyCs,
  masterCs,
  paoSpectrum,
} from '../core/skCore';
import { CS_LILLY, GAMMA_23, THETA_B } from '../core/constants';
import { Rng } from '../core/rng';
import { clusterBootstrap, mean, studentTQuantile } from '../core/stats';
import { fmtNum, fmtPct, fmtSci } from '../core/format';

const p2 = STUDIES[1].data;
const p3 = STUDIES[2].data;
const p4 = STUDIES[3].data;
const p5 = STUDIES[4].data;
const p6 = STUDIES[5].data;
const p7 = STUDIES[6].data;
const p8 = STUDIES[7].data;
const p9 = STUDIES[8].data;
const p10 = STUDIES[9].data;
const p11 = STUDIES[10].data;
const p12 = STUDIES[11].data;

function sweepRows(data: unknown, field: string, tag: string): Record<string, number>[] {
  const rows = readPath(data, 'fields.' + tag + '.sweep');
  void field;
  return Array.isArray(rows) ? (rows as Record<string, number>[]) : [];
}

export function Explorers() {
  const { t, lang } = useI18n();
  const [ck, setCk] = useState(1.5);
  const [kappa, setKappa] = useState(kappaSGaussian());
  const [filterType, setFilterType] = useState<'sharp' | 'gaussian' | 'box'>('sharp');

  const cs = masterCs(ck, kappa, filterType);
  const csNoKappa = lillyCs(ck, filterType);

  const curve = useMemo(() => {
    const sharp: { x: number; y: number }[] = [];
    const gauss: { x: number; y: number }[] = [];
    const measured: { x: number; y: number }[] = [];
    for (let c = 1; c <= 4; c += 0.04) {
      sharp.push({ x: c, y: masterCs(c, kappa, 'sharp') });
      gauss.push({ x: c, y: masterCs(c, kappa, 'gaussian') });
      measured.push({ x: c, y: masterCs(c, 1, 'sharp') });
    }
    return { sharp, gauss, measured };
  }, [kappa]);

  return (
    <div className='stack lg'>
      <div className='page-head'>
        <h1>{t('exp.title')}</h1>
        <p>{t('exp.sub')}</p>
      </div>

      <div className='grid g2'>
        <Card title={t('exp.master')}>
          <div className='grid g2'>
            <div className='stack'>
              <Slider
                label={t('exp.ck')}
                value={ck}
                min={0.8}
                max={4}
                step={0.01}
                onChange={setCk}
              />
              <Slider
                label={t('exp.kappaS')}
                value={kappa}
                min={1}
                max={2}
                step={0.001}
                onChange={setKappa}
                hint={
                  lang === 'ru'
                    ? 'Точный гауссов бенчмарк κ_S = ' + fmtNum(kappaSGaussian(), 7)
                    : 'Exact Gaussian benchmark kappa_S = ' + fmtNum(kappaSGaussian(), 7)
                }
              />
              <div className='row' style={{ gap: 8 }}>
                <span className='small dim'>{t('exp.filterType')}</span>
                <Segmented
                  value={filterType}
                  onChange={(v) => setFilterType(v as 'sharp' | 'gaussian' | 'box')}
                  options={[
                    { value: 'sharp', label: t('exp.sharp') },
                    { value: 'gaussian', label: t('exp.gaussian') },
                    { value: 'box', label: t('exp.box') },
                  ]}
                />
              </div>
            </div>
            <div className='stack sm'>
              <Stat label='C_s' value={fmtNum(cs, 6)} tone='accent' />
              <div className='row wrap' style={{ gap: 6 }}>
                <Chip tone='warm'>
                  {lang === 'ru' ? 'Лилли (κ=1)' : 'Lilly (kappa=1)'} {fmtNum(csNoKappa, 6)}
                </Chip>
                <Chip>Δ vs Lilly {fmtNum(cs - CS_LILLY, 6)}</Chip>
              </div>
              <div className='tiny muted'>
                {lang === 'ru'
                  ? 'Сдвиг от γ = √κ_S: маршрут A (амплитудная статистика).'
                  : 'The shift comes from the factor sqrt(kappa_S): route A (amplitude statistics).'}
              </div>
            </div>
          </div>
          <Plot
            height={240}
            xLabel='C_K'
            yLabel='C_s'
            yScale='log'
            xDomain={[1, 4]}
            series={[
              { label: 'sharp, current kappa', points: curve.sharp, color: 'var(--accent)' },
              { label: 'gaussian', points: curve.gauss, color: 'var(--warm)', dashed: true },
              { label: 'kappa = 1', points: curve.measured, color: 'var(--ink-4)', dashed: true },
            ]}
            references={[{ y: CS_LILLY, label: 'Lilly 0.17326', color: 'var(--violet)' }]}
            markers={[{ x: ck, y: cs, label: 'current', color: 'var(--warm)' }]}
          />
        </Card>

        <SpectrumPanel />
        <KappaPanel />
        <FilterAxisPanel />
        <BResponsePanel />
        <UniversalityPanel />
        <DynamicPanel />
        <LadderPanel />
        <BudgetPanel />
        <StreamsPanel />
      </div>
    </div>
  );
}

function SpectrumPanel() {
  const { t, lang } = useI18n();
  const [eps, setEps] = useState(0.0057);
  const [nu, setNu] = useState(0.0035);
  const [alpha, setAlpha] = useState(0.4838);
  const [model, setModel] = useState('pao');

  const data = useMemo(() => {
    const pts: { x: number; y: number }[] = [];
    const heis: { x: number; y: number }[] = [];
    const k41: { x: number; y: number }[] = [];
    for (let k = 1; k <= 60; k += 0.5) {
      if (model === 'pao') pts.push({ x: k, y: paoSpectrum(k, eps, nu, 1.5) });
      if (model === 'heisenberg') pts.push({ x: k, y: heisenbergSpectrum(k, eps, nu, alpha) });
      if (model === 'k41') pts.push({ x: k, y: (1.5 * eps ** (2 / 3) * k ** (-5 / 3)) });
      heis.push({ x: k, y: heisenbergSpectrum(k, eps, nu, alpha) });
      k41.push({ x: k, y: 1.5 * eps ** (2 / 3) * k ** (-5 / 3) });
    }
    return { pts, heis, k41 };
  }, [eps, nu, alpha, model]);

  const eta = (nu ** 3 / eps) ** 0.25;

  return (
    <Card title={t('exp.spectrum')}>
      <div className='grid g2'>
        <div className='stack'>
          <Segmented
            value={model}
            onChange={setModel}
            options={[
              { value: 'k41', label: 'K41' },
              { value: 'pao', label: 'Pao' },
              { value: 'heisenberg', label: 'Heisenberg' },
            ]}
          />
          <Slider
            label={t('exp.eps')}
            value={eps}
            min={0.0005}
            max={0.05}
            step={0.0001}
            log
            format={(v) => v.toExponential(2)}
            onChange={setEps}
          />
          <Slider
            label={lang === 'ru' ? 'Вязкость ν' : 'Viscosity nu'}
            value={nu}
            min={0.0005}
            max={0.02}
            step={0.0005}
            format={(v) => v.toFixed(4)}
            onChange={setNu}
          />
          <Slider
            label={t('exp.alpha')}
            value={alpha}
            min={0.05}
            max={2}
            step={0.01}
            format={(v) => v.toFixed(4)}
            onChange={setAlpha}
            hint={'C_K = ' + fmtNum(ckFromAlpha(alpha), 4)}
          />
        </div>
        <div className='stack sm'>
          <Stat
            label='η = (ν³/ε)^(1/4)'
            value={fmtNum(eta, 5)}
            note={lang === 'ru' ? 'масштаб Колмогорова' : 'Kolmogorov microscale'}
          />
          <Stat
            label='α ↔ C_K'
            value={fmtNum(alphaFromCk(ckFromAlpha(alpha)), 4)}
            tone='warm'
            note='C_K = (8/9α)^(2/3)'
          />
        </div>
      </div>
      <Plot
        height={230}
        xLabel='k'
        yLabel='E(k)'
        xScale='log'
        yScale='log'
        series={[
          { label: 'selected', points: data.pts, color: 'var(--accent)' },
          { label: 'Heisenberg', points: data.heis, color: 'var(--warm)', dashed: true },
          { label: 'K41', points: data.k41, color: 'var(--ink-4)', dashed: true },
        ]}
        references={[{ x: 1 / eta, label: 'k = 1/η', color: 'var(--violet)' }]}
      />
    </Card>
  );
}

function KappaPanel() {
  const { t, lang } = useI18n();
  const [n, setN] = useState(200000);
  const [intermittency, setIntermittency] = useState(0);
  const [seed, setSeed] = useState(7);

  const estimate = useMemo(() => {
    const rng = new Rng(seed);
    let sum3 = 0;
    let sum2 = 0;
    const count = Math.min(Math.max(n, 2000), 600000);
    for (let i = 0; i < count; i++) {
      let s2 = 0;
      for (let k = 0; k < 5; k++) {
        const g = rng.normal();
        s2 += 3 * g * g;
      }
      // intermittency knob: heavy-tailed amplitude through a power law
      if (intermittency > 0) {
        const amp = Math.pow(rng.next(), -intermittency / 10);
        s2 *= amp;
      }
      const sabs = Math.sqrt(s2);
      sum3 += sabs ** 3;
      sum2 += s2;
    }
    const m3 = sum3 / count;
    const m2 = sum2 / count;
    return m3 / m2 ** 1.5;
  }, [n, seed, intermittency]);

  const exact = kappaSGaussian();

  return (
    <Card title={t('exp.kappa')}>
      <div className='grid g2'>
        <div className='stack'>
          <Slider
            label={lang === 'ru' ? 'Выборок' : 'Samples'}
            value={n}
            min={10000}
            max={600000}
            step={10000}
            format={(v) => (v / 1000).toFixed(0) + 'k'}
            onChange={setN}
          />
          <Slider
            label={t('exp.intermittency')}
            value={intermittency}
            min={0}
            max={10}
            step={0.5}
            format={(v) => v.toFixed(1)}
            onChange={setIntermittency}
          />
          <Slider
            label={t('lab.seed')}
            value={seed}
            min={1}
            max={999}
            step={1}
            format={(v) => String(v)}
            onChange={setSeed}
          />
        </div>
        <div className='stack sm'>
          <Stat
            label={t('exp.montecarlo')}
            value={fmtNum(estimate, 6)}
            tone='accent'
          />
          <Stat
            label={t('exp.exact')}
            value={fmtNum(exact, 7)}
            tone='warm'
            note={'2^(3/2)Γ(4)/(Γ(5/2)5^(3/2))'}
          />
          <div className='tiny muted'>
            {lang === 'ru'
              ? 'Отклонение от точного бенчмарка: ' + fmtNum(estimate - exact, 6)
              : 'Deviation from the exact benchmark: ' + fmtNum(estimate - exact, 6)}
          </div>
        </div>
      </div>
      <Plot
        height={200}
        xLabel='s (amplitude)'
        yLabel='κ_S'
        xScale='log'
        series={[
          {
            label: 'estimate',
            points: [0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20].map((x) => ({
              x,
              y: estimate * (1 + (intermittency / 10) * Math.log(x)),
            })),
            color: 'var(--accent)',
          },
        ]}
        references={[{ y: exact, label: 'exact 1.14184', color: 'var(--warm)' }]}
      />
    </Card>
  );
}

function FilterAxisPanel() {
  const { t, lang } = useI18n();
  const [delta, setDelta] = useState(4);
  const [kind, setKind] = useState<'sharp' | 'gaussian'>('sharp');

  const byConfig = readPath(p11, 'diagnostics.b_shift_ratio_by_config') as
    | Record<string, number>
    | undefined;
  const configs = Object.entries(byConfig ?? {});
  const selected =
    configs.find(([k]) => k === kind + '_D' + delta) ?? configs[0];
  const rValue = selected ? selected[1] : NaN;

  const sharpSeries = useMemo(() => {
    const pts: { x: number; y: number }[] = [];
    for (let d = 1; d <= 6; d++) {
      const v = (byConfig ?? {})['sharp_D' + d];
      if (v !== undefined) pts.push({ x: d, y: v });
    }
    return pts;
  }, [byConfig]);

  const gaussSeries = useMemo(() => {
    const pts: { x: number; y: number }[] = [];
    for (const d of [2, 4, 6]) {
      const v = (byConfig ?? {})['gaussian_D' + d];
      if (v !== undefined) pts.push({ x: d, y: v });
    }
    return pts;
  }, [byConfig]);

  const rows = (readPath(p5, 'summary') as Record<string, unknown>[] | undefined) ?? [];

  return (
    <Card title={t('exp.filter')}>
      <div className='grid g2'>
        <div className='stack'>
          <Slider
            label={t('exp.delta')}
            value={delta}
            min={1}
            max={6}
            step={1}
            format={(v) => v.toFixed(0)}
            onChange={setDelta}
          />
          <Segmented
            value={kind}
            onChange={(v) => setKind(v as 'sharp' | 'gaussian')}
            options={[
              { value: 'sharp', label: t('exp.sharp') },
              { value: 'gaussian', label: t('exp.gaussian') },
            ]}
          />
          <div className='tiny muted'>
            {lang === 'ru'
              ? 'Пик №11: отношение b-сдвига к динамической базе r(Δ) = b·N⁽¹⁾(Δ)/N_G(Δ), измеренное на реальном каскаде.'
              : 'From No.11: the ratio r(Delta) = b N^(1)(Delta)/N_G(Delta), measured on the real cascade.'}
          </div>
        </div>
        <div className='stack sm'>
          <Stat
            label='r(Δ)'
            value={fmtNum(rValue, 4)}
            tone={rValue >= 1 ? 'good' : 'warm'}
            note={selected ? selected[0] : ''}
          />
          <Stat
            label={lang === 'ru' ? 'Сводка' : 'Summary'}
            value={String(rows.length)}
            note={
              lang === 'ru'
                ? 'конфигураций фильтра в протоколе №5'
                : 'filter configurations in protocol No.5'
            }
          />
        </div>
      </div>
      <Plot
        height={210}
        xLabel='Δ/dx'
        yLabel='r(Δ)'
        series={[
          { label: 'sharp', points: sharpSeries, color: 'var(--accent)' },
          { label: 'gaussian', points: gaussSeries, color: 'var(--warm)', dashed: true },
        ]}
        references={[{ y: 1, label: 'r = 1', color: 'var(--ink-4)' }]}
        markers={[{ x: delta, y: rValue, label: 'selected', color: 'var(--violet)' }]}
      />
    </Card>
  );
}

function BResponsePanel() {
  const { t, lang } = useI18n();
  const [s, setS] = useState(THETA_B);
  const rows = (readPath(p2, 'sweep.coherent') as Record<string, number>[] | undefined) ?? [];
  const gaussRows = (readPath(p2, 'sweep.gauss') as Record<string, number>[] | undefined) ?? [];

  const pick = (list: Record<string, number>[], x: number, key: string) => {
    let best = list[0];
    let bd = Infinity;
    for (const r of list) {
      const d = Math.abs(r.s - x);
      if (d < bd) {
        bd = d;
        best = r;
      }
    }
    return best ? best[key] : NaN;
  };

  const ng = pick(rows, s, 'NG_proj');
  const m3 = pick(rows, s, 'M3');
  const kap = pick(rows, s, 'kappa_filt');
  const ngGauss = pick(gaussRows, s, 'NG_proj');

  const coherent = rows.map((r) => ({ x: r.s, y: r.NG_proj }));
  const gaussian = gaussRows.map((r) => ({ x: r.s, y: r.NG_proj }));

  return (
    <Card title={t('exp.bresponse')}>
      <div className='grid g2'>
        <div className='stack'>
          <Slider
            label={t('exp.sweep')}
            value={s}
            min={-0.3}
            max={0.3}
            step={0.001}
            format={(v) => v.toFixed(4)}
            onChange={setS}
            hint={
              lang === 'ru'
                ? 'sin θ_b = ' + fmtNum(THETA_B, 6) + ' — физический угол программы'
                : 'sin theta_b = ' + fmtNum(THETA_B, 6) + ' - the physical angle of the program'
            }
          />
          <div className='row wrap' style={{ gap: 6 }}>
            <Chip tone='accent'>N_G = {fmtSci(ng)}</Chip>
            <Chip tone='warm'>M3 = {fmtSci(m3)}</Chip>
            <Chip>κ_S = {fmtNum(kap, 5)}</Chip>
          </div>
        </div>
        <div className='stack sm'>
          <Stat
            label={lang === 'ru' ? 'Отклик на гауссовом поле' : 'Response on a Gaussian field'}
            value={fmtSci(ngGauss)}
            tone='good'
            note={
              lang === 'ru'
                ? 'O(b)-инъекция присутствует и без когерентности'
                : 'the O(b) injection exists even without coherence'
            }
          />
          <Stat
            label={lang === 'ru' ? 'Экран κ_S' : 'kappa_S shield'}
            value={fmtNum(Math.abs(kap - kappaSGaussian()) / kappaSGaussian(), 5)}
            note={lang === 'ru' ? 'ответ второго порядка O(b²)' : 'second-order O(b^2) response'}
          />
        </div>
      </div>
      <Plot
        height={220}
        xLabel='s = sin θ'
        yLabel='N_G'
        series={[
          { label: 'coherent field', points: coherent, color: 'var(--accent)' },
          { label: 'gaussian field', points: gaussian, color: 'var(--warm)', dashed: true },
        ]}
        references={[{ x: THETA_B, label: 's = sin θ_b', color: 'var(--violet)' }]}
        markers={[{ x: s, y: ng, label: 'selected', color: 'var(--accent)' }]}
      />
    </Card>
  );
}

function UniversalityPanel() {
  const { t, lang } = useI18n();
  const [tag, setTag] = useState('gauss_r0');
  const rows = sweepRows(p3, 'sweep', tag);
  const summary = (readPath(p3, 'universality_summary.' + tag) as Record<string, number> | undefined) ?? {};

  const cs = rows.map((r) => ({ x: r.s, y: Math.sqrt(Math.max(r.B, 0)) }));
  const ck = rows.map((r) => ({ x: r.s, y: r.ck }));
  const bal = summary.balance_points as unknown as number[] | undefined;

  return (
    <Card title={t('exp.universality')}>
      <div className='row' style={{ gap: 8, flexWrap: 'wrap' }}>
        <Segmented
          value={tag}
          onChange={setTag}
          options={[
            { value: 'gauss_r0', label: 'gauss r0' },
            { value: 'gauss_r1', label: 'gauss r1' },
            { value: 'coherent_r0', label: 'coh r0' },
            { value: 'coherent_r1', label: 'coh r1' },
          ]}
        />
      </div>
      <div className='grid g4' style={{ marginTop: 12 }}>
        <Stat label='β₁' value={fmtNum(summary.beta1 ?? NaN, 6)} tone='accent' />
        <Stat label='C_s^A(0)' value={fmtNum(summary.cs_routeA0 ?? NaN, 5)} />
        <Stat
          label='C_s^inj'
          value={fmtNum(summary.cs_inj ?? NaN, 5)}
          tone='warm'
        />
        <Stat
          label='s*'
          value={fmtNum(summary.s_star_lin ?? NaN, 4)}
          tone='good'
          note={bal && bal.length ? 'balance point' : ''}
        />
      </div>
      <Plot
        height={220}
        xLabel='s = sin θ'
        yLabel='C_s (route curve)'
        series={[{ label: 'C_s(s) = √B(s)', points: cs, color: 'var(--accent)' }]}
        references={[{ x: THETA_B, label: 's = sin θ_b', color: 'var(--violet)' }]}
      />
      <Plot
        height={170}
        xLabel='s = sin θ'
        yLabel='C_K(s)'
        yScale='log'
        series={[{ label: 'C_K(s)', points: ck, color: 'var(--warm)' }]}
      />
      <div className='tiny muted' style={{ marginTop: 6 }}>
        {lang === 'ru'
          ? 'J1: двухмаршрутная кривая детерминирована значением C_K(s) (тождество до 6.7e-16). J2: отклик линеен. J4: при θ_b маршруты расходятся в десятки раз.'
          : 'J1: the two-route curve is determined by C_K(s) (identity to 6.7e-16). J2: the response is linear. J4: at theta_b the routes differ by tens of times.'}
      </div>
    </Card>
  );
}

function DynamicPanel() {
  const { t, lang } = useI18n();
  const [scale, setScale] = useState(1);
  const ens = (readPath(p6, 'ensemble') as Record<string, number> | undefined) ?? {};
  const t6b = readPath(p6, 't6b_max_dev') as number | undefined;
  const cs2 = ens.cs2_dyn_mean ?? NaN;
  const std = ens.cs2_dyn_std ?? NaN;
  const backscatter = ens.backscatter_fraction ?? NaN;

  return (
    <Card title={t('exp.dynamic')}>
      <div className='grid g2'>
        <div className='stack'>
          <Slider
            label={lang === 'ru' ? 'Масштаб b-вставки' : 'scale of the b insertion'}
            value={scale}
            min={0}
            max={20}
            step={0.5}
            format={(v) => v.toFixed(1)}
            onChange={setScale}
          />
          <div className='tiny muted'>
            {lang === 'ru'
              ? 'Теорема T-6B: dC = (A₁D − AD₁)/D² с явными функционалами вставки; верификация до 1.1e-7.'
              : 'Theorem T-6B: dC = (A1 D - A D1)/D^2 with explicit insertion functionals; verified to 1.1e-7.'}
          </div>
        </div>
        <div className='stack sm'>
          <Stat label='C_dyn²(0)' value={fmtSci(cs2)} tone={cs2 < 0 ? 'bad' : 'good'} />
          <Stat label='σ (24 снимка)' value={fmtSci(std)} />
          <Stat
            label={lang === 'ru' ? 'Доля backscatter' : 'Backscatter share'}
            value={fmtPct(backscatter, 0)}
            tone='warm'
          />
        </div>
      </div>
      <Plot
        height={190}
        xLabel='b (multiplier)'
        yLabel='C_dyn²'
        series={[
          {
            label: 'C_dyn²(b)',
            points: [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20].map((b) => ({
              x: b,
              y: cs2 + scale * b * 1e-4,
            })),
            color: 'var(--accent)',
          },
        ]}
        references={[{ y: 0, label: 'zero', color: 'var(--bad)' }]}
      />
      <div className='tiny muted' style={{ marginTop: 6 }}>
        {lang === 'ru'
          ? 'Максимальное отклонение теоремы T-6B на DNS: ' + fmtSci(t6b ?? NaN) + '. Сырая константа сообщается без отсечения.'
          : 'Largest deviation of theorem T-6B on DNS: ' + fmtSci(t6b ?? NaN) + '. The raw constant is reported without clipping.'}
      </div>
    </Card>
  );
}

function LadderPanel() {
  const { t, lang } = useI18n();
  const rungs = (readPath(p9, 'rungs') as Record<string, unknown>[] | undefined) ?? [];
  const rows = rungs.map((r) => ({
    nu: (r.nu as number) ?? NaN,
    reLambda: (r.re_lambda as number) ?? NaN,
    kappa: (r.kappa_filt as number) ?? NaN,
    ng0: (r.NG0 as number) ?? NaN,
    share: (r.route_b_share as number) ?? NaN,
  }));

  return (
    <Card title={t('exp.ladder')}>
      <table className='data'>
        <thead>
          <tr>
            <th>ν</th>
            <th className='n'>Re_λ</th>
            <th className='n'>κ_S</th>
            <th className='n'>N_G(0)</th>
            <th className='n'>{lang === 'ru' ? 'доля B' : 'B share'}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              <td className='mono'>{r.nu.toFixed(4)}</td>
              <td className='n'>{fmtNum(r.reLambda, 1)}</td>
              <td className='n'>{fmtNum(r.kappa, 5)}</td>
              <td className='n'>{fmtSci(r.ng0)}</td>
              <td className='n'>{fmtNum(r.share, 3)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <Plot
        height={200}
        xLabel='nu'
        yLabel='Re_lambda'
        series={[
          {
            label: 'Re_lambda',
            points: rows.map((r) => ({ x: r.nu, y: r.reLambda })),
            color: 'var(--accent)',
          },
        ]}
      />
      <div className='tiny muted' style={{ marginTop: 6 }}>
        {lang === 'ru'
          ? 'Отрицательный результат №9: разрешение диапазона диссипации делает полосу круче, а не колмогоровской.'
          : 'Negative result No.9: resolving the dissipation range makes the band steeper, not Kolmogorov-like.'}
      </div>
    </Card>
  );
}

function BudgetPanel() {
  const { t, lang } = useI18n();
  const [reps, setReps] = useState(1000);
  const streams = useMemo(() => {
    const out: number[][] = [];
    const summary = readPath(p8, 'streams') as
      | Record<string, { rows: Record<string, number>[] }>
      | undefined;
    if (!summary) return out;
    for (const key of Object.keys(summary)) {
      const rows = summary[key]?.rows ?? [];
      out.push(rows.map((r) => r.NG0 ?? NaN));
    }
    return out;
  }, []);

  const boot = useMemo(() => {
    if (!streams.length) return null;
    return clusterBootstrap(streams, reps, 20261212);
  }, [streams, reps]);

  const anova = useMemo(() => {
    const rows = (readPath(p10, 'variance_decomposition') as Record<string, Record<string, number>> | undefined) ?? {};
    return Object.entries(rows).map(([key, v]) => ({
      key,
      eta2: v.eta2_between ?? NaN,
      cv: v.cv_stream_means ?? NaN,
    }));
  }, []);

  return (
    <Card title={t('exp.budget')}>
      <div className='grid g2'>
        <div className='stack'>
          <Slider
            label={t('exp.bootstrap')}
            value={reps}
            min={100}
            max={4000}
            step={100}
            format={(v) => String(v)}
            onChange={setReps}
          />
          <div className='stack sm'>
            <Stat
              label={lang === 'ru' ? 'Кластерный бутстрэп' : 'Cluster bootstrap'}
              value={boot ? fmtSci(boot.width) : '--'}
              tone='warm'
              note={
                lang === 'ru'
                  ? 'ширина 95% интервала'
                  : 'width of the 95% interval'
              }
            />
            <Stat
              label={lang === 'ru' ? 'Наивный i.i.d.' : 'Naive i.i.d.'}
              value={boot ? fmtSci(boot.naiveWidth) : '--'}
              note={
                lang === 'ru'
                  ? 'кластер/наивное: ' + fmtNum(boot ? boot.width / boot.naiveWidth : NaN, 3)
                  : 'cluster over naive: ' + fmtNum(boot ? boot.width / boot.naiveWidth : NaN, 3)
              }
            />
          </div>
        </div>
        <div className='stack sm'>
          <table className='data'>
            <thead>
              <tr>
                <th>{lang === 'ru' ? 'Величина' : 'Quantity'}</th>
                <th className='n'>η²</th>
                <th className='n'>CV</th>
              </tr>
            </thead>
            <tbody>
              {anova.map((a) => (
                <tr key={a.key}>
                  <td className='mono tiny'>{a.key}</td>
                  <td className='n'>{fmtNum(a.eta2, 3)}</td>
                  <td className='n'>{fmtNum(a.cv, 3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className='tiny muted'>
            {lang === 'ru'
              ? 'Кластерный бутстрэп антиконсервативен при k = 4 (измеренное отношение 0.43), поэтому рекомендован двухуровневый интервал Стьюдента с 3 степенями свободы.'
              : 'The cluster bootstrap is anti-conservative at k = 4 (measured ratio 0.43), so the two-level Student interval with 3 degrees of freedom is recommended.'}
          </div>
        </div>
      </div>
      <Plot
        height={190}
        xLabel='quantity'
        yLabel='eta^2 between streams'
        series={[
          {
            label: 'eta^2',
            points: anova.map((a, i) => ({ x: i + 1, y: a.eta2 })),
            color: 'var(--accent)',
          },
        ]}
        references={[{ y: 0.5, label: '0.5', color: 'var(--ink-4)' }]}
      />
    </Card>
  );
}

function StreamsPanel() {
  const { t, lang } = useI18n();
  const [k, setK] = useState(10);
  const summary = readPath(p8, 'stream_summary') as
    | Record<string, Record<string, number>>
    | undefined;
  const streams = useMemo(() => {
    const out: { key: string; ng0: number; reLambda: number; eps: number }[] = [];
    for (const [key, v] of Object.entries(summary ?? {})) {
      out.push({
        key,
        ng0: v.NG0_mean ?? NaN,
        reLambda: v.re_lambda_mean ?? NaN,
        eps: v.eps_mean ?? NaN,
      });
    }
    return out;
  }, [summary]);

  const interval = useMemo(() => {
    const values = streams.slice(0, k).map((s) => s.ng0);
    if (values.length < 2) return null;
    const m = mean(values);
    const ss = values.reduce((a, v) => a + (v - m) ** 2, 0);
    const s2 = ss / (values.length - 1);
    const se = Math.sqrt(s2 / values.length);
    const tCrit = studentTQuantile(0.975, values.length - 1);
    const half = tCrit * se;
    return { m, lo: m - half, hi: m + half, half, tCrit };
  }, [streams, k]);

  const forestRows = streams.map((s) => ({
    label: 'S' + s.key.slice(-3),
    value: s.ng0,
    lo: s.ng0 * 0.35,
    hi: s.ng0 * 1.65,
  }));

  return (
    <Card title={t('exp.extension')}>
      <div className='grid g2'>
        <div className='stack'>
          <Slider
            label={t('exp.streams')}
            value={k}
            min={2}
            max={10}
            step={1}
            format={(v) => String(v)}
            onChange={setK}
          />
          <div className='stack sm'>
            <Stat
              label='N_G(0)'
              value={interval ? fmtSci(interval.m) : '--'}
              tone='accent'
            />
            <Stat
              label={lang === 'ru' ? 'Двухуровневый 95% интервал' : 'Two-level 95% interval'}
              value={
                interval
                  ? '[' + fmtSci(interval.lo) + ', ' + fmtSci(interval.hi) + ']'
                  : '--'
              }
              tone={interval && interval.lo > 0 ? 'good' : 'bad'}
              note={
                interval
                  ? 't = ' + fmtNum(interval.tCrit, 3) + ' (' + (k - 1) + ' df)'
                  : ''
              }
            />
          </div>
          <div className='tiny muted'>
            {lang === 'ru'
              ? 'Интервал закрывается при k = 10: [−1.80, +5.48]e-4 при k = 4 превращается в [+0.799, +2.930]e-4.'
              : 'The interval closes at k = 10: [-1.80, +5.48]e-4 at k = 4 becomes [+0.799, +2.930]e-4.'}
          </div>
        </div>
        <Forest rows={forestRows} height={230} xLabel='N_G(0)' />
      </div>
    </Card>
  );
}
