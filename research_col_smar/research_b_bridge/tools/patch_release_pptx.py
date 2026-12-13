#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_release_pptx.py — add slides for No.20/No.21 (R7 stages 2-3) to the
release decks EN/RU and refresh the colophon statistics to v4.2.

The new slides are cloned from an existing content slide (layout + fonts
inherited); the colophon numbers 98/98, 89/103, 783 files, v4.1 are updated
in place across all text frames.
"""
import copy
import re

from pptx import Presentation
from pptx.util import Inches, Pt

from pathlib import Path

_REL = Path(__file__).resolve().parent.parent / "b_bridge_release"
EN = str(_REL / "presentation_EN" / "B-BRIDGE_presentation_EN.pptx")
RU = str(_REL / "presentation_RU" / "B-BRIDGE_presentation_RU.pptx")

# ------------------------------------------------------------------ EN slides
SLIDE_20_EN = {
    "kicker": "R7 · STAGE 2 · No.20",
    "title": "The Re-targeted calibration: monotone, not first-order",
    "bullets": [
        "Five-point curve P ↦ Re_λ on the same solver: 31.64 → 402.3, 10 → 787.6, 3.33 → 289.4, 1.11 → 253.9, 0.37 → 209.3",
        "Frozen by the nearest-point rule at the registered target Re_λ = 165: P_STAR = 0.37 (log–log residual 0.188 filed vs 0.10)",
        "W-block at the frozen point: Route-B share 0.1207 — inside W5 [0.10, 0.30]",
        "Filed with the diagnosis: C2 (Re_λ 209.34 > [150,180]), W4 (slope −9.62), W4b (C_K 0.111), C3 (P_in/eps = −0.174)",
        "Bitwise determinism: the 60-step rerun reproduces the state with zero difference (D1)",
    ],
    "verdict": "FILED, NOT TUNED AWAY — the map is monotone; the first-order rule does not close the registered bands",
}

SLIDE_21_EN = {
    "kicker": "R7 · STAGE 3 · No.21",
    "title": "Natural forcing: the channel does not open at Re_λ ≈ 209",
    "bullets": [
        "Four literature-anchored profiles on the bitwise-identical No.20 state (T_LO = 21.83): solar (Kopp & Lean 2011), tidal M2 (Munk & Wunsch 1998), wind OU gusts (Garratt 1977; Wieringa 1977), evaporation bursts (Yu 2007; Wang 2002)",
        "Amplitudes are literature-anchored, not re-tuned; mean(m) = 1 by construction (N2); base state bitwise from No.20 (N0)",
        "State robust on all profiles: Re_λ 202–224 (N6); the machinery works — wind std(m) = 0.397 (N7a), dissipation tracks the forcing (N7b)",
        "But the coherence channel does not open: Route-B share 0.028–0.035 against the band [0.10, 0.30] — N4 filed on every profile with the full record",
    ],
    "verdict": "THE REGISTERED R7 OUTCOME — a measured fact of the synthetic protocol; the natural regime at higher Re_λ stays open (R8/R9)",
}

# ------------------------------------------------------------------ RU slides
SLIDE_20_RU = {
    "kicker": "R7 · ЭТАП 2 · №20",
    "title": "Перекалибровка по Re: монотонно, но не первого порядка",
    "bullets": [
        "Пятиточечная кривая P ↦ Re_λ на том же солвере: 31.64 → 402.3, 10 → 787.6, 3.33 → 289.4, 1.11 → 253.9, 0.37 → 209.3",
        "Заморозка правилом ближайшей точки у зарегистрированной цели Re_λ = 165: P_STAR = 0.37 (лог–лог невязка 0.188 зафиксирована против 0.10)",
        "W-блок в замороженной точке: доля маршрута B 0.1207 — внутри W5 [0.10, 0.30]",
        "Зафиксировано с диагнозом: C2 (Re_λ 209.34 > [150,180]), W4 (наклон −9.62), W4b (C_K 0.111), C3 (P_in/eps = −0.174)",
        "Побитовая детерминированность: повтор 60 шагов воспроизводит состояние с нулевой разницей (D1)",
    ],
    "verdict": "ЗАФИКСИРОВАНО, НЕ ПОДПРАВЛЕНО — отображение монотонно; правило первого порядка не закрывает зарегистрированные полосы",
}

SLIDE_21_RU = {
    "kicker": "R7 · ЭТАП 3 · №21",
    "title": "Естественный форсинг: канал не открывается при Re_λ ≈ 209",
    "bullets": [
        "Четыре привязанных к литературе профиля на побитово том же состоянии №20 (T_LO = 21.83): солнце (Kopp & Lean 2011), прилив M2 (Munk & Wunsch 1998), порывы ветра ОУ (Garratt 1977; Wieringa 1977), испарительные всплески (Yu 2007; Wang 2002)",
        "Амплитуды привязаны к литературе, не подстраиваются; среднее m = 1 по построению (N2); базовое состояние побитово от №20 (N0)",
        "Состояние устойчиво на всех профилях: Re_λ 202–224 (N6); механизм работает — ветер std(m) = 0.397 (N7a), диссипация следует форсингу (N7b)",
        "Но канал когерентности не открывается: доля маршрута B 0.028–0.035 против полосы [0.10, 0.30] — N4 зафиксировано на каждом профиле с полной записью",
    ],
    "verdict": "ИТОГ R7 ЗАРЕГИСТРИРОВАН — измеренный факт синтетического протокола; естественный режим при больших Re_λ остаётся открытым (R8/R9)",
}

# Colophon/текст обновления (обе презентации)
TEXT_SUBS = [
    (r"98/98", "125/125"),
    (r"89/103", "125/149"),
    (r"783 files", "845 files"),
    (r"783 файла", "845 файлов"),
    (r"ledger claims recomputed", "ledger claims recomputed (v4.2)"),
    (r"gates, 14 deviations registered with diagnoses",
     "gates, 24 deviations registered with diagnoses (v4.2)"),
    (r"гейтов, 14 зарегистрированных отклонений",
     "гейтов, 24 зарегистрированных отклонения с диагнозами (v4.2)"),
    (r"98/98 ledger claims", "125/125 ledger claims (v4.2)"),
    (r"gates, 14 deviations", "gates, 24 deviations (v4.2)"),
    (r"the SHA-256 manifest, 0 mismatches", "the SHA-256 manifest (845 files), 0 mismatches"),
    (r"манифест SHA-256, 0 расхождений", "манифест SHA-256 (845 файлов), 0 расхождений"),
    (r"v4\.1 · f63f814", "v4.2 · 2026-12-13 · R7 complete"),
    (r"v4\.1", "v4.2"),
]


def clone_slide(prs, proto_idx):
    """Clone a slide: python-pptx has no API; use the XML-level copy."""
    src = prs.slides[proto_idx]
    blank = prs.slide_layouts[0]  # the deck's single DEFAULT layout
    dest = prs.slides.add_slide(blank)
    # copy shapes from source
    for sh in src.shapes:
        el = copy.deepcopy(sh._element)
        dest.shapes._spTree.insert_element_before(el, "p:extLst")
    return dest


def fill_slide(slide, model):
    """Replace texts of the cloned slide: kicker/title/bullets/verdict."""
    texts = [sh for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
    # heuristics from the inspected deck: [1]=kicker-ish small, [2]=title, rest = body/verdict
    if not texts:
        return False
    kicker = texts[0]
    title = texts[1] if len(texts) > 1 else None
    body = texts[2] if len(texts) > 2 else None
    verdict = texts[3] if len(texts) > 3 else None
    if kicker is not None:
        kicker.text_frame.paragraphs[0].runs[0].text = model["kicker"] if kicker.text_frame.paragraphs[0].runs else model["kicker"]
    if title is not None:
        title.text_frame.paragraphs[0].runs[0].text = model["title"] if title.text_frame.paragraphs[0].runs else model["title"]
    if body is not None:
        tf = body.text_frame
        tf.clear()
        for i, b in enumerate(model["bullets"]):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            r = p.add_run()
            r.text = "• " + b
            r.font.size = Pt(13)
    if verdict is not None:
        verdict.text_frame.paragraphs[0].runs[0].text = model["verdict"] if verdict.text_frame.paragraphs[0].runs else model["verdict"]
    return True


def apply_text_subs(prs):
    n = 0
    def frames(shapes):
        for sh in shapes:
            if sh.has_text_frame:
                yield sh.text_frame
            if sh.shape_type == 6:  # group
                yield from frames(sh.shapes)
    def walk(slides):
        for sl in slides:
            yield from frames(sl.shapes)
    for tf in walk(prs.slides):
        for para in tf.paragraphs:
            for run in para.runs:
                t = run.text
                new = t
                for pat, rep in TEXT_SUBS:
                    new = re.sub(pat, rep, new)
                if new != t:
                    run.text = new
                    n += 1
    return n


def move_slide(prs, from_idx, to_idx):
    xml_slides = prs.slides._sldIdLst
    slides = list(xml_slides)
    xml_slides.remove(slides[from_idx])
    xml_slides.insert(to_idx, slides[from_idx])


def _deck_has_r7_slides(prs):
    txt = "\n".join(
        sh.text_frame.text
        for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
    return ("R7 · STAGE 2 · No.20" in txt) or ("R7 · ЭТАП 2 · №20" in txt)


for path, s20, s21 in ((EN, SLIDE_20_EN, SLIDE_21_EN), (RU, SLIDE_20_RU, SLIDE_21_RU)):
    prs = Presentation(path)
    if _deck_has_r7_slides(prs):
        print(f"{path.split('/')[-1]}: R7 stage slides already present — skipped")
        continue
    n = len(prs.slides)
    # proto: S16 (index 15) — the NOT PROVED slide: text-only, no picture
    proto = 15
    d20 = clone_slide(prs, proto)
    fill_slide(d20, s20)
    d21 = clone_slide(prs, proto)
    fill_slide(d21, s21)
    # move the two new slides (currently at the end: idx n = ch20, n+1 = ch21)
    # into positions 16 and 17 (0-based), i.e. right after S16 and before S17-colophon
    move_slide(prs, n, 16)      # ch20 -> position 16
    move_slide(prs, n + 1, 17)  # ch21 -> position 17 (right after ch20)
    subs = apply_text_subs(prs)
    prs.save(path)
    print(f"{path.split('/')[-1]}: slides {n} -> {len(prs.slides)}, colophon subs = {subs}")
