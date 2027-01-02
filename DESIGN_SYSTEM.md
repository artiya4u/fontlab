# Aun Sans (อุ่น แซนส์) — Bilingual Typography Design System & Spec (v2.0.11)

> **Family Name:** **Aun Sans** (*อุ่น แซนส์* — *อุ่น* = warm, cozy, intimate in Thai)  
> **Scripts:** Harmonized Latin (English, European languages and Vietnamese) & Modern Loopless Thai (*ไม่มีหัว*)  
> **Style:** Crisp, neutral humanist sans (inspired by Open Sans & MiSans; all outlines are original)  
> **License:** [SIL Open Font License 1.1](LICENSE)  
> **Primary Use:** Dating app UI and general product UI (Headings, Match Screens, Profile Bios, Chat Bubbles, Chips & Timestamps; recommended minimum **13px** for Thai copy)

---

## 1. Design Philosophy: Crisp, Neutral & Easy to Read

A dating app is mostly reading: names, bios, chat bubbles and timestamps, usually in mixed Thai and English at 13–18px. **Aun Sans** puts legibility first and stays out of the way of the content. Warmth comes from open, rounded curves rather than from decoration.

1. **Crisp Terminals:** Strokes end in one of three clean cuts: 30° on curves and tails (`c s S 2 3 6 ล จ อ ว ร า ช ส`), level on diagonals and stems (`v w x y พ ฟ`) and upright on hooks (`f g j l r t J`). The angle is the same in Latin and Thai and in every weight (`CUT_DEG` in `src/engine.py`). Outer corners are always sharp (`E F G L Z 4 5 7 ผ ฝ อ ไ`).
2. **Smooth, Continuous Curves:** Curved letters place their points at the true top, bottom and sides, and neighbouring segments share the same tangent, so `S s 2 5 6 9 ร` show no corners at large sizes.
3. **Open Modern Loopless Thai (*ไม่มีหัว*):** Loopless forms avoid small closed knots that fill in on phone screens. Look-alikes keep a clear difference: the raised join on `น` against the round base of `บ`, the notch on `ต` against the plain dome of `ด`, the low arch and open top-right wedge of `ห` against the single high arch of `ท`, and the short middle peak, top bar and tail flick of `ฬ` against the tall straight stem of `ฟ`.
4. **Low Stroke Contrast (~10–12%):** Horizontal strokes are slightly lighter than vertical stems (`77u` vs `86u` in Latin Regular; `109u` vs `124u` in Latin SemiBold), which keeps an even gray in long text.
5. **Shared Parts:** Letters of one family start and end the same way because they are built from the same parts in `src/glyphs_thai.py` and `src/glyphs_latin.py`:
   - `บ ป ษ ญ` share one round base, and `น ณ` use the exact mirror of the loop on `ม ฆ ฌ ฒ`. Their tops are all flat cuts at body height.
   - `ข ฃ ช ซ` share one cup, `ข ช` share a flat head, and `ฃ ซ ฆ ฑ` share a head with a small open cup. `ฃ` is exactly as wide as `ข`, and `ซ` as `ช`: change them together.
   - `ล ส ฉ จ ฐ อ ฮ ว` share one top arch, with the same curve, start and cut. On `จ ฐ` it is slightly wider, which makes `จ` about as wide as `ล`. `า ำ ๅ` start the same way. The base of `อ ฮ` turns evenly on both sides, close to the round base of `บ`.
   - `จ ฐ` share a flag that bends softly into a straight, slightly leaning stem, then a tight turn into the bowl. The lower right turns like the arch above it, as on `อ ว`.
   - `ฌ ญ ณ` are built from two equal halves, the first like `ถ` with the same foot, as wide as the second. The tail of `ญ` is connected: its right leg runs on below the baseline and turns left. The leg of `ฎ` ends level, just as deep, and its tail arches left with the end pointing down.
   - `ผ ฝ` share a flat head flag that stands for the loop. On `ย` a curved hook does, with the bend and cut of `ค ด`. `ท น ม บ` have the same inner width, and so does the base of `ฆ`.
   - Marks use the line of the letters: uprights of `่ ้ ๋ ์ ั ี` are as thick as a leg, and so are their level lines in Regular. In Bold level lines are slightly lighter so stacks fit the line, and `๊ ็ ึ ํ` are drawn lighter in every weight to stay open. From SemiBold up, the hole of `ึ ํ ำ` and the gap between the ticks of `ื` widen, and the upright of `ั` grows taller, so `จึง` and `จัง` stay distinct in small text. `ึ` is one shape: the foot of its bar flows into the foot of the ring, which is about as large as `ํ` and as tall as the ticks of `ี ื`. `ั` hangs about `50u` further right than `ิ ี ึ ื`, past the right leg and towards the next letter (not over `ป ฝ ฟ`, where the tail is in the way).
   - `็` has its own centre anchor on every consonant (`ก็`, `เด็ก`); the other marks above line up with the right side.
   - `ุ ู` end on the letter's right leg (slightly inside a round base), and marks over `ช ซ ศ ส ฐ ฮ ฬ` sit over the low part of the tail.
   - `ก ถ ภ ฤ ฦ ฎ ฏ ค ศ ด ท ฑ` share one right shoulder (`SH_X`, `SH_Y`), and `ฌ ญ ณ` use it at half width. Keep it this round: squarer, `ด` starts to read as `ต`, and the line inside gets a wave in Bold.
   - `ค ฅ ศ ด ต ฒ` share one dome and one short loop hint: a curved ear on `ค ฅ ศ`, the same shape turned upside down as a bottom hook on `ด ต ฒ`. `จ ฐ` share one body, and `ส ศ ฮ ฬ ฐ` share one tail.
   - `เ แ โ ใ ไ ถ ฤ` share one stem and level foot, mirrored on `ภ ฦ ฎ ฏ`. Tall Thai digits (`๒ ๔ ๕ ๖ ๗ ๘ ๙`) all end in a level cut at the top.
   - `B P R` (and `฿`) use one bowl construction with level runs like `D`, `M N` share flat stems with horizontally cut diagonals, `r` uses the shoulder of `n`, `u` is `n` turned half a circle, and `l t` share one foot. `C G c e` are drawn with a little more tension than the rings `O o`, so their outer edges match.
