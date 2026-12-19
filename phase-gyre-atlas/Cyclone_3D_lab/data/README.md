<div align="center">

# 💾 `Cyclone_3D_lab/data/`

### **метрики 9 прогонов DNS: траектории, сводка, 3D-снапшоты**

<kbd>3 файлов</kbd> <kbd>39152 KB</kbd> <kbd>CSV</kbd> <kbd>JSON</kbd> <kbd>NPZ</kbd>

[⬆ Cyclone_3D_lab](../README.md)

</div>

---

> Полные метрики всех девяти прогонов (3 режима Ro × 3 управления): `dns_metrics.csv` — повременные ряды Ω, ‖ω‖∞, I_BKM, R_ε и асимметрии; `dns_summary.json` — финальные реестры и сдвиги против контроля; `snapshots_ro06.npz` — 3D-снапшоты полей для видеорендера. Таблица результатов — в [главном README](../README.md).

## Инвентарь

| файл | размер | роль |
|---|---:|---|
| [`dns_metrics.csv`](dns_metrics.csv) | 1.7 KB | повременные метрики 9 прогонов — сырьё «гонки тормозов» |
| [`dns_summary.json`](dns_summary.json) | 1.2 MB | финальная сводка: Ω_peak, ‖ω‖∞, I_BKM, асимметрия, R_ε |
| [`snapshots_ro06.npz`](snapshots_ro06.npz) | 37.0 MB | 3D-снапшоты режима Ro = 0.60 для рендера видео |

## Место в атласе

```mermaid
flowchart TD
    A["data/"] --> B["Cyclone_3D_lab"]
    B --> C["Атлас"]
```

---

<div align="center">

[⬆ Cyclone_3D_lab](../README.md) · [⬆⬆ Атлас](../../README.md)

</div>
