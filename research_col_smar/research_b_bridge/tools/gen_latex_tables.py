# -*- coding: utf-8 -*-
"""Claim boxes, tables, docx -> tex conversion."""
import re
from gen_latex_rules import esc, mathify

# ----------------------------------------------------------------------
# 3. claim boxes, tables, docx -> tex
# ----------------------------------------------------------------------
BOX_KINDS = [
    ("THEOREM", "thm"), ("ТЕОРЕМА", "thm"),
    ("NUMERICAL RESULT", "res"), ("ЧИСЛЕННЫЙ РЕЗУЛЬТАТ", "res"),
    ("REGISTERED DEVIATION", "dev"), ("ЗАРЕГИСТРИРОВАННОЕ ОТКЛОНЕНИЕ", "dev"),
    ("ЗАРЕГИСТРИРОВАННЫЕ ОТКЛОНЕНИЯ", "dev"),
    ("HYPOTHESIS", "hyp"), ("ГИПОТЕЗА", "hyp"),
    ("ENVIRONMENT QUALIFIER", "qual"), ("КВАЛИФИКАТОР ОКРУЖЕНИЯ", "qual"),
]

BOX_ENV = {"thm": "claimthm", "res": "claimres", "dev": "claimdev",
           "hyp": "claimhyp", "qual": "claimqual"}

TABLE_SPECS = [
    # header signature -> (colspec, size, breakable?)
    # B-1: claims ledger (5 cols, ~99 rows; Expected needs ~0.20 width)
    (("ID", "Label", "Protocol", "Expected", "Tolerance"),
     r"{@{}>{\raggedright\arraybackslash}p{0.16\linewidth}>{}X"
     r">{\raggedright\arraybackslash}p{0.20\linewidth}"
     r">{\raggedright\arraybackslash}p{0.21\linewidth}"
     r">{\raggedright\arraybackslash}p{0.09\linewidth}@{}}",
     "scriptsize", True),
    (("Tag", "File", "Gates", "Gate identifiers", "all_pass"),
     r"{@{}>{\raggedright\arraybackslash}p{0.19\linewidth}"
     r">{\raggedright\arraybackslash}p{0.23\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{0.06\linewidth}@{}}",
     "scriptsize", True),
    (("profile", "literature anchor", "Re"),
     r"{@{}>{\raggedright\arraybackslash}p{0.17\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.09\linewidth}"
     r">{\raggedright\arraybackslash}p{0.15\linewidth}"
     r">{\raggedright\arraybackslash}p{0.11\linewidth}@{}}",
     "scriptsize", False),
    (("Not proved", "What is actually measured", "Source"),
     r"{@{}>{\raggedright\arraybackslash}p{0.30\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.13\linewidth}@{}}",
     "small", False),
    (("Не доказано", "Что измерено на самом деле", "Источник"),
     r"{@{}>{\raggedright\arraybackslash}p{0.30\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.13\linewidth}@{}}",
     "small", False),
    (("№", "Check", "What it catches"),
     r"{@{}p{0.04\linewidth}>{\raggedright\arraybackslash}p{0.30\linewidth}"
     r">{\raggedright\arraybackslash}X@{}}",
     "small", False),
    (("№", "Проверка", "Что ловит"),
     r"{@{}p{0.04\linewidth}>{\raggedright\arraybackslash}p{0.30\linewidth}"
     r">{\raggedright\arraybackslash}X@{}}",
     "small", False),
    (("P_inject", "Re", "status"),
     r"{@{}>{\raggedright\arraybackslash}p{0.14\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.36\linewidth}@{}}",
     "small", False),
]


