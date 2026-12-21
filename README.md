# Aun Sans (อุ่น แซนส์) — Bilingual Latin & Modern Loopless Thai Font

A warm, soft-rounded humanist typeface crafted for **romantic dating apps**, harmonizing **English (Latin)** and **Modern Loopless Thai (*ไม่มีหัว*)** into a single cohesive voice (inspired by MiSans & Noto Sans Thai) across headings, bios, chat bubbles, and UI controls.

## Dating App UI Showcase
![Aun Sans Dating App UI Examples](specimen/ui_examples.png)

## Bilingual Proof & Thai OpenType Shaping
![Aun Sans Dating UI Proof](specimen/proof_dating_ui.png)

## Highlights
- **True Cross-Script Harmony:** Thai body height (`565u`) optically balanced against Latin x-height (`530u`) and cap height (`720u`), with 95% Thai optical stem compensation (`80u` vs `84u` Regular) so mixed Thai–English text shares identical visual color.
- **Romantic Soft Geometry:** `42%` pillowed soft terminals (warm without looking cartoonish), shared superellipse curves (`n = 2.25`), and clean open loopless Thai counters built to stay ultra-legible down to 11–13px mobile chat text.
- **Zero-Clip Mobile Metrics:** `1000 UPM`, `typoAscender +1020`, `typoDescender -320`, `USE_TYPO_METRICS` enabled so 3-tier Thai stacks (`กี้`, `พี่`, `น้ำ`, `ปิ๊ง`) never clip in iOS, Android, or web UI components.
- **Full Thai OpenType Shaping:** Verified `GDEF`, `GSUB` (`ccmp`, `liga`, `ss01`, `tnum`), and `GPOS` (`mark`, `mkmk`, `kern`) — including `ำ → ํ + า` decomposition, removable lower feet (`ญ/ฐ.less`), tall-tail avoidance (`ป ฝ ฟ ฬ`), and Level-2 stacked tone marks.

- **OCR-Verified Readability:** Benchmarked with Tesseract 5 (`src/test_ocr.py`, 44px): **100.0%** English OCR and **96.5%** Regular (472/489, outperforming MiSansTH Medium's 96.3%) / **95.7%** SemiBold (468/489) Thai OCR across 10 mixed dating-app & full-alphabet sentences, with 5/10 sentences passing at **100.0%** exact match.

## Repository Structure
- `dist/` — Compiled **Regular (400)** and **SemiBold (600)** fonts in `.ttf`, `.otf`, and `.woff2` (232 glyphs each)
- `sources/` — Editable UFO v3 masters (`AunSans-Regular.ufo`, `AunSans-SemiBold.ufo`)
- `src/` — Parametric geometry engine, Latin & Thai glyph builders, OpenType compiler, specimen & UI showcase renderers, and OCR benchmark (`test_ocr.py`)
- `spec/` — Machine-readable design metrics (`metrics.json`) and glyph inventory (`glyph_inventory.json`)
- `blueprint/` — Interactive SVG glyph anatomy blueprint (`glyph_blueprint.html`)
- `specimen/` — HarfBuzz-rendered PNG proofs (`ui_examples.png`, `proof_dating_ui.png`, `proof_glyph_grid.png`), interactive 4-screen dating app UI (`dating_app_ui.html`), and live browser tester (`live_specimen.html`)
- `DESIGN_SYSTEM.md` — Full bilingual typography specification

## Rebuild From Source
Requires Python 3 with `fontTools`, `ufoLib2`, `brotli`, `numpy`, and `Pillow` (with `raqm`/HarfBuzz for proofs):

```bash
python3 src/build_font.py
python3 src/render_specimen.py
python3 src/render_ui_examples.py
python3 src/test_ocr.py
```

## Full Glyph Inventory Proof
![Aun Sans Glyph Grid Proof](specimen/proof_glyph_grid.png)
