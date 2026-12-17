# Module Texts (Markdown Content)

The verbatim texts of the module shipped into the app, in two subfolders:

- `docs/` — the reference documents: the audit, the claims registry, the
  derivations, the FAQ, the glossary, the numbers guide, the 96^3 plan and
  the roadmap.
- `theory/` — the twenty-six theory documents of studies No.1-No.26 (English),
  with the Russian twins in `theory/ru/`.

The files are ordinary markdown with inline mathematics; the Docs view
renders them through `../ui/markdown.tsx` (KaTeX), switching the language
with the interface.
