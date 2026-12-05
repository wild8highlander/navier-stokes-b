# -*- coding: utf-8 -*-
"""triad_lab.bridges -- сверка с вашими архивами и крюк под P7.

Ничего не копируется из чужих модулей: если архив не найден, гейт честно
получает статус SKIP с причиной (дисциплина «гейт, который нельзя вычислить,
не притворяется»)."""
from __future__ import annotations

import json
import os
import sys
from contextlib import contextmanager
from typing import Any, Dict, Optional


def _candidates(env: str, names):
    out = []
    if os.environ.get(env):
        out.append(os.environ[env])
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    for base in (root, os.path.dirname(root), os.getcwd()):
        for n in names:
            out.append(os.path.join(base, n))
    return out


@contextmanager
def _on_path(p: str):
    sys.path.insert(0, p)
    try:
        yield
    finally:
        if sys.path and sys.path[0] == p:
            sys.path.pop(0)


def find_polyvortex() -> Optional[str]:
    for c in _candidates("POLYVORTEX_DIR", ["polyvortex", os.path.join("work", "polyvortex")]):
        if os.path.isfile(os.path.join(c, "python", "polyvortex", "__init__.py")):
            return c
    return None


def polyvortex_crosscheck() -> Dict[str, Any]:
    root = find_polyvortex()
    if root is None:
        return {"status": "SKIP", "reason": "папка polyvortex не найдена (задайте POLYVORTEX_DIR)"}
    from . import laws
    with _on_path(os.path.join(root, "python")):
        from polyvortex import ansatz, classical            # type: ignore
        dev = {}
        dev["C_star"] = abs(laws.C_STAR - ansatz.C_CH_STAR)
        dev["ngon_omega"] = max(abs(laws.ngon_omega(1.0, r, n) - classical.ngon_omega(1.0, r, n))
                                for n in range(2, 9) for r in (0.5, 1.0, 2.0))
        dev["eps"] = max(abs(laws.gauge_amplitude(c) - ansatz.ansatz_amplitude(c))
                         for c in (0.5, 1.0, 2.5, 3.0, 5.0))
        dev["omega_gauge"] = max(abs(laws.gauge_frequency(c, t) - ansatz.ansatz_frequency(c, t))
                                 for c in (1.0, 3.0) for t in (1.0, 2 * 3.141592653589793))
    prot = os.path.join(root, "results", "protocols", "W7_bridge_default.json")
    if os.path.isfile(prot):
        tab = json.load(open(prot))["check"]["compatibility_table"]
        worst = 0.0
        n_rows = 0
        for row in tab:
            if row.get("admissible") and "T_comp" in row:
                mine = laws.t_comp(int(row["N"]), float(row["C_Ch"]), 1.0)
                worst = max(worst, abs(mine - row["T_comp"]) / abs(row["T_comp"]))
                n_rows += 1
        dev["T_comp_rel"] = worst
        dev["T_comp_rows"] = n_rows
    return {"status": "RUN", "dev": dev}


def find_p7() -> Optional[str]:
    for c in _candidates("P7_DIR", ["methodforge", os.path.join("work", "methodforge")]):
        if os.path.isfile(os.path.join(c, "p7_methodforge.py")):
            return c
    return None


def p7_hook() -> Dict[str, Any]:
    """Прогон гейтов V43..V58, если рядом лежат p7_methodforge.py И p6_predictability.py."""
    root = find_p7()
    if root is None:
        return {"status": "SKIP", "reason": "p7_methodforge.py не найден (задайте P7_DIR)"}
    if not os.path.isfile(os.path.join(root, "p6_predictability.py")):
        return {"status": "SKIP",
                "reason": "p6_predictability.py отсутствует рядом с P7 -- модуль не импортируется"}
    with _on_path(root):
        import importlib
        m = importlib.import_module("p7_methodforge")
        summ = m.ForgeGates.run(fast=True, verbose=False)
    return {"status": "RUN", "summary": {k: summ[k] for k in ("total", "passed", "failed", "skipped")}}
