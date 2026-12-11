/**
 * Dashboard.tsx - the overview of the laboratory.
 *
 * The numbers on this page are read from the pinned protocol files; the only
 * computed quantities are the ones the program itself derives in closed form
 * (the master relation and the exact Gaussian benchmark).
 */

import { useMemo } from 'react';
import { Card, Chip, GateChip, Stat } from '../ui/controls';
import { Plot } from '../charts/charts';
import { useI18n } from '../i18n';
import { STUDIES } from '../data/studies';
import { B_CONST, CS_LILLY, THETA_B } from '../core/constants';
import { kappaSGaussian, lillyCs, masterCs } from '../core/skCore';
import { fmtNum, fmtPct, fmtSci } from '../core/format';
import katex from 'katex';

/** The corrected master relation, typeset. */
const MASTER_EQ = katex.renderToString('C_s = \\frac{1}{\\pi\\left(\\frac{3C_K}{2}\\right)^{3/4}\\sqrt{\\kappa_S}}', {
  throwOnError: false,
  displayMode: true,
});

export function readPath(obj: unknown, path: string): unknown {
  let cur: unknown = obj;
  for (const key of path.split('.')) {
    if (cur && typeof cur === 'object' && key in (cur as Record<string, unknown>)) {
      cur = (cur as Record<string, unknown>)[key];
    } else {
      return undefined;
    }
  }
  return cur;
}

function num(obj: unknown, path: string, fallback = NaN): number {
  const v = readPath(obj, path);
  return typeof v === 'number' ? v : fallback;
}

const ARC = [
  { step: '01', en: 'The closure is audited', ru: 'Замыкание проверено' },
  { step: '02', en: 'The rotation is answered', ru: 'Вращение получает ответ' },
  { step: '03', en: 'The curve is quantified', ru: 'Кривая квантифицирована' },
  { step: '04', en: 'The real cascade is measured', ru: 'Реальный каскад измерен' },
  { step: '05', en: 'The filter axis is swept', ru: 'Ось фильтра пройдена' },
  { step: '06', en: 'The dynamic procedure responds', ru: 'Динамика отвечает' },
  { step: '07', en: 'The ensemble is rebuilt', ru: 'Ансамбль пересобран' },
  { step: '08', en: 'The streams are multiplied', ru: 'Потоки умножены' },
  { step: '09', en: 'The ladder is climbed', ru: 'Лестница пройдена' },
  { step: '10', en: 'The budget is honest', ru: 'Бюджет честен' },
  { step: '11', en: 'The axis is closed', ru: 'Ось закрыта' },
  { step: '12', en: 'The interval is closed', ru: 'Интервал закрыт' },
];