def table_kind(header, nrows=0):
    sig = tuple(c.split()[0].rstrip('_λλ').strip('№') for c in header)
    ncol = len(header)
    for keys, spec, size, brk in TABLE_SPECS:
        if sig == tuple(k.split()[0].strip('№') for k in keys):
            return spec, size, brk
    flat = " | ".join(header)
    # structural rules (language-independent): 5-col tables are B-1 / C-1 / 21-1
    if ncol == 5:
        if nrows >= 30:
            return TABLE_SPECS[0][1], TABLE_SPECS[0][2], True      # claims ledger
        if nrows >= 12:
            return TABLE_SPECS[1][1], TABLE_SPECS[1][2], True      # protocol registry
        return TABLE_SPECS[2][1], TABLE_SPECS[2][2], False         # natural profiles
    if "literature anchor" in flat or "литературная привязка" in flat:
        return TABLE_SPECS[2][1], TABLE_SPECS[2][2], False
    if "P_inject" in flat or "P\\_inject" in flat:
        return TABLE_SPECS[7][1], TABLE_SPECS[7][2], False
    if "Not proved" in flat or "Не доказано" in flat:
        return TABLE_SPECS[3][1], TABLE_SPECS[3][2], False
    if "Check" in flat or "Проверка" in flat:
        return TABLE_SPECS[5][1], TABLE_SPECS[5][2], False
    if "ID" in flat and "Protocol" in flat:
        return TABLE_SPECS[0][1], TABLE_SPECS[0][2], True
    if "all_pass" in flat or "all\\_pass" in flat:
        return TABLE_SPECS[1][1], TABLE_SPECS[1][2], True
    return None, "small", False


def fmt_box(cell_text):
    """1x1 box table -> tcolorbox. Returns latex or None for the cover."""
    paras = [p.strip() for p in cell_text.split("\n") if p.strip()]
    if not paras:
        return None
    first = paras[0]
    if first.startswith("B   -   B") or first.startswith("B · B"):
        return cover_block(paras)
    kind = "res"
    for prefix, k in BOX_KINDS:
        if first.startswith(prefix):
            kind = k
            break
    title = mathify(esc(first))
    body = paras[1:]
    env = BOX_ENV[kind]
    out = [f"\\begin{{{env}}}[{{{title}}}]"]
    if len(body) > 1:
        sub = mathify(esc(body[0]))
        rest = "\n\n".join(mathify(esc(p)) for p in body[1:])
        out.append("\\textit{" + sub + "}\\par\\smallskip")
        out.append(rest)
    elif body:
        out.append(mathify(esc(body[0])))
    out.append(f"\\end{{{env}}}")
    return "\n".join(out)


def cover_block(paras):
    """The decorative cover table -> a clean centered colophon."""
    lines = [r"\begin{center}"]
    for i, p in enumerate(paras):
        t = mathify(esc(p))
        if i == 0:
            lines.append("{\\footnotesize\\bfseries " + t.replace("B   -   B", "B · B").replace("   ", "\\,\\,") + "}\\\\[1.4em]")
        elif i == 1:
            lines.append("{\\LARGE\\bfseries " + t + "}\\\\[0.9em]")
        elif i == 2:
            lines.append("{\\large " + t + "}\\\\[0.9em]")
        else:
            lines.append(t + "\\\\[0.35em]")
    lines.append("\\end{center}")
    return "\n".join(lines)


