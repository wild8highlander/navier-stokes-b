# -*- coding: utf-8 -*-
"""triad_lab.sessions -- сохранение сессий исследования (append-only журнал).

Каждый прогон `run_lab.py --self-test` дописывает ОДНУ строку JSON в
`sessions/sessions.jsonl` и обновляет `sessions/LATEST.json`. Сессия --
это снимок состояния лаборатории: статусы/значения/полосы всех гейтов,
сводка, digest (sha256) и среда (python, numpy, платформа, время).

Дисциплина журнала -- та же, что у HISTORY.md:
  * записи прошлых сессий НЕ редактируются и НЕ удаляются;
  * новая сессия = новая строка; изменения видны через `--session diff`;
  * полосы (BANDS) в запись копируются как есть -- их правка между
    сессиями становится видимой при сравнении.

CLI:
  python3 run_lab.py --self-test            # прогон + автозапись сессии
  python3 run_lab.py --self-test --no-session
  python3 run_lab.py --session show         # вся история (или --last N)
  python3 run_lab.py --session diff         # последние две сессии
  python3 run_lab.py --session resume       # с чего продолжать работу
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

RESUME_HINTS = {
    "L12": "SKIP снимается заданием POLYVORTEX_DIR: папка polyvortex (python/polyvortex/__init__.py)",
    "L13": "SKIP снимается заданием P7_DIR (папка forge внутри triad_lab или methodforge) и P6_DIR "
           "(папка code с p6_predictability.py); в этом репозитории оба находятся автоматически",
    "E01": "SKIP снимается наполнением кэша: python3 fetch_empirical.py (см. data_empirical/PROVENANCE.md)",
    "E02": "SKIP снимается наполнением кэша: python3 fetch_empirical.py (см. data_empirical/PROVENANCE.md)",
    "E03": "SKIP снимается наполнением кэша: python3 fetch_empirical.py (см. data_empirical/PROVENANCE.md)",
    "E04": "SKIP снимается наполнением кэша: python3 fetch_empirical.py (см. data_empirical/PROVENANCE.md)",
    "E05": "SKIP снимается наполнением кэша: python3 fetch_empirical.py (см. data_empirical/PROVENANCE.md)",
    "E06": "SKIP снимается наполнением кэша: python3 fetch_empirical.py (см. data_empirical/PROVENANCE.md)",
}


def sessions_dir() -> str:
    """Папка журнала: triad_lab/sessions (рядом с run_lab.py)."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(os.path.dirname(here), "sessions")


def _gate_record(g) -> Dict[str, Any]:
    return {"id": g.id, "title": g.title, "tier": g.tier, "status": g.status,
            "value": g.value, "band": g.band}


