# Pinned Protocol JSONs

The machine-readable results of the studies, imported byte-for-byte into the
app so every displayed number is read, never re-typed:

- `p1a_kappa_audit.json` ... `p12l_stream_extension.json` — one file per
  study: constants, provenance, verification gates, the measured rows and
  the `all_pass` verdict where the study defines it.
- `p5e_filter_scaling_rerun_2026-12-11.json` — the in-place rerun recorded
  by the module audit.

These are the same files as the module's `data/` folder; the Provenance view
verifies their SHA-256 digests against the pinned manifest.
