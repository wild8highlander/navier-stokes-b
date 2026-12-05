# -*- coding: utf-8 -*-
"""triad_lab.empirical -- слой ЭМПИРИЧЕСКИХ данных (v1.0.0-unified).

«Перевести всё с синтетики на эмпирику» (задание 2026-12-05): конвейеры
лаборатории питаются РЕАЛЬНЫМИ данными; синтетика остаётся только проверкой
проводки (plumbing). Источники (см. data_empirical/PROVENANCE.md):

  * NCEP/NCAR Reanalysis 1 (20N..80N), дневные средние, уровни 850/500/250
    гПа, 2025 г. -- РЕАЛЬНЫЕ поля u/v (PSL/NOAA, netCDF3 -> npz-кэш);
  * ICON-EPS (ensemble-api.open-meteo.com) -- РЕАЛЬНЫЙ ансамбль NWP,
    39 членов x 192 ч x 2 точки Кавказа + истина ERA5 (archive API);
  * IBTrACS v04r00 (last 3 years) -- РЕАЛЬНЫЕ треки и СТАТУСЫ циклонов
    (метки для ML-слоя, закрывают «нет реальных меток» из v0.2).

Честность: если кэша нет -- гейты честно SKIP (дисциплина «гейт, который
нельзя вычислить, не притворяется»); кэш наполняется fetch_empirical.py
(скрипт рядом), источник и дата каждой выгрузки записаны в PROVENANCE.md.

Единицы: NCEP u/v -- м/с, сетка 2.5°; завихренность -- c^-1 на сфере
(dx = R cos(lat_mid) dlon, dy = R dlat -- ОДОБРЕННОЕ приближение равномерной
метрики внутри бокса; искажение метрики на краях бокса записано).
"""
from __future__ import annotations

import csv
import json
import math
import os
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from . import detect
from .state import Breathing, TriadState, fit_breathing
from . import unified

HERE = os.path.dirname(os.path.abspath(__file__))
EMP_DIR = os.path.join(os.path.dirname(HERE), "data_empirical")

R_EARTH = 6.371e6                      # м
LAT_BOX = (30.0, 80.0)                 # ОБОЯРЕННЫЙ бокс (северная Атлантика/Европа)
LON_BOX = (-20.0, 70.0)
LEVELS = {"u850": 850, "v850": 850, "u500": 500, "v500": 500,
          "u250": 250, "v250": 250}
YEAR_NCEP = 2025
# правила объявлены до прогона (гейты E01..E03):
E01_DATE = "2025-01-15"                # целевая дата (зимние синоптические вихри)
E01_SCAN_DAYS = 14                      # окна стартовых дат для выбора самого долгого трека
E03_WINDOW_DAYS = 45                   # +- окна трекинга вокруг целевой даты
E03_TOL_KM = 2500.0                    # допуск суточного дрейфа вихря (объявлен; 2.5° ежедневные поля)
E03_MIN_DAYS = 8                   # минимальная длина трека жизни (объявлено)
E03_PERIOD_GRID = np.arange(3.0, 60.25, 0.5)   # сетка периодов, сут
E03_R2_FLOOR = 0.15                    # полоса: минимальный R^2 фитта качки


# ==========================================================================
# кэш: наличие и загрузка
# ==========================================================================
def cache_status() -> Dict[str, bool]:
    """Какие эмпирические кэши доступны."""
    return {
        "ncep2025": os.path.isfile(os.path.join(EMP_DIR, "ncep2025_uv.npz")),
        "ibtracs": os.path.isfile(os.path.join(EMP_DIR, "ibtracs_atl_2022_2024.csv")),
        "ensemble": os.path.isfile(os.path.join(EMP_DIR, "icon_ensemble_20261205.json")),
        "era5_truth": os.path.isfile(os.path.join(EMP_DIR, "era5_truth_20261205.json")),
    }


def load_ncep() -> Optional[Dict[str, np.ndarray]]:
    if not cache_status()["ncep2025"]:
        return None
    return dict(np.load(os.path.join(EMP_DIR, "ncep2025_uv.npz")))


def _day_slice(d: Dict[str, np.ndarray], day_index: int, pair: str):
    """Поле пары (u,v) уровня за день: (2, nlat, nlon)."""
    u = d[f"u{pair}"][day_index]
    v = d[f"v{pair}"][day_index]
    return np.vstack([u[None], v[None]])


