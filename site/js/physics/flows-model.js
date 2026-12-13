/* ============================================================
   physics/flows-model — dimensionless analysis of the 20 flows
   ------------------------------------------------------------
   The catalogue nsb-lab-multilang/julia/nsb_lab_standalone.jl ships
   twenty real ocean and atmosphere flows with their measured
   velocity U, length L, viscosity ν, latitude and geometry.  This
   module turns those raw numbers into the dimensionless quantities a
   fluid dynamicist actually reasons about — Reynolds, Ekman, Rossby,
   Strouhal, Froude, Kolmogorov — and provides the analytic velocity
   profile that matches each family.
   ============================================================ */

/** The Earth's rotation rate, rad/s. */
export const OMEGA_EARTH = 7.292115e-5;
/** Standard gravity, m/s². */
export const G = 9.80665;
/** Speed of sound in air at 20 °C, m/s. */
export const C_AIR = 343;

/** The dimensionless numbers of one flow. */
export function dimless(f) {
  const U = f.U || 0;
  const L = f.L || 0;
  const nu = f.nu || 1e-6;
  const lat = f.lat ?? 0;
  const fCor = 2 * OMEGA_EARTH * Math.sin(lat * Math.PI / 180);
  const Re = (U * L) / nu;
  const out = {
    Re,
    Ek: (U * L) !== 0 ? nu / (U * L) : 0,
    Ro: (fCor !== 0 && L !== 0) ? U / (Math.abs(fCor) * L) : 0,
    St: (fCor !== 0 && U !== 0) ? Math.abs(fCor) * L / U : 0,
    Fr: f.H ? U / Math.sqrt(G * f.H) : 0,
    Ma: f.medium === 'air' ? U / C_AIR : 0,
    beta: 2 * OMEGA_EARTH * Math.cos(lat * Math.PI / 180) / L,
    aspect: f.width ? f.width / L : 0,
    lambda: f.lam || 0,
    depth: f.depth || 0,
    circulation: U * L,
    timespan: U !== 0 ? L / U : 0,
    epsilon: (U !== 0 && L !== 0) ? U * U * U / L : 0,
    kolmogorov: 0
  };
  if (out.epsilon > 0) out.kolmogorov = Math.pow(nu * nu * nu / out.epsilon, 0.25);
  out.isLab = lat > 900;
  out.regime = regimeOf(Re);
  return out;
}

/** The classical Reynolds regimes. */
export function regimeOf(Re) {
  if (!isFinite(Re) || Re <= 0) return 'none';
  if (Re < 1) return 'creeping';
  if (Re < 10) return 'steady';
  if (Re < 1000) return 'laminar';
  if (Re < 1e4) return 'transitional';
  if (Re < 5e5) return 'turbulent';
  return 'fullyTurbulent';
}

/**
 * The analytic velocity profile of a flow family, evaluated at the
 * non-dimensional cross-stream coordinate ξ ∈ [0,1] (ξ = r/r_c for a
 * vortex, ξ = y/(2σ) for a jet, ξ = x/λ for a wave).
 */
export function profile(f, xi) {
  const a = Math.abs(xi);
  switch (f.model) {
    case 'vortex': {
      // Rankine vortex: solid-body core, 1/r tail
      const rc = 0.28;
      const r = a * 0.5;
      if (r < rc) return (r / rc);
      return rc / Math.max(r, 1e-6);
    }
    case 'jet': {
      // Gaussian jet with the repository's width as the σ scale
      const s = Math.max(f.width && f.L ? f.width / (2 * f.L) : 0.2, 1e-3);
      return Math.exp(-0.5 * Math.pow(a / s, 2));
    }
    case 'wave': {
      // Stokes surface wave: the orbital velocity of the first harmonic
      return Math.abs(Math.cos(Math.PI * a));
    }
    default:
      return Math.exp(-a * a);
  }
}

/**
 * The vortex circulation of the family, in the same normalisation as
 * the profile: Γ = 2π·U·r_c for a Rankine vortex.
 */
export function circulation(f) {
  const d = dimless(f);
  return d.circulation * (f.model === 'vortex' ? 2 * Math.PI * 0.28 : 1);
}

/**
 * A normalised shape descriptor of the flow family, used by the
 * preview renderer: a list of [x, y] points of the cross-section.
 */
export function crossSection(f, samples = 64) {
  const pts = [];
  const half = f.model === 'wave' ? 0.5 : 1;
  for (let i = 0; i <= samples; i++) {
    const xi = -half + (2 * half * i) / samples;
    pts.push([xi, profile(f, xi)]);
  }
  return pts;
}

/**
 * The catalogue-level summary: how many flows share a family, the
 * span of the Reynolds numbers and the extremes.
 */
export function catalogueSummary(flows) {
  const byModel = {}, byCat = {}, byMedium = {};
  const res = [];
  for (const f of flows) {
    byModel[f.model] = (byModel[f.model] || 0) + 1;
    byCat[f.cat] = (byCat[f.cat] || 0) + 1;
    byMedium[f.medium] = (byMedium[f.medium] || 0) + 1;
    res.push({ id: f.id, Re: dimless(f).Re, Ro: dimless(f).Ro, d: dimless(f) });
  }
  const sorted = [...res].sort((a, b) => a.Re - b.Re);
  return {
    byModel, byCat, byMedium,
    count: flows.length,
    minRe: sorted[0],
    maxRe: sorted[sorted.length - 1],
    span: sorted[sorted.length - 1].Re / Math.max(sorted[0].Re, 1e-12)
  };
}