6. **Shared Measures:** Every round Latin lowercase letter reaches `544u` and `-14u`; every round Thai consonant reaches `580u` and about `-9u`. Straight stems keep one left side bearing (`73u` Regular, `70u` SemiBold) in both Latin cases. Thai digits use one stroke weight (that of the letters in Regular, 94% in Bold) and one shoulder height (`505u`). `$ £ ¥ €` use the line of the capitals with lighter bars; `@ %` use about 80% of it in Regular and 70% in Bold, where their small rings need the room. In Thai the left side is then trimmed letter by letter (`left_trim` in `src/glyphs_thai.py`) so gaps look even: hollow or open starts (`ฑ ฉ อ ฮ ล ส จ ฐ ร ฯ ๆ`) sit closer to the letter before, beaked ones (`ก ถ ฆ ฌ ญ ณ`, and `ไ`) a little further away. The outward foot of `ภ ฎ ฏ ฦ` reaches `86u` past the stem, beyond the beak above it, so `ภ` does not read as `ก` in small text. `ฃ ซ ฆ ฑ` share one head: a level-cut stem with a small open cup on its left, so `ซ` stays apart from `ช` and `ฑ` from `ท`. `ข ฃ ช ซ` stand on the round base of `บ`. Where the loop of `ม น ณ ฌ ฒ ฆ` meets its stem the line thins out, which keeps the inner corner round.

---

## 2. The 5-Pillar Cross-Script Harmony Matrix

When Thai and English appear in the same sentence — e.g., **`Match กันแล้ว! Say hi to พลอย`** — users immediately notice if the two scripts were designed separately. Aun Sans enforces five quantitative harmony rules (stored in [spec/metrics.json](spec/metrics.json)):

| Harmony Pillar | Latin | Modern Loopless Thai (*ไม่มีหัว*) | Why It Matters |
| :--- | :--- | :--- | :--- |
| **1. Vertical Optical Scale** | `Cap = 720u`, `x-height = 530u`, `Asc = 760u` | `Body = 570u` flat, `580u` round (`107.5%` of x-height, `79.2%` of cap) | Thai has no upper/lowercase. A body `40u` taller than the Latin x-height makes the two scripts look the same size in one line. |
| **2. Color / Gray Value** | Regular stem `86u`, bar `77u`; SemiBold `124u / 109u` | Regular stem `85u` (`98.8%`), bar `76u`; SemiBold `121u` (`97.6%`) / `106u` | Near-equal stems keep mixed paragraphs even; Thai is trimmed slightly because its letters are denser. |
| **3. Curve Tension** | Superellipse `n = 2.38` (`k = 0.660`) | Same tension, applied to `อ ว` and the round domes and bowls | `o c e` and `อ ว ด ค` read as one family. |
| **4. Terminals & Corners** | Flat, horizontal or vertical cuts; sharp outer corners | Same cuts and corners | Stroke ends match across scripts in words like `Say hi to พลอย`. |
| **5. Shared Shapes** | `s`, `u`, `n`, `a`, `w` | `ร` ↔ `s`, `น` ↔ `u`, `ท` ↔ `n`, `ล ส` ↔ `a`, `พ` ↔ `w` | Related letters share their construction, while `I / l / 1` stay distinct. |

