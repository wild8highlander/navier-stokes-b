# Development Scripts (Node-Side Checks)

Standalone TypeScript utilities that exercise the browser core outside the
app; they import from `../src/core/`, run under Node with a TypeScript
loader and print to stdout:

- `core-check.ts` — recomputes the pinned closed-form anchors (`b`, `theta_b`,
  `kappa_S^G`, the spectra and the `C_K` fit) and prints them next to the
  repository's reference values.
- `dns-check.ts` — spins up the in-browser DNS solver at a command-line grid
  size and prints its diagnostics.
- `dns-dbg.ts` ... `dns-dbg4.ts` — small debug probes of the solver internals
  (energy and dissipation after init, a NaN scan of the nonlinear term, the
  wavenumber mask, the spectrum evolution).
- `fft-bench.ts` — timing benchmark of the mixed-radix FFT.

Not wired into the npm scripts and not part of the app bundle.