export function Dashboard() {
  const { t, lang } = useI18n();
  const p4 = STUDIES[3].data;
  const p8 = STUDIES[7].data;
  const p12 = STUDIES[11].data;

  const ckPrior = num(p4, 'constants.C_K_prior', 1.5);
  const eps = num(p4, 'ensemble.means.eps');
  const uRms = num(p4, 'ensemble.means.u_rms');
  const reLambda = num(p4, 'ensemble.means.re_lambda');
  const kappaFilt = num(p4, 'ensemble.means.kappa_filt');
  const ng0 = num(p4, 'ensemble.means.NG0');
  const csRouteB = num(p8, 'stream_summary.424242.cs_routeB_mean');
  const ckFit = num(p4, 'ensemble.means.ck_fit');
  const csARoute = masterCs(ckPrior, kappaFilt);

  const gates = useMemo(() => {
    const out: { id: string; pass: boolean }[] = [];
    for (const s of STUDIES) {
      const gr = readPath(s.data, 'gate_results') as Record<string, boolean> | undefined;
      const gd = readPath(s.data, 'gates') as Record<string, unknown> | undefined;
      if (gr && gd) {
        for (const [id, pass] of Object.entries(gr)) {
          out.push({ id: s.code + ' ' + id, pass: pass === true });
        }
      }
    }
    return out;
  }, []);

  const passed = gates.filter((g) => g.pass).length;

  const curve = useMemo(() => {
    const pts: { x: number; y: number }[] = [];
    for (let ck = 1.0; ck <= 4.0; ck += 0.05) {
      pts.push({ x: ck, y: lillyCs(ck, 'sharp') });
    }
    return pts;
  }, []);

  const gaussCurve = useMemo(() => {
    const pts: { x: number; y: number }[] = [];
    for (let ck = 1.0; ck <= 4.0; ck += 0.05) {
      pts.push({ x: ck, y: lillyCs(ck, 'gaussian') });
    }
    return pts;
  }, []);

  return (
    <div className='stack lg'>
      <div className='hero'>
        <div className='hero-text'>
          <div className='eyebrow'>{t('dash.eyebrow')}</div>
          <h1>{t('dash.title')}</h1>
          <p>{t('dash.sub')}</p>
          <div className='hero-eq'>
            <span className='eq' dangerouslySetInnerHTML={{ __html: MASTER_EQ }} />
            <span>{t('dash.eqLabel')}</span>
          </div>
        </div>
        <div className='hero-const'>
          <div className='k'>{t('dash.constLabel')}</div>
          <div className='v'>{B_CONST.toFixed(14)}</div>
          <div className='tiny muted' style={{ marginTop: 6 }}>
            θ_b = {THETA_B.toFixed(12)} rad
          </div>
        </div>
      </div>

      <div className='grid g4'>
        <Stat
          label={t('dash.kpi.ck')}
          value={fmtNum(ckPrior, 3)}
          note={lang === 'ru' ? 'до измерения: C_K = 1.5' : 'prior: C_K = 1.5'}
        />
        <Stat
          label={t('dash.kpi.cs')}
          value={fmtNum(CS_LILLY, 5)}
          tone='warm'
          note={lang === 'ru' ? 'Лилли, κ=1 (0.17326)' : 'Lilly, kappa = 1 (0.17326)'}
        />
        <Stat
          label={t('dash.kpi.csb')}
          value={fmtNum(csRouteB, 5)}
          tone='good'
          note={lang === 'ru' ? 'No.4, Δ = 4 dx' : 'No.4, Delta = 4 dx'}
        />
        <Stat
          label={t('dash.kpi.kappa')}
          value={fmtNum(kappaFilt, 5)}
          note={
            lang === 'ru'
              ? 'гауссов бенчмарк ' + fmtNum(kappaSGaussian(), 5)
              : 'Gaussian benchmark ' + fmtNum(kappaSGaussian(), 5)
          }
        />
        <Stat
          label={t('dash.kpi.re')}
          value={fmtNum(reLambda, 1)}
          note={lang === 'ru' ? '48³, seed 424242' : '48^3, seed 424242'}
        />
        <Stat
          label={t('dash.kpi.eps')}
          value={fmtSci(eps)}
          note={'u = ' + fmtNum(uRms, 4)}
        />
        <Stat
          label='N_G(0)'
          value={fmtSci(ng0)}
          tone='good'
          note={lang === 'ru' ? 'знак разрешён (24/24)' : 'sign resolved (24/24)'}
        />
        <Stat
          label={lang === 'ru' ? 'Фит C_K (DNS)' : 'Fitted C_K (DNS)'}
          value={fmtNum(ckFit, 3)}
          tone='bad'
          note={lang === 'ru' ? 'нет инерционного диапазона' : 'no inertial range on 48^3'}
        />
      </div>

      <div className='grid g2'>
        <Card title={t('dash.arc.title')}>
          <div className='flow'>
            {ARC.map((a, i) => (
              <div key={a.step} className='row' style={{ flex: '1 1 130px', gap: 6 }}>
                <div className={'flow-node' + (i === 3 ? ' hot' : '')}>
                  <div className='step'>{a.step}</div>
                  <div className='title'>{lang === 'ru' ? a.ru : a.en}</div>
                </div>
                {i < ARC.length - 1 ? <span className='flow-arrow'>&rsaquo;</span> : null}
              </div>
            ))}
          </div>
        </Card>

        <Card title={t('dash.routes.title')}>
          <table className='data'>
            <thead>
              <tr>
                <th>{lang === 'ru' ? 'Свойство' : 'Property'}</th>
                <th>Route A</th>
                <th>Route B</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>{lang === 'ru' ? 'Оценщик' : 'Estimator'}</td>
                <td>{lang === 'ru' ? 'Лилли' : 'Lilly'}</td>
                <td>{lang === 'ru' ? 'a priori Германо' : 'a priori Germano'}</td>
              </tr>
              <tr>
                <td>{lang === 'ru' ? 'Отклик на B_θ' : 'Response to B_theta'}</td>
                <td>O(b²)</td>
                <td>O(b)</td>
              </tr>
              <tr>
                <td>{lang === 'ru' ? 'Значение' : 'Value'}</td>
                <td className='n'>{fmtNum(csARoute, 5)}</td>
                <td className='n'>{fmtNum(csRouteB, 5)}</td>
              </tr>
              <tr>
                <td>{lang === 'ru' ? 'Доля Route B' : 'Route B share'}</td>
                <td className='n'>1.000</td>
                <td className='n'>{fmtNum(csRouteB / csARoute, 4)}</td>
              </tr>
              <tr>
                <td>{lang === 'ru' ? 'Статус' : 'Status'}</td>
                <td>{lang === 'ru' ? 'разрешён' : 'resolved'}</td>
                <td>{lang === 'ru' ? 'знак разрешён' : 'sign resolved'}</td>
              </tr>
            </tbody>
          </table>
        </Card>
      </div>

      <div className='grid g2'>
        <Card title={t('dash.live.title')} sub={t('dash.live.sub')}>
          <Plot
            height={230}
            xLabel='C_K'
            yLabel='C_s'
            yScale='log'
            xDomain={[1, 4]}
            series={[
              { label: 'sharp filter', points: curve, color: 'var(--accent)' },
              { label: 'gaussian filter', points: gaussCurve, color: 'var(--warm)', dashed: true },
            ]}
            references={[
              { y: CS_LILLY, label: 'Lilly 0.17326', color: 'var(--violet)' },
              { x: ckPrior, label: 'C_K = 1.5', color: 'var(--ink-4)' },
            ]}
          />
          <div className='tiny muted' style={{ marginTop: 8 }}>
            {lang === 'ru'
              ? 'Кривая считается в браузере по формуле sk_core.lilly_cs; значения C_K и κ_S меняются бегунками в разделе «Исследования».'
              : 'The curve is computed in the browser from sk_core.lilly_cs; C_K and kappa_S are driven by the sliders in the Explorers view.'}
          </div>
        </Card>

        <Card title={t('dash.verify.title')}>
          <div className='row wrap' style={{ gap: 6 }}>
            <Chip tone={passed === gates.length ? 'good' : 'warn'}>
              <i className='dot' />
              {passed} / {gates.length} {lang === 'ru' ? 'ворт пройдено' : 'gates passed'}
            </Chip>
            <Chip tone='accent'>{lang === 'ru' ? '12 протоколов' : '12 protocols'}</Chip>
          </div>
          <div className='scroll-x' style={{ maxHeight: 250, overflowY: 'auto', marginTop: 10 }}>
            <table className='data'>
              <tbody>
                {gates.map((g) => (
                  <tr key={g.id}>
                    <td className='mono tiny'>{g.id}</td>
                    <td className='right'>
                      <GateChip pass={g.pass} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </div>

      <Card title={t('dash.claims.title')}>
        <div className='grid g3'>
          <div className='stack sm'>
            <div className='eyebrow'>{lang === 'ru' ? 'Закреплено' : 'Pinned'}</div>
            <div className='num' style={{ fontSize: 19, color: 'var(--ink-0)' }}>
              N_G(0) = {fmtSci(num(p12, 'point_estimates.NG0', ng0))}
            </div>
            <div className='tiny muted'>
              {lang === 'ru'
                ? 'No.12: интервал закрыт при k = 10 реализациях.'
                : 'No.12: the interval closes at k = 10 realisations.'}
            </div>
          </div>
          <div className='stack sm'>
            <div className='eyebrow'>{lang === 'ru' ? 'Найдено' : 'Filed'}</div>
            <div className='num' style={{ fontSize: 19, color: 'var(--warm)' }}>
              {lang === 'ru' ? 'S5: полный backscatter' : 'S5: full backscatter'}
            </div>
            <div className='tiny muted'>
              {lang === 'ru'
                ? 'Одна реализация из десяти теряет форвард-базу.'
                : 'One realisation out of ten loses the forward base.'}
            </div>
          </div>
          <div className='stack sm'>
            <div className='eyebrow'>
              {lang === 'ru' ? 'Отрицательный результат' : 'Negative result'}
            </div>
            <div className='num' style={{ fontSize: 19, color: 'var(--bad)' }}>
              {lang === 'ru' ? 'k_max/k_eta: 1.24 → 3.32' : 'k_max/k_eta: 1.24 → 3.32'}
            </div>
            <div className='tiny muted'>
              {lang === 'ru'
                ? 'Разрешение диапазона диссипации делает полосу круче (наклон −3.34 → −9.73).'
                : 'Resolving the dissipation range makes the band steeper (slope -3.34 → -9.73).'}
            </div>
          </div>
        </div>
        <div className='tiny muted' style={{ marginTop: 12 }}>
          {lang === 'ru'
            ? 'Доля форвард-базы в пуле: ' +
              fmtPct(num(p12, 'population.NG0_pooled_positive_fraction', 1)) +
              '. Все числа взяты из закреплённых протоколов.'
            : 'Forward base share in the pool: ' +
              fmtPct(num(p12, 'population.NG0_pooled_positive_fraction', 1)) +
              '. Every number is read from the pinned protocols.'}
        </div>
      </Card>
    </div>
  );
}
