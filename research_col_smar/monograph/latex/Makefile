# LaTeX editions of the research_col_smar monographs (RU + EN).
# Regenerates .tex from the DOCX masters and compiles with tectonic/xelatex.
#
#   make            — regenerate and compile all four editions
#   make MONOGRAPH_RU [MONOGRAPH_EN PHI_MONOGRAPH_RU PHI_MONOGRAPH_EN]
#   make noclean…   — see targets below
#   make clean      — remove PDFs and auxiliary files (keeps .tex)

NAMES := MONOGRAPH_RU MONOGRAPH_EN PHI_MONOGRAPH_RU PHI_MONOGRAPH_EN

.PHONY: all $(NAMES) clean tex-only

all: $(NAMES)

$(NAMES):
	python3 generate_tex.py $@

tex-only:
	python3 generate_tex.py all --no-compile

clean:
	rm -f *.pdf *.aux *.log *.toc *.out *.blg *.bcf *.run.xml