def fmt_table(rows, lang):
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    header = rows[0]
    spec, size, breakable = table_kind(header, nrows=len(rows))
    cells = [[mathify(esc(c.replace("\n", " ")).strip()) for c in r] for r in rows]
    head_cells = [c for c in cells[0]]
    body = cells[1:]
    if spec is None:
        spec = ("{@{}>{\\raggedright\\arraybackslash}p{0.22\\linewidth}"
                + ">{\\raggedright\\arraybackslash}X" * (ncol - 1) + "@{}}")
    size_cmd = {"scriptsize": "\\scriptsize", "small": "\\small",
                "footnotesize": "\\footnotesize"}.get(size, "\\small")
    if breakable:
        out = ["{" + size_cmd,
                "\\begin{xltabular}{\\linewidth}{" + spec + "}", "\\toprule"]
        out.append(" & ".join("\\textbf{" + c + "}" for c in head_cells) + " \\\\")
        out.append("\\midrule")
        out.append("\\endhead")
        for r in body:
            out.append(" & ".join(r) + " \\\\")
        out.append("\\bottomrule")
        out.append("\\end{xltabular}")
        out.append("}")
    else:
        out = ["\\noindent{" + size_cmd + "%",
                "\\begin{tabularx}{\\linewidth}{" + spec + "}", "\\toprule"]
        out.append(" & ".join("\\textbf{" + c + "}" for c in head_cells) + " \\\\")
        out.append("\\midrule")
        for r in body:
            out.append(" & ".join(r) + " \\\\")
        out.append("\\bottomrule")
        out.append("\\end{tabularx}")
        out.append("}")
    return "\n".join(out)


def docx_to_tex(docx_path, lang):
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document(str(docx_path))
    par_map = {p._p: p for p in doc.paragraphs}
    tbl_map = {t._tbl: t for t in doc.tables}
    body = []
    for el in doc.element.body:
        if el.tag == qn("w:p") and el in par_map:
            p = par_map[el]
            st, t = p.style.name, p.text.strip()
            if not t:
                continue
            if st.startswith("toc"):
                continue
            if st.split(" ")[0] in ("Heading", "Заголовок") and st.endswith("1"):
                m = re.match(r"(?:Chapter|Глава)\s+(\d+)\.\s*(.+)", t)
                if m:
                    body.append(f"\\section{{{mathify(esc(m.group(2)))}}}\\label{{ch:{m.group(1)}}}\n")
                    continue
                m2 = re.match(r"Appendix\s+([A-E])\.\s*(.+)|Приложение\s+([A-E])\.\s*(.+)", t)
                if m2:
                    letter = m2.group(1) or m2.group(3)
                    title = m2.group(2) or m2.group(4)
                    body.append(f"\\section{{{letter}. {mathify(esc(title))}}}\n")
                    continue
                body.append(f"\\section{{{mathify(esc(t))}}}\n")
            else:
                # docx artifacts and decorations
                if t.startswith("Note: this Table of Contents") or \
                   t.startswith("Примечание: оглавление"):
                    continue
                if re.match(r"^(Plate|Плашка|Плата)\s+C-\d+\s*·", t):
                    body.append("\\plate{" + mathify(esc(t)) + "}\n")
                    continue
                mtab = re.match(r"^(Table|Таблица)\s+(\d+-\d+)\.\s*(.+)", t)
                if mtab:
                    label = "Table" if mtab.group(1) == "Table" else "Таблица"
                    body.append("\\medskip\\noindent\\textbf{" + label + " "
                                + mtab.group(2) + ".} "
                                + mathify(esc(mtab.group(3))) + "\\par\\smallskip\n")
                    continue
                if re.match(r"^Part\s+[IVX]+\.", t) or re.match(r"^Часть\s+[IV]+\.", t):
                    body.append("\\bigskip\\noindent{\\Large\\bfseries "
                                + mathify(esc(t)) + "}\\par\\smallskip\n")
                    continue
                if re.match(r"^(chapter|глава)\s+\d+\s+—", t):
                    body.append("\\noindent{\\small\\itshape "
                                + mathify(esc(t)) + "}\\par\\bigskip\n")
                    continue
                body.append(mathify(esc(t)) + "\n\n")
        elif el.tag == qn("w:tbl") and el in tbl_map:
            tbl = tbl_map[el]
            rows = [[c.text.strip() for c in row.cells] for row in tbl.rows]
            if not rows or not any("".join(r) for r in rows):
                continue
            ncol = max(len(r) for r in rows)
            if ncol == 1:
                block = fmt_box(rows[0][0])
                if block:
                    body.append(block + "\n")
            else:
                body.append(fmt_table(rows, lang) + "\n")
    return "\n".join(body)
