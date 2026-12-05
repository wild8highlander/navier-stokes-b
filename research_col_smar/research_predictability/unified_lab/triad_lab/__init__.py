"""triad_lab -- лаборатория триад, объединённая с forge (unified_lab v0.3):
снимок -> триада -> единая поправка на качку -> стопка по высоте -> ML-остаток,
плюс эмпирический слой: реальный реанализ NCEP/NCAR R2 -> триады -> качка ->
eps -> барьер k* -> доля предсказуемости Ф."""
from . import laws, state, detect, kirchhoff, chain, stack, ml, bridges, gates, sessions   # noqa: F401

__version__ = "0.3.0-unified"
