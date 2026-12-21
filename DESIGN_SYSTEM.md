# Aun Sans (อุ่น แซนส์) — Bilingual Typography Design System & Glyph Blueprint

> **Working Name:** **Aun Sans** (*อุ่น* = warm, cozy, intimate in Thai — renameable to match your dating app brand)  
> **Scripts:** Harmonized Latin (English) + Modern Loopless Thai (*ไม่มีหัว*)  
> **Style:** Soft Rounded Humanist Sans (MiSans / Noto Sans Thai cross-script harmony)  
> **Primary Use:** Full Dating App UI (Headings, Match Screens, Profile Bios, Chat Bubbles, Chips & Timestamps)

---

## 1. Design Philosophy: What Makes a Dating App Font Feel "Romantic"?

Most dating apps fall into one of two extremes:
- **Cold corporate sans** (neutral grotesque / geometric) → readable, but feels transactional like a banking app.
- **Overly sweet script / comic rounded** (pure semicircular sausage-caps or cursive) → loses readability in chat messages and feels juvenile rather than genuinely romantic.

**Aun Sans** occupies the warm middle ground — **approachable, intimate, and softly poetic**, while preserving the crisp cross-script unity of **Noto Sans Thai Looped** and **MiSans**:

1. **Pillowed Soft Terminals (not cartoon round):** Instead of a full `50%` semicircular cap on every stroke end, terminals use a **`42%` pillowed corner radius** with a gentle convex crown. This feels tactile and affectionate at `32px` ("It's a Match!") yet clean and trustworthy at `14px` chat text.
2. **Petal-Teardrop Loops (*หัวหยดน้ำ*):** Modern looped Thai naturally conveys warmth, sincerity, and human touch. Rather than stiff geometric circles, Thai loops pinch softly like a flower petal or teardrop where they meet the stem — with generously open inner eyes so they stay crystal-clear on OLED mobile displays.
3. **Subtle Humanist Modulation (~12% stroke contrast):** Horizontal strokes are ~11–12% lighter than vertical stems (`74u` vs `84u` in Latin Regular; `71u` vs `80u` in Thai Regular). This gentle organic breathing gives the typeface emotional warmth that pure monoline geometric fonts lack.

---

## 2. The 5-Pillar Cross-Script Harmony Matrix (Why Both Languages Feel Like One Font)

