# Aun Sans (อุ่น แซนส์) — Bilingual Latin & Modern Loopless Thai Font

A crisp, neutral, formal humanist sans-serif typeface (modeled after **Open Sans** and **MiSans**) harmonizing **English / Western European & Nordic Latin** and **Modern Loopless Thai (*ไม่มีหัว*)** into a clean, engineered UI voice across interfaces, dashboards, editorial copy, and mobile apps.

**Live Font Tester:** https://artiya4u.github.io/fontlab/

## Dating App UI Showcase
![Aun Sans Dating App UI Examples](specimen/ui_examples.png)

## Bilingual Proof & Thai OpenType Shaping
![Aun Sans Dating UI Proof](specimen/proof_dating_ui.png)

## Highlights (v0.500)
- **Analytical Cubic Bezier Engine:** Direct analytical superellipses (`n = 2.38`), crisp flat / horizontal-cut / vertical-cut terminals, tight architectural corner fillets, parallel straight-line offsetting, and Hermite-Schneider cubic fitting — averaging **~41 TrueType points/glyph** (`I` = 4 points; ~52 KB TTF, ~41 KB OTF, ~20 KB WOFF2) with **319/319 Variable-Font-compatible UFO masters**.
- **True Cross-Script Harmony (Standard UI Scale):** Compiled Latin cap height (`720u`, 72.0%) and x-height (`530u`, 53.0%) optically matched to standard UI fonts (MiSansTH / SF Pro / Inter — identical `12px H` / `10px ก` at 16px), paired with `570u` Thai body height (+7.5% over x-height, matching MiSansTH) and matched Thai/Latin stem weight (`~85u` vs `86u` Regular; `~121u` vs `124u` SemiBold) with MiSansTH-matched spacing.
- **Formal Open Sans + MiSans Geometry:** Crisp flat terminals, horizontal-cut diagonal legs (`A V W X Y K k v w x y 4 7 พ ฟ`), crisp MiSans-style bottom virtual-head feet on `เ แ โ ใ ไ`, wide open Thai counters (`TH_SX = 1.13`), authentic open-left `ธ`, curved `ข ฃ ช ซ` cup base, sleek low-profile `ิ ี ึ ื`, taut straight-tailed `Q` and `y`, compact crisp `l / t / r`, geometric circular dots, and unmistakable `I / l / 1` differentiation recommended from **13px and up** for Thai UI copy.
- **Zero-Clip Mobile Metrics:** `1000 UPM`, `typoAscender +1135`, `typoDescender -380`, `winAscent 1145`, `winDescent 415`, `USE_TYPO_METRICS` enabled — verified via `src/verify_qa.py` so top stacks (`ที่`, `พี่`, `ชื่อ`, `ซึ่ง`, `อี์`, `สี์`, `ฐี์`) and deep bottom stacks (`ฎุ`, `ฎู`, `ฏุ`, `ฏู`, `ฤุ`) stay inside the line box on iOS, Android, and web.
- **Full Thai & Bilingual OpenType Shaping:** Verified `GDEF`, `GSUB` (`ccmp`, `liga`, `ss01`, `tnum` for both Latin and Thai numerals), `GPOS` (`mark`, `mkmk`, explicit + class-based `kern`), and `STAT` (`wght` 400 / 600) — including `ำ → ํ + า` decomposition, removable lower feet (`ญ/ฐ.less`), tall-tail avoidance (`ป ฝ ฟ ฬ` + `็/๎`), uniform-width above-vowels (`ิ ี ึ ื` across `ว น ร ง` clearing `ศรี`, `ศิริ`, `ฟรี`, `ปริญญา`, `ชรี`, `สริ`, `ศวิ`, `ฮวิ`, `รีวิว`), zero-width Thai line-breaking controls (`U+200B/200C/200D/2060`), and Level-2 stacked tone marks.
- **Extended Coverage (319 Glyphs):** Complete Thai block (44 consonants, vowels, marks, Thai digits `๐–๙`, currency `฿`, punctuation), Basic Latin + Western European & Nordic Latin-1 (`ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÑÒÓÔÕÖØÙÚÛÜ`, `àáâãäåæçèéêëìíîïñòóôõöøùúûü`, `ß`, `ı`), and UI symbols (`£ ¥ € ° · © ® ™ − ‑ ★ ♥ ❤ →`).
- **OCR Readability Check:** Benchmarked with Tesseract 5 (`src/test_ocr.py`, 44px across 10 mixed dating-app & full-alphabet Thai sentences and 3 English sentences): **100.0%** English OCR (144/144) and **95.3%** Regular (466/489) / **93.7%** SemiBold (458/489) Thai OCR (for context, MiSansTH Medium scores 96.3%, 471/489, on the same 489-character sample).

## Repository Structure
- `dist/` — Compiled **Regular (400)** and **SemiBold (600)** fonts in `.ttf`, `.otf`, and `.woff2` (319 glyphs each)
- `sources/` — Editable, 319/319 interpolation-compatible UFO v3 masters (`AunSans-Regular.ufo`, `AunSans-SemiBold.ufo`)
- `src/` — Analytical cubic Bezier engine (`engine.py`), Latin & Thai glyph builders, OpenType compiler, automated QA gate (`verify_qa.py`), specimen & UI showcase renderers, and OCR benchmark (`test_ocr.py`)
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
