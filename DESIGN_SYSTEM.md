# Aun Sans (อุ่น แซนส์) — Bilingual Typography Design System & Spec (v0.500)

> **Family Name:** **Aun Sans** (*อุ่น แซนส์* — *อุ่น* = warm, cozy, intimate in Thai)  
> **Scripts:** Harmonized Latin (English + Western European Latin-1) & Modern Loopless Thai (*ไม่มีหัว*)  
> **Style:** Soft Rounded Humanist Sans (inspired by MiSans & Noto Sans Thai cross-script harmony)  
> **License:** SIL Open Font License 1.1 (`LICENSE`)  
> **Primary Use:** Full Dating App UI (Headings, Match Screens, Profile Bios, Chat Bubbles, Chips & Timestamps)

---

## 1. Design Philosophy: Warmth Without Losing Crisp UI Legibility

Most dating apps fall into one of two extremes:
- **Cold corporate sans** (neutral grotesque / geometric) → readable, but feels transactional like a banking app.
- **Overly sweet script / comic rounded** (pure semicircular sausage-caps or cursive) → loses readability in chat messages and feels juvenile rather than genuinely romantic.

**Aun Sans** occupies the warm middle ground — **approachable, intimate, and modern**, pairing humanist Latin with clean **Modern Loopless Thai (*ไม่มีหัว*)**:

1. **Pillowed Soft Terminals (not cartoon round):** Instead of a full `50%` semicircular cap on every stroke end, terminals use a **`42%` pillowed corner radius** with a gentle convex crown. This feels tactile and affectionate at `32px` ("It's a Match!") yet crisp and trustworthy at `13–15px` chat text.
2. **Open Modern Loopless Thai (*ไม่มีหัว*):** Clean loopless geometry removes heavy internal knots that clog on compact mobile displays, preserving generous open counters (`ใ`, `อ`, `ด`, `ต`, `ย`, `ข`, `ฐ`, `๐–๙`) down to 11–13px in both Regular and SemiBold.
3. **Subtle Humanist Modulation (~14% stroke contrast):** Horizontal strokes are lighter than vertical stems (`72u` vs `84u` in Latin Regular; `69u` vs `80u` in Thai Regular; `98u` vs `120u` and `93u` vs `113u` in SemiBold), giving the typeface organic breathing room and visual warmth.

---

## 2. The 5-Pillar Cross-Script Harmony Matrix