> Values are measured from the compiled fonts. Latin is drawn at `0.96×` width and `1.00×` height; Thai is drawn on a `565u` body and compiled at `1.13×` width and `1.009×` height.

---

## 3. Vertical Metrics & Zero-Clip Mobile Grid (1000 UPM)

Mobile UI frameworks (iOS UIKit/SwiftUI, Android Compose, Flutter, React Native) frequently clip tall Thai tone stacks (`ที่`, `พี่`, `ชื่อ`, `ซึ่ง`, `อี์`, `สี์`, `ฐี์`) or deep descenders (`ฎุ`, `ฏู`, `ฤุ`) inside buttons and single-line badges if vertical metrics are too tight.

```text
+1145  ─────────────────  usWinAscent (Windows GDI hard top clip boundary)
+1135  ─────────────────  sTypoAscender / hheaAscender (line-box ceiling)
+1084  - - - - - - - - -  Tallest rare Bold stack (ฐี๊ = 1084, ฬี้ = 1083; common ที่ = 1051)
 +839  ─────────────────  Leading Vowels (โ up to 824 Reg / 839 SB; ใ ไ slightly lower)
 +760  ─────────────────  Latin Ascender (b d f h k l)
 +751  ─────────────────  Thai Tall Tails (ป ฝ ฟ)
 +720  ─────────────────  Latin Cap Height (H E T, ฿)
 +570  ═════════════════  THAI BODY HEIGHT (บ น พ ม; round tops ก อ reach 580)  [107.5% of x-height]
 +530  ═════════════════  LATIN X-HEIGHT (x v z; round tops reach 544)
    0  ═════════════════  SHARED BASELINE (round overshoot: -14u Latin / -9u Thai)
 -240  ─────────────────  Latin Descender (g j p q y) & ฤ ฦ (-242); ฎ -211, ฏ -188
 -350  - - - - - - - - -  Deepest stacks (ฤุ ฦุ = -350, ฏู = -349, ฎุ = -338)
 -380  ─────────────────  sTypoDescender / hheaDescender (line-box floor)
 -415  ─────────────────  usWinDescent (Windows GDI hard bottom clip boundary)
```

- **UPM:** `1000` (supports `.otf`/CFF, `.ttf`/TrueType, and `.woff2`).
- **Natural line height:** `1.515` (`1135 + 380`). **Line Gap:** `0`, with `USE_TYPO_METRICS` (`fsSelection` bit 7) enabled and verified across all compiled binaries by [src/verify_qa.py](src/verify_qa.py).
- **Underline:** `underlinePosition = -100`, `underlineThickness = 50 / 58 / 65 / 72` from Regular to Bold.

---

## 4. Weights, Analytical Bezier Engine & Variable Font

Shipped as five separate weights and one variable font (647 glyphs each), built by our **Analytical Cubic Bezier Engine** ([src/engine.py](src/engine.py)):

| Weight | `wght` | Latin Stem / Bar | Thai Stem / Bar | Source | Primary Role |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Light** | 300 | `67u / 61u` | `66u / 61u` | drawn | Large, calm headlines, prices, quotes (from 20px) |
| **Regular** | 400 | `86u / 77u` | `85u / 76u` | drawn | **Core UI**, profile bios, chat messages, captions |
| **Medium** | 500 | `105u / 93u` | `103u / 91u` | blended | Buttons, chat names, labels |
| **SemiBold** | 600 | `124u / 109u` | `121u / 106u` | drawn | Profile names, primary CTAs, match headings, badges |
| **Bold** | 700 | `143u / 125u` | `139u / 121u` | drawn | Large headlines, strong emphasis |

- **Masters:** Light, Regular, SemiBold and Bold have identical contours and points in all 647 glyphs. Medium is the exact middle of Regular and SemiBold.
- **Variable font:** `AunSans-Variable` has one `wght` axis from 300 to 700. At 300, 400, 500, 600 and 700 it matches the separate files. It has its own family name, `Aun Sans Variable`.
- **Naming:** Regular and Bold are one linked family, so the **B** button in office apps uses the real Bold. `STAT` names every weight.
- **Weight settings:** `S.by(regular, semibold, bold, light=…)` holds every optical value. Without a Bold or Light value, that weight continues the line from Regular through SemiBold.
- **Light:** its sidebearings are `4u` wider than Regular’s, because thin letters have more white inside. Use it from about `20px`; text and chat stay Regular.
- **Open counters:** round rings (`O, Q, o, 0, 8, %, ♥, ๏, ๐`) get slightly wider with weight, and Bold draws `พ ฟ ฬ w W #` 5% wider with the same stem.

