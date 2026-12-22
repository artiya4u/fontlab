# Aun Sans (อุ่น แซนส์) — Bilingual Typography Design System & Spec (v0.500)

> **Family Name:** **Aun Sans** (*อุ่น แซนส์* — *อุ่น* = warm, cozy, intimate in Thai)  
> **Scripts:** Harmonized Latin (English + Western European & Nordic Latin-1) & Modern Loopless Thai (*ไม่มีหัว*)  
> **Style:** Soft Rounded Humanist Sans (inspired by MiSans & Noto Sans Thai cross-script harmony)  
> **License:** [SIL Open Font License 1.1](LICENSE)  
> **Primary Use:** Full Dating App UI (Headings, Match Screens, Profile Bios, Chat Bubbles, Chips & Timestamps; recommended minimum **13px** for Thai copy)

---

## 1. Design Philosophy: Warmth Without Losing Crisp UI Legibility

Most dating apps fall into one of two extremes:
- **Cold corporate sans** (neutral grotesque / geometric) → readable, but feels transactional like a banking app.
- **Overly sweet script / comic rounded** (pure semicircular sausage-caps or cursive) → loses readability in chat messages and feels juvenile rather than genuinely romantic.

**Aun Sans** occupies the warm middle ground — **approachable, intimate, and modern**, pairing humanist Latin with clean **Modern Loopless Thai (*ไม่มีหัว*)**:

1. **Pillowed Soft Terminals (not cartoon round):** Instead of a full `50%` semicircular cap on every stroke end, terminals use a **`42%` pillowed corner radius** with a gentle convex crown. This feels tactile and affectionate at `32px` ("It's a Match!") yet crisp and trustworthy at `13–15px` chat text.
2. **Open Modern Loopless Thai (*ไม่มีหัว*):** Clean loopless geometry removes heavy internal knots that clog on compact mobile displays, preserving generous open counters (`ใ`, `อ`, `ด`, `ต`, `ย`, `ข`, `ฐ`, `๐–๙`) from 13px up in both Regular and SemiBold.
3. **Subtle Humanist Modulation (~14% stroke contrast):** Horizontal strokes are lighter than vertical stems (`72u` vs `84u` in Latin Regular; `69u` vs `80u` in Thai Regular; `98u` vs `120u` and `93u` vs `113u` in SemiBold), giving the typeface organic breathing room and visual warmth.

---

## 2. The 5-Pillar Cross-Script Harmony Matrix

When Thai and English appear in the same sentence — e.g., **`Match กันแล้ว! Say hi to พลอย`** — users immediately notice if the two scripts were designed separately. Aun Sans enforces five quantitative harmony rules (stored in [spec/metrics.json](spec/metrics.json)):

| Harmony Pillar | Latin (Compiled, scaled 0.90×W / 0.935×H) | Modern Loopless Thai (*ไม่มีหัว*) | Why This Creates the "Same-Font" Feeling |
| :--- | :--- | :--- | :--- |
| **1. Vertical Optical Scale** | `Cap = 673u`, `x-height = 496u`, `Asc = 711u` | `Body = 565u` (`113.9%` of x-height, `84.0%` of cap) | Thai has no uppercase/lowercase distinction. Setting Thai body ~69u taller than Latin x-height (and ~84% of Cap Height) equalizes perceived size in mixed Thai–English lines. |
| **2. Color / Gray Value** | Regular stem `84u`, bar `72u`; SemiBold `120u / 98u` | Regular stem `80u` (`95.2%`), bar `69u`; SemiBold `113u` (`94.2%`) / `93u` | Thai glyphs pack denser internal strokes per em than Latin. Trimming Thai stems by ~5% prevents Thai paragraphs from looking darker than English. |
| **3. Curve Tension** | Superellipse `n = 2.25` (`k = 0.626`) | Superellipse `n = 2.25` (`k = 0.626`) | Latin `O, o, e, c, d` and Thai `อ, ว, ด, ค, ม` share exact 4-cubic superellipse curvature. |
| **4. Terminal & Corner DNA** | Pillowed `42%` terminal (`R = 26u` Reg / `34u` SB) | Pillowed `42%` terminal (`R = 26u` Reg / `34u` SB) | Open stroke ends (`r, c, s, t, l` and `ก, ป, ร, ล, เ, ไ`) share the same 2-cubic pillowed finish. |
| **5. Signature Motif Echo** | Soft oval dots (`i, j, !, ?, .`), curved bottom-right foot on `l` & `t`, humanist double-story `a` | Softened beak on `ก`, clean open arches on `บ, น, ม, ข, อ`, crisp modern loopless numerals `๐–๙` | Warmth and legibility echo consistently across both scripts, including unambiguous `I / l / 1`. |

