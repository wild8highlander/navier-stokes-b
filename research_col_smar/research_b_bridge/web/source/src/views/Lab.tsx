/**
 * Lab.tsx - the three-dimensional laboratory.
 *
 * The solver runs in a worker; while it advances, the field is streamed to
 * the viewer as a 3D texture and the streaklines are advected through the
 * measured velocity field. The panels on the right are the instrument board:
 * every slider writes straight into the solver or the renderer.
 */

import { useEffect, useMemo, useRef, useState } from 'react';
import { Card, Chip, Panel, Segmented, Slider, Stat } from '../ui/controls';
import { Plot } from '../charts/charts';
import { useI18n } from '../i18n';
import { LabViewer, type FieldChannel, type ViewerMode } from '../three/viewer';
import { DNS_DEFAULTS, type DnsParams } from '../core/dns';
import { fmtNum, fmtSci, fmtTime } from '../core/format';
import type { WorkerRequest } from '../workers/dns.worker';

interface Progress {
  step: number;
  total: number;
  energy: number;
  eps: number;
  uRms: number;
  reLambda: number;
  elapsed: number;
}

interface Result {
  spectrum: number[];
  apriori: { delta: number; cs: number; ng: number; kappa: number }[];
  cs2dyn: number;
  diagnostics: { energy: number; eps: number; uRms: number; lambda: number; reLambda: number };
  elapsed: number;
}