---

## 5. Thai & Bilingual OpenType Shaping (`GSUB` + `GPOS`)

Full glyph inventory (647 glyphs) and feature rules are defined in [spec/glyph_inventory.json](spec/glyph_inventory.json) and verified automatically by [src/verify_qa.py](src/verify_qa.py):

### Mandatory Shaping Rules (`P0`)
1. **`ccmp` — SARA AM (`ำ`) Decomposition:**
   `sub saraAm-thai by nikhahit-thai saraAa-thai;` so tone marks (`่ ้ ๊ ๋`) stack cleanly above `ํ` in `น้ำ`, `ค่ำ`, `จำ`, `สำคัญ`.
2. **`ccmp` — Removable Foot Alternates (`ญ`, `ฐ`) with Mark Filtering:**
   Uses `UseMarkFilteringSet @thai_below_triggers` so `ญ` and `ฐ` swap to `.less` even when an above-vowel or tone mark intervenes (`หญิง`, `ฐาน`, `กตัญญู`), with explicit `lookupflag 0;` resets on subsequent lookups.
3. **`ccmp` — Tall-Tail Avoidance (`ป`, `ฝ`, `ฟ`):**
   Substitutes condensed `.left` alternates for `ิ ี ึ ื ั ํ ็ ๎` (`เป็ด`, `ป็`, `ฝ็`, `ฟ็`, `ฟี่`) and shifts top anchors left so above-marks clear rising right stems without overhanging preceding consonants. `ฬ` stops at body height, so it takes full-size marks shifted left of its tail, like `ส` and `ศ`.
4. **`ccmp` / `mark` / `mkmk` — Two-Tier Anchor Stacking & Compact `.low` / `.high` Marks:**
   - Stacked tones use compact `.high` alternates (`่ ้ ๊ ๋ ์`) and below-vowels under `ฎ/ฏ/ฤ/ฦ` use compact `.low` alternates (`ุ ู`) so both top and bottom stacks stay inside `+1135 / -380`.
5. **Uniform Above-Vowels:** `ิ ี ึ ื` keep one size over every consonant, including narrow `ร ง ว`. Letter spacing and protective kerning keep `ศรี`, `ฟรี` and `ปริญญา` clear.
6. **Thai Line-Breaking Controls:** Includes zero-width glyphs `U+200B` (ZWSP), `U+200C` (ZWNJ), `U+200D` (ZWJ), `U+2060` (WJ), and `U+00AD` (SHY).

### Latin Accents
All accents are built in [src/glyphs_latin_ext.py](src/glyphs_latin_ext.py) from one shared set of marks:
- **One gap:** every mark above starts `66u` (Regular) / `60u` (SemiBold) over the flat letter height: `530u` for lowercase, `720u` for capitals, `760u` over `h l`.
- **One set of cuts:** `´ ` ˆ ˇ ˘ ˝` end in level cuts, `˜` ends upright. Mark strokes are 74% of the letter's stem and bar.
- **Vietnamese stacks:** over `ˆ`, the acute and hook sit to the right and the grave to the left; the tilde sits on top. Over `˘`, every tone sits on top. The tallest stack is Bold `Ẳ` at `1092u`, inside the `1135u` line box.
- **Below:** `̣` hangs `70u` / `62u` under the baseline; cedilla and ogonek grow out of the letter; `ģ` carries its comma on top.
- **Upright carons:** `ď ľ ť Ľ` use a short slanted stroke instead of `ˇ`.
- **`ccmp` / `mark` / `mkmk`:** typed-out accents (letter + combining mark) give the same result as the single character, and `i j` lose their dot under an accent.
- **`locl`:** Romanian and Moldavian text shows `ş ţ` with a comma (`ș ț`).

### High-Craft UI & Brand Features (`P1–P2`)
- **Marks clear of their own letter:** every vowel and tone mark stays at least `20u` from the letter it belongs to, checked for all letters by [src/check_marks.py](src/check_marks.py). `๊ ๋` have their own anchors (`tri`, `chattawa`) so they clear the tall stems of `ป ฝ ฟ`; `ุ ู` hang under `ฎ ฏ` and to the left of the long stem of `ฤ ฦ`.
- **`kern`:** Class-based optical kerning across Latin (accented letters kern like their base letter, including `a.ss01`), punctuation (`T, V, Y, y. v.`, quotes `"A"`, `'A'`, `f"`, protective `(j)` / `[j]` / `ff`), Thai pairs (`ก/ถ/ภ/ร + า`), protective positive kerns (`(ศ)`, `(ส)`, `[ฮ]`, `ศาก`), and contextual protective spacing under the wide marks `ิ ี ึ ื ็ ๊` only (`ไรี่`, `ใรี่`, `โรี่`, `ไงี่`, `โป๊`), so everything else (`อะไร`, `ไร้`, `ไร่`, `ใคร`, `โรงแรม`, `ไง่`) keeps the same natural spacing, scaled by weight.
- **`tnum`:** Tabular numerals for both Latin (`0–9`, `576u` width) and Thai (`๐–๙`, `701u` width).
- **`liga`:** Standard `fi`, `fl`, plus Thai `ฤๅ` / `ฦๅ` ligatures.
- **`ss01` (Display Alternates):** Single-story `a` plus wider, more open forms of `ล, ส, ร`.