---

## 3. Vertical Metrics & Zero-Clip Mobile Grid (1000 UPM)

Mobile UI frameworks (iOS UIKit/SwiftUI, Android Compose, Flutter, React Native) frequently clip tall Thai tone stacks (`ที่`, `พี่`, `ชื่อ`, `ซึ่ง`, `อี์`, `สี์`, `ฐี์`) or deep descenders (`ฎุ`, `ฏู`, `ฤุ`) inside buttons and single-line badges if vertical metrics are too tight.

```text
+1110  ─────────────────  usWinAscent (Windows GDI hard top clip boundary)
+1100  ─────────────────  sTypoAscender / hheaAscender (Zero-clip line-box ceiling)
+1090  - - - - - - - - -  Tallest rare SemiBold stack peak (ฐี์ = 1090, สี์ = 1080; common ที่ = 1045)
 +745  ─────────────────  Thai Tall Tails (ป ฝ ฟ ฬ) & Leading Vowels (โ ใ ไ)
 +711  ─────────────────  Compiled Latin Ascender (b d f h k l)
 +673  ─────────────────  Compiled Latin Cap Height (H O M A, ฿)
 +565  ═════════════════  THAI BODY HEIGHT (ก ข ค บ พ ม น อ)  [113.9% of x-height]
 +496  ═════════════════  COMPILED LATIN X-HEIGHT (n o a e s r)
    0  ═════════════════  SHARED BASELINE (Overshoot: -12u round)
 -225  ─────────────────  Compiled Latin Descender (g j p q y) & Thai Tails (ฎ ฏ ฤ ฦ)
 -370  ─────────────────  sTypoDescender / hheaDescender (Covers ฎุ/ฏู -345 & ฤุ/ฦุ -360 inside line box!)
 -400  ─────────────────  usWinDescent (Windows GDI hard bottom clip boundary)
```

- **UPM:** `1000` (shared by Noto and MiSans; supports `.otf`/CFF, `.ttf`/TrueType, and `.woff2`).
- **Line Gap:** `0`, with `USE_TYPO_METRICS` (`fsSelection` bit 7) enabled and verified across all compiled binaries by [src/verify_qa.py](src/verify_qa.py).
- **Underline:** `underlinePosition = -100`, `underlineThickness = 50` (Regular) / `65` (SemiBold).

---

## 4. Weights, Analytical Bezier Engine & Variable Font Readiness

Currently shipped as two production static weights (319 glyphs each) built by our **Analytical Cubic Bezier Engine** ([src/engine.py](src/engine.py)) with `STAT` axis metadata (`wght` 400 elidable / 600) and RIBBI-compliant naming:

| Weight | `wght` | Latin Stem / Bar | Thai Stem / Bar | Terminal Radius | Avg TT Pts/Glyph | Primary Dating App Role |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Regular** | 400 | `84u / 72u` | `80u / 69u` | `26u` | `~54` | **Core UI**, profile bios, chat messages, captions |
| **SemiBold** | 600 | `120u / 98u` | `113u / 93u` | `34u` | `~55` | Profile names, primary CTAs, match headings, badges |

> **Optical Counter Protection & Interpolation Compatibility:** Round rings (`O, Q, o, 0, 8, %, ♥, ๏, ๐`) expand slightly outward in SemiBold (`+15u` Latin / `+13u` Thai) so interior counters stay open and widths never invert. All **319/319 UFO glyphs** have identical contour and point structures across Regular and SemiBold (passing joint `cu2qu` quadratic conversion for future Variable Font compilation).

---

## 5. Thai & Bilingual OpenType Shaping (`GSUB` + `GPOS`)

Full glyph inventory (319 glyphs) and feature rules are defined in [spec/glyph_inventory.json](spec/glyph_inventory.json) and verified automatically by [src/verify_qa.py](src/verify_qa.py):

### Mandatory Shaping Rules (`P0`)
1. **`ccmp` — SARA AM (`ำ`) Decomposition:**
   `sub saraAm-thai by nikhahit-thai saraAa-thai;` so tone marks (`่ ้ ๊ ๋`) stack cleanly above `ํ` in `น้ำ`, `ค่ำ`, `จำ`, `สำคัญ`.
2. **`ccmp` — Removable Foot Alternates (`ญ`, `ฐ`) with Mark Filtering:**
   Uses `UseMarkFilteringSet @thai_below_triggers` so `ญ` and `ฐ` swap to `.less` even when an above-vowel or tone mark intervenes (`หญิง`, `ฐาน`, `กตัญญู`), with explicit `lookupflag 0;` resets on subsequent lookups.