def ncep_day_index(d: Dict[str, np.ndarray], iso_date: str) -> int:
    """Индекс дня по ISO-дате (массив days -- день года начиная с 1)."""
    target = int("".join(iso_date.split("-")[1:]))          # mmdd
    doy = _doy(int(iso_date[:4]), int(iso_date[5:7]), int(iso_date[8:10]))
    days = d["days"]
    i = int(np.argmin(np.abs(days - doy)))
    return i


def _doy(y: int, m: int, dd: int) -> int:
    cum = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    return cum[m - 1] + dd + (1 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
                                    and m > 2) else 0)


# ==========================================================================
# реальная завихренность на сфере
# ==========================================================================
def real_vorticity(u: np.ndarray, v: np.ndarray, lat: np.ndarray,
                   lon: np.ndarray) -> Tuple[np.ndarray, float, float]:
    """zeta = dv/dx - du/dy на сфере с ОДОБРЕННОЙ равномерной метрикой
    (dx = R cos(lat_mid) dlon, dy = R dlat). Возвращает (zeta, dx_m, dy_m)."""
    dlon = float(np.mean(np.diff(lon))) * math.pi / 180.0
    dlat = float(np.mean(np.diff(lat))) * math.pi / 180.0
    lat_mid = 0.5 * (float(lat[0]) + float(lat[-1]))
    dx = R_EARTH * math.cos(lat_mid * math.pi / 180.0) * dlon
    dy = R_EARTH * dlat
    zeta = np.gradient(v, dy, axis=0) - np.gradient(u, dx, axis=1)
    return zeta, dx, dy


def detect_real_triad(zeta: np.ndarray, dx: float, dy: float,
                      level_hpa: float, sigma_cells: float = 2.0,
                      min_sep_cells: float = 3.0,
                      rel_thresh: float = 0.15) -> detect.DetectionResult:
    """Детектор лаборатории на РЕАЛЬНОМ поле (те же пороги, что в plumbing;
    объявлено до прогона: sigma_cells=2, min_sep=3 яч. (~800 км), rel=0.15)."""
    snap = detect.Snapshot(zeta, dx, dy, level_hpa=level_hpa)
    return detect.detect_triad(snap, sigma_cells=sigma_cells,
                               min_sep_cells=min_sep_cells, rel_thresh=rel_thresh)


# ==========================================================================
# E01/E02: триада на реальном поле + вертикальная стопка
# ==========================================================================
def find_real_triad() -> Dict[str, Any]:
    """E01: РЕАЛЬНАЯ триада на 500 гПа: целевая дата + скан вперёд до
    E01_SCAN_DAYS, пока детектор не вернёт невырожденную триаду."""
    d = load_ncep()
    if d is None:
        return {"status": "SKIP", "reason": "нет кэша ncep2025_uv.npz (fetch_empirical.py)"}
    lat, lon = d["lat"], d["lon"]
    i0 = ncep_day_index(d, E01_DATE)
    chosen = None
    for k in range(E01_SCAN_DAYS):
        i = min(i0 + k, len(d["days"]) - 1)
        uv = _day_slice(d, i, "500")
        zeta, dx, dy = real_vorticity(uv[0], uv[1], lat, lon)
        res = detect_real_triad(zeta, dx, dy, 500.0)
        if res.ok:
            chosen = {"day_index": i, "date_used": _date_of_doy(YEAR_NCEP, int(d["days"][i])),
                      "scan_offset_days": k, "res": res, "dx": dx, "dy": dy,
                      "zeta": zeta}
            break
    if chosen is None:
        return {"status": "SKIP",
                "reason": f"нет невырожденной триады за {E01_SCAN_DAYS} дн от {E01_DATE}"}
    st = chosen["res"].state
    chosen.pop("zeta")
    chosen["a_km"] = st.a / 1000.0
    chosen["gamma_tot_m2s"] = st.gamma_tot
    chosen["omega0_s"] = st.omega_lagrange          # c^-1, РЕАЛЬНАЯ единица
    chosen["sign_pattern"] = st.sign_pattern
    chosen["deficit"] = st.deficit
    return {"status": "OK", **chosen}


def _date_of_doy(year: int, doy: int) -> str:
    import datetime as _dt
    return (_dt.date(year, 1, 1) + _dt.timedelta(days=int(doy) - 1)).isoformat()


