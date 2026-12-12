<div align="center">

# 🔧 `tools/` — external-reference anchors

**Russian version:** [README.ru.md](README.ru.md)

### **The bridge to data this module does not produce: JHTDB comparators, offline by default**

[⬆ parent README](../README.md) · **English** · [Russian](README.ru.md) · [roadmap →](../docs/ROADMAP.md)

[![Scripts](https://img.shields.io/badge/scripts-1-3776AB?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)
[![Network](https://img.shields.io/badge/network-offline_by_default-3FB950?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)
[![Protocols](https://img.shields.io/badge/protocols-never_modified-3FB950?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)

</div>

---

## `jhtdb_compare.py` — the external-reference anchor (ROADMAP R9)

Compares the module's measured spectra/statistics against a **JHTDB-derived**
reference set (the Johns Hopkins Turbulence Database).

**The tool never embeds or requests a JHTDB token.** The user exports the
reference data themselves (e.g. the `isotropic1024coarse` energy spectrum and
gradient statistics) into a CSV:

```text
k,E_k            the shell spectrum (k in box units, E(k) per mass)
```

plus, optionally: `Re_lambda`, `skewness_dudx`, `kholmyanskaya` …

```bash
# with a reference set
python tools/jhtdb_compare.py --ref path/to/jhtdb_spectrum.csv

# offline-report mode (no arguments): prints the module's own measured
# curve and the comparison recipe, exits 0
python tools/jhtdb_compare.py
```

**Honesty rules of this folder:**

* it reads `data/p13m_resolution_96.json` and `data/p12l_stream_extension.json`
  — read-only;
* it **never** modifies a pinned protocol — the comparison is a report;
* it never touches the network; the token-based JHTDB download is the
  user's own step, outside this module.
