<div align="center">

# 💾 `Pulsed_BKM_study/data/`

### **полные траектории 12 прогонов + тайм-серии BKM + (Q,R)/E(k)**

<kbd>7 файлов</kbd> <kbd>449 KB</kbd> <kbd>CSV</kbd> <kbd>JSON</kbd>

[⬆ Pulsed_BKM_study](../README.md)

</div>

---

> Сырьё всех графиков и сенсорной панели: `bkm_multiparam_sweep.json` — полные траектории 12 прогонов; `bkm_taylor_green_timeseries.csv` — повременные ряды Ω, ‖ω‖∞, C_BKM, I_BKM; `v2_pulsed_qr_spectrum.json` — инварианты (Q, R) и спектры; `bkm_unified_results.json` — объединённый реестр P33EN/P34EN с внешними эталонами.

## Инвентарь

| файл | размер | роль |
|---|---:|---|
| [`bkm_multiparam_sweep.csv`](bkm_multiparam_sweep.csv) | 1.7 KB | сводная таблица свипа |
| [`bkm_multiparam_sweep.json`](bkm_multiparam_sweep.json) | 75.0 KB | полные траектории 12 DNS-прогонов (32³) |
| [`bkm_re_scaling_unified.csv`](bkm_re_scaling_unified.csv) | 530 B | скейлинг по Re_λ (16³ → 48³) |
| [`bkm_taylor_green_timeseries.csv`](bkm_taylor_green_timeseries.csv) | 40.0 KB | временные ряды Ω, ‖ω‖∞, C_BKM, I_BKM |
| [`bkm_unified_results.json`](bkm_unified_results.json) | 75.7 KB | объединённый реестр P33EN/P34EN + эталоны |
| [`v2_pulsed_qr_spectrum.json`](v2_pulsed_qr_spectrum.json) | 255.1 KB | инварианты (Q, R) + спектр E(k), версия 2 |
| [`v2_pulsed_summary.csv`](v2_pulsed_summary.csv) | 1.0 KB | сводка v2 — сырьё сенсорной панели deck_bkm |

## Место в атласе

```mermaid
flowchart TD
    A["data/"] --> B["Pulsed_BKM_study"]
    B --> C["Атлас"]
```

---

<div align="center">

[⬆ Pulsed_BKM_study](../README.md) · [⬆⬆ Атлас](../../README.md)

</div>
