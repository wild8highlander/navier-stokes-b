# MANIFEST / МАНИФЕСТ — PHASE GYRE ATLAS SUPER ARCHIVE

**820 files / 820 файлов · ~262 MB · bilingual RU/EN.**
Per-file SHA-256 over the whole tree: `SHA256SUMS.txt` in this folder (regenerated for the pushed layout). /
Хеши каждого файла по всему дереву: `SHA256SUMS.txt` в этой папке (перегенерированы под актуальную структуру).

---

## 00_CATALOG / КАТАЛОГ

| File | Size | What it is / Что это |
|---|---:|---|
| `index.html` | ~30 KB | Bilingual visual catalog of the whole archive (RU/EN toggle, embeds the GIF and both videos). Двуязычный визуальный каталог всего архива. |
| `MANIFEST.md` | this file | Bilingual manifest + mapping of the 8 uploaded files. Двуязычный манифест + сопоставление 8 присланных файлов. |
| `SHA256SUMS.txt` | auto | SHA-256 of all 820 files. Хеши всех 820 файлов. |

## 01_CYCLONE_3D_LAB — from / из `cyclone-gyre-atlas-3d-lab.zip` (17 files, byte-exact / байт-в-байт)

3D DNS of a rotating cyclone (`ζ>0`) — anticyclone (`ζ<0`) dipole on an f-plane (Northern Hemisphere); constant (`const_bkm`) vs pulsed (`pulsed_bkm`) BKM phase-gyroscope brake; pseudospectral Navier–Stokes, grid 32³, 2/3-dealiasing, RK2-Heun.
3D DNS вращающегося диполя циклон (`ζ>0`) — антициклон (`ζ<0`) на f-плоскости; постоянный (`const_bkm`) и импульсный (`pulsed_bkm`) тормоз фазового гироскопа БКМ; псевдоспектральная схема, сетка 32³, 2/3-деалиасинг, RK2-Heun.

Key numbers / Ключевые числа: `I_BKM` suppressed −53…−59% by `const_bkm` (cost `R_ε = 10.8–12.5×`); `pulsed_bkm` −30…−38% at `R_ε = 7.5–8.6×`.

| File | Size | RU | EN |
|---|---:|---|---|
| `README.md` | 5 KB | `README.ru.md` ✔ | ✔ |
| `src/simulate_dns.py` · `dns_solver.js` · `lab3d_engine.js` · `forecast.js` · `lab3d_template.html` · `make_figures.py` · `render_video.py` · `build_lab_3d.py` · `verify_lab_3d.py` | — | code / код | — |
| `data/dns_metrics.csv` · `dns_summary.json` · `snapshots_ro06.npz` | 1.8 KB · 1.3 MB · 37.0 MB | data / данные | — |
| `figures/fig1–fig4 *.png` | 0.16–0.25 MB | 4 figures / 4 графика | — |
| `lab_3d/index.html` | 251 KB | ✔ (WebGL2 volume lab + the archive forecast layer) | `lab_3d/index_EN.html` ✔ |
| `reports/cyclone_report.html` | 16 KB | ✔ | `reports/cyclone_report_EN.html` ✔ |
| `cyclone_anticyclone_dns_3d.mp4` | 1.0 MB | video 1280×720, 20 fps | — |

## 02_V2_PULSED_BKM_STUDY — from / из `phase-gyre-atlas-v2-pulsed-3d.zip` (29 files, byte-exact / байт-в-байт)

Extended BKM study: phase-gyre operator `B_θ[u]`, `b = 1/(4π+2√3) = 0.062381`, `θ_b = arcsin b = 3.5765°`; Taylor–Green DNS at `Re = 500/1000/1600`; multiparameter sweep, enstrophy, Ashurst alignment, QR-spectrum; pulsed brake window `t* ∈ [0.75, 2.15]`.
Расширенное BKM-исследование: оператор фазовой гиры `B_θ[u]`, `b = 1/(4π+2√3) = 0.062381`, `θ_b = arcsin b = 3.5765°`; DNS Тейлора–Грина при `Re = 500/1000/1600`; многопараметрический прогон, энстрофия, выравнивание Ашурста, QR-спектр; импульсное окно тормоза `t* ∈ [0.75, 2.15]`.