---

## 6. Dating App UI Type Scale

> Use **≥1.46× line-height** for Thai in single-line containers that crop (`overflow: hidden`). At `1.46` the box still reaches about `+1107 / -352`, enough for the tallest (`ฐี๊`) and deepest (`ฤุ`) stacks.

| UI Element | Size | Line Height | Weight | Tracking | Example |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Match Celebration** | `32px` | `47px` (`1.48`) | SemiBold `600` | `-0.015em` | `It's a Match! ใจตรงกันแล้ว ♥` |
| **Profile Name & Age** | `24px` | `36px` (`1.50`) | SemiBold `600` | `-0.01em` | `Ploy (พลอย), 26` |
| **Prompt Question** | `18px` | `27px` (`1.50`) | SemiBold `600` | `-0.005em` | `เดทแรกในฝันของคุณคือ...` |
| **Bio / Prompt Answer** | `15px` | `23px` (`1.53`) | Regular `400` | `0` | `จิบกาแฟช้าๆ ฟังเพลงอินดี้ แล้วเดินเล่นริมแม่น้ำ` |
| **Chat Message Bubble** | `15px` | `22.5px` (`1.50`) | Regular `400` | `0` | `คืนนี้ว่างไหมคะ? Coffee after work?` |
| **Interest Pill / Badge** | `13px` | `19px` (`1.46`) | SemiBold `600` | `+0.005em` | `Café Hopping • ฟังเพลงอินดี้` |
| **Timestamp / Distance** | `13px` | `19px` (`1.46`) | Regular `400` | `+0.01em` | `2.4 km away • อ่านแล้ว 21:42` |

---

## 7. Build & Automated QA Pipeline

- [src/engine.py](src/engine.py) — Analytical cubic Bezier vector stroke engine.
- [src/build_font.py](src/build_font.py) — Writes the four `.ufo` masters and the designspace, the five weights as `.ttf`, `.otf` and `.woff2`, and the variable font.
- [src/glyphs_latin_ext.py](src/glyphs_latin_ext.py) — Accented letters, Vietnamese, combining marks, extra Latin letters and symbols.
- [src/render_blueprint.py](src/render_blueprint.py) — Exports the outlines for the [Glyph Blueprint](blueprint/glyph_blueprint.html) page; runs at the end of every build.
- [src/verify_qa.py](src/verify_qa.py) — Automated QA gate verifying metadata, RIBBI naming, `STAT`, zero-width controls, full Latin coverage, vertical clipping ceilings (`+1135 / -380`), active GPOS kerning (including contextual Thai protective rules and natural unmarked spacing), zero adjacent ink collisions (`ศรี/ศิริ/ฟรี/ปริญญา/ชรี/สริ/ไร้/ไรี่/ใรี่/โรี่/ไงี่/โป้/ไป้/(j)/[j]/ÅØ/f"`), `Q` winding, point efficiency, 647/647 VF master compatibility, and FreeType/RAQM rendering of every `.ttf`, `.otf`, and `.woff2` binary in `dist/`.
- [src/test_ocr.py](src/test_ocr.py) — Tesseract Thai + English readability check: all five weights at eight sizes, the characters mixed up most, and `--compare` for other fonts or older builds.
- [spec/metrics.json](spec/metrics.json) & [spec/glyph_inventory.json](spec/glyph_inventory.json) — Machine-readable specs.
