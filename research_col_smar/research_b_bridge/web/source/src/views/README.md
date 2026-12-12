# The Seven Views

One React component per page of the laboratory, routed by `../App.tsx`:

- `Dashboard.tsx` — the overview: the master relation, KPI cards, the program
  dramaturgy and the two-route table; numbers read from the pinned protocols,
  only the closed-form quantities recomputed.
- `Studies.tsx` — the twelve measured studies, each card opening its pinned
  protocol.
- `Explorers.tsx` — the interactive panels that recompute pieces of the
  program in the browser (master relation, spectra, the `kappa_S`
  Monte-Carlo, the filter axis, the `B_theta` response, universality, the
  dynamic procedure, the viscosity ladder, the error budget, the streams).
- `Lab.tsx` — the 3D laboratory driven by the solver in
  `../workers/dns.worker.ts`.
- `Gallery.tsx` — the figures and animations in both label languages.
- `Docs.tsx` — the reading room: theory notes and reference documents (EN/RU).
- `Provenance.tsx` — recomputes the SHA-256 digests of every served file and
  resolves the claims registry.