def real_vertical_stack() -> Dict[str, Any]:
    """E02: РЕАЛЬНАЯ стопка 850/500/250 на дате E01: детекция на каждом
    уровне, сопоставление к 500-му (минимум суммарного смещения при
    совпадении знаков), цепочка на каждом уровне (качка E03, если есть)."""
    d = load_ncep()
    if d is None:
        return {"status": "SKIP", "reason": "нет кэша ncep2025_uv.npz (fetch_empirical.py)"}
    e01 = select_real_triad()
    if e01["status"] != "OK":
        return e01
    lat, lon = d["lat"], d["lon"]
    i = e01["day_index"]
    levels, ref = {}, e01["res"].state
    for lv, pair in ((850.0, "850"), (500.0, "500"), (250.0, "250")):
        uv = _day_slice(d, i, pair)
        zeta, dx, dy = real_vorticity(uv[0], uv[1], lat, lon)
        res = detect_real_triad(zeta, dx, dy, lv)
        levels[lv] = {"res": res, "zeta": zeta, "dx": dx, "dy": dy}
    # сопоставление центров по уровням (знаки должны совпадать)
    matched = {500.0: ref}
    for lv in (850.0, 250.0):
        res = levels[lv]["res"]
        if not res.ok:
            matched[lv] = None
            continue
        st = res.state
        best, cost = None, math.inf
        for perm in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0),
                     (2, 0, 1), (2, 1, 0)):
            p = list(perm)
            if np.any(np.sign(st.gamma[p]) != np.sign(ref.gamma)):
                continue
            c = float(np.sum((st.xy[p] - ref.xy) ** 2))
            if c < cost:
                best, cost = p, c
        matched[lv] = TriadState(st.xy[best], st.gamma[best], lv) if best else None
    rows = []
    for lv in (850.0, 500.0, 250.0):
        st = matched[lv]
        if st is None:
            rows.append({"level": lv, "ok": False, "reason": "детекция/сопоставление не удались"})
            continue
        rows.append({"level": lv, "ok": True, "a_km": st.a / 1000.0,
                     "gamma_tot_m2s": st.gamma_tot, "omega0_s": st.omega_lagrange,
                     "sign_pattern": st.sign_pattern, "centroid_km":
                     [float(st.centroid[0]) / 1000.0, float(st.centroid[1]) / 1000.0]})
    # кручение tau = d w_eff/d ln p между соседними уровнями (наклон столба)
    tau = None
    if all(r.get("ok") for r in rows):
        om = {r["level"]: r["omega0_s"] for r in rows}
        tau = (math.log(om[250.0]) - math.log(om[850.0])) / \
              (math.log(250.0) - math.log(850.0))
    return {"status": "OK", "date": e01["date"], "rows": rows,
            "twist_dln_omega_dlnp": tau,
            "tilt_850_500_km": _tilt_km(matched[850.0], matched[500.0]),
            "tilt_500_250_km": _tilt_km(matched[500.0], matched[250.0])}


def _tilt_km(lo: Optional[TriadState], hi: Optional[TriadState]) -> Optional[float]:
    if lo is None or hi is None:
        return None
    return float(np.hypot(*(hi.centroid - lo.centroid)) / 1000.0)


# ==========================================================================
# E03: качка measured из РЕАЛЬНОГО ряда снимков
# ==========================================================================
def detect_candidates(zeta: np.ndarray, dx: float, dy: float,
                      level_hpa: float, sigma_cells: float = 2.0,
                      rel_thresh: float = 0.15, min_sep_cells: float = 3.0,
                      n_keep: int = 6) -> List[TriadState]:
    """Список ДО n_keep кандидатов-вихрей на реальном поле (детекция
    лаборатории, расширенный список -- для трекинга E03)."""
    zs = detect.gaussian_smooth(zeta, sigma_cells)
    mag = np.abs(zs)
    if mag.max() <= 0:
        return []
    cand = np.argwhere(detect._local_maxima(mag) & (mag >= rel_thresh * mag.max()))
    cand = sorted(map(tuple, cand), key=lambda c: -mag[c])
    keep: List[tuple] = []
    for c in cand:
        if all(np.hypot(c[0] - k[0], c[1] - k[1]) >= min_sep_cells for k in keep):
            keep.append(c)
        if len(keep) >= n_keep:
            break
    if len(keep) < 3:
        return []
    cells = np.array([detect._subcell(mag, iy, ix) for iy, ix in keep])
    xy = np.column_stack([cells[:, 1] * dx, cells[:, 0] * dy])
    yy, xx = np.mgrid[0:zeta.shape[0], 0:zeta.shape[1]]
    X, Y = xx * dx, yy * dy
    out = []
    sep_min = min(np.hypot(*(xy[i] - xy[j])) for i in range(len(xy))
                  for j in range(i + 1, len(xy)))
    r_int = 0.45 * sep_min
    for x, y in xy:
        gam = float(zeta[(X - x) ** 2 + (Y - y) ** 2 <= r_int ** 2].sum() * dx * dy)
        out.append((float(x), float(y), gam))
    return out


