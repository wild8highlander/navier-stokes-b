# raw_subset — the offline flagship inputs

| file | what | integrity |
|---|---|---|
| `hurdat2_atlantic.txt` | NOAA HURDAT2 Atlantic best tracks 1851–2025 (verbatim download) | SHA-256 pinned in `results/real-gyre.protocol.json` → `data_integrity["hurdat2_atlantic.txt"]` |
| `encounters.json` | the 19 detected storm×buoy encounters (Haversine ≤ 120 nm) | see protocol |
| `buoy_candidates.json` | curated NDBC buoy coordinates in the Gulf/Atlantic box | see protocol |

These three files let **Track A2 (the 175-year ledger) and the encounter map run
with zero network access**. Everything else (IBTrACS, buoy stdmet archives,
NCEP/NCAR SLP netCDFs) is re-downloaded by `src/fetch_realdata.py` from the
stable public NOAA URLs listed in `DATA_SOURCES.md`.

— P35 · THE REAL GYRE
