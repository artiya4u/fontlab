"""
Aun Sans (อุ่น แซนส์) — OpenType Compiler & UFO / TTF / OTF / WOFF2 Builder

Draws four masters (Light 300, Regular 400, SemiBold 600, Bold 700) from the parametric
Latin + Modern Loopless Thai glyph builders and blends Medium 500 from Regular
and SemiBold. Writes UFO v3 sources with a designspace, compiles full Thai
OpenType shaping (GDEF, ccmp, liga, tnum, ss01, mark, mkmk, kern), and exports
one .ttf / .otf / .woff2 per weight plus one variable font (300-700).
"""

from __future__ import annotations

import pathlib
from typing import Dict, List, Tuple

import ufoLib2
from fontTools import varLib
from fontTools.cu2qu.ufo import fonts_to_quadratic
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram

import render_blueprint
from engine import BOLD, LIGHT, REGULAR, SEMIBOLD, GlyphData, StyleParams, draw_contours_to_pen, interpolate_glyphs, interpolate_style
from glyphs_latin import build_latin_glyphs
from glyphs_latin_ext import LATIN_MARKS_ABOVE, LATIN_MARKS_BELOW, Family, build_latin_ext
from glyphs_thai import build_thai_glyphs

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_UFO_DIR = ROOT / "sources"
DIST_DIR = ROOT / "dist"
VERSION_MAJOR = 2
VERSION_MINOR = 11         # release 2.0.11 is font version 2.011
VERSION_STR = f"{VERSION_MAJOR}.{VERSION_MINOR:03d}"
FONT_REV = float(VERSION_STR)
COPYRIGHT_STR = "Copyright (c) 2026 Aun Sans Project"
LICENSE_STR = "This Font Software is licensed under the SIL Open Font License, Version 1.1."
LICENSE_URL = "https://openfontlicense.org"

# Weight -> OS/2 PANOSE weight digit, underline thickness
WEIGHTS = {300: (4, 42), 400: (5, 50), 500: (6, 58), 600: (7, 65), 700: (8, 72)}
MASTERS = (LIGHT, REGULAR, SEMIBOLD, BOLD)
MEDIUM = interpolate_style("Medium", 500, REGULAR, SEMIBOLD)
SHIPPED = (LIGHT, REGULAR, MEDIUM, SEMIBOLD, BOLD)


# ---------------------------------------------------------------------------
# OpenType Feature File (.fea) Generator
# ---------------------------------------------------------------------------

