"""bb_export - the exporter that feeds the web front-end.

The web application must never contain a hand-typed number: every figure,
every chart series and every headline value it shows is exported here from
the pinned protocols. "bb export" rebuilds web/data/bundle.json from
scratch, so the site and the data can never drift apart.
"""
from __future__ import annotations

import json
import os
import re

import bb_core
import bb_claims
import bb_registry

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WEB = os.path.join(ROOT, "web")
DATA = os.path.join(ROOT, "data")

FIGURE_CAPTIONS = {
    "fig1_selection_rules": (
        "Selection rules: which statistics of B_theta u respond at O(s)",
        "Правила отбора: какие статистики B_theta u отвечают на O(s)"),
    "fig2_universality_curve": (
        "The two-route universality curve (C_s, C_K) under B_theta",
        "Кривая универсальности двух маршрутов (C_s, C_K) под B_theta"),
    "fig3_separation_theorem": (
        "Route separation: Route B is manufactured by the phase coherence",
        "Разделение маршрутов: Route B рождается фазовой когерентностью"),
    "fig4_dns_ensemble": (
        "The real cascade: the b-shift of the Germano numerator",
        "Реальный каскад: b-сдвиг числителя Германо"),
    "fig5_dns_linear_collapse": (
        "Filter-width scaling of the two routes",
        "Масштабирование двух маршрутов по ширине фильтра"),
    "fig6_curve_position_dns": (
        "Position of the real cascade on the universality curve",
        "Положение реального каскада на кривой универсальности"),
    "fig7_filter_scaling": (
        "kappa_S(Delta), N_G(Delta) and the two-route gap",
        "kappa_S(Delta), N_G(Delta) и разрыв двух маршрутов"),
    "fig8_dynamic_b_procedure": (
        "The b-response of the dynamic Germano-Lilly procedure",
        "b-отклик динамической процедуры Германо-Лилли"),
    "fig9_ensemble_robustness": (
        "Ensemble robustness over 16 fresh realizations",
        "Прочность вывода на 16 новых реализациях"),
    "fig10_multistream": (
        "The between-run ensemble: four forcing streams",
        "Ансамбль между прогонами: четыре потока возбуждения"),
    "fig11_viscosity_ladder": (
        "The viscosity ladder: resolution against Reynolds number",
        "Лестница вязкости: разрешение против числа Рейнольдса"),
    "fig12_error_budget": (
        "The statistical error budget of the DNS-side numbers",
        "Статистический бюджет ошибок DNS-чисел"),
    "fig14_ci_closure": (
        "The interval on N_G(0) closes at k = 10 forcing streams",
        "Интервал на N_G(0) закрывается при k = 10 потоках принуждения"),
    "fig13_b_response_axis": (
        "The b-response of Route B along the filter-width axis",
        "b-отклик Route B по оси ширины фильтра"),
    "fig15_resolution_96": (
        "The resolved 96^3 cascade: the P5b plan executed (W2/W3 pass, "
        "W1/W4 filed with the decay diagnosis)",
        "Разрешённый каскад 96^3: план P5b исполнен (W2/W3 пройдены, "
        "W1/W4 подшиты с диагнозом распада)"),
    "fig16_stream_campaign": (
        "The forcing-stream campaign at k = 16: the N_G(0) interval "
        "closes tighter",
        "Кампания потоков возбуждения при k = 16: интервал N_G(0) "
        "закрывается уже"),
    "fig17_state_conditional_r": (
        "The state-conditional response ratio: the forward class "
        "excludes zero",
        "Условное по состоянию отношение отклика: форвард-класс "
        "исключает ноль"),
    "fig18_backtransfer_state": (
        "The X2 anatomy: the backscatter state is a transient",
        "Анатомия X2: состояние обратного переноса - переходный "
        "процесс"),
    "fig19_cross_method": (
        "The cross-method check: the sign claim survives an independent "
        "solver",
        "Кросс-методная проверка: вывод о знаке переживает независимый "
        "решатель"),
    "fig20_control_b": (
        "The control-constant study: is the pinned b selected by the "
        "data?",
        "Контрольные константы: выделена ли закреплённая b данными?"),
    "gif1_dns_vorticity": (
        "Animated: the DNS vorticity evolution along the pinned trajectory",
        "Анимация: эволюция завихренности DNS вдоль закреплённой траектории"),
    "gif2_b_rotation": (
        "Animated: the B_theta polarization rotation over a DNS snapshot",
        "Анимация: вращение поляризации B_theta поверх DNS-снимка"),
    "gif3_filter_blur": (
        "Animated: the filter-width blur with the live kappa_S(Delta) trace",
        "Анимация: размытие фильтром с живой кривой kappa_S(Delta)"),
    "gif4_universality_curve": (
        "Animated: the two-route universality curve build-up",
        "Анимация: построение кривой универсальности двух маршрутов"),
    "gif5_ensemble_buildup": (
        "Animated: the 16-realization ensemble build-up",
        "Анимация: накопление ансамбля из 16 реализаций"),
    "gif6_dynamic_procedure": (
        "Animated: the dynamic-procedure response against the insertion theorem",
        "Анимация: отклик динамической процедуры против теоремы вставки"),
}

