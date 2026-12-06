/**
 * triad_lab console -- deterministic pseudo-random generation.
 *
 * Every stochastic check in the console (Monte Carlo Jensen bias, phase
 * ensembles, period recovery, detector noise) draws from a seeded PRNG
 * with the seed DECLARED next to the band, exactly like the parent
 * program. The generator is mulberry32: 32-bit state, period 2^32,
 * passes gjrand and is more than enough for the declared tolerances.
 * Gaussian draws use the polar Box-Muller transform (no rejection loop
 * on the tail: the spare is cached).
 */

/** Create a seeded uniform generator on [0, 1). */
export function makeRng(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Seeded standard normal draw (polar Box-Muller with a cached spare). */
export function makeGaussian(seed: number): () => number {
  const uniform = makeRng(seed);
  let spare: number | null = null;
  return () => {
    if (spare !== null) {
      const v = spare;
      spare = null;
      return v;
    }
    let u = 0;
    let v = 0;
    let s = 0;
    do {
      u = uniform() * 2 - 1;
      v = uniform() * 2 - 1;
      s = u * u + v * v;
    } while (s === 0 || s >= 1);
    const f = Math.sqrt((-2 * Math.log(s)) / s);
    spare = v * f;
    return u * f;
  };
}

/** The program-wide declared seed for every stochastic band. */
export const DECLARED_SEED = 20261205;