def generate_features_fea(glyphs: Dict[str, GlyphData], family: Family, style: StyleParams = REGULAR) -> str:
    """Build complete Adobe Feature File (.fea) with GDEF, GSUB, and GPOS."""
    lines: List[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "languagesystem latn ROM;",
        "languagesystem latn MOL;",
        "languagesystem thai dflt;",
        "",
    ]

    # Classify glyphs for GDEF & anchor lookups
    above_marks = [
        "saraI-thai", "saraIi-thai", "saraUe-thai", "saraUee-thai",
        "maiHanAkat-thai", "nikhahit-thai", "maiTaikhu-thai", "yamakkan-thai",
        "saraI-thai.left", "saraIi-thai.left", "saraUe-thai.left",
        "saraUee-thai.left", "maiHanAkat-thai.left", "nikhahit-thai.left",
        "maiTaikhu-thai.left", "yamakkan-thai.left",
    ]
    tone_marks = [
        "maiEk-thai", "maiTho-thai", "maiTri-thai", "maiChattawa-thai", "thanthakhat-thai",
        "maiEk-thai.high", "maiTho-thai.high", "maiTri-thai.high",
        "maiChattawa-thai.high", "thanthakhat-thai.high",
    ]
    below_marks = [
        "saraU-thai", "saraUu-thai", "phinthu-thai",
        "saraU-thai.low", "saraUu-thai.low",
    ]
    all_marks = [m for m in (above_marks + tone_marks + below_marks + LATIN_MARKS_ABOVE + LATIN_MARKS_BELOW) if m in glyphs]
    ligatures = [g for g in ("f_i", "f_l", "lakkhangyao-thai.lig") if g in glyphs]
    non_base = {".notdef", ".null", "CR", "uni200B", "uni200C", "uni200D", "uni2060", "uni00AD"}
    bases = [
        name for name in glyphs
        if name not in all_marks and name not in ligatures and name not in non_base
    ]

    tall_tail = [g for g in ("poPla-thai", "foFa-thai", "foFan-thai") if g in glyphs]

    lines.append(f"@GDEF_Base = [{' '.join(bases)}];")
    lines.append(f"@GDEF_Ligature = [{' '.join(ligatures)}];")
    lines.append(f"@GDEF_Mark = [{' '.join(all_marks)}];")
    lines.append(f"@thai_tall_tail = [{' '.join(tall_tail)}];")
    lines.append(f"@thai_above_vowels = [{' '.join([m for m in above_marks if m in glyphs])}];")
    lines.append("@thai_below_triggers = [saraU-thai saraUu-thai phinthu-thai];")
    lines.append("")

    # Explicit GDEF table (critical for HarfBuzz / CoreText Thai shaping)
    lines += [
        "table GDEF {",
        "  GlyphClassDef @GDEF_Base, @GDEF_Ligature, @GDEF_Mark, ;",
        "} GDEF;",
        "",
    ]

    # Mark classes for GPOS. ๊ ๋ are wide, so they have their own place next to the tall stem of ป ฝ ฟ.
    wide_tones = {"maiTri-thai": "tri", "maiChattawa-thai": "chattawa"}
    for m in above_marks + tone_marks:
        if m in glyphs and "_top" in glyphs[m].anchors:
            ax, ay = glyphs[m].anchors["_top"]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_{wide_tones.get(m, 'top')};")
        elif m in glyphs and "_mid" in glyphs[m].anchors:       # ็, centred on the letter
            ax, ay = glyphs[m].anchors["_mid"]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_mid;")
    for m in below_marks:
        if m in glyphs and "_bottom" in glyphs[m].anchors:
            ax, ay = glyphs[m].anchors["_bottom"]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_bottom;")
    for m in tone_marks:
        if m in glyphs and "_top" in glyphs[m].anchors:
            ax, ay = glyphs[m].anchors["_top"]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_tone;")
    latin_marks = [(LATIN_MARKS_ABOVE, "latnTop"), (LATIN_MARKS_BELOW, "latnBottom")]
    for names, anchor in latin_marks:
        for m in names:
            ax, ay = glyphs[m].anchors["_" + anchor]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_{anchor};")
    lines.append("")

    # GSUB: ccmp (Mandatory Thai composition/decomposition & contextual alternates)
    lines += [
        "feature ccmp {",
        "  # 1. Decompose SARA AM (ำ) into nikhahit (ํ) + saraAa (า) so tone marks center cleanly",
        "  lookup thai_decompose_am {",
        "    sub saraAm-thai by nikhahit-thai saraAa-thai;",
        "  } thai_decompose_am;",
        "",
        "  # 2. Drop the lower part of ญ and ฐ before below-vowels (resilient to Tone+BelowVowel order)",
        "  lookup thai_removable_foot {",
        "    lookupflag UseMarkFilteringSet @thai_below_triggers;",
        "    sub [yoYing-thai thoThan-thai]' @thai_below_triggers by [yoYing-thai.less thoThan-thai.less];",
        "  } thai_removable_foot;",
        "",
        "  # 3. Shift above-vowels (including ็ and ๎) left over tall-tail consonants (ป ฝ ฟ)",
        "  lookup thai_tall_tail_above {",
        "    lookupflag 0;",
        "    sub @thai_tall_tail [saraI-thai saraIi-thai saraUe-thai saraUee-thai maiHanAkat-thai nikhahit-thai maiTaikhu-thai yamakkan-thai]' by [saraI-thai.left saraIi-thai.left saraUe-thai.left saraUee-thai.left maiHanAkat-thai.left nikhahit-thai.left maiTaikhu-thai.left yamakkan-thai.left];",
        "  } thai_tall_tail_above;",
        "",
        "  # 3b. Uniform full-size above-vowels across all consonants (ว/ร/ง use the same ิ/ี/ึ/ื size as นิด!)",
        "",
        "  # 4. Compact .high tone marks when stacked above an above-vowel",
        "  lookup thai_stacked_tones {",
        "    lookupflag 0;",
        "    sub @thai_above_vowels [maiEk-thai maiTho-thai maiTri-thai maiChattawa-thai thanthakhat-thai]' by [maiEk-thai.high maiTho-thai.high maiTri-thai.high maiChattawa-thai.high thanthakhat-thai.high];",
        "  } thai_stacked_tones;",
        "",
        "  # 5. Compact .low below-vowels under descending ฎ, ฏ, ฤ, ฦ (resilient to Tone+BelowVowel order)",
        "  lookup thai_low_below {",
        "    lookupflag UseMarkFilteringSet @thai_below_triggers;",
        "    sub [doChada-thai toPatak-thai ru-thai lu-thai] [saraU-thai saraUu-thai]' by [saraU-thai.low saraUu-thai.low];",
        "  } thai_low_below;",
        "",
        "  # 6. i and j lose their dot under a combining accent (i + ◌́ = í)",
        "  lookup latin_soft_dotted {",
        "    lookupflag UseMarkFilteringSet @MC_latnTop;",
        "    sub [i j]' @MC_latnTop by [dotlessi dotlessj];",
        "  } latin_soft_dotted;",
        "} ccmp;",
        "",
    ]

    # GSUB: locl (Romanian and Moldavian write ş ţ with a comma), liga, tnum, ss01
    lines += [
        "feature locl {",
        "  script latn;",
        "  language ROM exclude_dflt;",
        "  lookup romanian_comma {",
        "    sub [Scedilla scedilla uni0162 uni0163] by [Scommaaccent scommaaccent uni021A uni021B];",
        "  } romanian_comma;",
        "  language MOL exclude_dflt;",
        "  lookup romanian_comma;",
        "} locl;",
        "",
        "feature liga {",
        "  lookupflag 0;",
        "  sub f i by f_i;",
        "  sub f l by f_l;",
        "  sub [ru-thai lu-thai] lakkhangyao-thai' by lakkhangyao-thai.lig;",
        "} liga;",
        "",
        "feature tnum {",
        "  sub [zero one two three four five six seven eight nine] by [zero.tnum one.tnum two.tnum three.tnum four.tnum five.tnum six.tnum seven.tnum eight.tnum nine.tnum];",
        "  sub [zero-thai one-thai two-thai three-thai four-thai five-thai six-thai seven-thai eight-thai nine-thai] by [zero-thai.tnum one-thai.tnum two-thai.tnum three-thai.tnum four-thai.tnum five-thai.tnum six-thai.tnum seven-thai.tnum eight-thai.tnum nine-thai.tnum];",
        "} tnum;",
        "",
        "feature ss01 {",
        "  featureNames {",
        '    name "Display Alternates";',
        "  };",
        *[f"  sub {n} by {n}.ss01;" for n in ["a"] + [n for n in family["a"] if not n.endswith(".ss01")]],
        "  sub loLing-thai by loLing-thai.ss01;",
        "  sub soSua-thai by soSua-thai.ss01;",
        "  sub roRua-thai by roRua-thai.ss01;",
        "} ss01;",
        "",
    ]

    # GPOS: mark (Mark-to-Base for Thai consonants + dottedCircle)
    lines.append("feature mark {")
    lines.append("  lookup mark_top_base {")
    for name in bases:
        g = glyphs[name]
        if "top" in g.anchors:
            ax, ay = g.anchors["top"]
            mx, my = g.anchors["mid"]
            wide = " ".join(f"<anchor {round(g.anchors.get(k, g.anchors['top'])[0])} {round(ay)}> mark @MC_{k}" for k in wide_tones.values())
            lines.append(f"    pos base {name} <anchor {round(ax)} {round(ay)}> mark @MC_top <anchor {round(mx)} {round(my)}> mark @MC_mid {wide};")
    lines.append("  } mark_top_base;")
    lines.append("")
    lines.append("  lookup mark_bottom_base {")
    for name in bases:
        g = glyphs[name]
        if "bottom" in g.anchors:
            ax, ay = g.anchors["bottom"]
            lines.append(f"    pos base {name} <anchor {round(ax)} {round(ay)}> mark @MC_bottom;")
    lines.append("  } mark_bottom_base;")
    for _, anchor in latin_marks:
        lines.append(f"  lookup mark_{anchor} {{")
        for name in bases:
            if anchor in glyphs[name].anchors:
                ax, ay = glyphs[name].anchors[anchor]
                lines.append(f"    pos base {name} <anchor {round(ax)} {round(ay)}> mark @MC_{anchor};")
        lines.append(f"  }} mark_{anchor};")
    lines.append("} mark;")
    lines.append("")

    # GPOS: mkmk (Mark-to-Mark: stacked tone marks above above-vowels & nikhahit)
    lines.append("feature mkmk {")
    lines.append("  lookup mkmk_tone_over_vowel {")
    for m in above_marks:
        if m in glyphs and "top" in glyphs[m].anchors:
            ax, ay = glyphs[m].anchors["top"]
            lines.append(f"    pos mark {m} <anchor {round(ax)} {round(ay)}> mark @MC_tone;")
    lines.append("  } mkmk_tone_over_vowel;")
    for names, anchor in latin_marks:
        lines.append(f"  lookup mkmk_{anchor} {{")
        lines.append(f"    lookupflag UseMarkFilteringSet @MC_{anchor};")
        for m in names:
            ax, ay = glyphs[m].anchors[anchor]
            lines.append(f"    pos mark {m} <anchor {round(ax)} {round(ay)}> mark @MC_{anchor};")
        lines.append(f"  }} mkmk_{anchor};")
    lines.append("} mkmk;")
    lines.append("")

    # GPOS: kern (Class-Based Optical Latin + Thai Kerning, weight-calibrated)
    # Heavier weights soften negative kerns so thick strokes keep clean air, and widen
    # the positive kerns that protect tails.
    def k_val(v: int) -> int:
        regular = int(round(v * 1.04))
        semibold = int(round(v * (0.88 if v < 0 else 1.24)))
        # An even difference, so Medium is a whole number and equals the variable font at 500
        semibold += (semibold - regular) % 2
        if style.wght <= 600:
            return int(round(regular + (semibold - regular) * (style.wght - 400) / 200.0))
        return int(round(v * style.by(1.04, 0.88 if v < 0 else 1.24)))

    def cls_def(cname: str, members: List[str]) -> str:
        present = [m for m in members if m in glyphs]
        return f"{cname} = [{' '.join(present)}];" if present else ""

    # ď ľ ť Ľ end in an upright caron, so they keep their own spacing
    own_spacing = {"dcaron", "lcaron", "tcaron", "Lcaron", "Ldot", "ldot", "ij", "napostrophe", "fraction"}

    def fam(*roots: str) -> List[str]:
        return [n for r in roots for n in [r, *family.get(r, [])] if n not in own_spacing]

    KERN_LETTERS = ["T", "V", "W", "Y", "L", "P", "F", "K", "r", "s", "t", "v", "w", "y", "p"]
    # Marks wide enough to come near a leading โ/ใ/ไ; ่ ้ ๋ ์ ั stay clear of it
    thai_wide_marks = [m for m in above_marks if m.split("-")[0] in ("saraI", "saraIi", "saraUe", "saraUee", "maiTaikhu") and m in glyphs]
    thai_wide_marks += [m for m in ("maiTri-thai",) if m in glyphs]
    kern_classes = [
        ("@K_A", fam("A", "AE")),
        ("@K_O", fam("O", "Oslash", "Q", "C", "G", "D")),
        ("@K_U", fam("U")),
        ("@K_a", fam("a", "a.ss01", "ae")),
        ("@K_e", fam("e", "o", "oslash", "c", "d", "q")),
        ("@K_u", fam("u", "mu")),
        ("@K_j", fam("j")),
        # Letters that kern on their own take their accented forms along
        *[(f"@K_{x}", fam(x)) for x in KERN_LETTERS],
        ("@K_punct", ["period", "comma", "ellipsis"]),
        ("@K_quote", ["quotesingle", "quotedbl", "quoteleft", "quotedblleft", "quoteright", "quotedblright"]),
        ("@K_lopen", ["parenleft", "bracketleft", "braceleft"]),
        ("@K_rclose", ["parenright", "bracketright", "braceright"]),
        ("@K_thai_tail", ["soSala-thai", "soSua-thai", "soSua-thai.ss01", "hoNokhuk-thai", "loChula-thai"]),
        ("@K_thai_lead_high", ["saraO-thai", "saraAiMaimuan-thai", "saraAiMaimalai-thai"]),
        ("@K_thai_tall_or_beak", ["poPla-thai", "foFa-thai", "foFan-thai", "phoPhan-thai", "loChula-thai"]),
        ("@K_thai_ro", ["roRua-thai", "roRua-thai.ss01"]),
        ("@K_thai_wide_marks", thai_wide_marks),
    ]

    class_names_active = set()
    for cname, members in kern_classes:
        line = cls_def(cname, members)
        if line:
            lines.append(line)
            class_names_active.add(cname)
    lines.append("")

    kern_pairs: List[Tuple[str, str, int]] = [
        # Latin uppercase-uppercase & uppercase-lowercase (class-based!)
        ("@K_A", "V", -38), ("V", "@K_A", -38), ("@K_A", "W", -26), ("W", "@K_A", -26),
        ("@K_A", "Y", -38), ("Y", "@K_A", -38), ("@K_A", "T", -30), ("T", "@K_A", -30),
        ("@K_A", "@K_O", -14), ("@K_O", "@K_A", -14), ("@K_O", "V", -16), ("@K_O", "Y", -18),
        ("@K_O", "T", -14), ("@K_O", "W", -12),
        ("@K_A", "@K_e", -12), ("@K_A", "t", -14), ("@K_A", "v", -16), ("@K_A", "w", -14), ("@K_A", "y", -16),
        ("@K_A", "@K_quote", -36), ("@K_quote", "@K_A", -36),
        ("L", "T", -40), ("L", "V", -42), ("L", "Y", -50), ("L", "W", -30),
        ("L", "@K_e", -18), ("L", "@K_a", -12), ("L", "@K_u", -14), ("L", "y", -22), ("L", "@K_quote", -34),
        ("T", "@K_e", -34), ("T", "@K_a", -32), ("T", "@K_u", -24), ("T", "r", -24), ("T", "s", -22), ("T", "w", -20), ("T", "y", -18), ("T", "@K_punct", -48), ("T", "hyphen", -24),
        ("V", "@K_a", -26), ("V", "@K_e", -28), ("V", "@K_u", -18), ("V", "y", -14), ("V", "@K_punct", -48),
        ("W", "@K_a", -20), ("W", "@K_e", -22), ("W", "@K_u", -14), ("W", "y", -12), ("W", "@K_punct", -38),
        ("Y", "@K_a", -32), ("Y", "@K_e", -34), ("Y", "@K_u", -24), ("Y", "p", -24), ("Y", "@K_punct", -52),
        ("P", "@K_A", -42), ("P", "@K_a", -22), ("P", "@K_e", -18), ("P", "@K_punct", -55),
        ("F", "@K_A", -44), ("F", "@K_a", -24), ("F", "@K_e", -22), ("F", "@K_u", -14), ("F", "r", -16), ("F", "@K_punct", -52),
        ("K", "@K_e", -18), ("K", "@K_u", -14), ("K", "y", -16), ("K", "v", -14),
        # Latin lowercase, quotes & brackets
        ("r", "@K_a", -14), ("r", "@K_e", -12), ("r", "t", -8), ("r", "y", -12), ("r", "v", -10), ("r", "@K_punct", -35),
        ("t", "@K_e", -10), ("t", "@K_a", -8), ("t", "@K_quote", -14),
        ("f", "@K_e", -12), ("f", "@K_a", -10), ("f", "f", 14), ("f", "@K_quote", 26), ("f", "question", 18), ("f", "exclam", 16), ("f", "@K_rclose", 22),
        ("y", "@K_e", -16), ("y", "@K_a", -16), ("y", "@K_punct", -32), ("y", "@K_quote", -14),
        ("v", "@K_e", -14), ("v", "@K_a", -16), ("v", "@K_punct", -32), ("v", "@K_quote", -14),
        ("w", "@K_e", -12), ("w", "@K_a", -16), ("w", "@K_punct", -26), ("w", "@K_quote", -12),
        ("@K_a", "y", -14), ("@K_e", "y", -12), ("@K_a", "w", -12), ("@K_a", "v", -12),
        ("@K_quote", "@K_a", -18), ("@K_quote", "@K_e", -18), ("@K_quote", "r", -18), ("@K_quote", "s", -18),
        ("@K_lopen", "@K_j", 48),
        ("seven", "four", -22), ("seven", "@K_punct", -38),
        # Thai optical kerning (consonants + saraAa, including ถา, ภา, ร.ss01+า)
        ("koKai-thai", "saraAa-thai", -16),
        ("thoThung-thai", "saraAa-thai", -16),
        ("phoSamphao-thai", "saraAa-thai", -14),
        ("roRua-thai", "saraAa-thai", -20),
        ("roRua-thai.ss01", "saraAa-thai", -20),
        ("woWaen-thai", "saraAa-thai", -18),
        ("choChan-thai", "saraAa-thai", -16),
        # Thai protective positive kerns: overhanging right tails before closing brackets & saraAa
        ("@K_thai_tail", "@K_rclose", 42),
        ("@K_thai_tail", "saraAa-thai", 22),
        ("choChang-thai", "saraAa-thai", 14),
        # Gentle clearance on unmarked โร and โ/ใ/ไ + ฑ (ฑ has -30u left_trim), keeping อะไร/ใคร/ไง natural;
        # stronger protective clearance under wide marks (ไรี่/ใรี่/โรี่/ไงี่/โป๊) is applied contextually below.
        ("saraO-thai", "roRua-thai", 10),
        ("saraO-thai", "roRua-thai.ss01", 10),
        ("saraO-thai", "thoNangmontho-thai", 22),
        ("saraAiMaimuan-thai", "thoNangmontho-thai", 22),
        ("saraAiMaimalai-thai", "thoNangmontho-thai", 22),
        ("saraO-thai", "koKai-thai", -10),
        ("saraAiMaimuan-thai", "koKai-thai", -10),
        ("saraAiMaimalai-thai", "koKai-thai", -10),
    ]
    kern_pairs = [
        (f"@K_{a}" if a in KERN_LETTERS else a, f"@K_{b}" if b in KERN_LETTERS else b, v) for a, b, v in kern_pairs
    ]
    # Emit explicit glyph-to-glyph pairs FIRST in their own lookup so class rules NEVER shadow them!
    glyph_kern = [(a, b, v) for (a, b, v) in kern_pairs if not a.startswith("@") and not b.startswith("@")]
    class_kern = [(a, b, v) for (a, b, v) in kern_pairs if a.startswith("@") or b.startswith("@")]

    lines.append("feature kern {")
    lines.append("  lookup kern_glyph_pairs {")
    lines.append("    lookupflag IgnoreMarks;")
    for a, b, val in glyph_kern:
        if a in glyphs and b in glyphs:
            lines.append(f"    pos {a} {b} {k_val(val)};")
    lines.append("  } kern_glyph_pairs;")
    lines.append("  lookup kern_class_pairs {")
    lines.append("    lookupflag IgnoreMarks;")
    for a, b, val in class_kern:
        a_ok = (a in class_names_active) if a.startswith("@") else (a in glyphs)
        b_ok = (b in class_names_active) if b.startswith("@") else (b in glyphs)
        if a_ok and b_ok:
            lines.append(f"    pos {a} {b} {k_val(val)};")
    lines.append("  } kern_class_pairs;")
    lines.append("  # Contextual protective spacing: only widen โ/ใ/ไ before ร/ง/ป/ฝ/ฟ/พ/ฬ/ฑ under a wide mark (ิ ี ึ ื ็ ๊)")
    lines.append("  lookup kern_thai_marked_lead {")
    lines.append("    lookupflag UseMarkFilteringSet @K_thai_wide_marks;")
    lines.append(f"    pos [saraAiMaimalai-thai saraAiMaimuan-thai]' <0 0 {k_val(64)} 0> @K_thai_ro @K_thai_wide_marks;")
    lines.append(f"    pos saraO-thai' <0 0 {k_val(38)} 0> @K_thai_ro @K_thai_wide_marks;")
    lines.append(f"    pos [saraAiMaimalai-thai saraAiMaimuan-thai]' <0 0 {k_val(56)} 0> ngoNgu-thai @K_thai_wide_marks;")
    lines.append(f"    pos saraO-thai' <0 0 {k_val(36)} 0> ngoNgu-thai @K_thai_wide_marks;")
    lines.append(f"    pos @K_thai_lead_high' <0 0 {k_val(36)} 0> @K_thai_tall_or_beak @K_thai_wide_marks;")
    lines.append(f"    pos @K_thai_lead_high' <0 0 {k_val(16)} 0> thoNangmontho-thai @K_thai_wide_marks;")
    lines.append("  } kern_thai_marked_lead;")
    lines.append("} kern;")
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# UFO Writer
# ---------------------------------------------------------------------------

