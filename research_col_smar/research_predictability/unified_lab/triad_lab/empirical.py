# -*- coding: utf-8 -*-
"""triad_lab.empirical -- ЭМПИРИЧЕСКИЙ слой: реальный реанализ -> триады -> качка -> цепочка -> барьер.

Здесь конвейер triad_lab переводится с синтетических снимков на реальные поля
NCEP/NCAR Reanalysis-2 (NOAA PSL): завихренность из u/v со сферическими
метриками, локальная касательная проекция для детектора, отслеживание
сильнейшей триады во времени, МНК-качка из эмпирического ряда, оценка
диссипации eps по реальному зональному спектру и мост «снимок -> k*»
(ограничение 7 из README triad_lab: pi_spectrum раньше принимал k* извне).

Дисциплина та же, что у всего каркаса:
  * без данных -- честный SKIP с подсказкой (python3 fetch_data.py);
  * прибор объявлен ДО прогона (см. instrument()); полосы -- в gates.BANDS;
  * каждая величина помечает provenance ("empirical").

Прибор (объявлен):
  * сетка 2.5 град, вырезка data/empirical/{uwnd,vwnd}_subset.nc
    (уровни 850/500/250 гПа, 4 среза в сутки);
  * завихренность: zeta = (1/(R cos(phi))) dv/dlam - (1/R) du/dphi + u tan(phi)/R;
  * локальная проекция: касательная плоскость в центре пятна, dx = dy = 150 км,
    пятно 13x13 узлов (~1800x1800 км); билинейная интерполяция zeta;
  * отслеживание: два режима -- 'strongest_triad' (перебор центров по |zeta|)
    и 'advective' (центр = центроид триады предыдущего среза);
  * спектр: зональные 1D спектры u,v по широтным рядам (метрика точная:
    dx_row = R cos(phi) dlam), полоса k из instrument()["band"];
  * eps: eps = ((P(k) k^(5/3))/C_K)^(3/2), геометрическое среднее по полосе
    (K41-оценка; при наклоне ~ -3 это приборная оценка, не теорема);
  * nu -- МОЛЕКУЛЯРНАЯ вязкость воздуха 1.5e-5 м^2/с (заявлено);
    k* = xi* eps^(1/4) nu^(-3/4) -- колмогоровская позиция барьера Пао.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from . import detect, laws
from .state import Breathing, TriadState

R_EARTH = 6.371e6                 # м, средний радиус Земли
NU_AIR = 1.5e-5                   # м^2/с, молекулярная вязкость воздуха (заявлено)
C_KOL = 1.5                       # постоянная Колмогорова (заявлено)
XI_STAR = 0.5945025               # универсальная константа барьера Пао (P7 F01, V45)

DEFAULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "data", "empirical")

# ── прибор (объявлен до прогона; черновики цитируются в HISTORY.md) ─────────
INSTRUMENT = dict(
    patch_cells=13,               # пятно 13x13 узлов (~1800 км)
    patch_dx_km=150.0,            # касательная сетка 150 км
    sigma_cells=1.5,              # сглаживание детектора: 1.5 ячейки ~ 225 км
    rel_thresh=0.15,              # порог экстремумов относительно пика
    min_sep_cells=2.5,            # минимальный разнос экстремумов (2.5-град сетка)
    r_int_frac=0.45,              # радиус интегрирования циркуляции
    max_centers=8,                # режим population: перебор центров по убыванию |zeta|
    track_mode_population="strongest_triad",   # E02: сильнейшая триада среза
    track_mode_track="advective",              # E03: сопровождение системы (центр = центроид t-1)
    coherence_step_km=900.0,      # правило когерентности: скачок центроида > 900 км
                                  # за 6 ч (переносный поток > ~42 м/с) = смена системы;
                                  # серия делится на эпизоды, берётся длиннейший.
                                  # Обоснование: синоптические системы переносятся
                                  # потоком 20-50 м/с (450-1100 км/6ч) --
                                  # перерегистрировано до прогона (черновик 400 км
                                  # давал эпизоды <= 9 срезов: [9, 7, 6, 6, 5])
    anomaly_sigma=(1.5, 8.0),     # band-pass: синоптическая аномалия zeta
                                  # (гладкая 1.5 ~ 225 км минус гладкая 8.0 ~ 1200 км);
                                  # фон (крупномасштабный поток, бета-эффект) не входит
                                  # в циркуляции триад -- перерегистрировано до прогона
    band_km=(2500.0, 400.0),      # полоса спектра: длины волн [2500; 400] км
    eps_plaus=(1e-9, 1e-4),       # м^2/с^3, физически правдоподобная полоса
    slope_band=(-3.5, -1.6),      # переход синоптика(-3)->мезомасштаб(-5/3) [Nastrom-Gage]
    period_grid=(3.0, 40.0, 0.5), # сетка периодов качки, сут
    min_r2_sum=0.15,              # слабый, но заявленный порог суммарного R^2
    min_track_points=20,          # минимум детекций сопровождаемой системы (5 сут x 4)
    a_km_band=(300.0, 3000.0),    # синоптический масштаб стороны триады
    weff_day_band=(0.05, 30.0),   # рад/сут, правдоподобная полоса w_eff
)


def instrument() -> Dict:
    """Словарь прибора: печатается в значениях E-гейтов (объявлено до прогона)."""
    return dict(INSTRUMENT)


# ── данные ──────────────────────────────────────────────────────────────────
def data_dir(override: Optional[str] = None) -> str:
    return override or os.environ.get("TRIAD_LAB_DATA", DEFAULT_DIR)


def fields_available(d: Optional[str] = None) -> bool:
    d = data_dir(d)
    return all(os.path.isfile(os.path.join(d, f"{v}_subset.nc"))
               for v in ("uwnd", "vwnd"))


@dataclass
class FieldSet:
    """Реальные поля u, v на сетке lat/lon для одного уровня давления."""
    u: np.ndarray                 # (nt, nlat, nlon), м/с
    v: np.ndarray
    lat: np.ndarray               # град, север +
    lon: np.ndarray               # град, восток +
    level_hpa: float
    source: str = "NCEP/NCAR R2 (NOAA PSL), эмпирика"

    @property
    def nt(self) -> int:
        return self.u.shape[0]


def load_fields(d: Optional[str] = None, level_hpa: float = 850.0) -> FieldSet:
    """Читает сжатые вырезки; бросает FileNotFoundError, если данных нет."""
    try:
        from netCDF4 import Dataset
    except Exception as e:                                     # pragma: no cover
        raise FileNotFoundError("netCDF4 недоступен (pip install netCDF4)") from e
    d = data_dir(d)
    fu = os.path.join(d, "uwnd_subset.nc")
    fv = os.path.join(d, "vwnd_subset.nc")
    if not (os.path.isfile(fu) and os.path.isfile(fv)):
        raise FileNotFoundError(
            f"эмпирические вырезки не найдены в {d}: "
            "выполните python3 fetch_data.py (см. README unified_lab)")
    du, dv = Dataset(fu), Dataset(fv)
    levs = np.asarray(du.variables["level"][:], float)
    i = int(np.argmin(np.abs(levs - level_hpa)))
    if abs(levs[i] - level_hpa) > 1e-6:
        raise FileNotFoundError(f"уровень {level_hpa} гПа отсутствует; есть {levs}")
    u = np.asarray(du.variables["uwnd"][:, i], float)
    v = np.asarray(dv.variables["vwnd"][:, i], float)
    lat = np.asarray(du.variables["lat"][:], float)
    lon = np.asarray(du.variables["lon"][:], float)
    du.close(); dv.close()
    return FieldSet(u, v, lat, lon, level_hpa)


# ── завихренность со сферическими метриками ─────────────────────────────────
def vorticity_spherical(u: np.ndarray, v: np.ndarray,
                        lat_deg: np.ndarray, lon_deg: np.ndarray) -> np.ndarray:
    """zeta = (1/(R cos phi)) dv/dlam - (1/R) du/dphi + u tan(phi)/R, [1/с].

    dv/dlam -- по каждому широтному ряду (dx_row = R cos(phi) dlam, точная
    метрика ряда); du/dphi -- по широте (dy = R dphi)."""
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    dphi = float(lat[1] - lat[0])
    out = np.zeros_like(u)
    y = R_EARTH * lat
    for iy in range(u.shape[1]):
        x_row = R_EARTH * math.cos(lat[iy]) * lon            # равномерный ряд
        dvdx = np.gradient(v[:, iy, :], x_row, axis=1)
        out[:, iy, :] = dvdx
    dudy = np.gradient(u, y, axis=1)
    out -= dudy
    out += (u * np.tan(lat)[None, :, None]) / R_EARTH
    return out


# ── локальная касательная проекция ──────────────────────────────────────────
def local_patch(field: FieldSet, zeta: np.ndarray, t: int,
                lat0: float, lon0: float) -> Tuple[np.ndarray, float, Tuple[float, float]]:
    """Вырезка zeta на касательной плоскости (dx = dy = 150 км, билинейно).

    Широта в реанализе УБЫВАЕТ (80 -> 25), поэтому индексы окна сортируются
    по возрастанию координат; пятно обязано лежать ВНУТРИ вырезки
    (покрытие [−half; +half] по обеим осям), иначе -- честный отказ.
    Возвращает (zeta_patch [dx, dy в метрах], dx, (lat0, lon0))."""
    n = INSTRUMENT["patch_cells"]
    dx = INSTRUMENT["patch_dx_km"] * 1e3
    half = dx * (n - 1) / 2.0
    lat = field.lat; lon = field.lon
    jy = int(np.argmin(np.abs(lat - lat0)))
    jx = int(np.argmin(np.abs(lon - lon0)))
    d_lat_m = R_EARTH * math.radians(abs(float(lat[1] - lat[0])))
    d_lon_m = (R_EARTH * math.cos(math.radians(lat0))
               * math.radians(abs(float(lon[1] - lon[0]))))
    hy = max(2, int(math.ceil(half / d_lat_m)) + 1)
    hx = max(2, int(math.ceil(half / d_lon_m)) + 1)
    iy0, iy1 = max(0, jy - hy), min(len(lat), jy + hy + 1)
    ix0, ix1 = max(0, jx - hx), min(len(lon), jx + hx + 1)
    idx_y = np.arange(iy0, iy1)
    idx_x = np.arange(ix0, ix1)
    if len(idx_y) < 2 or len(idx_x) < 2:
        raise ValueError("пятно вышел за пределы вырезки")
    if lat[idx_y[0]] > lat[idx_y[-1]]:                       # широта убывает -> переворот
        idx_y = idx_y[::-1]
    if lon[idx_x[0]] > lon[idx_x[-1]]:                       # долгота убывает -> переворот
        idx_x = idx_x[::-1]
    yy = (np.asarray(lat)[idx_y] - lat0) * R_EARTH * math.pi / 180.0
    xx = ((np.asarray(lon)[idx_x] - lon0) * R_EARTH
          * math.cos(math.radians(lat0)) * math.pi / 180.0)
    if yy[0] > -half or yy[-1] < half or xx[0] > -half or xx[-1] < half:
        raise ValueError("пятно вышел за пределы вырезки")
    z = zeta[t][np.ix_(idx_y, idx_x)]
    gx = np.linspace(-half, half, n)
    gy = np.linspace(-half, half, n)
    out = np.empty((n, n))
    for a, gyv in enumerate(gy):
        wy = np.clip((gyv - yy[0]) / (yy[-1] - yy[0]), 0, 1) * (len(yy) - 1)
        i0 = int(wy); w = wy - i0
        row = z[i0] * (1 - w) + z[min(i0 + 1, len(yy) - 1)] * w
        for b in range(n):
            wx = np.clip((gx[b] - xx[0]) / (xx[-1] - xx[0]), 0, 1) * (len(xx) - 1)
            j0 = int(wx); w2 = wx - j0
            out[a, b] = row[j0] * (1 - w2) + row[min(j0 + 1, len(xx) - 1)] * w2
    return out, dx, (lat0, lon0)


def _detect_at(field: FieldSet, zeta_all: np.ndarray, t: int,
               lat0: float, lon0: float) -> TrackStep:
    """Одна детекция в заданном центре (внутренняя, без перебора)."""
    try:
        zp, dx, _ = local_patch(field, zeta_all, t, lat0, lon0)
        res = detect.detect_triad(
            detect.Snapshot(zp, dx, dx, field.level_hpa),
            sigma_cells=INSTRUMENT["sigma_cells"],
            rel_thresh=INSTRUMENT["rel_thresh"],
            min_sep_cells=INSTRUMENT["min_sep_cells"],
            r_int_frac=INSTRUMENT["r_int_frac"])
    except Exception as e:
        return TrackStep(t, False, None, lat0, lon0, str(e))
    if not res.ok:
        return TrackStep(t, False, None, lat0, lon0, res.reason)
    st = res.state
    # координаты детектора отсчитываются от УГЛА пятна (ix*dx, iy*dy);
    # касательная плоскость центрирована в (lat0, lon0) -> вычитаем полуразмер
    half = INSTRUMENT["patch_dx_km"] * 1e3 * (INSTRUMENT["patch_cells"] - 1) / 2.0
    st.xy = st.xy - np.array([half, half])
    cos0 = math.cos(math.radians(lat0))
    st.meta["lat0"] = lat0
    st.meta["lon0"] = lon0
    st.meta["lat_triad"] = (lat0 + st.xy[:, 1] / R_EARTH * 180 / math.pi).tolist()
    st.meta["lon_triad"] = (lon0 + st.xy[:, 0] / R_EARTH / cos0 * 180 / math.pi).tolist()
    return TrackStep(t, True, st, lat0, lon0)


# ── детекция и отслеживание триад ───────────────────────────────────────────
@dataclass
class TrackStep:
    t: int
    ok: bool
    state: Optional[TriadState] = None
    lat0: float = 0.0
    lon0: float = 0.0
    reason: str = ""


def _extrema_descending(zsm: np.ndarray, max_n: int = 8):
    """Координаты до max_n локальных максимумов |zeta| по убыванию величины."""
    mag = np.abs(zsm)
    cand = np.argwhere(detect._local_maxima(mag))
    order = np.argsort([-mag[tuple(c)] for c in cand])
    return [tuple(map(int, cand[i])) for i in order[:max_n]]


def vorticity_anomaly(field: FieldSet) -> np.ndarray:
    """Синоптическая аномалия завихренности (band-pass): zeta(σ=1.5) − zeta(σ=8).

    Фон (крупномасштабный поток и монопольные блокинги, σ=8 ~ 1200 км) вычитается:
    дисковые циркуляции триад тогда характеризуют ПЕРТУРБАЦИЮ, а не фон.
    Сглаживание применяется по каждому временному срезу отдельно (2D-ядро).
    Перерегистрировано до первого записанного прогона (черновик: eg до −44 --
    циркуляции были фон-доминированы, см. HISTORY.md п. 5д)."""
    raw = vorticity_spherical(field.u, field.v, field.lat, field.lon)
    s1 = INSTRUMENT["anomaly_sigma"][0]
    s2 = INSTRUMENT["anomaly_sigma"][1]
    out = np.empty_like(raw)
    for t in range(raw.shape[0]):
        out[t] = (detect.gaussian_smooth(raw[t], s1)
                  - detect.gaussian_smooth(raw[t], s2))
    return out


def _clamp_center(field: FieldSet, lat0: float, lon0: float) -> Tuple[float, float]:
    """Прижимает центр пятна к внутренней области вырезки: пятно обязано
    помещаться целиком ПОСЛЕ привязки к ближайшему узлу сетки (запас -- одна
    ячейка сетки с каждой стороны; правило tracking, заявлено в INSTRUMENT)."""
    half = INSTRUMENT["patch_dx_km"] * 1e3 * (INSTRUMENT["patch_cells"] - 1) / 2.0
    cell_lat = R_EARTH * math.radians(abs(float(field.lat[1] - field.lat[0])))
    lat_lo, lat_hi = float(field.lat[-1]), float(field.lat[0])
    if lat_lo > lat_hi:
        lat_lo, lat_hi = lat_hi, lat_lo
    lat_c = min(max(lat0, lat_lo + (half + cell_lat) / (R_EARTH * math.pi / 180.0)),
                lat_hi - (half + cell_lat) / (R_EARTH * math.pi / 180.0))
    # долгота: запас считается на ШИРОТЕ центра (после клампинга широты)
    cell_lon = (R_EARTH * math.cos(math.radians(lat_c))
                * math.radians(abs(float(field.lon[1] - field.lon[0]))))
    d_lon = (half + cell_lon) / (R_EARTH * math.cos(math.radians(lat_c))
                                 * math.pi / 180.0)
    lon_lo, lon_hi = float(field.lon[0]), float(field.lon[-1])
    if lon_lo > lon_hi:
        lon_lo, lon_hi = lon_hi, lon_lo
    lon_c = min(max(lon0, lon_lo + d_lon), lon_hi - d_lon)
    return lat_c, lon_c


def track_series(field: FieldSet, t_indices: Optional[List[int]] = None,
                 mode: str = "strongest_triad") -> List[TrackStep]:
    """Отслеживание триад по ряду (два заявленных режима).

    * 'strongest_triad' (E02): пятно центрируется на сильнейших локальных
      максимумах |zeta| среза (до INSTRUMENT['max_centers']), берётся первый
      центр, где детектор находит НЕВЫРОЖДЕННУЮ триаду -- «сильнейшая триада
      среза»;
    * 'advective' (E03): сопровождение ОДНОЙ системы -- центр каждого среза
      равен центроиду триады предыдущего среза (инерционный tracking); центр
      прижимается к внутренней области вырезки (_clamp_center), при отказе
      детекции центр сохраняется, отказ считается в ok_frac."""
    zeta_all = vorticity_anomaly(field)          # синоптическая аномалия (band-pass)
    steps: List[TrackStep] = []
    ts = t_indices if t_indices is not None else list(range(field.nt))
    prev_centroid = None
    for t in ts:
        zsm = zeta_all[t]                        # уже сглажено band-pass-ом
        if mode == "advective":
            if prev_centroid is None:
                iy, ix = np.unravel_index(int(np.argmax(np.abs(zsm))), zsm.shape)
                c_lat, c_lon = _clamp_center(field, float(field.lat[iy]),
                                             float(field.lon[ix]))
            else:
                c_lat, c_lon = prev_centroid
            step = _detect_at(field, zeta_all, t, c_lat, c_lon)
            if not step.ok and prev_centroid is None:
                # старт в краевом максимуме: повтор после клампинга уже сделан;
                # ещё одна попытка со сдвигом к центру домена
                c_lat2, c_lon2 = _clamp_center(
                    field, float(np.mean([lat0_ for lat0_ in (c_lat, float(field.lat.mean()))])),
                    float(np.mean([lon0_ for lon0_ in (c_lon, float(field.lon.mean()))])))
                step = _detect_at(field, zeta_all, t, c_lat2, c_lon2)
            if step.ok:
                prev_centroid = _clamp_center(
                    field, float(np.mean(step.state.meta["lat_triad"])),
                    float(np.mean(step.state.meta["lon_triad"])))
                step.lat0, step.lon0 = prev_centroid
            steps.append(step)
        elif mode == "strongest_triad":
            best = None
            for (iy, ix) in _extrema_descending(zsm, INSTRUMENT["max_centers"]):
                cl = _clamp_center(field, float(field.lat[iy]), float(field.lon[ix]))
                step = _detect_at(field, zeta_all, t, cl[0], cl[1])
                if step.ok:
                    best = step
                    break
            steps.append(best if best is not None else
                         TrackStep(t, False, None, float(field.lat[0]), float(field.lon[0]),
                                   "нет невырожденной триады ни у одного центра"))
        else:
            raise ValueError(f"неизвестный режим {mode}")
    return steps


# ── эмпирическая качка ──────────────────────────────────────────────────────
def _harmonic_fit(t: np.ndarray, y: np.ndarray, P: float) -> Tuple[float, float, float]:
    """МНК по [1, cos(om t), sin(om t)] -> (mean, amp, R^2)."""
    om = 2 * np.pi / P
    A = np.column_stack([np.ones_like(t), np.cos(om * t), np.sin(om * t)])
    coef, *_ = np.linalg.lstsq(A, np.asarray(y, float), rcond=None)
    pred = A @ coef
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return float(coef[0]), float(np.hypot(coef[1], coef[2])), r2


def breathing_empirical(t_days: np.ndarray, a: np.ndarray, gamma: np.ndarray) -> Dict:
    """Период + качка по реальному ряду: сетка периодов, максимум суммарного R^2.

    Возвращает dict: P (сут), Breathing (source='measured'), r2_a, r2_g, r2_sum,
    sigma_a_rel (остаток гармонической модели стороны относительно среднего)."""
    from .state import fit_breathing
    p_lo, p_hi, p_step = INSTRUMENT["period_grid"]
    best = None
    for P in np.arange(p_lo, p_hi + p_step / 2, p_step):
        ma, amp_a, r2_a = _harmonic_fit(t_days, a, float(P))
        mg, amp_g, r2_g = _harmonic_fit(t_days, gamma, float(P))
        s = r2_a + r2_g
        if best is None or s > best[0]:
            best = (s, float(P), r2_a, r2_g, ma, amp_a)
    s, P, r2_a, r2_g, ma, amp_a = best
    br = fit_breathing(t_days, a, gamma, P)
    sigma_a_rel = float(np.std(a - _harmonic_pred(t_days, a, P)) / np.mean(a))
    return dict(P=P, breathing=br, r2_a=r2_a, r2_g=r2_g, r2_sum=s,
                sigma_a_rel=sigma_a_rel)


def _harmonic_pred(t: np.ndarray, y: np.ndarray, P: float) -> np.ndarray:
    om = 2 * np.pi / P
    A = np.column_stack([np.ones_like(t), np.cos(om * t), np.sin(om * t)])
    return A @ np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


# ── спектр -> eps -> k* -> мост ─────────────────────────────────────────────
def zonal_spectrum(field: FieldSet, t_indices: Optional[List[int]] = None) -> Dict:
    """Зональные 1D спектры u и v по широтным рядам (точная метрика ряда).

    Каждая широтная строка имеет СВОЮ метрику dx = R cos(phi) dlam, поэтому
    её периодограмма интерполируется (log-log) на опорную k-сетку средней
    широты, и только затем усредняется по строкам и срезам.
    P(k) = |X_k|^2 dx / N -- односторонняя периодограмма; KE = (Pu + Pv)/2.
    Возвращает k [1/м], P [м^3/с^2], наклон в заявленной полосе, eps."""
    p_lo = 2 * math.pi / (INSTRUMENT["band_km"][0] * 1e3)
    p_hi = 2 * math.pi / (INSTRUMENT["band_km"][1] * 1e3)
    ts = t_indices if t_indices is not None else list(range(0, field.nt, 8))
    lat = np.deg2rad(field.lat)
    dlam = math.radians(abs(float(field.lon[1] - field.lon[0])))
    n = field.u.shape[2]
    # опорная k-сетка: строка, ближайшая к средней широте
    iy_ref = int(np.argmin(np.abs(field.lat - float(np.mean(field.lat)))))
    dx_ref = R_EARTH * math.cos(lat[iy_ref]) * dlam
    k_ref = 2 * np.pi * np.arange(1, n // 2 + 1) / (n * dx_ref)
    band = (k_ref >= p_lo) & (k_ref <= p_hi)
    if band.sum() < 4:
        raise ValueError("в заявленной полосе меньше 4 бинов -- увеличьте вырезку")
    acc = np.zeros(int(band.sum()))
    n_acc = 0
    for t in ts:
        for iy in range(len(field.lat)):
            dx_row = R_EARTH * math.cos(lat[iy]) * dlam
            k_row = 2 * np.pi * np.arange(1, n // 2 + 1) / (n * dx_row)
            P_row = np.zeros_like(k_row)
            for arr in (field.u[t, iy], field.v[t, iy]):
                x = np.asarray(arr, float) - np.mean(arr)
                X = np.fft.rfft(x)
                P_row += (np.abs(X[1:n // 2 + 1]) ** 2) * dx_row / (n * n) * 2.0
            P_row *= 0.5                                   # KE = (Pu + Pv)/2
            m = (k_row >= p_lo) & (k_row <= p_hi)
            if m.sum() < 4:
                continue
            acc += np.exp(np.interp(np.log(k_ref[band]), np.log(k_row[m]),
                                    np.log(P_row[m])))
            n_acc += 1
    if n_acc == 0:
        raise ValueError("спектр не построился: пустая выборка")
    P = acc / n_acc
    kk = k_ref[band]
    slope, _ = np.polyfit(np.log(kk), np.log(P), 1)
    # K41-оценка eps: eps = ((P k^(5/3)) / C_K)^(3/2), геометрическое среднее
    eps_pts = (P * kk ** (5.0 / 3.0) / C_KOL) ** 1.5
    eps = float(np.exp(np.mean(np.log(eps_pts))))
    return dict(k=kk, P=P, slope=float(slope), eps=eps,
                n_snap=len(ts), n_rows=n_acc)


def barrier_from_eps(eps: float, nu: float = NU_AIR) -> Dict:
    """Мост «снимок -> k*»: k* = xi* eps^(1/4) nu^(-3/4); kolmogorov eta; Пи-фракция."""
    kstar = laws.pao_barrier(eps, nu)
    eta = laws.kolmogorov_scale(eps, nu)
    return dict(kstar=kstar, eta_m=eta, xi_star=laws.XI_STAR, nu=nu, eps=eps)


def phi_fraction(k_a: float, kstar: float) -> float:
    """Ф(k_a) = Pi(k_a)/Pi_max in [0;1] -- доля максимальной «покупаемой»
    предсказуемости на собственном масштабе триады (новый мост, provisional)."""
    return laws.phi_fraction(k_a, kstar)


# ── полный эмпирический конвейер одного уровня ───────────────────────────────
def coherent_episodes(steps: List[TrackStep]) -> List[List[TrackStep]]:
    """Делит серию сопровождения на когерентные эпизоды: consecutive OK-срезы,
    между которыми скачок центроида <= INSTRUMENT['coherence_step_km'] за 6 ч.
    Скачок больше -- смена системы, эпизод закрыт (правило заявлено до прогона)."""
    eps: List[List[TrackStep]] = []
    cur: List[TrackStep] = []
    prev_ok = None
    for s in steps:
        if not s.ok:
            if cur:
                eps.append(cur); cur = []
            prev_ok = None
            continue
        if prev_ok is not None:
            lat_prev = float(np.mean(prev_ok.state.meta["lat_triad"]))
            lon_prev = float(np.mean(prev_ok.state.meta["lon_triad"]))
            lat_c = float(np.mean(s.state.meta["lat_triad"]))
            lon_c = float(np.mean(s.state.meta["lon_triad"]))
            jump = _haversine_km(lat_prev, lon_prev, lat_c, lon_c)
            if jump > INSTRUMENT["coherence_step_km"]:
                eps.append(cur); cur = []
        cur.append(s)
        prev_ok = s
    if cur:
        eps.append(cur)
    return eps


def level_pipeline(d: Optional[str], level_hpa: float,
                   max_series: int = 488) -> Dict:
    """Все шаги на реальных данных одного уровня.

    Режимы (заявлены): 'strongest_triad' -- детекционная статистика среза
    (E02); 'advective' -- сопровождение с правилом когерентности: серия
    делится на эпизоды (скачок центроида > 900 км/6ч = смена системы), для
    качки берётся ДЛИННЕЙШИЙ эпизод (одна система, не смешение).
    max_series=488 -- полный ряд осени 2023; сетка периодов 3..40 сут
    требует окна >= 40 сут."""
    from . import chain
    fld = load_fields(d, level_hpa)
    ts = list(range(min(fld.nt, max_series)))
    pop = track_series(fld, ts, mode="strongest_triad")
    trk = track_series(fld, ts, mode="advective")
    ok_trk = [s for s in trk if s.ok]
    eps = coherent_episodes(trk)
    eps_long = [e for e in eps if len(e) >= INSTRUMENT["min_track_points"]]
    if not eps_long:
        lens = sorted((len(e) for e in eps), reverse=True)[:5]
        raise ValueError(
            f"сопровождение: ни одного когерентного эпизода >= "
            f"{INSTRUMENT['min_track_points']} срезов; длины эпизодов {lens}; "
            f"всего OK {len(ok_trk)}/{len(trk)}")
    episode = max(eps_long, key=len)
    # фильтр эпизода (заявлен): только синоптические невырожденные триады --
    # иначе МНК-качка взрывается на микротриадах (черновик: ea = -31, HISTORY 5е)
    a_lo, a_hi = INSTRUMENT["a_km_band"]
    kept = [s for s in episode
            if (not s.state.is_degenerate) and a_lo * 1e3 <= s.state.a <= a_hi * 1e3]
    if len(kept) < INSTRUMENT["min_track_points"]:
        raise ValueError(
            f"длиннейший эпизод ({len(episode)} срезов) после фильтра синоптического "
            f"масштаба [{a_lo:.0f}; {a_hi:.0f}] км дал {len(kept)} состояний < "
            f"{INSTRUMENT['min_track_points']}")
    episode = kept
    pop_ok = sum(1 for s in pop if s.ok)
    t = np.array([float(s.t) / 4.0 for s in episode])            # 4 среза/сут -> сутки
    a = np.array([s.state.a for s in episode])
    G = np.array([s.state.gamma_tot for s in episode])
    fit = breathing_empirical(t, a, G)
    br = fit["breathing"]
    sigma_a_rel = fit["sigma_a_rel"]           # эмпирическая сигма стороны (для J)
    st0 = episode[len(episode) // 2].state     # репрезентативное состояние системы
    r = chain.evaluate(st0, br, sigma_a_rel)
    return dict(level_hpa=level_hpa, n_ok=len(ok_trk), n_total=len(trk),
                pop_ok=pop_ok, pop_total=len(pop),
                n_episodes=len(eps), episode_len=len(episode),
                episode_t0=float(t[0]), episode_t1=float(t[-1]),
                a_mean=float(np.mean(a)), gamma_mean=float(np.mean(G)),
                period_d=fit["P"], r2_a=fit["r2_a"], r2_g=fit["r2_g"],
                breathing=br, sigma_a_rel=sigma_a_rel,
                chain=r, state=st0, t=t, a=a, G=G, field=fld,
                steps_pop=pop, steps_trk=trk)


# ── метки для ML: IBTrACS v04 (адаптер, честный отказ без файла) ────────────
def ibtracs_labels(csv_path: Optional[str], steps: List[TrackStep],
                   radius_km: float = 300.0) -> Optional[List[str]]:
    """Метки «cyclone»/«none» для детекций по трекам IBTrACS v04 (NOAA).

    csv_path -- файл IBTrACS (например, ibtracs.last3years.list.v04r01.csv);
    сопоставление: тот же срез времени (4 среза/сут = шаг 6 ч) и центр триады
    в радиусе radius_km от точки трека. Без файла возвращает None -- честный
    отказ: меток нет, ML-гейт остаётся проводкой (L11, SYNTHETIC)."""
    if csv_path is None or not os.path.isfile(csv_path):
        return None
    import csv as _csv
    pts = []
    with open(csv_path, encoding="utf-8", errors="ignore") as fh:
        rd = _csv.DictReader(fh)
        for row in rd:
            try:
                lat = float(row["LAT"]); lon = float(row["LON"])
                sid = row["SID"]; iso = row["ISO_TIME"]
            except Exception:
                continue
            pts.append((iso, sid, lat, lon))
    if not pts:
        return None
    out = []
    for s in steps:
        lab = "none"
        if s.ok and s.state is not None:
            la0 = float(np.mean(s.state.meta.get("lat_triad", [s.lat0])))
            lo0 = float(np.mean(s.state.meta.get("lon_triad", [s.lon0])))
            day_s = s.t / 4.0
            for iso, sid, la, lo in pts:
                dd = (_iso_day_diff(iso, day_s))
                if dd is None or dd > 0.13:                    # окно +-3 ч
                    continue
                if _haversine_km(la0, lo0, la, lo) <= radius_km:
                    lab = f"cyclone:{sid}"
                    break
        out.append(lab)
    return out


def _iso_day_diff(iso_time: str, day_float: float) -> Optional[float]:
    """Разность (сутки) между ISO-временем IBTrACS и t среза (в сутках от начала)."""
    try:
        import datetime as _dt
        base = _dt.datetime(2023, 9, 1)                        # начало окна вырезки
        ts = iso_time.replace("Z", "").replace("T", " ")[:19]
        t = _dt.datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        return (t - base).total_seconds() / 86400.0 - day_float
    except Exception:
        return None


def _haversine_km(la1, lo1, la2, lo2) -> float:
    la1, la2 = math.radians(la1), math.radians(la2)
    dla = la2 - la1
    dlo = math.radians(lo2 - lo1)
    h = math.sin(dla / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    return 2 * R_EARTH * math.asin(math.sqrt(h)) / 1e3