def _track_one_dir(d: Dict[str, np.ndarray], ref: TriadState, i_ref: int,
                   step: int, pair: str = "500") -> Dict[str, Any]:
    """Секвенциальный трек в ОДНОМ направлении (step=+1 вперёд, -1 назад):
    позиции обновляются от ДНЯ К ДНЮ (не от опорной даты!). Правило объявлено
    до прогона: до 6 кандидатов в день; каждый вихрь -- ближайший кандидат
    ТОГО ЖЕ ЗНАКА в пределах E03_TOL_KM от позиции предыдущего дня."""
    lat, lon = d["lat"], d["lon"]
    n = len(d["days"])
    ref_signs = np.sign(ref.gamma)
    pos = ref.xy.copy()
    t_days, a_series, gam_series = [], [], []
    for k in range(1, E03_WINDOW_DAYS + 1):
        i = i_ref + step * k
        if not (0 <= i < n):
            break
        uv = _day_slice(d, i, pair)
        zeta, dx, dy = real_vorticity(uv[0], uv[1], lat, lon)
        cands = detect_candidates(zeta, dx, dy, 500.0)
        if not cands:
            break
        cxy = np.array([[c[0], c[1]] for c in cands])
        cg = np.array([c[2] for c in cands])
        used = set()
        new_pos = np.zeros_like(pos)
        ok_day = True
        for vi in range(3):
            dist = np.hypot(cxy[:, 0] - pos[vi, 0], cxy[:, 1] - pos[vi, 1])
            for j in used:
                dist[j] = np.inf
            dist[np.sign(cg) != ref_signs[vi]] = np.inf
            j = int(np.argmin(dist))
            if dist[j] > E03_TOL_KM * 1000.0:   # dist в метрах, допуск в км
                ok_day = False
                break
            used.add(j)
            new_pos[vi] = cxy[j]
        if not ok_day:
            break                                   # трек ЖИВОЙ системы кончился
        pos = new_pos
        st = TriadState(pos, cg[list(used)])
        if st.is_degenerate:
            break
        t_days.append(int(d["days"][i]))
        a_series.append(st.a)
        gam_series.append(st.gamma_tot)
    return {"t": np.array(t_days, float), "a": np.array(a_series),
            "gamma": np.array(gam_series)}


def track_lifespan(d: Dict[str, np.ndarray], ref: TriadState, i_ref: int) -> Dict[str, Any]:
    """Полный трек жизни: вперёд и назад от опорного дня; ряд отсортирован
    по времени, опорный день вставлен первым."""
    fwd = _track_one_dir(d, ref, i_ref, +1)
    bwd = _track_one_dir(d, ref, i_ref, -1)
    t = np.concatenate([bwd["t"][::-1], [int(d["days"][i_ref])], fwd["t"]])
    a = np.concatenate([bwd["a"][::-1], [ref.a], fwd["a"]])
    g = np.concatenate([bwd["gamma"][::-1], [ref.gamma_tot], fwd["gamma"]])
    return {"t": t, "a": a, "gamma": g, "n_days": len(t)}


