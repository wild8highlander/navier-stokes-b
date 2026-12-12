# B·Bridge Studio — the phase-coherence laboratory

An interactive web application for the research program
`research_col_smar/research_b_bridge` of the repository
[wild8highlander/navier-stokes-b](https://github.com/wild8highlander/navier-stokes-b).

The application carries the whole program into the browser: a pseudo-spectral
DNS of the master track runs in a web worker, the volumetric field rotates in
three.js, every closed form is recomputed as the sliders move, and the numbers
that must not be invented are read from the module's pinned protocols.

## What is inside

| Section | Contents |
| --- | --- |
| **Overview** | the master relation, the program KPIs, the twelve-step dramaturgy, the two-route table, the claims registry and live re-derivation |
| **3D laboratory** | a real DNS in the browser: a 12/16/24/32³ grid, the solver in a worker, volumetric raycasting of a 3D texture, particle advection along the real velocity field, three mutually perpendicular slices, a live spectrum and the a-priori C_s / N_G / kappa_S table |
| **Studies** | ten study panels: the master relation, the spectrum family, the kappa_S Monte-Carlo, the Delta filter axis, the B_theta response, universality, the dynamic procedure, the viscosity ladder, the error budget, streams and the interval closure |
| **Protocols** | twelve studies with their protocols, verification gates and numbers straight from the files |
| **Theory** | twelve theory entries and the module's reference documents, in English and Russian, with KaTeX |
| **Gallery** | fourteen figures and six animations of the repository, in both versions |
| **Provenance** | the browser recomputes the SHA-256 of every served file, checks it against the pinned manifest, and then resolves the 78 registry claims inside the protocols |

## Stack

Vite + React 18 + TypeScript, three.js (imperative, no R3F), KaTeX,
an in-house SVG chart engine, xoshiro128** for Monte-Carlo,
an in-house SHA-256 implementation and a mixed FFT. No UI frameworks and no
chart libraries.

## Running

    npm install
    npm run dev        # http://localhost:5173
    npm run build      # tsc --noEmit && vite build  ->  dist/
    npm run preview    # local preview of the built version

## Honesty of the numbers

* All measured quantities are read from the files src/protocols/*.json,
  which are imported byte-for-byte and verified against MANIFEST.sha256.
* Everything recomputed in the browser is labelled "recomputed in the browser".
* The in-browser generator (xoshiro128**) does not reproduce numpy PCG64
  bitwise, so the DNS-rerun numbers may differ from the protocol;
  the interface states this explicitly.
* The full protocol (48³, 1600 steps) is unreachable in a browser within a
  reasonable time, so the laboratory offers reduced grids and honestly
  shows the expected runtime.

## Verification

    npx tsc --noEmit
    npx esbuild scripts/core-check.ts --bundle --format=esm --platform=node --outfile=/tmp/c.mjs && node /tmp/c.mjs
    npx esbuild scripts/dns-check.ts --bundle --format=esm --platform=node --outfile=/tmp/d.mjs && node /tmp/d.mjs 24 60

The a-priori block (germanoNumerator, the dynamic procedure, M3) is checked
against the numpy implementation from the repository: the deviation does not
exceed 2e-13 in relative magnitude.

## Structure

    src/core/      physics: FFT, fields and filters, DNS, statistics, SHA-256
    src/workers/   the DNS solver in a web worker
    src/three/     volumetric rendering, particles, the geometric b-bridge diagram
    src/charts/    the in-house SVG chart engine
    src/views/     the seven pages of the application
    src/content/   the module's documents (theory and reference files)
    src/protocols/ the pinned protocols
    public/figures the repository's figures and animations

B·Bridge Studio, the phase laboratory.
