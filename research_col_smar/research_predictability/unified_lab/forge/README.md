# forge -- копия кузницы методов P7 (methodforge) внутри unified_lab

Здесь живёт `p7_methodforge.py` -- движок GENA + ROST/MERA/ANTIGRAD-FORGE,
гейты V43..V58 (копия модуля из ../methodforge, байт-в-байт).

ПРИМЕЧАНИЕ ДЛЯ ЭТОЙ ВЕТКИ: сам модуль (96 КБ) не дублируется в git-коммите
этой ветки -- мост `triad_lab.bridges.find_p7()` сначала ищет файл здесь
(`forge/p7_methodforge.py`), а при отсутствии честно падает обратно на
`../methodforge/p7_methodforge.py` (штатное место в репозитории), поэтому
гейт L13 работает в обеих раскладках. Полная самодостаточная копия -- в
архиве unified_lab_v0.3.zip. Чтобы сделать папку полностью автономной:

    cp ../methodforge/p7_methodforge.py forge/