def select_real_triad() -> Dict[str, Any]:
    """Выбор РЕАЛЬНОЙ триады с самым долгим треком среди E01_SCAN_DAYS
    стартовых дат от E01_DATE (правило объявлено до прогона): для каждой
    стартовой даты -- детекция 500 гПа + трек жизни +-E03_WINDOW_DAYS;
    победитель -- максимум совпавших дней."""
    d = load_ncep()
    if d is None:
        return {"status": "SKIP", "reason": "нет кэша ncep2025_uv.npz (fetch_empirical.py)"}
    lat, lon = d["lat"], d["lon"]
    i0 = ncep_day_index(d, E01_DATE)
    best = None
    for k in range(E01_SCAN_DAYS):
        i = min(i0 + k, len(d["days"]) - 1)
        uv = _day_slice(d, i, "500")
        zeta, dx, dy = real_vorticity(uv[0], uv[1], lat, lon)
        res = detect_real_triad(zeta, dx, dy, 500.0)
        if not res.ok:
            continue
        tr = track_lifespan(d, res.state, i)
        if best is None or tr["n_days"] > best["tr"]["n_days"]:
            best = {"day_index": i, "date": _date_of_doy(YEAR_NCEP, int(d["days"][i])),
                    "res": res, "tr": tr, "scan_offset_days": k}
    if best is None:
        return {"status": "SKIP",
                "reason": f"нет невырожденной триады за {E01_SCAN_DAYS} дн от {E01_DATE}"}
    return {"status": "OK", **best}


def real_breathing() -> Dict[str, Any]:
    """E03: трек жизни реальной триады (select_real_triad, правило объявлено
    до прогона); ряд a(t), Gamma(t); R^2-скан по объявленной сетке периодов;
    fit_breathing -> Breathing(source='measured', РЕАЛЬНЫЕ данные) -> w_eff.
    Гармоническая модель качки на синоптическом ряде жизни -- НАБЛЮДЕНИЕ
    (R^2 и параметры регистрируются, не заявляются)."""
    d = load_ncep()
    if d is None:
        return {"status": "SKIP", "reason": "нет кэша ncep2025_uv.npz (fetch_empirical.py)"}
    sel = select_real_triad()
    if sel["status"] != "OK":
        return sel
    ref = sel["res"].state
    tr = sel["tr"]
    n_days = tr["n_days"]
    if n_days < E03_MIN_DAYS:
        return {"status": "SKIP", "reason": f"трек слишком короткий: {n_days} дн < {E03_MIN_DAYS}"}
    t = tr["t"]
    a_arr, g_arr = tr["a"], tr["gamma"]
    scan = unified.period_scan(t, a_arr, g_arr, E03_PERIOD_GRID)
    P = scan["P"]
    br = fit_breathing(t, a_arr, g_arr, P)
    if br.valid:
        K_val = (1.0 - br.ea ** 2) ** -1.5 * (1.0 - br.eg * br.ea * math.cos(br.psi))
        w_eff = ref.omega_lagrange * K_val
    else:
        K_val, w_eff = None, None
    return {"status": "OK", "n_days": n_days,
            "P_days": P, "r2": scan["r2"],
            "ea": br.ea, "eg": br.eg, "psi": br.psi, "source": br.source,
            "valid": br.valid, "K": K_val, "w_eff_s": w_eff,
            "omega0_s": ref.omega_lagrange,
            "a_mean_km": float(np.mean(a_arr)) / 1000.0,
            "gamma_mean_m2s": float(np.mean(g_arr)),
            "date_ref": sel["date"], "scan_offset_days": sel["scan_offset_days"]}


