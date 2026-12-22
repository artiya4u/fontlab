# Aun Sans (อุ่น แซนส์) — Bilingual Latin & Modern Loopless Thai Font

A warm, soft-rounded humanist typeface crafted for **romantic dating apps**, harmonizing **English / Western Latin** and **Modern Loopless Thai (*ไม่มีหัว*)** into a single cohesive voice (inspired by MiSans & Noto Sans Thai) across headings, bios, chat bubbles, and UI controls.

**Live Font Tester:** https://artiya4u.github.io/fontlab/

## Dating App UI Showcase
![Aun Sans Dating App UI Examples](specimen/ui_examples.png)

## Bilingual Proof & Thai OpenType Shaping
![Aun Sans Dating UI Proof](specimen/proof_dating_ui.png)

## Highlights (v0.500)
- **True Cross-Script Harmony:** Thai body height (`565u`) optically balanced against compiled Latin x-height (`496u`, +13.9% ratio) and cap height (`673u`), with ~95% Thai optical stem compensation (`80u` vs `84u` Regular; `113u` vs `120u` SemiBold) so mixed Thai–English text shares identical visual color.
- **Romantic Soft Geometry:** `42%` pillowed soft terminals (warm without looking cartoonish), shared superellipse curves (`n = 2.25`), clean open loopless Thai counters, and unmistakable `I / l / 1` differentiation built for 11–13px mobile chat text.
- **Verified Zero-Clip Mobile Metrics:** `1000 UPM`, `typoAscender +1070`, `typoDescender -320`, `winAscent 1095`, `winDescent 430`, `USE_TYPO_METRICS` enabled — programmatically verified via `src/verify_qa.py` so 3-tier top stacks (`ที่`, `พี่`, `ชื่อ`, `ซึ่ง`, `อี์`) and descending bottom stacks (`ฎุ`, `ฏุ`, `ฤุ`) never clip on iOS, Android, or web.
- **Full Thai & Bilingual OpenType Shaping:** Verified `GDEF`, `GSUB` (`ccmp`, `liga`, `ss01`, `tnum` for both Latin and Thai numerals), `GPOS` (`mark`, `mkmk`, class-based `kern`), and `STAT` (`wght` 400 / 600) — including `ำ → ํ + า` decomposition, removable lower feet (`ญ/ฐ.less`), tall-tail avoidance (`ป ฝ ฟ ฬ` + `็/๎`), zero-width Thai line-breaking controls (`U+200B/200C/200D/2060`), and Level-2 stacked tone marks.
- **Extended Coverage (305 Glyphs):** Full Thai block (44 consonants, vowels, marks, Thai digits `๐–๙`, currency `฿`, punctuation), Basic Latin + Western Latin-1 accents (`À–ÿ`, `ß`, `ı`), and UI symbols (`£ ¥ € ° · © ® ™ − ‑ ★ ♥ ❤ →`).
- **OCR Readability Check:** Benchmarked with Tesseract 5 (`src/test_ocr.py`, 44px across 10 mixed dating-app & full-alphabet Thai sentences and 3 English sentences): **100.0%** English OCR (144/144) and **97.5%** Regular (477/489) / **97.3%** SemiBold (476/489) Thai OCR (for context, MiSansTH Medium scores 96.3%, 471/489, on the same 489-character sample).

## Repository Structure
- `dist/` — Compiled **Regular (400)** and **SemiBold (600)** fonts in `.ttf`, `.otf`, and `.woff2` (305 glyphs each)
- `sources/` — Editable UFO v3 masters (`AunSans-Regular.ufo`, `AunSans-SemiBold.ufo`)
- `src/` — Parametric geometry engine, Latin & Thai glyph builders, OpenType compiler, automated QA gate (`verify_qa.py`), specimen & UI showcase renderers, and OCR benchmark (`test_ocr.py`)
- `spec/` — Machine-readable design metrics (`metrics.json`) and glyph inventory (`glyph_inventory.json`)
- `blueprint/` — Interactive SVG glyph anatomy blueprint (`glyph_blueprint.html`)
- `specimen/` — HarfBuzz-rendered PNG proofs (`ui_examples.png`, `proof_dating_ui.png`, `proof_glyph_grid.png`), interactive 4-screen dating app UI (`dating_app_ui.html`), and live browser tester (`live_specimen.html`)
- `index.html` — Live interactive webfont tester & glyph inspector hosted on GitHub Pages
- `DESIGN_SYSTEM.md` — Full bilingual typography specification
- `LICENSE` — SIL Open Font License 1.1

## Rebuild & Verify From Source
Requires Python 3 with `fontTools`, `ufoLib2`, `brotli`, `numpy`, and `Pillow` (with `raqm`/HarfBuzz for proofs; optional `tesseract` for OCR):

```bash
python3 src/build_font.py
python3 src/verify_qa.py
python3 src/render_specimen.py
python3 src/render_ui_examples.py
python3 src/test_ocr.py
```

## License
Licensed under the [SIL Open Font License, Version 1.1](LICENSE).

## Full Glyph Inventory Proof
![Aun Sans Glyph Grid Proof](specimen/proof_glyph_grid.png)