| File | Size | RU | EN |
|---|---:|---|---|
| `README.md` | 9 KB | `README.ru.md` ✔ | ✔ |
| `src/run_bkm_empirical_study.py` · `run_bkm_sweep.py` · `run_v2_pulsed_qr_spectrum.py` · `generate_figures.py` · `render_v2_video_and_fig.py` · `protocolith_plate07_creative_atlas.py` · `build_forecast_dataset.py` · `backtest_forecast.py` · `backtest_forecast.js` · `verify_tg_lab.js` | — | code / код | — |
| `data/bkm_taylor_green_timeseries.csv` · `bkm_multiparam_sweep.*` · `bkm_unified_results.json` · `v2_pulsed_qr_spectrum.json` · `v2_pulsed_summary.csv` · `bkm_re_scaling_unified.csv` · `forecast_dataset.json` · `forecast_backtest.json` | — | data / данные | — |
| `figures/fig1–fig4 *.png` | 0.12–0.29 MB | 4 figures / 4 графика | — |
| `lab_3d/index.html` | 205 KB | ✔ (rebuilt on the shared WebGL2 engine, live Taylor–Green DNS + the forecast layer) | `lab_3d/index_EN.html` ✔ |
| `reports/bkm-phase-gyre-report.html` | 27 KB | ✔ | `reports/bkm-phase-gyre-report_EN.html` ✔ |
| `video/vortex_gyre_dns_3d.mp4` | 1.6 MB | video | — |

## 03_PHASES_P33EN_P34EN — from / из `phase-gyre-atlas-P33EN-P34EN.zip` (15 files, byte-exact / байт-в-байт)

| Plate | Content / Содержимое | RU | EN |
|---|---|---|---|
| `P33EN/` | `protocolith_plate06_proj_delta.py`, graphics summary PNG+SVG, `proj-lamb-delta.protocol.json`, SHA256SUMS | `README.ru.md` ✔ | `README.md` ✔ |
| `P34EN/` | `protocolith_plate07_creative_atlas.py`, graphics summary PNG+SVG, `creative-atlas-p34en.protocol.json`, SHA256SUMS | `README.ru.md` ✔ | `README.md` ✔ |
| `phase-gyre-atlas-P33-P34-3D-trailer.mp4` | 4.5 MB | 3D trailer / 3D-трейлер | — |

## 04_STANDALONE_MEDIA — the 8 uploaded files / 8 присланных файлов

| Original upload / Присланный файл | Archive file / Файл в архиве | Size | RU | EN |
|---|---|---:|---|---|
| `1797653831827.gif` | `1797653831827.gif` | 2.6 MB | cover art: two counter-rotating helical vortices in a glass tank — cyclone (blue) vs anticyclone (amber) · обложка: два противовращающихся спиральных вихря в стеклянном баке | — |
| `cyclone-gyre-atlas-3d-lab.zip` | → expanded → `01_CYCLONE_3D_LAB/` | 40 MB | — | — |
| `phase-gyre-atlas-v2-pulsed-3d.zip` | → expanded → `02_V2_PULSED_BKM_STUDY/` | 2.5 MB | — | — |
| `phase-gyre-atlas-P33EN-P34EN.zip` | → expanded → `03_PHASES_P33EN_P34EN/` | 5.5 MB | — | — |
| `cyclone_anticyclone_dns_3d.mp4` | `cyclone_anticyclone_dns_3d.mp4` | 1.0 MB | DNS video / DNS-видео | — |
| `vortex_gyre_dns_3d.mp4` | `vortex_gyre_dns_3d.mp4` | 1.6 MB | DNS video / DNS-видео | — |
| `3D Лаборатория_ Циклон — Антициклон & Фазовый гироскоп (BKM).html` | `lab3d_cyclone_anticyclone_BKM_RU.html` | 251 KB | ✔ | `lab3d_cyclone_anticyclone_BKM_EN.html` ✔ |
| — | `lab3d_taylor_green_BKM_RU.html` | 205 KB | ✔ (the Taylor–Green laboratory, same engine) | `lab3d_taylor_green_BKM_EN.html` ✔ |
| `Циклон и антициклон_ 3D DNS с фазовым гироскопом БКМ.html` | `report_cyclone_dns_BKM_RU.html` | 16 KB | ✔ | `report_cyclone_dns_BKM_EN.html` ✔ |

Note / Примечание: the standalone laboratory files are byte-identical to their sources — `04_STANDALONE_MEDIA/lab3d_cyclone_anticyclone_BKM_RU.html` = `01_CYCLONE_3D_LAB/lab_3d/index.html` and `lab3d_cyclone_anticyclone_BKM_EN.html` = `01_CYCLONE_3D_LAB/lab_3d/index_EN.html`; the standalone report stays content-identical to `01_CYCLONE_3D_LAB/reports/cyclone_report.html` (differ only by a trailing newline); all copies are kept verbatim. The 3-D laboratory was rebuilt as a WebGL2 volume renderer driven by the live 32³ DNS and gained the archive-backed forecast layer (surrogate / scaling law / Q–R guard); the Taylor–Green laboratory was rebuilt on the same engine. The EN twins are translations of the same content. / Два автономных русских HTML совпадают по содержанию с файлами внутри секции 01 (различие — только завершающий перевод строки); обе копии сохранены как есть.

