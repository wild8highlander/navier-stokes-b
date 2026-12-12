# Push Package No. 8 — Code: the Multistream Ensemble

`08_multistream_ensemble.py` — the executable of Research No.8: the
between-run ensemble — the forcing-stream axis of the pinned P4 protocol
(the designated No.8 of the module ROADMAP R2).

Every DNS-based number of No.4-6 inherits one forcing realization (seed
424242), so the script runs four independent streams of the same committed
protocol (seeds 424242, 424243, 424244, 424245 — identical engine, grid, IC
construction and ensemble bookkeeping, differing only in the seed) and
computes per snapshot `eps`, `u_rms`, `Re_lambda`, `kappa_S`, `N_G`, `M3`,
`H`, the shell spectrum `E(k)` and the band `C_K` fit; the canonical stream
is cross-checked bitwise against the pinned No.4 ensemble (gate S1).

Companions in this package: `../theory/08_multistream_ensemble.md` and
`../data/p8h_multistream.json`. Byte-identical copy of the module's
`code/08_multistream_ensemble.py`.
