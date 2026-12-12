# Push Package No. 8 — Data: Pinned Protocol Output

`p8h_multistream.json` — the pinned protocol output of Research No.8 (the
between-run ensemble of the P4 protocol over four forcing streams).

Top-level sections: `constants`, `provenance` (sources and reference protocol
hashed), `gates` / `gate_results` (including the bitwise S1 check), the
per-stream `stream_summary`, the cross-stream `population` statistics, the
per-snapshot `streams` rows, `all_pass` and `integrity`.

Produced by `../code/08_multistream_ensemble.py`, described by
`../theory/08_multistream_ensemble.md`; the same file is served to the web
laboratory from the module's protocol set (`web/source/src/protocols/`).
