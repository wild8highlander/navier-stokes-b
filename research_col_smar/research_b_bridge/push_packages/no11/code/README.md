# Push Package No. 11 — Code: the B-Response Along the Filter Axis

`11_b_response_filter_axis.py` — the executable of Research No.11: the
b-response of Route B along the filter-width axis — the last unmeasured axis
of the coherence channel (the designated No.11 of the module ROADMAP R3).

No.4 measured the b-shift at one test filter (Delta = 4 dx sharp); this
script measures the b-response as a function of `Delta` on the pinned P4
trajectory (seed 424242, verified bitwise against the pinned No.4 ensemble,
gate K1) across eight test-filter configurations — sharp `Delta/dx` in
{1, 2, 3, 4, 6} and Gaussian in {2, 4, 6} — asking whether the O(1)
b-shift of the Germano numerator survives the whole filter family.

Companions in this package: `../theory/11_b_response_filter_axis.md` and
`../data/p11k_b_response_filter_axis.json`. Byte-identical copy of the
module's `code/11_b_response_filter_axis.py`.
