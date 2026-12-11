/**
 * dns.worker.ts - the solver thread of the laboratory.
 *
 * The pseudo-spectral DNS of the master track runs here so that the
 * interface stays responsive. While the solver advances it streams the
 * diagnostics and, every few steps, a coarse volumetric payload (vorticity,
 * strain, Q-criterion and speed) plus the velocity field used by the
 * streaklines, so the three-dimensional view fills up while the run proceeds.
 */

import { DNS, type DnsParams } from '../core/dns';
import {
  dynamicSmagorinsky,
  filterHat,
  germanoNumerator,
  makeGrid,
} from '../core/fields';

export interface WorkerRunMessage {
  type: 'run';
  params: DnsParams;
  volumeSize: number;
  streamEvery: number;
}

export interface WorkerStopMessage {
  type: 'stop';
}

export type WorkerRequest = WorkerRunMessage | WorkerStopMessage;

let stopRequested = false;

function post(message: unknown, transfer?: Transferable[]): void {
  (self as unknown as Worker).postMessage(message, transfer ?? []);
}

self.onmessage = (ev: MessageEvent<WorkerRequest>) => {
  const msg = ev.data;
  if (msg.type === 'stop') {
    stopRequested = true;
    return;
  }
  if (msg.type === 'run') {
    stopRequested = false;
    run(msg);
  }
};

function run(msg: WorkerRunMessage): void {
  const t0 = Date.now();
  const { params, volumeSize, streamEvery } = msg;
  let dns: DNS;
  try {
    dns = new DNS(params);
  } catch (err) {
    post({ type: 'error', message: String(err) });
    return;
  }
  const n = params.n;
  const grid = makeGrid(n, n, n);
  const samples: { eps: number[]; uRms: number[] } = { eps: [], uRms: [] };

  for (let step = 0; step < params.steps; step++) {
    if (stopRequested) {
      post({ type: 'stopped', step });
      return;
    }
    dns.step();
    if (step >= params.statSkip && step % params.sampleEvery === 0) {
      const d = dns.diagnostics(step);
      samples.eps.push(d.eps);
      samples.uRms.push(d.uRms);
    }
    if (step % 25 === 0 || step === params.steps - 1) {
      const d = dns.diagnostics(step);
      post({
        type: 'progress',
        step,
        total: params.steps,
        energy: d.energy,
        eps: d.eps,
        uRms: d.uRms,
        reLambda: d.reLambda,
        elapsed: (Date.now() - t0) / 1000,
      });
    }
    if (step % streamEvery === 0 && step > 0) {
      const vol = dns.volume(volumeSize);
      const vel = velocityPayload(dns, Math.min(n, 48));
      post(
        {
          type: 'field',
          step,
          size: vol.size,
          rgba: vol.data,
          velocity: vel.xyz,
          velocitySize: vel.size,
        },
        [vol.data.buffer, vel.xyz.buffer],
      );
    }
  }

  const u = dns.physical();
  const apriori: { delta: number; cs: number; ng: number; kappa: number }[] = [];
  for (const dxm of [2, 3, 4, 6]) {
    const delta = dxm * ((2 * Math.PI) / n);
    const gh = filterHat(grid, delta, 'gaussian');
    const res = germanoNumerator(u, gh, grid);
    // the protocol convention: N_G = -<L_ij Sbar_ij> is positive for a forward
    // cascade, and C_s^2 = N_G / (Delta^2 <|Sbar|^3>)
    const cs = Math.sqrt(Math.max(res.ng, 0) / (delta ** 2 * res.s3Filt));
    apriori.push({ delta: dxm, cs, ng: res.ng, kappa: res.kappaFilt });
  }
  const delta4 = 4 * ((2 * Math.PI) / n);
  const cs2dyn = dynamicSmagorinsky(u, delta4, grid, 'gaussian');
  const e = dns.spectrum();
  const d = dns.diagnostics(params.steps);
  const vol = dns.volume(volumeSize);
  const vel = velocityPayload(dns, Math.min(n, 48));
  post(
    {
      type: 'result',
      spectrum: Array.from(e),
      apriori,
      cs2dyn,
      diagnostics: d,
      samples: { eps: samples.eps, uRms: samples.uRms },
      elapsed: (Date.now() - t0) / 1000,
      size: vol.size,
      rgba: vol.data,
      velocity: vel.xyz,
      velocitySize: vel.size,
    },
    [vol.data.buffer, vel.xyz.buffer],
  );
}

function velocityPayload(dns: DNS, size: number): { size: number; xyz: Float32Array } {
  const n = dns.n;
  const u = dns.physical();
  const xyz = new Float32Array(size * size * size * 3);
  const step = n / size;
  for (let ti = 0; ti < size; ti++) {
    for (let tj = 0; tj < size; tj++) {
      for (let tk = 0; tk < size; tk++) {
        const si = Math.min(n - 1, Math.floor(ti * step));
        const sj = Math.min(n - 1, Math.floor(tj * step));
        const sk = Math.min(n - 1, Math.floor(tk * step));
        const src = (si * n + sj) * n + sk;
        const dst = (ti * size + tj) * size + tk;
        xyz[dst * 3] = u[src];
        xyz[dst * 3 + 1] = u[n * n * n + src];
        xyz[dst * 3 + 2] = u[2 * n * n * n + src];
      }
    }
  }
  return { size, xyz };
}