3. **`ccmp` — Tall-Tail Avoidance (`ป`, `ฝ`, `ฟ`, `ฬ`):**
   Substitutes condensed `.left` alternates for `ิ ี ึ ื ั ํ ็ ๎` (`เป็ด`, `ป็`, `ฝ็`, `ฟ็`, `ฬ็`, `ฬี่`) and shifts top anchors left so above-marks clear rising right stems without overhanging preceding consonants.
4. **`ccmp` / `mark` / `mkmk` — Two-Tier Anchor Stacking & Compact `.low` / `.high` Marks:**
   - Stacked tones use compact `.high` alternates (`่ ้ ๊ ๋ ์`) and below-vowels under `ฎ/ฏ/ฤ/ฦ` use compact `.low` alternates (`ุ ู`) so both top and bottom stacks stay inside `+1100 / -370`.
5. **Thai Line-Breaking Controls:** Includes zero-width glyphs `U+200B` (ZWSP), `U+200C` (ZWNJ), `U+200D` (ZWJ), `U+2060` (WJ), and `U+00AD` (SHY).

### High-Craft UI & Brand Features (`P1–P2`)
- **`kern`:** Class-based optical kerning across Latin (including Western European & Nordic accents and `a.ss01`), punctuation (`T, V, Y, y. v.`), Thai pairs (`ก/ถ/ภ/ร + า`), and protective positive kerns (`(ศ)`, `(ส)`, `[ฮ]`, `ศาก`, `โป้`, `ไป้`, `โฟ`, `ไฟ`, `ไร้`, `ไรี่`, `ใรี่`, `โรี่`) scaled for SemiBold.
- **`tnum`:** Tabular numerals for both Latin (`0–9`, `540u` scaled width) and Thai (`๐–๙`, `620u` width).
- **`liga`:** Standard `fi`, `fl`, plus Thai `ฤๅ` / `ฦๅ` ligatures.
- **`ss01` (Romantic Display Set):** Single-story soft `a` plus expressive flared curves on `ล, ส, ร`.

---

## 6. Dating App UI Type Scale

> Use **≥1.45× line-height** for Thai headings inside containers that crop (`overflow: hidden`) so 3-tier stacked marks (`ที่`, `พี่`, `นี้`) never clip vertically.

| UI Element | Size | Line Height | Weight | Tracking | Example |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Match Celebration** | `32px` | `47px` (`1.48`) | SemiBold `600` | `-0.015em` | `It's a Match! ใจตรงกันแล้ว ♥` |
| **Profile Name & Age** | `24px` | `36px` (`1.48`) | SemiBold `600` | `-0.01em` | `Ploy (พลอย), 26` |
| **Prompt Question** | `18px` | `27px` (`1.50`) | SemiBold `600` | `-0.005em` | `เดทแรกในฝันของคุณคือ...` |
| **Bio / Prompt Answer** | `15px` | `23px` (`1.53`) | Regular `400` | `0` | `จิบกาแฟช้าๆ ฟังเพลงอินดี้ แล้วเดินเล่นริมแม่น้ำ` |
| **Chat Message Bubble** | `15px` | `22.5px` (`1.50`) | Regular `400` | `0` | `คืนนี้ว่างไหมคะ? Coffee after work?` |
| **Interest Pill / Badge** | `13px` | `19px` (`1.48`) | SemiBold `600` | `+0.005em` | `Café Hopping • ฟังเพลงอินดี้` |
| **Timestamp / Distance** | `13px` | `19px` (`1.48`) | Regular `400` | `+0.01em` | `2.4 km away • อ่านแล้ว 21:42` |

---

## 7. Build & Automated QA Pipeline

- [src/engine.py](src/engine.py) — Analytical cubic Bezier vector stroke engine.
- [src/build_font.py](src/build_font.py) — Compiles Regular (400) & SemiBold (600) into `.ufo`, `.ttf`, `.otf`, and `.woff2`.
- [src/verify_qa.py](src/verify_qa.py) — Automated QA gate verifying metadata, RIBBI naming, `STAT`, zero-width controls, vertical clipping ceilings (`+1100 / -370`), active GPOS kerning, zero adjacent ink collisions (`ศรี/ศิริ/ฟรี/ปริญญา/ชรี/สริ/ไร้/ไรี่/ใรี่/โรี่/ไงี่/โป้/ไป้`), `Q` winding, point efficiency, 319/319 VF master compatibility, and FreeType/RAQM rendering of every `.ttf`, `.otf`, and `.woff2` binary in `dist/`.
- [src/test_ocr.py](src/test_ocr.py) — Tesseract 5 Thai + English readability benchmark.
- [spec/metrics.json](spec/metrics.json) & [spec/glyph_inventory.json](spec/glyph_inventory.json) — Machine-readable specs.