## 05_REAL_GYRE_RESEARCH — real-data BKM package / пакет BKM на реальных данных

Built from real empirical datasets / Построено на реальных эмпирических данных: HURDAT2 (1851–2025), IBTrACS (2024–2026), NDBC buoys / буи, NCEP/NCAR Reanalysis-2 SLP (1948–2025).

| File | RU | EN |
|---|---|---|
| `README.md` / `README.ru.md` | ✔ | ✔ |
| `docs/METHODOLOGY_RU.md` / `docs/METHODOLOGY_EN.md` | ✔ | ✔ |
| `docs/RU/P35/` · `docs/EN/P35EN/` | ✔ | ✔ |
| `DATA_SOURCES.md` — all source URLs / все источники | bilingual / двуязычный | |
| `data/` — storm BKM table, buoy series, SLP field peaks (BERYL/IDA/HELENE), ledgers 175y + 78y | data / данные | |
| `graphics/` — 14 plates (7 scenes × RU/EN) | figures / графики | |
| `results/real-gyre.protocol.json` + `SHA256SUMS.txt` | pinned protocol / закреплённый протокол | |
| `src/` — `fetch_realdata.py`, `real_gyre.py`, `run_all.py`, `make_figures.py`, `build_lab_3d.py`, `build_protocol.py`, `pack_zip.py` | code / код | |
| `lab_3d/index.html` | bilingual 3D lab / двуязычная 3D-лаборатория | |

---

## 6 · ДОПОЛНЕНИЯ АТЛАСА / ATLAS ADDITIONS

The RU twins of Plates Ⅵ–Ⅶ, the visual-suite parity, the sensor decks, the bilingual front doors
and the per-folder README network (every `code/ · graphics/ · results/ · animations/ · renders/`
folder of all 14 plates carries its own illustrated README with a file inventory).

Русские тезки пластин Ⅵ–Ⅶ, паритет визуального комплекта, сенсорные панели, двуязычные front-door
и сеть README: каждая вложенная папка всех 14 пластин несёт собственный README с инвентарём файлов.

| Addition / Добавление | RU | EN |
|---|---|---|
| `../Phases/RU/P33/` — the RU twin of Plate Ⅵ: `README.ru.md` (front door), `results/33_proj_lamb_delta_ru.md` + EN mirror, `p33c` protocol (byte-identical to EN), RU figure/packs/3 GIF animations, 2 renders, `research_no33_proj_lamb_delta_ru.docx/.pdf` | ✔ | ✔ |
| `../Phases/RU/P34/` — the RU twin of Plate Ⅶ: `README.ru.md`, `results/34_creative_atlas_ru.md` + EN mirror, `p34d` protocol (byte-identical), RU figure/packs/3 GIF animations, 2 renders, `research_no34_creative_atlas_ru.docx/.pdf` | ✔ | ✔ |
| `../Phases/EN/P33EN/` + `P34EN/` parity additions: `pack-*_en{A,B}.{png,svg}`, `animations/*_en.gif` (3+3), `renders/*.png` (2+2), `visualpack_*` + `animator_*` generators | — | ✔ |
| `../brand/sensors/deck_{phases,cyclone,gyre,bkm}_{ru,en}.png` — the sensor decks (control-room gauges drawn only from the pinned data) | ✔ | ✔ |
| `../README.ru.md` — the RU twin of the root README (all 11 sections) | ✔ | — |
| `../Catalog/README.md` · `../brand/README.md` · `../media/README.md` — bilingual front doors for the folders that had none | ✔ | ✔ |
| Root `README.md` + `MANIFEST.md` + `../Phases/README.md` cover Plates Ⅵ–Ⅷ, the 74-gate ledger and the unified `Phases/` layout (cross-references resolve) | ✔ | ✔ |

Honesty note / Примечание о честности: no pinned protocol, figure or number was altered.
The two new protocols appear byte-identically in four places (EN + RU twins + the archive anchors in
`../GYRE_Research/data/archive_anchor/`). Ни один закреплённый протокол, график или число не изменены;
оба новых протокола байт-идентичны во всех четырёх местах появления.

---

## 06_IDENTITY_KIT / КИТ ИДЕНТИЧНОСТИ — brand/modules + data charts (added to the pushed layout / добавлено к текущей структуре)

