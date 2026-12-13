# site/assets/docs — materials & downloads

Ready-to-share artefacts of the universal b-correction program, served
by the site section `#/docs` (`site/js/sections/docs.js`). Every file
here opens offline, carries no third-party watermarks and no metadata:

- the generator's corner watermark was removed by inpainting
  (background reconstruction, figure pixels untouched);
- EXIF/APP1 profiles of the PNGs were stripped;
- the PPTX core/app properties (stale 2006/2011 template dates) were
  cleaned and the embedded thumbnail dropped;
- the PDF carries an empty Info dictionary.

## Files

| file | what it is | size |
|---|---|---|
| `b-correction-program.pdf` | the program, one page per block (10 pages) | ≈ 12 MB |
| `b-correction-slides.pptx` | the same ten blocks as an editable deck | ≈ 12 MB |
| `b-correction-infographic-portrait.png` | vertical one-pager, 1530×2720 | ≈ 4.8 MB |
| `b-correction-infographic-landscape.png` | wide-screen edition, 2720×1530 | ≈ 4.8 MB |
| `b-correction-infographic-square.png` | square summary, 2048×2048 | ≈ 4.9 MB |
| `*-preview.jpg` | downscaled JPEG previews used by the gallery | ≈ 0.1–0.2 MB |

The hashes and byte sizes of every file are pinned in the repository's
`MANIFEST.json` — regenerate it with `make manifest` after any change.
