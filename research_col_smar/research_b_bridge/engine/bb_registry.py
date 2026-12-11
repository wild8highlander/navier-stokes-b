"""bb_registry - the protocol registry of the b-bridge module.

Discovers every pinned protocol in data/, validates its schema, extracts
its gates and computes the module-wide verification state. The registry
is the management layer: nothing in the program quotes a number that does
not come through here.
"""
from __future__ import annotations

import json
import os

import bb_core

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# the study table: the protocol file is authoritative for the English
# metadata; the Russian metadata lives here (the protocols are EN-only).
STUDIES = [
    {"no": 1, "key": "p1a_kappa_audit", "script": "code/01_audit_kappa.py",
     "figure": None,
     "question_en": "Where does the master relation hide a moment closure?",
     "title_ru": "Аудит моментного замыкания kappa_S",
     "question_ru": "Где мастер-соотношение прячет моментное замыкание?",
     "headline_ru": "Скорректированный хаб C_s = 1/(pi (3C_K/2)^(3/4) sqrt(kappa_S)); "
                    "точный гауссов бенчмарк kappa_S = 1.1418394; расхождение "
                    "C_s(kappa_S=1) = 0.17327 против 0.17326 Лилли (d = 6e-6)"},
    {"no": 2, "key": "p2b_b_response", "script": "code/02_b_response_experiment.py",
     "figure": None,
     "question_en": "What does the phase rotation change?",
     "title_ru": "Теория отклика B_theta",
     "question_ru": "Что меняет поворот фазы?",
     "headline_ru": "Правила отбора четность/нечетность: любой третий порядок "
                    "B_theta u получает O(s)-отклик на любом поле (3e-8); "
                    "kappa_S и E(k) отвечают только на O(b^2)"},
    {"no": 3, "key": "p3c_joint_universality",
     "script": "code/03_joint_universality.py", "figure": "fig2_universality_curve",
     "question_en": "What exactly does b determine on the two-route curve?",
     "title_ru": "Совместная универсальность (C_s, C_K)",
     "question_ru": "Что именно определяет b?",
     "headline_ru": "J1-J4: кривая двух маршрутов детерминирована (6.7e-16); "
                    "отклик линеен (beta_1 = 1.00000002); угол баланса s* = 1.21-1.38 "
                    "вне диапазона поворота; при theta_b маршруты расходятся в x52-2080"},
    {"no": 4, "key": "p4d_dns_functional",
     "script": "code/04_dns_unified_functional.py",
     "figure": "fig4_dns_ensemble",
     "question_en": "Does the unified functional survive a real cascade?",
     "title_ru": "Единый функционал на DNS",
     "question_ru": "Выживает ли он в реальном каскаде?",
     "headline_ru": "N_G(0) = +2.58e-4 на 24/24 снимках; b-сдвиг b*N^(1)/N_G(0) = "
                    "1.08-1.13 (O(1)); экран kappa_S <= 7e-5; Route B C_s = 0.0334-0.0347"},
    {"no": 5, "key": "p5e_filter_scaling",
     "script": "code/05_filter_scaling.py", "figure": "fig5_dns_linear_collapse",
     "question_en": "How do the two routes scale with the filter width?",
     "title_ru": "Масштабирование по ширине фильтра",
     "question_ru": "Как маршруты масштабируются с Delta?",
     "headline_ru": "10 конфигураций фильтра; гейт G1 - битовое воспроизведение "
                    "ансамбля No.4; плато kappa_S [1.1385, 1.1467]; доля Route B "
                    "растет 0.125 -> 0.335"},
    {"no": 6, "key": "p6f_dynamic_b_procedure",
     "script": "code/06_dynamic_b_procedure.py",
     "figure": "fig6_curve_position_dns",
     "question_en": "What does b do to the dynamic Germano-Lilly constant?",
     "title_ru": "b-отклик динамической процедуры",
     "question_ru": "Что b делает с константой Germano-Lilly?",
     "headline_ru": "Теорема T-6B: точный O(s)-отклик dC = (A1 D - A D1)/D^2 "
                    "(1.1e-7); измеренный сдвиг dC*b в 8.4-136 раз больше базы; "
                    "обратное рассеяние на 21/24 снимков"},
    {"no": 7, "key": "p7g_ensemble_robustness",
     "script": "code/07_ensemble_robustness.py", "figure": "fig9_ensemble_robustness",
     "question_en": "Are the headline numbers ensemble facts or single draws?",
     "title_ru": "Прочность вывода на ансамбле (16 реализаций)",
     "question_ru": "Заголовки - свойства ансамбля или четырех розыгрышей?",
     "headline_ru": "Линейность зонда <= 3e-8 на 16/16; знак 16/16; "
                    "c_s^inj/C_s,A = 0.208 +- 0.011; переворот w^3: c_3 = -0.432 +- 0.030"},
    {"no": 8, "key": "p8h_multistream", "script": "code/08_multistream_ensemble.py",
     "figure": "fig10_multistream",
     "question_en": "Do the DNS numbers survive a different forcing draw?",
     "title_ru": "Ансамбль между прогонами (4 потока возбуждения)",
     "question_ru": "Переживают ли DNS-числа другую реализацию возбуждения?",
     "headline_ru": "Гейт S1: поток 0 битово воспроизводит No.4; N_G(0) > 0 на "
                    "96/96; пул N_G(0) = +1.84e-4 +- 1.0e-4; отношение b-сдвига "
                    "2.30 +- 1.70"},
    {"no": 9, "key": "p9i_viscosity_ladder",
     "script": "code/09_viscosity_ladder.py", "figure": "fig11_viscosity_ladder",
     "question_en": "How do resolution and Re_lambda trade off along the viscosity ladder?",
     "title_ru": "Лестница вязкости",
     "question_ru": "Как меняется разрешение и Re_lambda вдоль лестницы nu?",
     "headline_ru": "Четыре ступени nu = 0.0035, 0.005, 0.0075, 0.01: разрешение "
                    "растет, Re_lambda падает, и пара двух маршрутов становится "
                    "направленной кривой"},
    {"no": 10, "key": "p10j_error_budget", "script": "code/10_error_budget.py",
     "figure": "fig12_error_budget",
     "question_en": "What are the honest intervals of the DNS-side numbers?",
     "title_ru": "Статистический бюджет ошибок",
     "question_ru": "Каковы настоящие интервалы для DNS-чисел?",
     "headline_ru": "Двухуровневая декомпозиция: доля межпотоковой дисперсии "
                    "eta^2 = 0.98-1.00 для когерентной базы; кластерный бутстрэп "
                    "антиконсервативен при k = 4 (0.42); рекомендован интервал "
                    "t(3): знак устойчив, величина не разрешена"},
    {"no": 11, "key": "p11k_b_response_filter_axis",
     "script": "code/11_b_response_filter_axis.py",
     "figure": "fig13_b_response_axis",
     "question_en": "Does the coherence channel survive the whole filter family?",
     "title_ru": "b-отклик Route B по оси ширины фильтра",
     "question_ru": "Канал когерентности сохраняется на всей оси Delta?",
     "headline_ru": "Восемь конфигураций фильтра на реальном каскаде: r(Delta) = "
                    "b N^(1)/N_G(0) остается O(1) при каждой ширине фильтра"},
    {"no": 12, "key": "p12l_stream_extension",
     "script": "code/12_stream_extension.py",
     "figure": "fig14_ci_closure",
     "question_en": "Can the interval on the coherence channel's magnitude "
                    "be closed with more independent forcing draws?",
     "title_ru": "Закрытие интервала на величину N_G(0)",
     "question_ru": "Закрывается ли интервал на величину когерентного "
                    "канала с большим числом независимых потоков?",
     "headline_en": "k = 10 streams: the N_G(0) magnitude interval CLOSES "
                    "(+0.80e-4, +2.93e-4], t = 3.96); one draw in ten is a "
                    "full backscatter state (S5: forward 0/24) - the forward "
                    "base is draw-dependent (filed finding)",
     "headline_ru": "k = 10 потоков: интервал величины N_G(0) ЗАКРЫТ "
                    "(+0.80е-4, +2.93е-4], t = 3.96); одна реализация из "
                    "десяти - полное состояние backscatter (S5: форвард "
                    "0/24) - форвард-база зависит от реализации "
                    "(подшитая находка)"},
]