When Thai and English appear in the same sentence — e.g., **`Match กันแล้ว! Say hi to พลอย`** — users immediately notice if the two scripts were designed separately. Aun Sans enforces five quantitative harmony rules (stored in [metrics.json](file:///home/robot/fontlab/spec/metrics.json)):

| Harmony Pillar | Latin (Compiled, scaled 0.90×W / 0.935×H) | Modern Loopless Thai (*ไม่มีหัว*) | Why This Creates the "Same-Font" Feeling |
| :--- | :--- | :--- | :--- |
| **1. Vertical Optical Scale** | `Cap = 673u`, `x-height = 496u`, `Asc = 711u` | `Body = 565u` (`113.9%` of x-height, `84.0%` of cap) | Thai has no uppercase/lowercase distinction. Setting Thai body ~69u taller than Latin x-height (and ~84% of Cap Height) equalizes perceived size in mixed Thai–English lines. |
| **2. Color / Gray Value** | Regular stem `84u`, bar `72u`; SemiBold `120u / 98u` | Regular stem `80u` (`95.2%`), bar `69u`; SemiBold `113u` (`94.2%`) / `93u` | Thai glyphs pack denser internal strokes per em than Latin. Trimming Thai stems by ~5% prevents Thai paragraphs from looking darker than English. |
| **3. Curve Tension** | Superellipse `n = 2.25` (handle `0.57`) | Superellipse `n = 2.25` (handle `0.57`) | Latin `O, o, e, c, d` and Thai `อ, ว, ด, ค, ม` share the same outer/inner shoulder curvature. |
| **4. Terminal & Corner DNA** | Pillowed `42%` terminal (`R = 26u` Reg / `34u` SB) | Pillowed `42%` terminal (`R = 26u` Reg / `34u` SB) | Open stroke ends (`r, c, s, t, l` and `ก, ป, ร, ล, เ, ไ`) share the same soft tactile finish. |
| **5. Signature Motif Echo** | Soft oval dots (`i, j, !, ?, .`), curved bottom-right foot on `l` & `t`, humanist double-story `a` | Softened beak on `ก`, clean open arches on `บ, น, ม, ข, อ`, crisp modern loopless numerals `๐–๙` | Warmth and legibility echo consistently across both scripts, including unambiguous `I / l / 1` and `ด / ต / ถ`. |

---

## 3. Vertical Metrics & Zero-Clip Mobile Grid (1000 UPM)

Mobile UI frameworks (iOS UIKit/SwiftUI, Android Compose, Flutter, React Native) frequently clip tall Thai tone stacks (`ที่`, `พี่`, `ชื่อ`, `ซึ่ง`, `อี์`) or deep descenders (`ฎุ`, `ฏุ`, `ฤุ`) inside buttons and single-line badges if vertical metrics are too tight.

```text
+1095  ─────────────────  usWinAscent (Windows GDI hard top clip boundary)
+1070  ─────────────────  sTypoAscender / hheaAscender (Zero-clip line-box ceiling)
+1059  - - - - - - - - -  Tallest SemiBold 3-tier stack peak (พี่ / ที่ / อี์)
 +745  ─────────────────  Thai Tall Tails (ป ฝ ฟ ฬ) & Leading Vowels (โ ใ ไ)
 +711  ─────────────────  Compiled Latin Ascender (b d f h k l)
 +673  ─────────────────  Compiled Latin Cap Height (H O M A, ฿)
 +565  ═════════════════  THAI BODY HEIGHT (ก ข ค บ พ ม น อ)  [113.9% of x-height]
 +496  ═════════════════  COMPILED LATIN X-HEIGHT (n o a e s r)
    0  ═════════════════  SHARED BASELINE (Overshoot: -12u round)
 -225  ─────────────────  Compiled Latin Descender (g j p q y) & Thai Tails (ฎ ฏ ฤ ฦ)
 -320  ─────────────────  sTypoDescender / hheaDescender
 -430  ─────────────────  usWinDescent (Zero-clip bottom ceiling for ฎุ / ฏุ / ฤุ)
```

- **UPM:** `1000` (shared by Noto and MiSans; supports `.otf`/CFF, `.ttf`/TrueType, and `.woff2`).
- **Line Gap:** `0`, with `USE_TYPO_METRICS` (`fsSelection` bit 7) enabled and verified by `src/verify_qa.py`.
- **Underline:** `underlinePosition = -100`, `underlineThickness = 50` (Regular) / `65` (SemiBold).

---

## 4. Static Weights & Optical Weight Scaling

Currently shipped as two production static weights (305 glyphs each) with `STAT` axis metadata (`wght` 400 elidable / 600) and RIBBI-compliant Windows/macOS naming:

| Weight | `wght` | Latin Stem / Bar | Thai Stem / Bar | Terminal Radius | Primary Dating App Role |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Regular** | 400 | `84u / 72u` | `80u / 69u` | `26u` | **Core UI**, profile bios, chat messages, captions |
| **SemiBold** | 600 | `120u / 98u` | `113u / 93u` | `34u` | Profile names, primary CTAs, match headings, badges |

> **Optical Counter Protection in SemiBold:** Round rings (`O, Q, o, 0, 8, %, ♥, ๏, ๐`) expand slightly outward in SemiBold (`+15u` Latin / `+13u` Thai) so interior counters remain open and advance widths never invert between Regular and SemiBold. Note: the two weights are independent parametric static masters (contour point counts are not currently interpolation-compatible for a single Variable Font binary).

---

## 5. Thai & Bilingual OpenType Shaping (`GSUB` + `GPOS`)

Full glyph inventory (305 glyphs) and feature rules are defined in [glyph_inventory.json](file:///home/robot/fontlab/spec/glyph_inventory.json) and verified automatically by [verify_qa.py](file:///home/robot/fontlab/src/verify_qa.py):

### Mandatory Shaping Rules (`P0`)
1. **`ccmp` — SARA AM (`ำ`) Decomposition:**
   `sub saraAm-thai by nikhahit-thai saraAa-thai;` so tone marks (`่ ้ ๊ ๋`) stack cleanly above `ํ` in `น้ำ`, `ค่ำ`, `จำ`, `สำคัญ`.
2. **`ccmp` — Removable Foot Alternates (`ญ`, `ฐ`) with Mark Filtering:**
   Uses `UseMarkFilteringSet @thai_below_triggers` so `ญ` and `ฐ` swap to `.less` even when an above-vowel or tone mark intervenes (e.g., `ญิุ`, `ฐีุ`, `หญิง`, `ฐาน`, `กตัญญู`), with explicit `lookupflag 0;` resets on subsequent lookups.
3. **`ccmp` — Tall-Tail Avoidance (`ป`, `ฝ`, `ฟ`, `ฬ`):**
   Substitutes condensed `.left` alternates for `ิ ี ึ ื ั ํ ็ ๎` (including `เป็ด`, `ป็`, `ฝ็`, `ฟ็`, `ฬ็`) and shifts top anchors left so above-marks never touch ascending right stems or overhang preceding consonants (`กปิ๊`, `สปี`).
4. **`ccmp` / `mark` / `mkmk` — Two-Tier Anchor Stacking & Compact `.low` / `.high` Marks:**
   - Standard consonants define `top` (`y = 588`, raised to `594–616` on tailed `ส/ศ/ฐ`) and `bottom` (`y = -20`, lowered to `-198/-212` on `ฎ/ฏ/ฤ/ฦ`).
   - Stacked tones use compact `.high` alternates (`่ ้ ๊ ๋ ์`) and below-vowels under `ฎ/ฏ/ฤ/ฦ` use compact `.low` alternates (`ุ ู`) so all stacks stay inside `+1070 / -430`.
5. **Thai Line-Breaking Controls:** Includes zero-width glyphs `U+200B` (ZWSP), `U+200C` (ZWNJ), `U+200D` (ZWJ), `U+2060` (WJ), and `U+00AD` (SHY) required by Thai text layout engines.

### High-Craft UI & Brand Features (`P1–P2`)
- **`kern`:** Class-based optical kerning across Latin (including accented Latin-1 & `a.ss01`), punctuation (`T, V, Y, y. v.`), Thai pairs (`ก/ถ/ภ/ร + า`, `เ/แ/โ/ใ/ไ + consonants`), and protective positive kerns (`(ศ)`, `(ส)`, `[ฮ]`, `ศาก`, `โป้`, `ไป้`, `โฟ`, `ไฟ`) scaled for SemiBold.
- **`tnum`:** Tabular numerals for both Latin (`0–9`, `550u` fixed width) and Thai (`๐–๙`, `620u` fixed width) so timestamps (`21:45` / `๒๑:๔๕`) and distances never jitter.
- **`liga`:** Standard `fi`, `fl`, plus Thai `ฤๅ` / `ฦๅ` ligatures.
- **`ss01` (Romantic Display Set):** Single-story soft `a` plus expressive flared curves on `ล, ส, ร`.

---

## 6. Dating App UI Type Scale

| UI Element | Size | Line Height | Weight | Tracking | Example |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Match Celebration** | `32px` | `40px` (`1.25`) | SemiBold `600` | `-0.015em` | `It's a Match! ใจตรงกันแล้ว ♥` |
| **Profile Name & Age** | `24px` | `32px` (`1.33`) | SemiBold `600` | `-0.01em` | `Ploy (พลอย), 26` |
| **Prompt Question** | `18px` | `26px` (`1.44`) | SemiBold `600` | `-0.005em` | `เดทแรกในฝันของคุณคือ...` |
| **Bio / Prompt Answer** | `15px` | `23px` (`1.53`) | Regular `400` | `0` | `จิบกาแฟช้าๆ ฟังเพลงอินดี้ แล้วเดินเล่นริมแม่น้ำ` |
| **Chat Message Bubble** | `15px` | `21.5px` (`1.43`) | Regular `400` | `0` | `คืนนี้ว่างไหมคะ? Coffee after work?` |
| **Interest Pill / Badge** | `13px` | `18px` (`1.38`) | SemiBold `600` | `+0.005em` | `Café Hopping • ฟังเพลงอินดี้` |
| **Timestamp / Distance** | `12px` | `17px` (`1.42`) | Regular `400` | `+0.01em` | `2.4 km away • อ่านแล้ว 21:42` |

---

## 7. Build & Automated QA Pipeline

- [src/build_font.py](file:///home/robot/fontlab/src/build_font.py) — Compiles Regular (400) & SemiBold (600) into `.ufo`, `.ttf`, `.otf`, and `.woff2`.
- [src/verify_qa.py](file:///home/robot/fontlab/src/verify_qa.py) — Automated QA gate verifying metadata, RIBBI naming, `STAT`, zero-width controls, vertical clipping ceilings, Thai mark collision clearance, `Q` winding, and cross-weight ring growth.
- [src/test_ocr.py](file:///home/robot/fontlab/src/test_ocr.py) — Tesseract 5 Thai + English readability benchmark.
- [spec/metrics.json](file:///home/robot/fontlab/spec/metrics.json) & [spec/glyph_inventory.json](file:///home/robot/fontlab/spec/glyph_inventory.json) — Machine-readable specs.