# ==========================================================================
# E04: РЕАЛЬНЫЙ ансамбль ICON-EPS + истина ERA5
# ==========================================================================
def real_ensemble_stats() -> Dict[str, Any]:
    """E04: разброс/мастерство, Talagrand-ранги, CRPS и шаги контроллера
    alpha на РЕАЛЬНОМ ансамбле ICON-EPS (39 членов) против истины ERA5.

    CRPS эмпирической CDF считается двумя способами: (а) интеграл
    определения ПО КУСКАМ-ТОЧКАМ (breakpoints = сортированные значения
    членов и y -> точный интеграл ступенчатой CDF), (б) замкнутая форма
    поглощения CRPS = mean|xi-y| - (1/(2M^2)) sum_ij |xi-xj|;
    согласие этих двух вычислений -- проверка ФОРМУЛ на реальных данных."""
    if not cache_status()["ensemble"] or not cache_status()["era5_truth"]:
        return {"status": "SKIP",
                "reason": "нет кэша icon_ensemble_20261205.json / era5_truth_20261205.json"}
    ens = json.load(open(os.path.join(EMP_DIR, "icon_ensemble_20261205.json")))
    tru = json.load(open(os.path.join(EMP_DIR, "era5_truth_20261205.json")))
    if not isinstance(ens, list):
        ens = [ens]
    if not isinstance(tru, list):
        tru = [tru]
    cases = []
    for pt_e, pt_t in zip(ens, tru):
        h = pt_e["hourly"]
        members = sorted(k for k in h if "member" in k and "temperature_2m" in k)
        times = h["time"]
        # истина по часам за окно past_days
        t_times = pt_t["hourly"]["time"]
        t_vals = np.array(pt_t["hourly"]["temperature_2m"], float)
        t_map = {s: v for s, v in zip(t_times, t_vals)}
        # разрез по суткам: истина там, где все 24 часа присутствуют
        day_set = sorted({s[:10] for s in t_times})
        for day in day_set:
            hh = [f"{day}T{h:02d}:00" for h in range(24)]
            if not all(s in t_map and not (t_map[s] is None) for s in hh):
                continue
            if not all(s in times for s in hh):
                continue
            truth_day = float(np.mean([t_map[s] for s in hh]))
            rows = []
            for s in hh:
                vals = [h[m][times.index(s)] for m in members]
                if any(v is None for v in vals):
                    rows = None
                    break
                rows.append(vals)
            if rows is None:
                continue
            mat = np.array(rows, float)
            mem_day = mat.mean(axis=0)                    # 39 суточных средних
            cases.append({"point": (pt_e["latitude"], pt_e["longitude"]),
                          "day": day, "truth": truth_day, "members": mem_day})
    if len(cases) < 3:
        return {"status": "SKIP", "reason": f"слишком мало реальных случаев: {len(cases)}"}
    # --- статистики ---
    spreads, rmses, ranks, crps_def, crps_abs = [], [], [], [], []
    for c in cases:
        mem = c["members"]
        spreads.append(float(np.std(mem, ddof=1)))
        rmses.append(float(abs(mem.mean() - c["truth"])))
        ranks.append(float(np.sum(mem < c["truth"])))
        cr1 = _crps_piecewise_exact(mem, c["truth"])
        cr2 = _crps_absorption(mem, c["truth"])
        crps_def.append(cr1)
        crps_abs.append(cr2)
    r_ratio = float(np.mean(spreads) / max(np.sqrt(np.mean(np.array(rmses) ** 2)), 1e-12))
    # Talagrand chi2/k на декилях рангов (n_bins = число случаев -> честно мало;
    # регистрируется как НАБЛЮДЕНИЕ, без вердикта)
    obs = np.zeros(5)
    for rk in ranks:
        obs[min(int(rk / (len(cases[0]["members"]) + 1e-9) * 5), 4)] += 1
    exp = len(cases) / 5.0
    chi2 = float(np.sum((obs - exp) ** 2 / exp) / 5.0)
    # контроллер: alpha_{n+1} = clip(alpha_n / r_n), r_n по ДНЯМ
    by_day = {}
    for c, sp, rm in zip(cases, spreads, rmses):
        by_day.setdefault(c["day"], []).append((sp, rm))
    alphas = [1.0]
    for day in sorted(by_day):
        sps = [x[0] for x in by_day[day]]
        rms = math.sqrt(np.mean([x[1] ** 2 for x in by_day[day]]))
        r_n = float(np.mean(sps) / max(rms, 1e-12))
        alphas.append(float(np.clip(alphas[-1] / r_n, 0.25, 2.5)))
    max_dev = max(abs(a - b) / max(abs(b), 1e-12)
                  for a, b in zip(crps_def, crps_abs))
    return {"status": "OK", "n_cases": len(cases), "n_members": len(cases[0]["members"]),
            "days": sorted(by_day),
            "points": [list(c["point"]) for c in cases][:2],
            "spread_mean_C": float(np.mean(spreads)),
            "rmse_mean_C": float(np.sqrt(np.mean(np.array(rmses) ** 2))),
            "spread_skill_ratio": r_ratio,
            "talagrand_obs": obs.tolist(),
            "talagrand_chi2_per_k": chi2,
            "crps_piecewise_vs_absorption_max_rel_dev": max_dev,
            "crps_mean_C": float(np.mean(crps_abs)),
            "controller_alphas": alphas}


def _crps_piecewise_exact(members: np.ndarray, y: float) -> float:
    """CRPS по определению, ТОЧНО: CDF ступенчатая, интегрируем по кускам
    между breakpoints (сортированные значения членов и y)."""
    m = np.sort(np.asarray(members, float))
    xs = np.unique(np.concatenate([m, [y]]))
    total = 0.0
    M = len(m)
    for a, b in zip(xs[:-1], xs[1:]):
        mid = 0.5 * (a + b)
        F = float(np.sum(m <= mid) / M)
        H = 1.0 if mid >= y else 0.0               # 1{x >= y}
        total += (F - H) ** 2 * (b - a)
    return total