When Thai and English appear in the same sentence — e.g., **`Match กันแล้ว! Say hi to พลอย`** — users immediately notice if the two scripts were designed separately. Aun Sans enforces five quantitative harmony rules (stored in [metrics.json](file:///home/robot/fontlab/spec/metrics.json)):

| Harmony Pillar | Latin (English) | Modern Looped Thai (*มีหัว*) | Why This Creates the "Same-Font" Feeling |
| :--- | :--- | :--- | :--- |
| **1. Vertical Optical Scale** | `Cap = 720u`, `x-height = 530u` | `Body = 565u` (`106.6%` of x-height) | Thai has no uppercase/lowercase distinction and carries internal loops. Setting Thai body ~35u taller than Latin x-height (and ~78.5% of Cap Height) equalizes perceived size in mixed lines. |
| **2. Color / Gray Value** | Regular stem `84u`, bar `74u` | Regular stem `80u` (`95%`), bar `71u`, loop `56u` | Looped Thai packs more ink per em than Latin. Trimming Thai stems by ~5% prevents Thai paragraphs from looking "bold" next to English. |
| **3. Curve Tension** | Superellipse `n = 2.25` (handle `0.57`) | Superellipse `n = 2.25` (handle `0.57`) | Latin `O, o, e, c, d` and Thai `อ, ว, ด, ค, ม` share the exact same outer/inner shoulder curvature. |
| **4. Terminal & Corner DNA** | Pillowed `42%` terminal (`R = 30u` @ Regular) | Pillowed `42%` terminal (`R = 28–30u` @ Regular) | Every open stroke end (`r, c, s, t` and `ก, ป, ร, ล, เ, ไ`) shares the same soft tactile finish. |
| **5. Signature Motif Echo** | Soft oval dots (`i, j, !, ?, .`) + curved humanist finials (`a, g, f, y`) | Open teardrop petal-loops (`บ, น, ม, ข, อ`) + softened beak on `ก, ธ` | The emotional "heartbeat" of Thai loops echoes subtly in Latin's soft finials and slightly organic punctuation dots. |

---

## 3. Vertical Metrics & Zero-Clip Mobile Grid (1000 UPM)

Mobile UI frameworks (iOS UIKit/SwiftUI, Android Compose, Flutter, React Native) frequently clip Thai tone marks (`กี้`, `พี่`, `น้ำ`) inside buttons and single-line badges if metrics aren't engineered specifically for 3-tier Thai stacking.

```text
+1020  ─────────────────  typoAscender / hheaAscender (Safe top ceiling; winAscent 1060)
 +980  - - - - - - - - -  Tone Mark Level 2 Top  (่ ้ ๊ ๋ stacked over ิ ี ึ ื ั ํ)
 +815  - - - - - - - - -  Tone Mark Level 2 Base
 +760  ─────────────────  Latin Ascender (b d f h k l) & Thai Tall Tails (ป ฝ ฟ ฬ)
 +720  ─────────────────  Latin Cap Height (H O M A) & Thai Above-Vowel Core (ิ ี ึ ื)
 +615  - - - - - - - - -  Above-Vowel / Level-1 Tone Mark Floor (~50u air above body)
 +565  ═════════════════  THAI BODY HEIGHT (ก ข ค บ พ ม น อ)  [106.6% of x-height]
 +530  ═════════════════  LATIN X-HEIGHT (n o a e s r)
    0  ═════════════════  SHARED BASELINE (Overshoot: -14u round, -18u pointed)
  -40  - - - - - - - - -  Thai Below-Vowel Top (ุ ู ฺ)
 -240  ─────────────────  Latin Descender (g j p q y) & Thai Descender Tails (ฎ ฏ ฤ ฦ)
 -320  ─────────────────  typoDescender / hheaDescender (winDescent 340)
```

- **UPM:** `1000` (industry standard shared by Noto and MiSans; clean 10-unit design grid, supports both `.otf`/CFF and `.ttf`/TrueType cleanly).
- **Line Gap:** `0` (`USE_TYPO_METRICS` bit set in `OS/2.fsSelection` so iOS, Android, macOS, Windows, and Web browsers render identical vertical alignment!).

---

## 4. Control Glyphs Blueprint (The 20 Anchor Characters)

Before drawing all 230 MVP glyphs, we lock the visual system using **10 Latin + 10 Thai control glyphs** (visualized side-by-side in [glyph_blueprint.html](file:///home/robot/fontlab/blueprint/glyph_blueprint.html)):

### Latin Control Glyphs (`H O n o a e g s r i`)
- **`H` / `n`**: Establishes vertical stem (`84u`), crossbar (`74u`), pillowed flat-convex foot/top terminals (`R = 30u`), and soft arch shoulder (`n` arch joins smoothly with a `10u` subtle optical thinning at the crotch so small text never clogs).
- **`O` / `o`**: Superelliptical bowl (`n = 2.25`), vertical overshoot `+14u / -14u`, maximum stroke on sides (`84u`), subtle thinning at top/bottom (`74u`).
- **`a` / `g`**: **Double-story `a`** (keeps UI text distinguished from `o` and `d` while adding romantic humanist charm with a curved upper terminal) paired with a **single-story `g`** (clean, open, cozy rounded loop that stays uncluttered in mobile chat).
- **`e` / `s` / `r`**: Generous open apertures (~40° angled terminal cut with softened corners) for effortless reading on phone screens; `r` features a warm drooping teardrop ear echoing Thai loops.
- **`i`**: Slightly oval soft dot (`96u × 90u`), centered at `y = 665`, visually echoing Thai `นิคหิต` (`ํ`) and loop scale.

### Thai Control Glyphs (`บ อ ก ข ค น ม ป ส ร`)
- **`บ` / `น` / `ม`**: Defines the baseline **Standard Thai Box (`580u` wide × `565u` tall)** and outer vs. inner **Petal-Teardrop Loop** (`152u` outer diameter, `66u` open eye, `56u` loop wall). Bottom corners use a soft `R = 68u` outer / `R = 26u` inner curve — warm and pillowed, never rigid square boxes.
- **`อ`**: Cross-script counterpart to Latin `o` — shares identical superellipse bowl curvature on the right and bottom, balanced by an open upper-left loop.
- **`ก`**: Softened beak (*ปากไก่*): instead of a razor-sharp angle, the beak uses a subtle `18u` rounded notch with a gentle outward chest curve, maintaining unmistakable Thai recognition while feeling affectionate.
- **`ข` / `ค`**: Tests loop-plus-curve harmony; `ข` uses a softly dimpled neck (*คอคอด*) without harsh pinch points.
- **`ป`**: Tall ascending right tail reaching `y = 760` (matching Latin `b/d/h/l`), with a pillowed rounded tip and a **left-shifted top anchor (`x = 0.34 * W`)** so `ปี้ / ปั๊ม` never collide with the tail.
- **`ส` / `ร`**: Tests diagonal/curved romantic expression — `ส` carries a warm curved top tail (`หาง ส`) echoing the softness of Latin `s` and `r`.

---

## 5. Weight System & Multi-Master Interpolation (`wght` 300–700)

The family is architected as a **Variable Font** (`wght` axis `300–700`, with 2 extreme masters + 1 Regular master for optimal interpolation) producing 5 static UI weights:

| Weight | `wght` | Latin Stem / Bar | Thai Stem / Bar | Thai Loop Wall | Terminal Radius | Primary Dating App Role |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Light** | 300 | `54u / 49u` | `51u / 47u` | `38u` | `20u` | Editorial quotes, airy onboarding subtitles |
| **Regular** | 400 | `84u / 74u` | `80u / 71u` | `56u` | `30u` | **Core UI**, profile bios, chat messages |
| **Medium** | 500 | `104u / 90u` | `99u / 86u` | `67u` | `35u` | Interest pills, tab bars, secondary buttons |
| **SemiBold** | 600 | `128u / 108u` | `121u / 103u` | `78u` | `40u` | Profile names, primary CTAs, match headings |
| **Bold** | 700 | `152u / 124u` | `143u / 118u` | `88u` | `44u` | Hero titles, notification badges, emphasis |

> **Optical Loop Protection in Bold:** Notice that as Thai stems grow `1.79×` from Regular (`80u`) to Bold (`143u`), loop walls grow more conservatively (`1.57×`, `56u → 88u`) so Thai loops never collapse into solid dark blobs in bold headlines!

---

## 6. Thai OpenType Shaping Engineering (`GSUB` + `GPOS`)

A Thai UI font is only as good as its OpenType shaping. Full glyph inventory and rules are defined in [glyph_inventory.json](file:///home/robot/fontlab/spec/glyph_inventory.json) (230 MVP glyphs):

### Mandatory Shaping Rules (`P0`)
1. **`ccmp` — SARA AM (`ำ`) Decomposition:**
   ```fea
   sub saraAm-thai by nikhahit-thai saraAa-thai;
   ```
   Ensures words like **`น้ำ`**, **`ค่ำ`**, **`จำ`**, **`สำคัญ`** automatically place tone marks (`่ ้ ๊ ๋`) cleanly above the `ํ` circle over the base consonant instead of crashing into `า`.
2. **`ccmp` — Removable Foot Alternates (`ญ`, `ฐ`):**
   ```fea
   sub [yoYing-thai thoThan-thai]' [saraU-thai saraUu-thai phinthu-thai] by [yoYing-thai.less thoThan-thai.less];
   ```
   Removes the lower detached foot of `ญ` and `ฐ` when followed by `ุ`, `ู`, or `ฺ` (e.g. `หญิง`, `ฐาน`, `กตัญญู`).
3. **`ccmp` / `calt` — Tall-Tail Avoidance (`ป`, `ฝ`, `ฟ`, `ฬ`):**
   Shifts above-vowels (`ิ ี ึ ื ั ํ`) slightly left (`.left` alternates + left-shifted `top` anchor at `0.34 * W`) so words like **`ปิ๊ง`**, **`ฝันดี`**, **`ฟิน`** have crisp breathing room away from the rising right stem.
4. **`mark` & `mkmk` — Two-Tier Anchor Stacking:**
   - Every base consonant defines `top` (`y = 595`) and `bottom` (`y = -20`, lowered to `-255` on `ฎ, ฏ`).
   - Every above-vowel defines both `_top` (`y = 595`, attaches to consonant) and `top` (`y = 795`, hosts stacked tone marks).
   - Tone marks (`่ ้ ๊ ๋`) and `์` automatically elevate cleanly from Level 1 (`625–785`) to Level 2 (`815–980`) when stacked, using slightly compact `.high` alternates for balanced silhouettes.

### High-Craft UI & Brand Features (`P1–P2`)
- **`kern`:** Optical Latin pairs (`AV, To, Va, We, f"`), Thai pairs (`ก+า`, `ร+า`, `เ+ก`, `ไ+ป`), and subtle Thai–Latin boundary spacing.
- **`tnum`:** Tabular numerals (`zero.tnum`–`nine.tnum`) so chat timestamps (`22:14`), distances (`1.8 km`), and countdown timers never jitter horizontally.
- **`ss01` (Romantic Display Set):** Optional stylistic set for Hero/Match screens introducing slightly more lyrical curved tails on `ส, ร, ล` and a warm single-story `a` option.

---

## 7. Dating App UI Type Scale

| UI Element | Size | Line Height | Weight | Tracking | Example |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Match Celebration** | `32px` | `40px` (`1.25`) | SemiBold `600` | `-0.015em` | `It's a Match! ใจตรงกันแล้ว` |
| **Profile Name & Age** | `24px` | `32px` (`1.33`) | SemiBold `600` | `-0.01em` | `Ploy (พลอย), 26` |
| **Prompt Question** | `18px` | `26px` (`1.44`) | SemiBold `600` | `-0.005em` | `เดทแรกในฝันของคุณคือ...` |
| **Bio / Prompt Answer** | `15px` | `23px` (`1.53`) | Regular `400` | `0` | `จิบกาแฟช้าๆ ฟังเพลงชิลล์ๆ แล้วเดินเล่นริมแม่น้ำ` |
| **Chat Message Bubble** | `15px` | `21.5px` (`1.43`) | Regular `400` | `0` | `คืนนี้ว่างไหมคะ? Coffee after work?` |
| **Interest Pill / Badge** | `13px` | `18px` (`1.38`) | Medium `500` | `+0.005em` | `Café Hopping • ฟังเพลงอินดี้` |
| **Timestamp / Distance** | `12px` | `17px` (`1.42`) | Regular `400` | `+0.01em` | `2.4 km away • อ่านแล้ว 21:42` |

---

## 8. Workspace Structure & Next Phase Roadmap

Current blueprint files in `/home/robot/fontlab`:
- [DESIGN_SYSTEM.md](file:///home/robot/fontlab/DESIGN_SYSTEM.md) — This complete bilingual typography specification.
- [spec/metrics.json](file:///home/robot/fontlab/spec/metrics.json) — Machine-readable metrics, curve parameters, weight masters, and Thai anchor coordinates.
- [spec/glyph_inventory.json](file:///home/robot/fontlab/spec/glyph_inventory.json) — Complete 230-glyph MVP inventory + OpenType feature plan.
- [blueprint/glyph_blueprint.html](file:///home/robot/fontlab/blueprint/glyph_blueprint.html) — Visual SVG anatomy & bilingual harmony sheet + dating app UI preview.

### Ready for Phase 2 (Font Generation Pipeline)
Once you approve or tweak any parameters in this blueprint, we can immediately build the Python + `ufoLib2` + `fontTools` pipeline to:
1. Generate clean parametric **Regular & SemiBold `.ufo` source masters** directly from `spec/metrics.json` & `spec/glyph_inventory.json`.
2. Compile full Thai OpenType shaping (`ccmp`, `mark`, `mkmk`, `kern`, `tnum`, `ss01`) via `fontTools.feaLib`.
3. Export production-ready **`.ttf`**, **`.otf`**, and **`.woff2`** files + live HTML/PNG specimen sheets testing real Thai+English dating app chat & profile screens!
