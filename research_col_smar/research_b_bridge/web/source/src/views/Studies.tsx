/**
 * Studies.tsx - the twelve measured studies.
 *
 * Each card opens the pinned protocol of its study: the question, the
 * headline result, the verification gates and the numbers that the protocol
 * itself records.
 */

import { useMemo, useState } from 'react';
import { Card, Chip, GateChip, Stat } from '../ui/controls';
import { useI18n } from '../i18n';
import { STUDIES, type Study } from '../data/studies';
import { readPath } from './Dashboard';
import { store, useAppState } from '../app/store';
import { fmtNum, fmtSci } from '../core/format';

function headlineNumbers(study: Study): { label: string; value: string }[] {
  const d = study.data;
  const out: { label: string; value: string }[] = [];
  const push = (label: string, path: string, digits = 4) => {
    const v = readPath(d, path);
    if (typeof v === 'number') out.push({ label, value: fmtNum(v, digits) });
  };
  switch (study.id) {
    case 'p1a':
      push('C_s(kappa=1)', 'master_cs_kappa1', 6);
      push('kappa_S^G', 'kappa_s_gaussian', 7);
      push('C_s(kappa^G)', 'master_cs_kappa_gaussian', 6);
      break;
    case 'p2b':
      push('C_s injection', 'constants.routeA_cs2_at_kappa1', 6);
      push('b', 'constants.b', 8);
      break;
    case 'p3c':
      push('beta_1', 'universality_summary.gauss_r0.beta1', 6);
      push('C_s inj', 'universality_summary.gauss_r0.cs_inj', 5);
      push('s*', 'universality_summary.gauss_r0.s_star_lin', 4);
      break;
    case 'p4d':
      push('eps', 'ensemble.means.eps', 6);
      push('Re_lambda', 'ensemble.means.re_lambda', 1);
      push('N_G(0)', 'ensemble.means.NG0', 4);
      push('kappa_S', 'ensemble.means.kappa_filt', 5);
      break;
    case 'p5e':
      push('r(Delta=4)', 'diagnostics.b_shift_ratio_by_config.sharp_D4', 4);
      break;
    case 'p6f':
      push('C_dyn^2', 'ensemble.cs2_dyn_mean', 4);
      push('backscatter', 'ensemble.backscatter_fraction', 3);
      break;
    case 'p7g':
      push('c_s inj / A', 'ensemble.cs_inj_fraction.pooled.mean', 4);
      push('c_3', 'ensemble.c3_mid.pooled.mean', 4);
      break;
    case 'p8h':
      push('N_G(0) pooled', 'population.NG0_pooled_mean', 4);
      push('b-shift', 'population.b_shift_over_NG0_pooled_mean', 4);
      push('streams', 'population.n_snapshots_total', 0);
      break;
    case 'p9i':
      push('Re_lambda', 'rungs.0.re_lambda', 1);
      push('kappa_S', 'rungs.0.kappa_filt', 5);
      break;
    case 'p10j':
      push('N_G(0)', 'point_estimates.NG0', 4);
      push('eta^2', 'variance_decomposition.NG0.eta2_between', 4);
      push('cluster/naive', 'intervals.NG0.cluster_over_naive_width', 4);
      break;
    case 'p11k':
      push('r(Delta=2)', 'diagnostics.b_shift_ratio_by_config.sharp_D2', 4);
      push('r(Delta=6)', 'diagnostics.b_shift_ratio_by_config.sharp_D6', 4);
      break;
    case 'p12l':
      push('N_G(0)', 'point_estimates.NG0', 4);
      push('C_s^B', 'point_estimates.cs_routeB', 5);
      push('share B/A', 'point_estimates.csB_over_csA', 4);
      break;
  }
  return out;
}

export function Studies() {
  const { t, lang } = useI18n();
  const state = useAppState();
  const [local, setLocal] = useState<string | null>(null);
  const open = state.study ?? local ?? 'p4d';
  const setOpen = (id: string) => {
    setLocal(id);
    store.set({ view: 'studies', study: id });
  };
  const study = useMemo(() => STUDIES.find((s) => s.id === open) ?? STUDIES[0], [open]);
  const gates = useMemo(() => {
    const gr = readPath(study.data, 'gate_results') as Record<string, boolean> | undefined;
    const gd = readPath(study.data, 'gates') as Record<string, unknown> | undefined;
    if (!gr || !gd) return [];
    return Object.keys(gr).map((k) => ({
      id: k,
      threshold: String(gd[k]),
      pass: gr[k] === true,
    }));
  }, [study]);
  const numbers = headlineNumbers(study);

  return (
    <div className='stack lg'>
      <div className='page-head'>
        <h1>{t('stud.title')}</h1>
        <p>{t('stud.sub')}</p>
      </div>

      <div className='grid g3'>
        {STUDIES.map((s) => {
          const gr = readPath(s.data, 'gate_results') as Record<string, boolean> | undefined;
          const passed = gr ? Object.values(gr).filter(Boolean).length : 0;
          const total = gr ? Object.keys(gr).length : 0;
          return (
            <button
              key={s.id}
              className='card card-pad stack sm'
              style={{
                textAlign: 'left',
                borderColor: s.id === open ? 'var(--accent-dim)' : undefined,
                cursor: 'pointer',
              }}
              onClick={() => setOpen(s.id)}
            >
              <div className='row'>
                <span className='eyebrow'>{s.code}</span>
                <span className='spacer' />
                {total > 0 ? (
                  <Chip tone={passed === total ? 'good' : 'warn'}>
                    {passed}/{total}
                  </Chip>
                ) : null}
              </div>
              <div style={{ color: 'var(--ink-0)', fontSize: 14, fontWeight: 600 }}>
                {lang === 'ru' ? s.title.ru : s.title.en}
              </div>
              <div className='tiny muted'>
                {lang === 'ru' ? s.question.ru : s.question.en}
              </div>
              <div className='mono tiny' style={{ color: 'var(--ink-4)' }}>
                {s.file}
              </div>
            </button>
          );
        })}
      </div>

      <Card
        title={study.code + ' · ' + (lang === 'ru' ? study.title.ru : study.title.en)}
        right={<Chip tone='accent'>{study.file}</Chip>}
      >
        <div className='grid g2'>
          <div className='stack'>
            <div>
              <div className='eyebrow'>{t('stud.question')}</div>
              <p style={{ marginTop: 6 }}>{lang === 'ru' ? study.question.ru : study.question.en}</p>
            </div>
            <div>
              <div className='eyebrow'>{t('stud.result')}</div>
              <p style={{ marginTop: 6, lineHeight: 1.7 }}>
                {lang === 'ru' ? study.result.ru : study.result.en}
              </p>
            </div>
            <div>
              <div className='eyebrow'>{t('stud.method')}</div>
              <p className='small dim' style={{ marginTop: 6 }}>
                {lang === 'ru' ? study.method.ru : study.method.en}
              </p>
            </div>
          </div>
          <div className='stack'>
            {numbers.length ? (
              <div className='grid g2'>
                {numbers.map((n) => (
                  <Stat key={n.label} label={n.label} value={n.value} />
                ))}
              </div>
            ) : null}
            <div>
              <div className='eyebrow' style={{ marginBottom: 6 }}>
                {t('stud.gates')}
              </div>
              <table className='data'>
                <tbody>
                  {gates.map((g) => (
                    <tr key={g.id}>
                      <td className='mono tiny'>{g.id}</td>
                      <td className='mono tiny muted'>{g.threshold}</td>
                      <td className='right'>
                        <GateChip pass={g.pass} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </Card>
    </div>
  );
}