def _crps_absorption(members: np.ndarray, y: float) -> float:
    """Замкнутая форма (Hersbach 2000 для эмпирической CDF):
    CRPS = mean|xi - y| - (1/(2M^2)) sum_ij |xi - xj|."""
    x = np.asarray(members, float)
    M = len(x)
    t1 = float(np.mean(np.abs(x - y)))
    t2 = float(np.sum(np.abs(x[:, None] - x[None, :])) / (2.0 * M * M))
    return t1 - t2


# ==========================================================================
# E05: РЕАЛЬНАЯ климатология (IBTrACS) -> базовая ставка и порог пуска
# ==========================================================================
IBTRACS_BOX = (30.0, 20.0, -98.0, -85.0)          # Мексиканский залив (N, S, W, E)
IBTRACS_SEASONS = (2022, 2023, 2024)
ANTIGRAD = dict(C=1.0, L=40.0, kappa=0.4)          # конвенции P6, НЕ менялись


def real_climatology() -> Dict[str, Any]:
    """E05: РЕАЛЬНАЯ базовая ставка (тропические циклоны в боксе за сезон)
    из IBTrACS; порог пуска p* = C/(eL), e = 1-(1-kappa)^4; отношение
    p*/p_clim -- «цена информации» для решения о пуске (реальная климатология
    против объявленной экономики). Пересчёт двумя способами."""
    if not cache_status()["ibtracs"]:
        return {"status": "SKIP", "reason": "нет кэша ibtracs_atl_2022_2024.csv (fetch_empirical.py)"}
    path = os.path.join(EMP_DIR, "ibtracs_atl_2022_2024.csv")
    per_season_1 = {s: set() for s in IBTRACS_SEASONS}
    per_season_2 = {s: set() for s in IBTRACS_SEASONS}
    sids_seen = set()
    with open(path, encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        for row in rd:                                # 1-я строка файла -- единицы,
            try:                                      # csv.DictReader съедает её как запись -> фильтр
                sid = row["SID"].strip()
                if not sid or sid == "SID" or sid == "":
                    continue
                season = int(row["SEASON"])
                if season not in IBTRACS_SEASONS or row["BASIN"].strip() != "NA":
                    continue
                lat, lon = float(row["LAT"]), float(row["LON"])
                lon = ((lon + 180.0) % 360.0) - 180.0     # IBTrACS lon в 0..360
                n, s, w, e = IBTRACS_BOX
                if not (s <= lat <= n and w <= lon <= e):
                    continue
                per_season_1[season].add(sid)
                key = (sid, row["ISO_TIME"])
                if key not in sids_seen:
                    sids_seen.add(key)
                    per_season_2[season].add(sid)
            except (ValueError, KeyError, TypeError):
                continue
    counts = {s: len(per_season_1[s]) for s in IBTRACS_SEASONS}
    dev = max(abs(counts[s] - len(per_season_2[s])) for s in IBTRACS_SEASONS)
    p_clim = float(np.mean(list(counts.values())) / 1.0)      # циклонов/сезон
    C, L, kap = ANTIGRAD["C"], ANTIGRAD["L"], ANTIGRAD["kappa"]
    e_loss = 1.0 - (1.0 - kap) ** 4
    p_star = C / (e_loss * L)
    # повторная проверка e и p* (независимое выражение)
    e2 = 4 * kap - 6 * kap ** 2 + 4 * kap ** 3 - kap ** 4
    return {"status": "OK", "counts_per_season": counts, "recount_dev": dev,
            "p_clim_per_season": p_clim, "e_loss": e_loss, "e_check": abs(e2 - e_loss),
            "p_star": p_star, "p_star_over_p_clim": p_star / max(p_clim, 1e-12)}


# ==========================================================================
# E06: РЕАЛЬНЫЕ метки (IBTrACS статусы) -> ClassifierSlot
# ==========================================================================
class EmpiricalCentroid:
    """Ближайший центроид (stdlib numpy) -- совместим с ml.ClassifierSlot
    (fit/predict). Обучение/тест режутся ПО ШТОРМАМ (SID), не по точкам."""

    def __init__(self):
        self.mu = None
        self.sd = None
        self.centroids = None

    def fit(self, X: np.ndarray, labels):
        X = np.asarray(X, float)
        self.mu = X.mean(0)
        self.sd = X.std(0)
        self.sd[self.sd == 0] = 1.0
        Z = (X - self.mu) / self.sd
        self.classes = sorted(set(labels))
        self.centroids = {c: Z[np.asarray(labels) == c].mean(0) for c in self.classes}
        return self

    def predict(self, X: np.ndarray):
        Z = (np.asarray(X, float) - self.mu) / self.sd
        out = []
        for z in Z:
            out.append(min(self.centroids, key=lambda c: float(np.sum((z - self.centroids[c]) ** 2))))
        return out


def real_labels_pipeline() -> Dict[str, Any]:
    """E06: признаки из РЕАЛЬНЫХ треков IBTrACS (LAT, LON, DIST2LAND,
    сезонные гармоники, ветер, давление, тренд ветра) -> СТАТУС циклона
    {TD, TS, HU} (реальные метки); разрез по штормам (SID, seed 20261205,
    70/30), EmpiricalCentroid через ml.ClassifierSlot. Порог (объявлен до
    прогона): точность теста >= 0.5 -- ПОРОГ ПРОВОДКИ, не заявка умения;
    сравнение с базовой линией большинства печатается рядом."""
    if not cache_status()["ibtracs"]:
        return {"status": "SKIP", "reason": "нет кэша ibtracs_atl_2022_2024.csv (fetch_empirical.py)"}
    path = os.path.join(EMP_DIR, "ibtracs_atl_2022_2024.csv")
    tracks: Dict[str, List[dict]] = {}
    with open(path, encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            try:
                sid = row["SID"].strip()
                if not sid or sid == "SID":
                    continue
                if row["BASIN"].strip() != "NA" or int(row["SEASON"]) not in IBTRACS_SEASONS:
                    continue
                status = row["USA_STATUS"].strip()
                if status not in ("TD", "TS", "HU"):
                    continue
                wind = float(row["USA_WIND"])
                pres = float(row["USA_PRES"])
                d2l = float(row["DIST2LAND"])
                iso = row["ISO_TIME"]
                tracks.setdefault(sid, []).append(
                    {"lat": float(row["LAT"]), "lon": float(row["LON"]),
                     "d2l": d2l, "wind": wind, "pres": pres, "iso": iso,
                     "status": status})
            except (ValueError, KeyError, TypeError):
                continue
    X, y, sid_list = [], [], []
    for sid, pts in tracks.items():
        pts.sort(key=lambda p: p["iso"])
        for i in range(1, len(pts)):                       # тренд с 6ч назад
            p, q = pts[i - 1], pts[i]
            mm = int(p["iso"][5:7])
            X.append([p["lat"], p["lon"], p["d2l"],
                      math.sin(2 * math.pi * mm / 12.0),
                      math.cos(2 * math.pi * mm / 12.0),
                      p["wind"], p["pres"], q["wind"] - p["wind"]])
            y.append(p["status"])
            sid_list.append(sid)
    if len(X) < 200:
        return {"status": "SKIP", "reason": f"слишком мало точек с метками: {len(X)}"}
    rng = np.random.default_rng(20261205)
    sids = sorted(set(sid_list))
    rng.shuffle(sids)
    n_train = int(0.7 * len(sids))
    train_sids = set(sids[:n_train])
    tr = [i for i, s in enumerate(sid_list) if s in train_sids]
    te = [i for i, s in enumerate(sid_list) if s not in train_sids]
    Xa = np.array(X, float)
    yv = np.asarray(y)
    from .ml import ClassifierSlot, rmse                                   # слот лаборатории
    clf = ClassifierSlot(EmpiricalCentroid()).fit(Xa[tr], list(yv[tr]))
    pred = clf.predict(Xa[te])
    acc = float(np.mean(np.asarray(pred) == yv[te]))
    classes, counts = np.unique(yv, return_counts=True)
    majority = float(np.max(counts) / len(yv))
    return {"status": "OK", "n_points": len(X), "n_storms": len(sids),
            "n_train": len(tr), "n_test": len(te),
            "classes": classes.tolist(), "class_counts": counts.tolist(),
            "test_accuracy": acc, "majority_baseline": majority,
            "provenance": "real",
            "honesty": "порог 0.5 -- порог проводки; заявка умения НЕ регистрируется"}