def make_ufo(style: StyleParams, glyphs: Dict[str, GlyphData], fea_text: str) -> ufoLib2.Font:
    ufo = ufoLib2.Font()
    ufo.info.familyName = "Aun Sans"
    ufo.info.styleName = style.name
    ufo.info.unitsPerEm = 1000
    ufo.info.ascender = 1135
    ufo.info.descender = -380
    ufo.info.capHeight = int(round(style.cap_h))
    ufo.info.xHeight = int(round(style.x_h))
    ufo.info.openTypeOS2WeightClass = style.wght
    ufo.info.openTypeOS2TypoAscender = 1135
    ufo.info.openTypeOS2TypoDescender = -380
    ufo.info.openTypeOS2TypoLineGap = 0
    ufo.info.openTypeOS2WinAscent = 1145
    ufo.info.openTypeOS2WinDescent = 415
    ufo.info.openTypeHheaAscender = 1135
    ufo.info.openTypeHheaDescender = -380
    ufo.info.openTypeHheaLineGap = 0
    ufo.info.versionMajor = VERSION_MAJOR
    ufo.info.versionMinor = VERSION_MINOR
    ufo.info.copyright = COPYRIGHT_STR
    ufo.features.text = fea_text

    for name, gd in glyphs.items():
        ug = ufo.newGlyph(name)
        ug.width = int(round(gd.width))
        if gd.unicode is not None:
            ug.unicode = gd.unicode
        if gd.contours:
            pen = ug.getPen()
            draw_contours_to_pen(gd.contours, pen)
        for aname, (ax, ay) in gd.anchors.items():
            ug.appendAnchor({"name": aname, "x": round(ax), "y": round(ay)})

    return ufo