def digest(rec: Dict[str, Any]) -> str:
    """sha256 канонической записи гейтов (стабилен между запусками)."""
    payload = json.dumps(rec["gates"], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def summary(gates: List[Dict[str, Any]]) -> Dict[str, int]:
    return {"pass": sum(g["status"] == "PASS" for g in gates),
            "fail": sum(g["status"] == "FAIL" for g in gates),
            "skip": sum(g["status"] == "SKIP" for g in gates),
            "info": sum(g["status"] == "INFO" for g in gates)}


def record(results, note: str = "", argv: Optional[List[str]] = None) -> Dict[str, Any]:
    """Собирает запись сессии из результата gates.run_all()."""
    gates = [_gate_record(g) for g in results]
    try:
        import numpy
        np_ver = numpy.__version__
    except Exception:                                     # pragma: no cover
        np_ver = None
    rec: Dict[str, Any] = {
        "id": "s" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "iso_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.split()[0],
        "numpy": np_ver,
        "platform": platform.platform(),
        "cwd": os.getcwd(),
        "argv": list(argv or []),
        "note": note,
        "lab_version": _lab_version(),
        "summary": summary(gates),
        "gates": gates,
    }
    rec["digest"] = digest(rec)
    return rec


def _lab_version() -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        from . import __version__
        return __version__
    except Exception:                                     # pragma: no cover
        return open(os.path.join(os.path.dirname(here), "triad_lab", "__init__.py"),
                    encoding="utf-8").read()  # pragma: no cover


def save(rec: Dict[str, Any]):
    """Дописывает сессию в sessions.jsonl и обновляет LATEST.json."""
    d = sessions_dir()
    os.makedirs(d, exist_ok=True)
    jsonl = os.path.join(d, "sessions.jsonl")
    with open(jsonl, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    latest = os.path.join(d, "LATEST.json")
    with open(latest, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1)
    return jsonl, latest


def load(limit: Optional[int] = None) -> List[Dict[str, Any]]:
    """Читает журнал (хронологически); limit -- последние N сессий."""
    path = os.path.join(sessions_dir(), "sessions.jsonl")
    out: List[Dict[str, Any]] = []
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
    return out[-limit:] if limit else out


# ── сравнение сессий ─────────────────────────────────────────────────────────
def diff(prev: Dict[str, Any], cur: Dict[str, Any]) -> Dict[str, Any]:
    p = {g["id"]: g for g in prev["gates"]}
    c = {g["id"]: g for g in cur["gates"]}
    status_changes, value_changes = [], []
    for gid in sorted(set(p) | set(c)):
        a, b = p.get(gid), c.get(gid)
        if a is None:
            status_changes.append({"id": gid, "from": None, "to": b["status"],
                                   "what": "новый гейт"})
        elif b is None:
            status_changes.append({"id": gid, "from": a["status"], "to": None,
                                   "what": "гейт удалён"})
        elif a["status"] != b["status"]:
            status_changes.append({"id": gid, "from": a["status"], "to": b["status"],
                                   "what": b["title"]})
        elif a["band"] != b["band"]:
            status_changes.append({"id": gid, "from": a["status"], "to": b["status"],
                                   "what": b["title"] + " -- ПОЛОСА ИЗМЕНИЛАСЬ: "
                                   f"[{a['band']}] -> [{b['band']}]"})
        elif str(a["value"]) != str(b["value"]):
            value_changes.append({"id": gid, "prev": a["value"], "cur": b["value"]})
    return {"prev_id": prev["id"], "cur_id": cur["id"],
            "prev_summary": prev["summary"], "cur_summary": cur["summary"],
            "prev_digest": prev.get("digest", ""), "cur_digest": cur.get("digest", ""),
            "status_changes": status_changes, "value_changes": value_changes}


# ── печать ───────────────────────────────────────────────────────────────────
def _summ_line(s: Dict[str, int]) -> str:
    return f"PASS {s['pass']} · FAIL {s['fail']} · SKIP {s['skip']} · INFO {s['info']}"


def print_show(recs: List[Dict[str, Any]], last: int = 10) -> None:
    print("=" * 86)
    print(f"SESSION JOURNAL · sessions/sessions.jsonl · показано {min(len(recs), last)} из {len(recs)}")
    print("=" * 86)
    for r in recs[-last:]:
        print(f"  {r['id']}  {r['iso_utc']}  {_summ_line(r['summary'])}  digest {r.get('digest', '')[:12]}")
        if r.get("note"):
            print(f"          note: {r['note']}")
        skips = [g["id"] for g in r["gates"] if g["status"] == "SKIP"]
        fails = [g["id"] for g in r["gates"] if g["status"] == "FAIL"]
        if fails:
            print(f"          FAIL: {', '.join(fails)}")
        if skips:
            print(f"          SKIP: {', '.join(skips)}")


def print_diff(d: Dict[str, Any]) -> None:
    print("=" * 86)
    print(f"SESSION DIFF · {d['prev_id']} -> {d['cur_id']}")
    print(f"  сводка: {_summ_line(d['prev_summary'])}  ->  {_summ_line(d['cur_summary'])}")
    if d["prev_digest"] == d["cur_digest"]:
        print("  digest совпадает: состояние гейтов не изменилось (детерминированный прогон)")
    else:
        print(f"  digest: {d['prev_digest'][:12]} -> {d['cur_digest'][:12]}")
    if d["status_changes"]:
        print("  изменения статусов/полос:")
        for ch in d["status_changes"]:
            print(f"    {ch['id']}: {ch['from']} -> {ch['to']}  ({ch['what']})")
    else:
        print("  изменений статусов нет")
    if d["value_changes"]:
        print(f"  изменились значения ({len(d['value_changes'])} гейтов; числовые дрейфы при том же статусе):")
        for ch in d["value_changes"][:8]:
            v = str(ch["cur"])
            print(f"    {ch['id']}: {v[:120]}")
    else:
        print("  значений без смены статуса: нет")


def print_resume(rec: Dict[str, Any]) -> None:
    print("=" * 86)
    print(f"RESUME · последняя сессия {rec['id']} ({rec['iso_utc']})")
    print(f"  сводка: {_summ_line(rec['summary'])} · digest {rec.get('digest', '')[:12]}")
    print(f"  версия лаборатории: {rec.get('lab_version')}; python {rec['python']}; numpy {rec['numpy']}")
    if rec.get("note"):
        print(f"  note: {rec['note']}")
    print("  с чего продолжать:")
    for g in rec["gates"]:
        if g["status"] in ("FAIL", "SKIP"):
            hint = RESUME_HINTS.get(g["id"], "")
            print(f"    [{g['status']}] {g['id']} -- {g['title']}")
            if hint:
                print(f"        как снять: {hint}")
        if g["status"] == "INFO":
            print(f"    [INFO] {g['id']} -- {g['title']} (наблюдение, вердикт не требуется)")
    print("  следующий шаг по README «Дальше»: реальные поля реанализа и метки -- L18/L19 ждут данные")