BACKTICK = chr(96)
GLOSSARY_RE = re.compile(r"^\*\*" + BACKTICK + r"([^" + BACKTICK + r"]+)"
                          + BACKTICK + r"\s*(?:—|-)\s*(.*)$")
# entries that do not use the backticked-term convention
GLOSSARY_RE2 = re.compile(r"^\*\*(?!\s*\**" + BACKTICK + r")([^—\n]{2,60}?)"
                           r"\s*—\s*(.*)$")
GLOSSARY_RE3 = re.compile(r"^\*\*" + BACKTICK + r"([^" + BACKTICK + r"]+)"
                           + BACKTICK + r"\*\*\s*(?:—|-)\s*(.*)$")


def parse_glossary(path: str | None = None) -> list[dict]:
    """Parse docs/GLOSSARY.md into {term, section, text} records."""
    path = path or os.path.join(ROOT, "docs", "GLOSSARY.md")
    with open(path, "r", encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    terms, section, cur = [], None, None
    for line in lines:
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        m = GLOSSARY_RE.match(line.strip())
        if m is None:
            m = GLOSSARY_RE3.match(line.strip())
        if m is None:
            m = GLOSSARY_RE2.match(line.strip())
        if m:
            if cur:
                terms.append(cur)
            term = m.group(1).strip().rstrip("*").strip()
            definition = m.group(2).strip().rstrip("*").strip()
            cur = {"term": term, "section": section or "",
                   "definition": definition, "body": []}
            continue
        if cur is not None:
            stripped = line.strip()
            if stripped.startswith("**") and not stripped.startswith("**" + BACKTICK):
                terms.append(cur)
                cur = None
                continue
            cur["body"].append(line.rstrip())
    if cur:
        terms.append(cur)
    for t in terms:
        t["text"] = (t["definition"] + " " + " ".join(
            b for b in t["body"] if b.strip())).strip()
        t.pop("body", None)
        t.pop("definition", None)
    return terms


def highlights_for(key: str, proto: dict) -> list[dict]:
    """Per-study headline values, extracted from the pinned protocol."""
    out: list[dict] = []
    if key == "p1a_kappa_audit":
        g = proto["gaussian_benchmark"]
        cc = proto["corrected_constants"]
        rp = proto["reference_point"]
        out = [
            {"label": "kappa_S (Gaussian, exact)", "value": g["kappa_S_exact"],
             "note": "closed form 2^(3/2) Gamma(4)/(Gamma(5/2) 5^(3/2))"},
            {"label": "C_s at kappa_S = 1 (sharp)",
             "value": cc["C_s_at_kappa_1"], "note": "the historic master relation"},
            {"label": "C_s at kappa_S = Gaussian",
             "value": cc["C_s_at_kappa_gaussian_exact"], "note": "corrected hub"},
            {"label": "Lilly 1966/67 reference", "value": rp["C_s_lilly_1966"],
             "note": "literature anchor"},
        ]
    elif key == "p2b_b_response":
        tc = proto.get("theorem_checks", {}).get("coherent_r0", {})
        pr = proto.get("precision", {}).get("coherent_r0", {})
        out = [
            {"label": "T1 master expansion identity",
             "value": tc.get("T1_master_expansion_maxrel"),
             "note": "the expansion is exact to machine precision"},
            {"label": "T2 divergence identity (L2)",
             "value": tc.get("T2_div_identity_lp_rel_l2"),
             "note": "div B_theta[u] = -sin(theta) omega"},
            {"label": "T4 mirror equivariance (O(3))",
             "value": tc.get("T4_mirror_equivariance_maxrel"),
             "note": "the symmetry theorems hold exactly"},
            {"label": "odd-channel probe (N_G)",
             "value": (pr.get("NG") or {}).get("max_abs_residual"),
             "note": "the O(s) channel on any field, including Gaussian"},
            {"label": "even-channel probe (kappa_S)",
             "value": (pr.get("kappa") or {}).get("max_abs_residual"),
             "note": "the shielded O(b^2) channel"},
        ]
    elif key == "p3c_joint_universality":
        us = proto["universality_summary"]
        out = [
            {"label": "J1 inversion residual", "value": proto["J1_max_inversion_rel"],
             "note": "the two-route curve is deterministic"},
            {"label": "beta_1 (coherent r0)", "value": us["coherent_r0"]["beta1"],
             "note": "the linear response of C_s^2"},
            {"label": "s* (balance angle, coherent r0)",
             "value": us["coherent_r0"]["s_star_lin"],
             "note": "outside the rotation range (s <= 1)"},
            {"label": "manufactured C_s (coherent r0)",
             "value": us["coherent_r0"]["cs_inj"],
             "note": "Route-B constant injected by b"},
        ]
    elif key == "p4d_dns_functional":
        m = proto["ensemble"]["means"]
        curve = proto.get("TD4_curve", [])
        csb = [c["cs_routeB"] for c in curve] or [None]
        cki = [c["ck_implied"] for c in curve if c.get("ck_implied")] or [None]
        out = [
            {"label": "N_G(0) (ensemble mean)", "value": m["NG0"],
             "note": "the coherent base of the real cascade"},
            {"label": "kappa_S(4dx sharp)", "value": m["kappa_filt"],
             "note": "near-Gaussian"},
            {"label": "C_s Route B (mean)", "value": sum(csb) / len(csb),
             "note": "sqrt(N_G/(Delta^2 <|Sbar|^3>))"},
            {"label": "C_K implied (mean)", "value": sum(cki) / len(cki),
             "note": "the universality-curve inverse"},
            {"label": "Re_lambda", "value": m["re_lambda"], "note": "48^3 DNS"},
            {"label": "free band slope", "value": m["slope_free"],
             "note": "no inertial range at 48^3 - a resolution limit"},
        ]
    elif key == "p5e_filter_scaling":
        s4 = [s for s in proto["summary"] if s["filter"] == "sharp"
              and s["delta_over_dx"] == 4.0][0]
        out = [
            {"label": "kappa_S at Delta = 4dx (sharp)", "value": s4["kappa_mean"],
             "note": "the plateau"},
            {"label": "N_G at Delta = 4dx (sharp)", "value": s4["NG_mean"],
             "note": "the coherent base"},
            {"label": "Route-B share at Delta = 4dx", "value": s4["csB_over_csA_mean"],
             "note": "C_s^B / C_s^A"},
            {"label": "C_K-implied at Delta = 4dx", "value": s4["ck_implied_mean"],
             "note": "the resolution statement"},
        ]
    elif key == "p6f_dynamic_b_procedure":
        e = proto["ensemble"]
        out = [
            {"label": "C_dyn^2 (raw, unclamped)", "value": e["cs2_dyn_mean"],
             "note": "negative means backscatter"},
            {"label": "backscatter fraction", "value": e["backscatter_fraction"],
             "note": "reported unclamped"},
            {"label": "T-6A residual", "value": proto["t6a_max_dev"],
             "note": "numerator linearity at 2Delta"},
            {"label": "T-6B residual", "value": proto["t6b_max_dev"],
             "note": "the exact O(s) dynamic insertion"},
        ]
    elif key == "p7g_ensemble_robustness":
        e = proto["ensemble"]
        out = [
            {"label": "c_s^inj / C_s,A", "value": e["cs_inj_fraction"],
             "note": "the manufactured constant, ensemble value"},
            {"label": "c_3 (w^3 turnover)", "value": e["c3_mid"],
             "note": "the No.3 universality candidate"},
            {"label": "even-channel median", "value": e["even_quad_ratio_gauss"],
             "note": "the documented spread of the even channel"},
        ]
    elif key == "p8h_multistream":
        pop = proto["population"]
        out = [
            {"label": "N_G(0) pooled", "value": pop["NG0_pooled_mean"],
             "note": "96 snapshots, 4 streams"},
            {"label": "N_G(0) spread", "value": pop["NG0_pooled_std"],
             "note": "the forcing stream is a first-order input"},
            {"label": "b-shift ratio pooled", "value": pop["b_shift_over_NG0_pooled_mean"],
             "note": "b N^(1)/N_G(0)"},
            {"label": "forward fraction", "value": pop["NG0_pooled_positive_fraction"],
             "note": "the population theorem"},
        ]
    elif key == "p9i_viscosity_ladder":
        for r in proto.get("rungs", [])[:4]:
            out.append({"label": "nu = %s: k_max/k_eta" % r.get("nu"),
                        "value": r.get("kmax_over_keta"),
                        "note": "Re_lambda %s" % r.get("re_lambda_mean")})
    elif key == "p10j_error_budget":
        iv = proto["intervals"]
        dec = proto["variance_decomposition"]
        out = [
            {"label": "N_G(0) 95% interval",
             "value": [iv["NG0"]["two_stage"]["lo"], iv["NG0"]["two_stage"]["hi"]],
             "note": "two-stage t(3): includes zero"},
            {"label": "b-shift ratio 95% interval",
             "value": [iv["b_shift_ratio"]["two_stage"]["lo"],
                       iv["b_shift_ratio"]["two_stage"]["hi"]],
             "note": "the magnitude is not resolved"},
            {"label": "eta^2 (between-stream share), N_G(0)",
             "value": dec["NG0"]["eta2_between"],
             "note": "the forcing stream dominates"},
            {"label": "cluster/naive width ratio",
             "value": iv["NG0"]["cluster_over_naive_width"],
             "note": "the honest interval is ~5x wider"},
        ]
    elif key == "p13m_resolution_96":
        sd = proto.get("stationary_diagnostics", {})
        cc = proto.get("coherence_channel", {})
        eb = proto.get("energy_budget_diagnosis", {})
        out = [
            {"label": "k_max/k_eta (Nyquist)", "value": sd.get("kmax_over_keta_nyquist"),
             "note": "the resolution corner is reached (W2)"},
            {"label": "k_max/k_eta (dealias)", "value": sd.get("kmax_over_keta_dealias"),
             "note": "the 2/3-limited resolution"},
            {"label": "N_G(0) forward fraction", "value": cc.get("NG0_positive_fraction"),
             "note": "the forward base survives 24/24 at lower energy (W3)"},
            {"label": "dE/dt over eps_viscous (probe)",
             "value": (eb.get("probe_48") or {}).get("ratio_dE_dt_over_eps"),
             "note": "the decay-dominated budget (the filed W1 diagnosis)"},
        ]
    elif key == "p14n_stream_campaign":
        iv = proto.get("intervals", {}).get("NG0", {})
        out = [
            {"label": "N_G(0) pooled (k = 16)", "value": iv.get("point"),
             "note": "six fresh forward streams S11-S16"},
            {"label": "hierarchical lo", "value": (iv.get("two_stage_hierarchical") or {}).get("lo"),
             "note": "the closed interval"},
            {"label": "hierarchical hi", "value": (iv.get("two_stage_hierarchical") or {}).get("hi"),
             "note": "t = 5.66 at df = 15"},
            {"label": "forward fraction of streams",
             "value": (proto.get("backscatter_census") or {}).get("forward_fraction_of_streams"),
             "note": "15/16 (one backscatter draw in the whole pool)"},
        ]
    elif key == "p15o_state_conditional_r":
        cond = proto.get("conditional", {}).get("b_shift_ratio", {})
        k16 = (proto.get("k16_pair") or {}).get("conditional", {}).get("b_shift_ratio", {})
        out = [
            {"label": "forward-class r (k = 10)", "value": cond.get("point_forward"),
             "note": "the state-conditional grouping"},
            {"label": "forward-class r (k = 16)", "value": k16.get("point_forward"),
             "note": "the campaign pair"},
            {"label": "c* = N_G(0)/N^(1)", "value": (proto.get("data_selected_constant") or {}).get("c_star"),
             "note": "the b-free data-selected constant"},
            {"label": "backscatter fraction p-hat", "value": (proto.get("census") or {}).get("p_hat"),
             "note": "the exact CP interval in the protocol"},
        ]
    elif key == "p16p_backtransfer_state":
        per = proto.get("persistence", {})
        s5 = per.get("424246", {})
        out = [
            {"label": "S5 forward fraction, window A", "value": s5.get("fwd_fraction_A"),
             "note": "the filed X2 state"},
            {"label": "S5 forward fraction, window B", "value": s5.get("fwd_fraction_B"),
             "note": "after +1600 steps: the state returns forward"},
            {"label": "S5 NG0 mean, window A", "value": s5.get("NG0_mean_A"),
             "note": "the backscatter sign"},
            {"label": "S5 NG0 mean, window B", "value": s5.get("NG0_mean_B"),
             "note": "the transient verdict"},
        ]
    elif key == "p17q_cross_method":
        cm = proto.get("cross_method", {})
        out = [
            {"label": "cross-method forward fraction", "value": cm.get("forward_fraction"),
             "note": "the sign claim survives an independent solver"},
            {"label": "cross-method N_G(0)", "value": cm.get("NG0_mean"),
             "note": "RK4 + rotation form + full-complex FFT"},
            {"label": "cross-method kappa_S", "value": cm.get("kappa_filt_mean"),
             "note": "vs the engine 1.1418 (the filed magnitude note)"},
            {"label": "cross-method Re_lambda", "value": cm.get("re_lambda_mean"),
             "note": "entangled with the decay stage"},
        ]
    elif key == "p18r_control_b":
        sp = proto.get("selection_percentile", {})
        out = [
            {"label": "r(b) = b/c*", "value": (proto.get("response_grid") or {}).get("r_at_b"),
             "note": "inside the conditional interval"},
            {"label": "selection percentile", "value": sp.get("value"),
             "note": "uniform controls on [0, 3b] fitting at least as well"},
            {"label": "c* / b", "value": (proto.get("b_free_ratio") or {}).get("c_star_forward"),
             "note": "the data-implied constant"},
        ]
    elif key == "p11k_b_response_filter_axis":
        for s in proto.get("summary", []):
            out.append({"label": "r(Delta) %s D=%g" % (s["filter"], s["delta_over_dx"]),
                        "value": s["b_shift_ratio_mean"],
                        "note": "b N^(1)/N_G(0)"})
    return out


def series_for(key: str, proto: dict) -> dict:
    """Chart-ready series per study."""
    if key == "p3c_joint_universality":
        out = {}
        for tag, field in proto.get("fields", {}).items():
            out[tag] = {
                "base": field.get("base"),
                "sweep": [{"s": r["s"], "kappa_f": r["kappa_f"], "NG": r["NG"],
                           "cs2_apriori": r.get("cs2_apriori"),
                           "s3_f": r.get("s3_f")} for r in field.get("sweep", [])],
                "J3": field.get("J3"),
                "J4": field.get("J4"),
            }
        return {"fields": out}
    if key == "p4d_dns_functional":
        return {"curve": proto.get("TD4_curve", []),
                "ensemble_rows": proto["ensemble"]["rows"],
                "means": proto["ensemble"]["means"]}
    if key == "p5e_filter_scaling":
        return {"summary": proto["summary"]}
    if key == "p6f_dynamic_b_procedure":
        return {"ensemble": proto["ensemble"],
                "sweeps": [{k: v for k, v in s.items() if k != "rows"}
                           for s in proto.get("sweeps", [])]}
    if key == "p7g_ensemble_robustness":
        return {"ensemble": proto["ensemble"],
                "realizations": {tag: {"base": r.get("base"),
                                       "verdict": r.get("verdict")}
                                 for tag, r in proto.get("realizations", {}).items()}}
    if key == "p8h_multistream":
        return {"stream_summary": proto.get("stream_summary", {}),
                "population": proto.get("population", {}),
                "streams": {s: {"rows": [{"snapshot": r["snapshot"], "NG0": r["NG0"],
                                         "N1": r["N1"], "kappa_filt": r["kappa_filt"],
                                         "cs_routeB": r["cs_routeB"],
                                         "csB_over_csA": r["csB_over_csA"],
                                         "ck_fit": r["ck_fit"],
                                         "re_lambda": r["re_lambda"],
                                         "eps": r["eps"]}
                                        for r in rows["rows"]]}
                            for s, rows in proto.get("streams", {}).items()}}
    if key == "p9i_viscosity_ladder":
        return {k: v for k, v in proto.items()
                if k in ("rungs", "ladder", "summary", "gates", "gate_results",
                         "diagnostics")}
    if key == "p10j_error_budget":
        return {"intervals": proto["intervals"],
                "decomposition": proto["variance_decomposition"],
                "loo": proto["leave_one_stream_out"],
                "filter_axis": proto["filter_axis"],
                "conclusions": proto.get("substantive_conclusions")}
    if key == "p11k_b_response_filter_axis":
        return {"summary": proto.get("summary", []),
                "diagnostics": proto.get("diagnostics", {})}
    return {}


def build_bundle(data_dir: str = DATA, web_dir: str = WEB) -> dict:
    """Build the full web bundle from the pinned protocols."""
    studies = []
    for entry in bb_registry.discover(data_dir):
        proto = entry.get("protocol", {})
        studies.append({
            "no": entry["no"],
            "key": entry["key"],
            "program": entry.get("program"),
            "title_en": entry.get("title_en"),
            "title_ru": entry.get("title_ru"),
            "question_en": entry.get("question_en"),
            "question_ru": entry.get("question_ru"),
            "headline_ru": entry.get("headline_ru"),
            "date": entry.get("date"),
            "script": entry.get("script"),
            "figure": entry.get("figure"),
            "all_pass": entry.get("all_pass"),
            "gates": entry.get("gates", []),
            "issues": entry.get("issues", []),
            "highlights": highlights_for(entry["key"], proto),
            "series": series_for(entry["key"], proto),
            "constants": proto.get("constants", {}),
            "provenance": proto.get("provenance", {}),
        })

    claims_state = bb_claims.verify(data_dir=data_dir)
    figures = []
    assets = os.path.join(ROOT, "assets")
    if os.path.isdir(assets):
        for name in sorted(os.listdir(assets)):
            ext = os.path.splitext(name)[1].lower()
            if ext in (".svg", ".gif"):
                stem = os.path.splitext(name)[0]
                cap_en, cap_ru = FIGURE_CAPTIONS.get(stem, (stem, stem))
                figures.append({"file": name, "stem": stem,
                                "caption_en": cap_en, "caption_ru": cap_ru,
                                "svg": ext == ".svg", "gif": ext == ".gif"})
    ru_assets = os.path.join(assets, "ru")
    ru_files = sorted(os.listdir(ru_assets)) if os.path.isdir(ru_assets) else []

    bundle = {
        "meta": {
            "module": "research_b_bridge",
            "title": "B-Bridge - the phase-coherence program",
            "subtitle": "b -> phase coherence -> transport statistics -> (C_K, C_s)",
            "generated_by": "engine/bb_export.py",
            "n_studies": len(studies),
            "n_gates": sum(len(s["gates"]) for s in studies),
            "n_gates_pass": sum(1 for s in studies for g in s["gates"] if g["pass"]),
            "n_studies_pass": sum(1 for s in studies if s["all_pass"]),
        },
        "constants": {
            "b": bb_core.B_CONST,
            "theta_b": bb_core.THETA_B,
            "theta_b_deg": bb_core.THETA_B * 180.0 / 3.141592653589793,
            "kappa_s_gaussian": bb_core.kappa_s_gaussian(),
            "C_K_prior": bb_core.CK_PRIOR,
            "C_K_sreenivasan": bb_core.CK_SREENIVASAN,
            "C_s_lilly": bb_core.CS_LILLY,
            "C_s_master_kappa1_sharp": bb_core.master_cs(bb_core.CK_PRIOR, 1.0, "sharp"),
            "C_s_master_kappaG_sharp": bb_core.master_cs(
                bb_core.CK_PRIOR, bb_core.kappa_s_gaussian(), "sharp"),
        },
        "studies": studies,
        "claims": claims_state,
        "glossary": parse_glossary(),
        "figures": figures,
        "figures_ru": ru_files,
    }
    os.makedirs(os.path.join(web_dir, "data"), exist_ok=True)
    out = os.path.join(web_dir, "data", "bundle.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(bundle, fh, ensure_ascii=False, indent=1)
    # a JS twin so the site also works from file:// (no fetch, no CORS)
    js_out = os.path.join(web_dir, "data", "bundle.js")
    with open(js_out, "w", encoding="utf-8") as fh:
        fh.write("// generated by engine/bb_export.py - do not edit\n")
        fh.write("window.__BB_BUNDLE__ = ")
        json.dump(bundle, fh, ensure_ascii=False, indent=1)
        fh.write(";\n")

    # copy the figures next to the site (the site never links outside its root).
    # Only the SVG versions are copied: matplotlib writes the text as paths and
    # embeds the fonts, so an SVG renders identically in an <img> tag at a
    # fraction of the raster weight.
    import shutil
    fig_dir = os.path.join(web_dir, "assets", "figures")
    os.makedirs(fig_dir, exist_ok=True)
    n_fig = 0
    if os.path.isdir(assets):
        for name in sorted(os.listdir(assets)):
            if name.lower().endswith((".svg", ".gif")):
                shutil.copy2(os.path.join(assets, name),
                             os.path.join(fig_dir, name))
                n_fig += 1
        ru_src = os.path.join(assets, "ru")
        ru_dst = os.path.join(fig_dir, "ru")
        if os.path.isdir(ru_src):
            os.makedirs(ru_dst, exist_ok=True)
            for name in sorted(os.listdir(ru_src)):
                if name.lower().endswith(".svg"):
                    shutil.copy2(os.path.join(ru_src, name),
                                 os.path.join(ru_dst, name))
    bundle["meta"]["figures_copied"] = n_fig
    return {"path": out, "bundle": bundle}

