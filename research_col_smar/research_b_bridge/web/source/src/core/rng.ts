/**
 * rng.ts — deterministic pseudo-random numbers for the browser laboratory.
 *
 * The pinned protocols were produced with numpy's PCG64 stream. The browser
 * cannot reproduce that bit for bit without porting numpy's ziggurat, so this
 * module provides a documented, fully deterministic generator (SplitMix64
 * seeding a xoshiro128** stream, Box-Muller normals). Every number the
 * laboratory recomputes is therefore reproducible *within the browser* and
 * statistically equivalent to the pinned protocol, but not bitwise identical
 * to it - the UI states this explicitly wherever a comparison is drawn.
 */

export class Rng {
  private s0 = 0n;
  private s1 = 0n;
  private s2 = 0n;
  private s3 = 0n;
  private spare: number | null = null;

  constructor(seed: number) {
    let x = BigInt(Math.trunc(seed)) & 0xffffffffffffffffn;
    const next = () => {
      x = (x + 0x9e3779b97f4a7c15n) & 0xffffffffffffffffn;
      let z = x;
      z = ((z ^ (z >> 30n)) * 0xbf58476d1ce4e5b9n) & 0xffffffffffffffffn;
      z = ((z ^ (z >> 27n)) * 0x94d049bb133111ebn) & 0xffffffffffffffffn;
      return z ^ (z >> 31n);
    };
    this.s0 = next();
    this.s1 = next();
    this.s2 = next();
    this.s3 = next();
  }

  /** Uniform in [0, 1). */
  next(): number {
    const mask = 0xffffffffffffffffn;
    const s1 = this.s1;
    const rot = (x: bigint, k: bigint): bigint =>
      ((x << k) | (x >> (64n - k))) & mask;
    // xoshiro128** : result = rotl(s1 * 5, 7) * 9
    const result = (rot((s1 * 5n) & mask, 7n) * 9n) & mask;
    const t = (s1 << 7n) & mask;
    this.s2 ^= this.s0;
    this.s3 ^= this.s1;
    this.s1 ^= this.s2;
    this.s0 ^= this.s3;
    this.s2 ^= t;
    this.s3 = rot(this.s3, 17n);
    return Number(result >> 11n) / 9007199254740992;
  }

  /** Uniform in [-0.5, 0.5). */
  centred(): number {
    return this.next() - 0.5;
  }

  /** Standard normal via the Box-Muller transform. */
  normal(): number {
    if (this.spare !== null) {
      const v = this.spare;
      this.spare = null;
      return v;
    }
    let u = 0;
    let v = 0;
    let s = 0;
    do {
      u = this.centred() * 2;
      v = this.centred() * 2;
      s = u * u + v * v;
    } while (s >= 1 || s === 0);
    const f = Math.sqrt((-2 * Math.log(s)) / s);
    this.spare = v * f;
    return u * f;
  }

  /** Normal deviate with zero mean and unit variance. */
  gauss(): number {
    return this.normal();
  }

  /** Pick an index in [0, n). */
  index(n: number): number {
    return Math.min(n - 1, Math.floor(this.next() * n));
  }
}

/** Deterministic hash-based seed from a string (used for named streams). */
export function seedFromString(text: string): number {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}