def write_ufo(style: StyleParams, glyphs: Dict[str, GlyphData], fea_text: str) -> pathlib.Path:
    SRC_UFO_DIR.mkdir(parents=True, exist_ok=True)
    out_path = SRC_UFO_DIR / f"AunSans-{style.name}.ufo"
    make_ufo(style, glyphs, fea_text).save(out_path, overwrite=True)
    return out_path


def make_designspace() -> DesignSpaceDocument:
    """One weight axis with the four masters and the five named weights."""
    doc = DesignSpaceDocument()
    axis = AxisDescriptor()
    axis.name, axis.tag = "Weight", "wght"
    axis.minimum, axis.default, axis.maximum = 300, 400, 700
    doc.addAxis(axis)
    for style in MASTERS:
        src = SourceDescriptor()
        src.filename = f"AunSans-{style.name}.ufo"
        src.name = f"AunSans-{style.name}"
        src.familyName, src.styleName = "Aun Sans", style.name
        src.location = {"Weight": style.wght}
        doc.addSource(src)
    for style in SHIPPED:
        inst = InstanceDescriptor()
        inst.familyName, inst.styleName = "Aun Sans", style.name
        inst.postScriptFontName = f"AunSans-{style.name}"
        inst.location = {"Weight": style.wght}
        doc.addInstance(inst)
    return doc