The reference README system of the atlas: one avatar and one banner per module, plate avatars No. 28–No. 35,
and the data charts drawn from the pinned protocol numbers. /
Эталонная README-система атласа: аватар и баннер на каждый модуль, аватары пластин No. 28–No. 35
и графики, построенные из закреплённых чисел протоколов.

| File | Size | What it is / Что это |
|---|---:|---|
| `brand/modules/<module>-avatar.svg` ×16 | ~2–4 KB each | square animated module avatars (512×512, SMIL gyre spiral) / квадратные анимированные аватары модулей |
| `brand/modules/<module>-header.svg` ×16 | ~3–5 KB each | wide animated module banners (1200×200) / широкие анимированные баннеры модулей |
| `brand/modules/plate-28…35-avatar.svg` ×8 | ~3 KB each | animated plate avatars / анимированные аватары пластин |
| `brand/modules/README.md` | the kit catalog | the full inventory + gallery of all 40 SVGs / полный инвентарь и галерея всех 40 SVG |
| `audit/assets/gate-ledger.svg` | data chart | the pinned gate ledger, protocol by protocol / реестр ворот по протоколам |
| `audit/assets/README.md` | chart catalog | provenance: counted from the protocol JSONs / происхождение: посчитано из JSON протоколов |
| `phase-gyre-py-julia/assets/benchmarks-32.svg` | data chart | the 32³ parity baseline per engine / базовый паритет 32³ по движкам |
| `phase-gyre-py-julia/assets/scaling.svg` | data chart | ms/step vs N — rFFT vs full FFTN / масштабирование по сетке |
| `phase-gyre-py-julia/assets/accuracy.svg` | data chart | budget residual per scheme / невязка бюджета по схемам |
| `phase-gyre-py-julia/assets/README.md` | chart catalog | provenance: BENCHMARKS.md numbers / происхождение: числа BENCHMARKS.md |
| `Cyclone_3D_lab/figures/cyclone-bkm-cost.svg` | data chart | I_BKM suppression and R_ε cost per regime / подавление I_BKM и цена R_ε по режимам |
| `Pulsed_BKM_study/figures/pulsed-sweep.svg` | data chart | the Re 500/1000/1600 sweep, pinned deltas / развертка Re с пиннутыми дельтами |
| `GYRE_Research/graphics/gyre-pdi.svg` | data chart | the all-time PDI champions of the 1689-storm ledger / чемпионы PDI реестра из 1689 штормов |

---

## 07_VISUAL_WAVE_2 / ВТОРАЯ ВИЗУАЛЬНАЯ ВОЛНА — the second wave of renders and GIFs

The second editorial visual wave of the atlas: 3-D renders and animations drawn only from the
archived fields and ledgers of the labs. /
Вторая редакционная визуальная волна атласа: 3D-рендеры и анимации, построенные только
из архивных полей и реестров лабораторий.

| File | Size | What it is / Что это |
|---|---:|---|
| `phase-gyre-py-julia/assets/render-dipole-3d.png` | 370 KB | the archived 64³ dipole peak — \|ω\| isosurface / архивный пик диполя 64³ — изоповерхность \|ω\| |
| `phase-gyre-py-julia/assets/render-tg-3d.png` | 507 KB | the archived 32³ Taylor–Green peak (Re 1000, BKM g = 0.5) / архивный пик Тейлора–Грина 32³ |
| `phase-gyre-py-julia/assets/render-forced-3d.png` | 600 KB | the archived 64³ forced stratified + brake peak / архивный пик forced-прогона 64³ |
| `phase-gyre-py-julia/assets/dipole-3d-rotation.gif` | 420 KB | the dipole peak rotating through a full turn / вращение пика диполя |
| `phase-gyre-py-julia/assets/tg-3d-rotation.gif` | 604 KB | the Taylor–Green peak rotating / вращение пика Тейлора–Грина |
| `Cyclone_3D_lab/figures/cyclone-3d-vorticity.png` | 205 KB | the 32³ dipole at `t* = 2.60` / диполь 32³ при `t* = 2.60` |
| `Cyclone_3D_lab/figures/cyclone-evolution.gif` | 779 KB | the 81-snapshot evolution of the dipole / эволюция диполя по 81 снимку |
| `Pulsed_BKM_study/figures/bkm-ledger-race.gif` | 254 KB | `I_BKM(t)` at Re 500 and Re 1600, control vs brake / гонка `I_BKM(t)` |
| `GYRE_Research/graphics/renders_3d/render-storm-globe.png` | 139 KB | the 320-storm atlas on the sphere / глобус 320 штормов |
| `GYRE_Research/graphics/animations/storm-globe-175y.gif` | 555 KB | the storm globe filling over 175 seasons / глобус заполняется за 175 сезонов |
