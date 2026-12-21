"""
Aun Sans (อุ่น แซนส์) — OpenType Compiler & UFO / TTF / OTF / WOFF2 Builder

Builds Regular (400) and SemiBold (600) masters from the parametric Latin +
Modern Looped Thai glyph builders, writes UFO v3 sources, compiles full Thai
OpenType shaping (GDEF, ccmp, liga, tnum, ss01, mark, mkmk, kern), and
exports production-ready .ttf, .otf, and .woff2 font binaries.
"""

from __future__ import annotations

import pathlib
from typing import Dict, List, Tuple

import ufoLib2
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import ttProgram

from engine import REGULAR, SEMIBOLD, GlyphData, StyleParams, draw_contours_to_pen
from glyphs_latin import build_latin_glyphs
from glyphs_thai import build_thai_glyphs

ROOT = pathlib.Path("/home/robot/fontlab")
SRC_UFO_DIR = ROOT / "sources"
DIST_DIR = ROOT / "dist"


# ---------------------------------------------------------------------------
# OpenType Feature File (.fea) Generator
# ---------------------------------------------------------------------------

def generate_features_fea(glyphs: Dict[str, GlyphData]) -> str:
    """Build complete Adobe Feature File (.fea) with GDEF, GSUB, and GPOS."""
    lines: List[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "languagesystem thai dflt;",
        "",
    ]

    # Classify glyphs for GDEF & anchor lookups
    above_marks = [
        "saraI-thai", "saraIi-thai", "saraUe-thai", "saraUee-thai",
        "maiHanAkat-thai", "nikhahit-thai", "maiTaikhu-thai", "yamakkan-thai",
        "saraI-thai.left", "saraIi-thai.left", "saraUe-thai.left",
        "saraUee-thai.left", "maiHanAkat-thai.left", "nikhahit-thai.left",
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
    all_marks = [m for m in (above_marks + tone_marks + below_marks) if m in glyphs]
    ligatures = [g for g in ("f_i", "f_l", "lakkhangyao-thai.lig") if g in glyphs]
    bases = [
        name for name in glyphs
        if name not in all_marks and name not in ligatures and name not in (".notdef", ".null", "CR")
    ]

    tall_tail = [g for g in ("poPla-thai", "foFa-thai", "foFan-thai", "loChula-thai") if g in glyphs]

    lines.append(f"@GDEF_Base = [{' '.join(bases)}];")
    lines.append(f"@GDEF_Ligature = [{' '.join(ligatures)}];")
    lines.append(f"@GDEF_Mark = [{' '.join(all_marks)}];")
    lines.append(f"@thai_tall_tail = [{' '.join(tall_tail)}];")
    lines.append(f"@thai_above_vowels = [{' '.join([m for m in above_marks if m in glyphs])}];")
    lines.append("")

    # Explicit GDEF table (critical for HarfBuzz / CoreText Thai shaping)
    lines += [
        "table GDEF {",
        "  GlyphClassDef @GDEF_Base, @GDEF_Ligature, @GDEF_Mark, ;",
        "} GDEF;",
        "",
    ]

    # Mark classes for GPOS
    for m in above_marks + tone_marks:
        if m in glyphs and "_top" in glyphs[m].anchors:
            ax, ay = glyphs[m].anchors["_top"]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_top;")
    for m in below_marks:
        if m in glyphs and "_bottom" in glyphs[m].anchors:
            ax, ay = glyphs[m].anchors["_bottom"]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_bottom;")
    for m in tone_marks:
        if m in glyphs and "_top" in glyphs[m].anchors:
            ax, ay = glyphs[m].anchors["_top"]
            lines.append(f"markClass {m} <anchor {round(ax)} {round(ay)}> @MC_tone;")
    lines.append("")

    # GSUB: ccmp (Mandatory Thai composition/decomposition & contextual alternates)
    lines += [
        "feature ccmp {",
        "  # 1. Decompose SARA AM (ำ) into nikhahit (ํ) + saraAa (า) so tone marks center cleanly",
        "  lookup thai_decompose_am {",
        "    sub saraAm-thai by nikhahit-thai saraAa-thai;",
        "  } thai_decompose_am;",
        "",
        "  # 2. Remove detached bottom foot on ญ and ฐ before below-vowels (ุ ู ฺ)",
        "  lookup thai_removable_foot {",
        "    sub [yoYing-thai thoThan-thai]' [saraU-thai saraUu-thai phinthu-thai] by [yoYing-thai.less thoThan-thai.less];",
        "  } thai_removable_foot;",
        "",
        "  # 3. Shift above-vowels left over tall-tail consonants (ป ฝ ฟ ฬ)",
        "  lookup thai_tall_tail_above {",
        "    sub @thai_tall_tail [saraI-thai saraIi-thai saraUe-thai saraUee-thai maiHanAkat-thai nikhahit-thai]' by [saraI-thai.left saraIi-thai.left saraUe-thai.left saraUee-thai.left maiHanAkat-thai.left nikhahit-thai.left];",
        "  } thai_tall_tail_above;",
        "",
        "  # 4. Compact .high tone marks when stacked above an above-vowel",
        "  lookup thai_stacked_tones {",
        "    sub @thai_above_vowels [maiEk-thai maiTho-thai maiTri-thai maiChattawa-thai thanthakhat-thai]' by [maiEk-thai.high maiTho-thai.high maiTri-thai.high maiChattawa-thai.high thanthakhat-thai.high];",
        "  } thai_stacked_tones;",
        "",
        "  # 5. Lowered .low below-vowels under descending ฎ and ฏ",
        "  lookup thai_low_below {",
        "    sub [doChada-thai toPatak-thai] [saraU-thai saraUu-thai]' by [saraU-thai.low saraUu-thai.low];",
        "  } thai_low_below;",
        "} ccmp;",
        "",
    ]

    # GSUB: liga, tnum, ss01
    lines += [
        "feature liga {",
        "  sub f i by f_i;",
        "  sub f l by f_l;",
        "  sub [ru-thai lu-thai] lakkhangyao-thai' by lakkhangyao-thai.lig;",
        "} liga;",
        "",
        "feature tnum {",
        "  sub [zero one two three four five six seven eight nine] by [zero.tnum one.tnum two.tnum three.tnum four.tnum five.tnum six.tnum seven.tnum eight.tnum nine.tnum];",
        "} tnum;",
        "",
        "feature ss01 {",
        "  featureNames {",
        '    name "Romantic Display Alternates";',
        "  };",
        "  sub a by a.ss01;",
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
            lines.append(f"    pos base {name} <anchor {round(ax)} {round(ay)}> mark @MC_top;")
    lines.append("  } mark_top_base;")
    lines.append("")
    lines.append("  lookup mark_bottom_base {")
    for name in bases:
        g = glyphs[name]
        if "bottom" in g.anchors:
            ax, ay = g.anchors["bottom"]
            lines.append(f"    pos base {name} <anchor {round(ax)} {round(ay)}> mark @MC_bottom;")
    lines.append("  } mark_bottom_base;")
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
    lines.append("} mkmk;")
    lines.append("")

    # GPOS: kern (Optical Latin + Thai kerning pairs)
    kern_pairs: List[Tuple[str, str, int]] = [
        # Latin uppercase-uppercase & uppercase-lowercase
        ("A", "V", -38), ("V", "A", -38), ("A", "W", -26), ("W", "A", -26),
        ("A", "Y", -38), ("Y", "A", -38), ("A", "T", -30), ("T", "A", -30),
        ("A", "c", -12), ("A", "t", -14), ("A", "v", -16), ("A", "w", -14), ("A", "y", -16),
        ("L", "T", -34), ("L", "V", -34), ("L", "Y", -40), ("L", "W", -24),
        ("L", "o", -20), ("L", "a", -12), ("L", "e", -16), ("L", "u", -14), ("L", "y", -22),
        ("T", "o", -34), ("T", "a", -32), ("T", "e", -34), ("T", "r", -24), ("T", "y", -18),
        ("V", "a", -26), ("V", "e", -26), ("V", "o", -28),
        ("W", "a", -20), ("W", "e", -20), ("W", "o", -22),
        ("Y", "a", -32), ("Y", "e", -32), ("Y", "o", -34),
        ("P", "a", -22), ("P", "o", -18), ("P", "e", -18), ("P", "period", -55), ("P", "comma", -55),
        ("F", "a", -24), ("F", "o", -22), ("F", "e", -20), ("F", "period", -52), ("F", "comma", -52),
        ("T", "period", -48), ("V", "period", -48), ("W", "period", -38), ("Y", "period", -52),
        ("r", "a", -14), ("r", "o", -12), ("r", "e", -12), ("r", "t", -8), ("r", "y", -12),
        ("r", "period", -35), ("r", "comma", -35),
        ("t", "o", -10), ("t", "a", -8), ("t", "e", -10),
        ("f", "o", -12), ("f", "a", -10), ("f", "e", -12),
        ("y", "o", -16), ("y", "a", -16), ("y", "e", -16),
        ("v", "o", -14), ("v", "a", -16), ("v", "e", -14),
        ("w", "o", -12), ("w", "a", -16), ("w", "e", -12),
        ("a", "y", -14), ("o", "y", -12), ("a", "w", -12), ("a", "v", -12),
        ("f", "quotedblright", 24), ("f", "quoteright", 20), ("f", "question", 18),
        # Thai optical kerning
        ("koKai-thai", "saraAa-thai", -16),
        ("roRua-thai", "saraAa-thai", -20),
        ("woWaen-thai", "saraAa-thai", -18),
        ("choChan-thai", "saraAa-thai", -16),
    ]
    lines.append("feature kern {")
    lines.append("  lookup kern_pairs {")
    lines.append("    lookupflag IgnoreMarks;")
    for a, b, val in kern_pairs:
        if a in glyphs and b in glyphs:
            lines.append(f"    pos {a} {b} {val};")
    lines.append("  } kern_pairs;")
    lines.append("} kern;")
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# UFO Writer
# ---------------------------------------------------------------------------

def write_ufo(style: StyleParams, glyphs: Dict[str, GlyphData], fea_text: str) -> pathlib.Path:
    SRC_UFO_DIR.mkdir(parents=True, exist_ok=True)
    ufo = ufoLib2.Font()
    ufo.info.familyName = "Aun Sans"
    ufo.info.styleName = style.name
    ufo.info.unitsPerEm = 1000
    ufo.info.ascender = 1020
    ufo.info.descender = -320
    ufo.info.capHeight = int(round(style.cap_h * 0.935))
    ufo.info.xHeight = int(round(style.x_h * 0.935))
    ufo.info.openTypeOS2WeightClass = style.wght
    ufo.info.openTypeOS2TypoAscender = 1020
    ufo.info.openTypeOS2TypoDescender = -320
    ufo.info.openTypeOS2TypoLineGap = 0
    ufo.info.openTypeOS2WinAscent = 1060
    ufo.info.openTypeOS2WinDescent = 340
    ufo.info.openTypeHheaAscender = 1020
    ufo.info.openTypeHheaDescender = -320
    ufo.info.openTypeHheaLineGap = 0
    ufo.info.versionMajor = 0
    ufo.info.versionMinor = 2
    ufo.info.copyright = "Copyright (c) 2026 Aun Sans Project"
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

    out_path = SRC_UFO_DIR / f"AunSans-{style.name}.ufo"
    ufo.save(out_path, overwrite=True)
    return out_path


# ---------------------------------------------------------------------------
# TTF / OTF / WOFF2 Compiler (via fontTools.fontBuilder)
# ---------------------------------------------------------------------------

def compile_font_binaries(style: StyleParams, glyphs: Dict[str, GlyphData], fea_text: str) -> Dict[str, pathlib.Path]:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    glyph_order = [".notdef"] + [k for k in glyphs if k != ".notdef"]
    cmap = {gd.unicode: name for name, gd in glyphs.items() if gd.unicode is not None}

    outputs: Dict[str, pathlib.Path] = {}

    for is_ttf in (True, False):
        fb = FontBuilder(1000, isTTF=is_ttf)
        fb.setupGlyphOrder(glyph_order)
        fb.setupCharacterMap(cmap)

        if is_ttf:
            glyf_dict = {}
            for name in glyph_order:
                gd = glyphs[name]
                tt_pen = TTGlyphPen(None)
                if gd.contours:
                    cu2qu = Cu2QuPen(tt_pen, max_err=1.0, reverse_direction=True)
                    draw_contours_to_pen(gd.contours, cu2qu)
                glyf_dict[name] = tt_pen.glyph()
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
                },
                charStringsDict=charstrings,
                privateDict={"defaultWidthX": 560, "nominalWidthX": 0},
            )
            fb.setupHorizontalMetrics(metrics)
            fb.setupMaxp()

        # Zero-clip mobile vertical metrics
        fb.setupHorizontalHeader(ascent=1020, descent=-320, lineGap=0)

        # Naming table
        is_regular = style.wght == 400
        subfamily = style.name if is_regular else "Bold"
        # Use Typographic Family / Subfamily (IDs 16 & 17) for clean SemiBold recognition
        name_strings = {
            "familyName": "Aun Sans",
            "styleName": style.name,
            "uniqueFontIdentifier": f"0.200;AUNS;AunSans-{style.name}",
            "fullName": f"Aun Sans {style.name}",
            "version": "Version 0.200",
            "psName": f"AunSans-{style.name}",
            "typographicFamily": "Aun Sans",
            "typographicSubfamily": style.name,
            "description": "Warm Soft-Rounded Latin & Modern Looped Thai UI font for dating apps",
        }
        fb.setupNameTable(name_strings)

        # OS/2 table with USE_TYPO_METRICS (bit 7) + REGULAR (bit 6 for non-Bold weights)
        fs_sel = (1 << 7) | (1 << 6)
        fb.setupOS2(
            version=4,
            sTypoAscender=1020,
            sTypoDescender=-320,
            sTypoLineGap=0,
            usWinAscent=1060,
            usWinDescent=340,
            sxHeight=int(round(style.x_h * 0.935)),
            sCapHeight=int(round(style.cap_h * 0.935)),
            usWeightClass=style.wght,
            fsSelection=fs_sel,
            fsType=0,
            ulUnicodeRange1=(1 << 0) | (1 << 24),  # Bit 0: Basic Latin, Bit 24: Thai
            ulCodePageRange1=(1 << 0) | (1 << 16),  # Bit 0: Latin 1, Bit 16: Thai (CP874)
        )
        fb.setupPost()

        font = fb.font
        # Standard Google Fonts / MiSans non-hinting prep + gasp tables for TTF/WOFF2:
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

        ext = "ttf" if is_ttf else "otf"
        out_path = DIST_DIR / f"AunSans-{style.name}.{ext}"
        font.save(out_path)
        outputs[ext] = out_path

        # Also export compressed WOFF2 from the TrueType outline (best cross-platform web hinting)
        if is_ttf:
            font.flavor = "woff2"
            woff2_path = DIST_DIR / f"AunSans-{style.name}.woff2"
            font.save(woff2_path)
            outputs["woff2"] = woff2_path

    return outputs


def build_all() -> None:
    for style in (REGULAR, SEMIBOLD):
        latin = build_latin_glyphs(style)
        thai = build_thai_glyphs(style)
        glyphs = {**latin, **thai}
        fea_text = generate_features_fea(glyphs)
        ufo_path = write_ufo(style, glyphs, fea_text)
        bins = compile_font_binaries(style, glyphs, fea_text)
        print(f"Built {style.name} ({len(glyphs)} glyphs):")
        print(f"  UFO:   {ufo_path}")
        for fmt, p in bins.items():
            print(f"  {fmt.upper():5s}: {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_all()