# ---------------------------------------------------------------------------
# TTF / OTF / WOFF2 Compiler (via fontTools.fontBuilder)
# ---------------------------------------------------------------------------

def stat_value(style: StyleParams) -> dict:
    value = {"value": style.wght, "name": style.name, "flags": 0x2 if style.wght == 400 else 0x0}
    if style.wght == 400:
        value["linkedValue"] = 700     # the B button in office apps goes to Bold
    return value


def make_font(style: StyleParams, glyphs: Dict[str, GlyphData], fea_text: str, is_ttf: bool, quadratic=None) -> TTFont:
    """Compile one weight. `quadratic` supplies ready TrueType outlines (needed for variable font masters)."""
    panose_weight, underline = WEIGHTS[style.wght]
    glyph_order = [".notdef"] + [k for k in glyphs if k != ".notdef"]
    cmap = {gd.unicode: name for name, gd in glyphs.items() if gd.unicode is not None}

    fb = FontBuilder(1000, isTTF=is_ttf)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)

    if is_ttf:
        glyf_dict = {}
        for name in glyph_order:
            gd = glyphs[name]
            tt_pen = TTGlyphPen(None)
            if quadratic is not None:
                quadratic[name].draw(tt_pen)
            elif gd.contours:
                cu2qu = Cu2QuPen(tt_pen, max_err=1.0, reverse_direction=True)
                draw_contours_to_pen(gd.contours, cu2qu)
            g = tt_pen.glyph()
            # Mark multi-contour overlapping strokes with OVERLAP_SIMPLE (0x40) per OpenType spec
            if g.numberOfContours > 1 and getattr(g, "flags", None):
                g.flags[0] |= 0x40
            glyf_dict[name] = g
        fb.setupGlyf(glyf_dict)
        metrics = {}
        for name in glyph_order:
            g = glyf_dict[name]
            lsb = g.xMin if hasattr(g, "xMin") and g.numberOfContours != 0 else 0
            metrics[name] = (int(round(glyphs[name].width)), int(lsb))
        fb.setupHorizontalMetrics(metrics)
        fb.setupMaxp()
    else:
        charstrings = {}
        metrics = {}
        for name in glyph_order:
            gd = glyphs[name]
            w = int(round(gd.width))
            t2_pen = T2CharStringPen(w, None)
            if gd.contours:
                draw_contours_to_pen(gd.contours, t2_pen)
            charstrings[name] = t2_pen.getCharString()
            if gd.contours:
                from engine import contours_bbox
                x0, _, _, _ = contours_bbox(gd.contours)
                lsb = int(round(x0))
            else:
                lsb = 0
            metrics[name] = (w, lsb)
        fb.setupCFF(
            psName=f"AunSans-{style.name}",
            fontInfo={
                "FullName": f"Aun Sans {style.name}",
                "FamilyName": "Aun Sans",
                "Weight": style.name,
                "Notice": COPYRIGHT_STR,
                "UnderlinePosition": -100,
                "UnderlineThickness": underline,
            },
            charStringsDict=charstrings,
            privateDict={
                "defaultWidthX": 580,
                "nominalWidthX": 0,
                "BlueValues": [-14, 0, 530, 544, 570, 580, 720, 734, 760, 774],
                "OtherBlues": [-254, -240],
                "StdHW": int(round(style.l_bar)),
                "StdVW": int(round(style.l_stem)),
            },
        )
        fb.setupHorizontalMetrics(metrics)
        fb.setupMaxp()

    # Zero-clip mobile vertical metrics (+1135 / -380 line-box gives headroom above ฐี์ and below ฤุ/ฎู!)
    fb.setupHorizontalHeader(ascent=1135, descent=-380, lineGap=0)

    # OpenType RIBBI-compliant Naming table: Regular and Bold are one linked family
    # (ID1="Aun Sans"), so the B button finds the real Bold. Light, Medium and SemiBold use
    # ID1="Aun Sans <Weight>", ID2="Regular", and ID16/ID17 group all five.
    is_bold = style.wght == 700
    linked = style.wght in (400, 700)
    name_strings = {
        "copyright": COPYRIGHT_STR,
        "familyName": "Aun Sans" if linked else f"Aun Sans {style.name}",
        "styleName": "Bold" if is_bold else "Regular",
        "uniqueFontIdentifier": f"{VERSION_STR};AUNS;AunSans-{style.name}",
        "fullName": f"Aun Sans {style.name}",
        "version": f"Version {VERSION_STR}",
        "psName": f"AunSans-{style.name}",
        "typographicFamily": "Aun Sans",
        "typographicSubfamily": style.name,
        "description": "Crisp Humanist Latin & Modern Loopless Thai UI font for dating apps",
        "licenseDescription": LICENSE_STR,
        "licenseInfoURL": LICENSE_URL,
    }
    fb.setupNameTable(name_strings)

    # OS/2 table with USE_TYPO_METRICS (bit 7) + BOLD (bit 5) or REGULAR (bit 6), matching ID2 and macStyle
    fs_sel = (1 << 7) | (1 << 5 if is_bold else 1 << 6)
    panose = {
        "bFamilyType": 2,
        "bSerifStyle": 11,
        "bWeight": panose_weight,
        "bProportion": 3,
        "bContrast": 2,
        "bStrokeVariation": 2,
        "bArmStyle": 3,
        "bLetterForm": 2,
        "bMidline": 2,
        "bXHeight": 4,
    }
    # Basic Latin, Latin-1, Extended-A, Extended-B, modifiers, combining marks, Thai, Extended Additional, punctuation
    ul_ur1 = sum(1 << b for b in (0, 1, 2, 3, 5, 6, 24, 29, 31))
    ul_ur2 = (1 << 1) | (1 << 5) | (1 << 16) | (1 << 23)   # Currency (33), Arrows (37), Geometric (48), Misc Symbols (55)
    fb.setupOS2(
        version=4,
        achVendID="AUNS",
        panose=panose,
        sTypoAscender=1135,
        sTypoDescender=-380,
        sTypoLineGap=0,
        usWinAscent=1145,
        usWinDescent=415,
        sxHeight=int(round(style.x_h)),
        sCapHeight=int(round(style.cap_h)),
        usWeightClass=style.wght,
        fsSelection=fs_sel,
        fsType=0,
        ulUnicodeRange1=ul_ur1,
        ulUnicodeRange2=ul_ur2,
        # Western, Central European, Turkish, Baltic, Vietnamese, Thai
        ulCodePageRange1=sum(1 << b for b in (0, 1, 4, 7, 8, 16)),
    )
    fb.setupPost(underlinePosition=-100, underlineThickness=underline)

    font = fb.font
    font["head"].fontRevision = FONT_REV
    font["head"].macStyle = 1 if is_bold else 0

    # Minimal STAT table: this weight's place on the wght axis
    buildStatTable(
        font,
        axes=[{
            "tag": "wght",
            "name": "Weight",
            "ordering": 0,
            "values": [stat_value(style)],
        }],
    )
    # Standard Google Fonts non-hinting prep + gasp tables for TTF/WOFF2:
    # enables symmetric grayscale AA and prevents FreeType auto-hinter from
    # independently shifting base consonant stems vs zero-width Thai marks (±1px drift).
    if is_ttf:
        gasp = newTable("gasp")
        gasp.gaspRange = {65535: 0x000F}
        font["gasp"] = gasp
        prep = newTable("prep")
        prog = ttProgram.Program()
        prog.fromAssembly([
            "PUSHW[ ]", "511", "SCANCTRL[ ]",
            "PUSHW[ ]", "4", "SCANTYPE[ ]",
        ])
        prep.program = prog
        font["prep"] = prep

    # Compile OpenType GDEF/GSUB/GPOS features
    addOpenTypeFeaturesFromString(font, fea_text)
    return font