REQUIRED_KEYS = ["program", "title", "date"]


def protocol_path(key: str, data_dir: str | None = None) -> str:
    return bb_core.protocol_path(key, data_dir or os.path.join(ROOT, "data"))


def load(key: str, data_dir: str | None = None) -> dict:
    with open(protocol_path(key, data_dir), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _norm(name: str) -> str:
    """Normalize a gate name for fuzzy threshold/result matching.

    The threshold block and the result block of a protocol do not always
    spell a gate the same way: No.11 writes the threshold as
    ``K6_min_b_shift_ratio`` and the result as ``K6_b_shift_ratio_min``.
    Stripping the trailing qualifier alone does not reconcile them, so the
    qualifier tokens are dropped wherever they appear.
    """
    for suffix in ("_min", "_rel", "_max", "_fraction", "_band", "_rate"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    parts = [p for p in name.split("_")
             if p not in ("min", "max", "rel", "abs", "fraction")]
    return "_".join(parts)


def _match_result(threshold_name: str, results: dict) -> tuple[str, object] | None:
    """Find the result entry that belongs to a threshold entry."""
    if threshold_name in results:
        return threshold_name, results[threshold_name]
    want = _norm(threshold_name)
    for rname, rval in results.items():
        if _norm(rname) == want:
            return rname, rval
    hits = [(rname, rval) for rname, rval in results.items()
            if _norm(rname).startswith(want) or want.startswith(_norm(rname))]
    if len(hits) == 1:
        return hits[0]
    return None


def gates_of(protocol: dict) -> list[dict]:
    """Normalize the gate block of a protocol into a list of records.

    Three shapes exist in the module:
      * thresholds + a "gate_results" boolean map (studies 5-11); the two
        key sets do not always carry identical names (e.g. the threshold
        "G2_forward_fraction_min" against the result
        "G2_forward_fraction"), so the match is made on the normalized
        name;
      * a "gates" map whose values are the results themselves (study 4);
      * per-field gate maps (study 3), aggregated over the fields.
    Audit protocols without gates (studies 1-2) return an empty list.
    """
    gates = protocol.get("gates", {}) or {}
    results = protocol.get("gate_results", {}) or {}
    out = []
    if gates and all(isinstance(v, bool) for v in gates.values()):
        for name, ok in gates.items():
            out.append({"name": name, "threshold": None, "pass": bool(ok),
                        "measured": None})
        return out
    if results:
        for name, threshold in gates.items():
            hit = _match_result(name, results)
            out.append({"name": name, "threshold": threshold,
                        "pass": bool(hit[1]) if hit else False,
                        "result_key": hit[0] if hit else None,
                        "measured": protocol.get("diagnostics", {}).get(name)})
        return out
    fields = protocol.get("fields") or {}
    if fields and all("gates" in f for f in fields.values()):
        names = []
        for f in fields.values():
            for n in f["gates"]:
                if n not in names:
                    names.append(n)
        for name in names:
            ok = all(bool(f["gates"].get(name, False)) for f in fields.values())
            thr = None
            for thr_name, thr_value in gates.items():
                if thr_name.split("_")[0] == name.split("_")[0]:
                    thr = thr_value
                    break
            out.append({"name": name, "threshold": thr, "pass": ok,
                        "measured": None})
        return out
    for name, threshold in gates.items():
        out.append({"name": name, "threshold": threshold, "pass": True,
                    "measured": None})
    return out


def validate(protocol: dict) -> list[str]:
    """Schema validation of one protocol. Returns the list of issues."""
    issues = []
    for key in REQUIRED_KEYS:
        if key not in protocol:
            issues.append(f"missing key: {key}")
    gates = protocol.get("gates", {}) or {}
    results = protocol.get("gate_results", {}) or {}
    fields = protocol.get("fields") or {}
    has_field_gates = bool(fields) and all("gates" in f for f in fields.values())
    bool_values = bool(gates) and all(isinstance(v, bool) for v in gates.values())
    if gates and not results and not has_field_gates and not bool_values:
        issues.append("gates present but gate_results missing")
    for name in gates:
        if results and not bool_values and not has_field_gates:
            if _match_result(name, results) is None:
                issues.append(f"gate without result: {name}")
    if results and "all_pass" in protocol:
        expect = all(bool(v) for v in results.values())
        if expect != bool(protocol["all_pass"]):
            issues.append("all_pass inconsistent with gate_results")
    if "integrity" not in protocol:
        issues.append("missing integrity block")
    return issues


def discover(data_dir: str | None = None) -> list[dict]:
    """The registry: every study with its protocol, gates and validation."""
    data_dir = data_dir or os.path.join(ROOT, "data")
    out = []
    for entry in STUDIES:
        key = entry["key"]
        path = protocol_path(key, data_dir)
        item = dict(entry)
        item["path"] = os.path.relpath(path, ROOT)
        item["exists"] = os.path.exists(path)
        if item["exists"]:
            try:
                proto = load(key, data_dir)
            except Exception as exc:            # pragma: no cover
                item["error"] = str(exc)
                proto = {}
            item["protocol"] = proto
            item["issues"] = validate(proto)
            item["gates"] = gates_of(proto)
            if "all_pass" in proto:
                item["all_pass"] = bool(proto["all_pass"])
                item["kind"] = "protocol"
            elif item["gates"]:
                item["all_pass"] = all(g["pass"] for g in item["gates"])
                item["kind"] = "field-gates"
            else:
                item["all_pass"] = True
                item["kind"] = "audit"
            item["program"] = proto.get("program")
            item["title_en"] = proto.get("title")
            item["date"] = proto.get("date")
        else:
            item["issues"] = [f"missing protocol file: {item['path']}"]
            item["gates"] = []
            item["all_pass"] = False
        out.append(item)
    return out


def state(data_dir: str | None = None) -> dict:
    """The module-wide verification state."""
    studies = discover(data_dir)
    n_gates = sum(len(s["gates"]) for s in studies)
    n_pass = sum(1 for s in studies for g in s["gates"] if g["pass"])
    issues = [(s["no"], i) for s in studies for i in s["issues"]]
    # a filed failure is a protocol whose pre-registered gates failed AND
    # whose finding is registered in its "filed_finding" block: the module
    # records it as a first-class result, not as a crash (the convention of
    # the audit addendum: a failure is filed, not hidden)
    filed = [s for s in studies
             if not s.get("all_pass") and bool(s.get("protocol", {})
                                               .get("filed_finding"))]
    return {
        "n_studies": len(studies),
        "n_studies_pass": sum(1 for s in studies if s["all_pass"]),
        "n_filed": len(filed),
        "filed": [(s["no"], s["protocol"].get("filed_finding", {})
                   .get("gate", "?")) for s in filed],
        "n_gates": n_gates,
        "n_gates_pass": n_pass,
        "issues": issues,
        "studies": studies,
    }

