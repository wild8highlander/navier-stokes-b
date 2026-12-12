# Push Package No. 12 — Code: the Forcing-Stream Extension

`12_stream_extension.py` — the executable of Research No.12: closing the
interval on the coherence channel's magnitude — the forcing-stream extension
S5-S10.

No.8 measured four forcing streams and No.10 showed the between-stream
scatter (`eta^2` = 0.98-1.00) dominates, so the script runs six fresh streams
of the pinned protocol (S5-S10, seeds 424246-424251; the No.8 engine and
diagnostics unchanged), pools S1-S10 (k = 10 streams, 240 snapshots) and
re-derives the intervals with the No.10 machinery imported unchanged — the
conservative two-stage estimator (for comparability) and the pre-registered
hierarchical two-stage interval, the textbook SE of a grand mean.

Companions in this package: `../theory/12_stream_extension.md` and
`../data/p12l_stream_extension.json`. Byte-identical copy of the module's
`code/12_stream_extension.py`.