def compile_font_binaries(style: StyleParams, glyphs: Dict[str, GlyphData], fea_text: str) -> Dict[str, pathlib.Path]:
    """Write the .ttf, .otf and .woff2 (from the TrueType outlines) of one weight."""
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {ext: DIST_DIR / f"AunSans-{style.name}.{ext}" for ext in ("ttf", "woff2", "otf")}
    font = make_font(style, glyphs, fea_text, is_ttf=True)
    font.save(outputs["ttf"])
    font.flavor = "woff2"
    font.save(outputs["woff2"])
    otf = make_font(style, glyphs, fea_text, is_ttf=False)
    try:
        from fontTools.ttLib.removeOverlaps import removeOverlaps
        removeOverlaps(otf)
    except ImportError:
        pass  # skia-pathops is optional; install it to union overlapping contours in static CFF v1 .otf
    otf.save(outputs["otf"])
    return outputs


def compile_variable_font(masters: List[Tuple[StyleParams, Dict[str, GlyphData], str]]) -> Dict[str, pathlib.Path]:
    """Merge the masters into one font with a wght axis from 300 to 700."""
    ufos = [make_ufo(*m) for m in masters]
    fonts_to_quadratic(ufos, max_err=1.0, reverse_direction=True)   # same points in every master
    doc = make_designspace()
    for src, master, ufo in zip(doc.sources, masters, ufos):
        src.font = make_font(*master, is_ttf=True, quadratic=ufo)
    font, _, _ = varLib.build(doc)

    # Its own family name, so it can be installed next to the separate weights
    names = font["name"]
    for name_id, text in {
        1: "Aun Sans Variable", 2: "Regular", 3: f"{VERSION_STR};AUNS;AunSansVariable", 4: "Aun Sans Variable",
        6: "AunSansVariable-Regular", 16: "Aun Sans Variable", 17: "Regular", 25: "AunSansVariable",
    }.items():
        names.setName(text, name_id, 3, 1, 0x409)
        if names.getName(name_id, 1, 0, 0):
            names.setName(text, name_id, 1, 0, 0)
    buildStatTable(font, axes=[{"tag": "wght", "name": "Weight", "ordering": 0, "values": [
        stat_value(st) for st in SHIPPED]}])

    outputs = {ext: DIST_DIR / f"AunSans-Variable.{ext}" for ext in ("ttf", "woff2")}
    font.save(outputs["ttf"])
    font.flavor = "woff2"
    font.save(outputs["woff2"])
    return outputs


def build_all() -> None:
    masters = []
    for style in MASTERS:
        glyphs = build_latin_glyphs(style)
        family = build_latin_ext(style, glyphs)
        glyphs.update(build_thai_glyphs(style))
        masters.append((style, glyphs, generate_features_fea(glyphs, family, style)))
    light, regular, semibold, bold = masters
    medium = interpolate_glyphs(regular[1], semibold[1], 0.5)
    weights = [light, regular, (MEDIUM, medium, generate_features_fea(medium, family, MEDIUM)), semibold, bold]

    for master in masters:
        print(f"UFO: {write_ufo(*master)}")
    make_designspace().write(SRC_UFO_DIR / "AunSans.designspace")
    built = [(style.name, compile_font_binaries(style, glyphs, fea)) for style, glyphs, fea in weights]
    built.append(("Variable", compile_variable_font(masters)))
    for name, bins in built:
        print(f"Built {name} ({len(medium)} glyphs): " + ", ".join(f"{p.name} {p.stat().st_size:,} bytes" for p in bins.values()))
    print(f"Blueprint data: {render_blueprint.main()}")


if __name__ == "__main__":
    build_all()
