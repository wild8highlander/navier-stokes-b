# Web Worker

`dns.worker.ts` — the solver thread of the laboratory: the pseudo-spectral
DNS of the master track (`../core/dns.ts`) runs here so the interface stays
responsive.

While the solver advances it streams the diagnostics and, every few steps, a
coarse volumetric payload (vorticity and related fields) that the Lab view
and the three.js viewer turn into the 3D texture and the advected particles.