export function Lab() {
  const { t, lang } = useI18n();
  const hostRef = useRef<HTMLDivElement>(null);
  const viewerRef = useRef<LabViewer | null>(null);
  const workerRef = useRef<Worker | null>(null);

  const [params, setParams] = useState<DnsParams>({ ...DNS_DEFAULTS });
  const [running, setRunning] = useState(false);
  const [progress, setProgress] = useState<Progress | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [mode, setMode] = useState<ViewerMode>('volume');
  const [channel, setChannel] = useState<FieldChannel>('vorticity');
  const [threshold, setThreshold] = useState(0.32);
  const [density, setDensity] = useState(0.8);
  const [iso, setIso] = useState(0.32);
  const [steps, setSteps] = useState(96);
  const [shade, setShade] = useState(true);
  const [showSlices, setShowSlices] = useState(true);
  const [showBox, setShowBox] = useState(true);
  const [particleSpeed, setParticleSpeed] = useState(1);
  const [slicePos, setSlicePos] = useState(0.5);
  const [hasField, setHasField] = useState(false);

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    const viewer = new LabViewer(host, { channel, mode });
    viewerRef.current = viewer;
    return () => {
      viewer.dispose();
      viewerRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const worker = new Worker(new URL('../workers/dns.worker.ts', import.meta.url), {
      type: 'module',
    });
    workerRef.current = worker;
    worker.onmessage = (ev: MessageEvent) => {
      const data = ev.data as Record<string, unknown>;
      if (data.type === 'progress') {
        setProgress(data as unknown as Progress);
      } else if (data.type === 'field') {
        const rgba = data.rgba as Uint8Array;
        const velocity = data.velocity as Float32Array;
        viewerRef.current?.setVolume({ size: data.size as number, rgba });
        viewerRef.current?.setVelocity({
          size: data.velocitySize as number,
          xyz: velocity,
        });
        viewerRef.current?.resetParticles();
        setHasField(true);
      } else if (data.type === 'result') {
        setResult(data as unknown as Result);
        setRunning(false);
        const rgba = data.rgba as Uint8Array;
        const velocity = data.velocity as Float32Array;
        viewerRef.current?.setVolume({ size: data.size as number, rgba });
        viewerRef.current?.setVelocity({
          size: data.velocitySize as number,
          xyz: velocity,
        });
      } else if (data.type === 'stopped' || data.type === 'error') {
        setRunning(false);
      }
    };
    return () => {
      worker.terminate();
      workerRef.current = null;
    };
  }, []);

  useEffect(() => {
    const v = viewerRef.current;
    if (!v) return;
    v.setOption('channel', channel);
    v.setOption('threshold', threshold);
    v.setOption('density', density);
    v.setOption('iso', iso);
    v.setOption('steps', steps);
    v.setOption('shade', shade);
    v.setOption('showSlices', showSlices);
    v.setOption('showBox', showBox);
    v.setOption('advectionSpeed', particleSpeed);
    v.setOption('slice', slicePos);
  }, [channel, threshold, density, iso, steps, shade, showSlices, showBox, particleSpeed, slicePos]);

  const run = () => {
    const worker = workerRef.current;
    if (!worker) return;
    setRunning(true);
    setResult(null);
    setProgress(null);
    const msg: WorkerRequest = {
      type: 'run',
      params,
      volumeSize: 64,
      streamEvery: Math.max(5, Math.round(params.steps / 12)),
    };
    worker.postMessage(msg);
  };

  const stop = () => {
    workerRef.current?.postMessage({ type: 'stop' } as WorkerRequest);
    setRunning(false);
  };

  const spectrum = useMemo(() => {
    if (!result) return [];
    return result.spectrum.map((v, i) => ({ x: i, y: v }));
  }, [result]);

  const pct = progress ? Math.round((progress.step / Math.max(progress.total, 1)) * 100) : 0;
  const eta = progress
    ? (progress.elapsed / Math.max(progress.step, 1)) * (progress.total - progress.step)
    : 0;

  return (
    <div className='stack lg'>
      <div className='page-head'>
        <h1>{t('lab.title')}</h1>
        <p>{t('lab.sub')}</p>
      </div>

      <div className='lab'>
        <div className='stack'>
          <div className='viewport' ref={hostRef} style={{ height: 520 }}>
            <div className='viewport-overlay'>
              <div className='vp-tools'>
                <Segmented
                  value={mode}
                  onChange={(v) => {
                    setMode(v as ViewerMode);
                    viewerRef.current?.setMode(v as ViewerMode);
                  }}
                  options={[
                    { value: 'volume', label: t('lab.volume') },
                    { value: 'bridge', label: 'b-bridge' },
                  ]}
                />
                <Segmented
                  value={channel}
                  onChange={(v) => setChannel(v as FieldChannel)}
                  options={[
                    { value: 'vorticity', label: 'ω' },
                    { value: 'strain', label: 'S' },
                    { value: 'q', label: 'Q' },
                    { value: 'speed', label: '|u|' },
                  ]}
                />
                <button className='btn ghost' onClick={() => viewerRef.current?.resetCamera()}>
                  {t('lab.reset')}
                </button>
              </div>
              <div className='row' style={{ justifyContent: 'space-between' }}>
                <div className='vp-hud'>
                  {running
                    ? t('lab.busy') +
                      ' · ' +
                      progress?.step +
                      '/' +
                      progress?.total +
                      ' · ' +
                      fmtTime(progress?.elapsed ?? 0)
                    : result
                      ? t('lab.done') +
                        ' · ' +
                        fmtTime(result.elapsed) +
                        ' · ' +
                        (lang === 'ru' ? 'сетка ' : 'grid ') +
                        params.n +
                        '³'
                      : t('lab.pending')}
                </div>
                <div className='vp-hud'>
                  {lang === 'ru' ? 'ЛКМ — поворот, колесо — масштаб' : 'drag to rotate, wheel to zoom'}
                </div>
              </div>
            </div>
          </div>

          {running || result ? (
            <Card title={lang === 'ru' ? 'Спектр и измерения' : 'Spectrum and measurements'}>
              {running ? (
                <div className='stack sm'>
                  <div className='progress'>
                    <i style={{ width: pct + '%' }} />
                  </div>
                  <div className='row tiny muted'>
                    <span>
                      {progress?.step ?? 0} / {progress?.total ?? params.steps}
                    </span>
                    <span className='spacer' />
                    <span>
                      {t('lab.elapsed')} {fmtTime(progress?.elapsed ?? 0)} ·{' '}
                      {t('lab.eta')} {fmtTime(eta)}
                    </span>
                  </div>
                </div>
              ) : null}
              {result ? (
                <>
                  <Plot
                    height={220}
                    xLabel='k'
                    yLabel='E(k)'
                    yScale='log'
                    series={[{ label: 'E(k)', points: spectrum, color: 'var(--accent)' }]}
                    references={[{ x: params.n / 3, label: 'k_c = N/3', color: 'var(--warm)' }]}
                  />
                  <div className='grid g4' style={{ marginTop: 12 }}>
                    <Stat
                      label='E'
                      value={fmtNum(result.diagnostics.energy, 4)}
                      note={lang === 'ru' ? 'средняя кинетическая энергия' : 'mean kinetic energy'}
                    />
                    <Stat
                      label='ε'
                      value={fmtSci(result.diagnostics.eps)}
                      tone='warm'
                    />
                    <Stat
                      label="u'"
                      value={fmtNum(result.diagnostics.uRms, 4)}
                    />
                    <Stat
                      label='Re_λ'
                      value={fmtNum(result.diagnostics.reLambda, 1)}
                      tone='good'
                    />
                  </div>
                </>
              ) : null}
            </Card>
          ) : null}
        </div>

        <div className='stack'>
          <Panel
            title={t('lab.solver')}
            right={
              running ? (
                <button className='btn' onClick={stop}>
                  {t('common.stop')}
                </button>
              ) : (
                <button className='btn primary' onClick={run}>
                  {t('common.run')}
                </button>
              )
            }
          >
            <Segmented
              value={String(params.n)}
              onChange={(v) => setParams((p) => ({ ...p, n: Number(v) }))}
              options={[
                { value: '12', label: '12³' },
                { value: '16', label: '16³' },
                { value: '24', label: '24³' },
                { value: '32', label: '32³' },
              ]}
            />
            <Slider
              label={t('lab.nu')}
              value={params.nu}
              min={0.0005}
              max={0.02}
              step={0.0005}
              format={(v) => v.toFixed(4)}
              onChange={(v) => setParams((p) => ({ ...p, nu: v }))}
            />
            <Slider
              label={t('lab.dt')}
              value={params.dt}
              min={0.001}
              max={0.008}
              step={0.0005}
              format={(v) => v.toFixed(4)}
              onChange={(v) => setParams((p) => ({ ...p, dt: v }))}
            />
            <Slider
              label={t('lab.steps')}
              value={params.steps}
              min={40}
              max={600}
              step={20}
              format={(v) => String(v)}
              onChange={(v) =>
                setParams((p) => ({
                  ...p,
                  steps: v,
                  statSkip: Math.floor(v / 3),
                }))
              }
              hint={
                lang === 'ru'
                  ? 'Шаг ≈ 60 мс при 24³, ≈ 25 мс при 16³.'
                  : 'Roughly 60 ms per step at 24^3, 25 ms at 16^3.'
              }
            />
            <Slider
              label={t('lab.forcing')}
              value={params.pInject}
              min={0.01}
              max={0.4}
              step={0.01}
              format={(v) => v.toFixed(2)}
              onChange={(v) => setParams((p) => ({ ...p, pInject: v }))}
            />
            <Slider
              label={t('lab.seed')}
              value={params.seed}
              min={1}
              max={999999}
              step={1}
              format={(v) => String(v)}
              onChange={(v) => setParams((p) => ({ ...p, seed: v }))}
            />
            <div className='tiny muted'>
              {lang === 'ru'
                ? 'Протокол мастер-трека: 48³, ν = 0.0035, dt = 0.004, seed 424242, 1600 шагов.'
                : 'Master-track protocol: 48^3, nu = 0.0035, dt = 0.004, seed 424242, 1600 steps.'}
            </div>
          </Panel>

          <Panel title={t('lab.render')}>
            <Slider
              label={t('lab.threshold')}
              value={threshold}
              min={0.02}
              max={0.9}
              step={0.01}
              onChange={setThreshold}
            />
            <Slider
              label={t('lab.opacity')}
              value={density}
              min={0.02}
              max={0.9}
              step={0.01}
              onChange={setDensity}
            />
            <Slider
              label={t('lab.iso')}
              value={iso}
              min={0.05}
              max={0.95}
              step={0.01}
              onChange={setIso}
            />
            <Slider
              label={lang === 'ru' ? 'Шаги рейкаста' : 'Ray-march steps'}
              value={steps}
              min={24}
              max={160}
              step={8}
              format={(v) => String(v)}
              onChange={setSteps}
            />
            <Slider
              label={t('lab.speed')}
              value={particleSpeed}
              min={0}
              max={3}
              step={0.05}
              onChange={setParticleSpeed}
            />
            <div className='row' style={{ gap: 16 }}>
              <label className='row tiny' style={{ gap: 7 }}>
                <input
                  type='checkbox'
                  checked={shade}
                  onChange={(e) => setShade(e.target.checked)}
                />
                {lang === 'ru' ? 'затенение' : 'shading'}
              </label>
              <label className='row tiny' style={{ gap: 7 }}>
                <input
                  type='checkbox'
                  checked={showSlices}
                  onChange={(e) => setShowSlices(e.target.checked)}
                />
                {t('lab.slices')}
              </label>
              <label className='row tiny' style={{ gap: 7, minWidth: 168 }}>
                <span className='muted'>{t('lab.slicePos')}</span>
                <input
                  className='slider'
                  type='range'
                  min={0}
                  max={1}
                  step={0.01}
                  value={slicePos}
                  style={{ ['--fill' as string]: slicePos * 100 + '%' }}
                  onChange={(e) => setSlicePos(Number(e.target.value))}
                />
              </label>
              <label className='row tiny' style={{ gap: 7 }}>
                <input
                  type='checkbox'
                  checked={showBox}
                  onChange={(e) => setShowBox(e.target.checked)}
                />
                {t('lab.box')}
              </label>
            </div>
          </Panel>

          {result ? (
            <Panel title={t('lab.diagnostics')}>
              <table className='data'>
                <thead>
                  <tr>
                    <th>Δ/dx</th>
                    <th className='n'>C_s (a priori)</th>
                    <th className='n'>N_G</th>
                    <th className='n'>κ_S</th>
                  </tr>
                </thead>
                <tbody>
                  {result.apriori.map((a) => (
                    <tr key={a.delta}>
                      <td>{a.delta}</td>
                      <td className='n'>{fmtNum(a.cs, 5)}</td>
                      <td className='n'>{fmtSci(a.ng)}</td>
                      <td className='n'>{fmtNum(a.kappa, 5)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <div className='row'>
                <Chip tone={result.cs2dyn >= 0 ? 'good' : 'warn'}>
                  C_dyn² = {fmtSci(result.cs2dyn)}
                </Chip>
                <span className='tiny muted'>
                  {lang === 'ru'
                    ? 'Отрицательное значение — обнаруженный backscatter (протокол сообщает без отсечения).'
                    : 'A negative value means detected backscatter (the protocol reports it without clipping).'}
                </span>
              </div>
            </Panel>
          ) : null}
        </div>
      </div>
    </div>
  );
}
