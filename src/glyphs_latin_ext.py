"""
Aun Sans (อุ่น แซนส์) — Extended Latin

Completes the Latin script on top of the base letters in glyphs_latin.py:
Latin-1, Latin Extended-A, Vietnamese, Romanian, Welsh, Azerbaijani schwa,
capital ß, combining marks and the matching ª º ¹ ² ³ ¼ ½ ¾ « » symbols.

Every accent comes from one shared set of marks. A mark is drawn once around
x = 0 with its lowest point on y = 0, then placed a fixed gap above the letter,
so é ế ź ǻ all use the same shapes at the same heights.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict, List, Optional, Tuple

from engine import (
    CUT_DEG,
    Contour,
    GlyphData,
    StyleParams,
    closed_cubic_contour,
    contours_bbox,
    cubic_chain,
    concat_paths,
    expand_stroke,
    fillet_polyline,
    fit_glyph,
    line_path,
    scale_contours,
    soft_dot,
    superellipse_arc_path,
    superellipse_ring,
    translate_contours,
)
from glyphs_latin import build_latin_glyphs

# Letters drawn from a base letter plus marks: "name codepoint base mark[+mark]"
COMPOSITES = """
Agrave 00C0 A grave|Aacute 00C1 A acute|Acircumflex 00C2 A circumflex|Atilde 00C3 A tilde
Adieresis 00C4 A dieresis|Aring 00C5 A ring|Amacron 0100 A macron|Abreve 0102 A breve
Aogonek 0104 A ogonek|Aringacute 01FA A ring_acute|AEacute 01FC AE acute|AEmacron 01E2 AE macron
Ccedilla 00C7 C cedilla|Cacute 0106 C acute|Ccircumflex 0108 C circumflex|Cdotaccent 010A C dotaccent|Ccaron 010C C caron
Dcaron 010E D caron
Egrave 00C8 E grave|Eacute 00C9 E acute|Ecircumflex 00CA E circumflex|Edieresis 00CB E dieresis
Emacron 0112 E macron|Ebreve 0114 E breve|Edotaccent 0116 E dotaccent|Eogonek 0118 E ogonek|Ecaron 011A E caron
Gcircumflex 011C G circumflex|Gbreve 011E G breve|Gdotaccent 0120 G dotaccent|Gcommaaccent 0122 G commaaccent|Gcaron 01E6 G caron
Hcircumflex 0124 H circumflex
Igrave 00CC I grave|Iacute 00CD I acute|Icircumflex 00CE I circumflex|Idieresis 00CF I dieresis
Itilde 0128 I tilde|Imacron 012A I macron|Ibreve 012C I breve|Iogonek 012E I ogonek|Idotaccent 0130 I dotaccent
Jcircumflex 0134 J circumflex|Kcommaaccent 0136 K commaaccent
Lacute 0139 L acute|Lcommaaccent 013B L commaaccent
Ntilde 00D1 N tilde|Nacute 0143 N acute|Ncommaaccent 0145 N commaaccent|Ncaron 0147 N caron
Ograve 00D2 O grave|Oacute 00D3 O acute|Ocircumflex 00D4 O circumflex|Otilde 00D5 O tilde|Odieresis 00D6 O dieresis
Omacron 014C O macron|Obreve 014E O breve|Ohungarumlaut 0150 O hungarumlaut|Oslashacute 01FE Oslash acute
Racute 0154 R acute|Rcommaaccent 0156 R commaaccent|Rcaron 0158 R caron
Sacute 015A S acute|Scircumflex 015C S circumflex|Scedilla 015E S cedilla|Scaron 0160 S caron|Scommaaccent 0218 S commaaccent
uni0162 0162 T cedilla|Tcaron 0164 T caron|uni021A 021A T commaaccent
Ugrave 00D9 U grave|Uacute 00DA U acute|Ucircumflex 00DB U circumflex|Udieresis 00DC U dieresis
Utilde 0168 U tilde|Umacron 016A U macron|Ubreve 016C U breve|Uring 016E U ring|Uhungarumlaut 0170 U hungarumlaut|Uogonek 0172 U ogonek
Wgrave 1E80 W grave|Wacute 1E82 W acute|Wcircumflex 0174 W circumflex|Wdieresis 1E84 W dieresis
Yacute 00DD Y acute|Ycircumflex 0176 Y circumflex|Ydieresis 0178 Y dieresis
Zacute 0179 Z acute|Zdotaccent 017B Z dotaccent|Zcaron 017D Z caron
agrave 00E0 a grave|aacute 00E1 a acute|acircumflex 00E2 a circumflex|atilde 00E3 a tilde
adieresis 00E4 a dieresis|aring 00E5 a ring|amacron 0101 a macron|abreve 0103 a breve
aogonek 0105 a ogonek|aringacute 01FB a ring_acute|aeacute 01FD ae acute|aemacron 01E3 ae macron
ccedilla 00E7 c cedilla|cacute 0107 c acute|ccircumflex 0109 c circumflex|cdotaccent 010B c dotaccent|ccaron 010D c caron
egrave 00E8 e grave|eacute 00E9 e acute|ecircumflex 00EA e circumflex|edieresis 00EB e dieresis
emacron 0113 e macron|ebreve 0115 e breve|edotaccent 0117 e dotaccent|eogonek 0119 e ogonek|ecaron 011B e caron
gcircumflex 011D g circumflex|gbreve 011F g breve|gdotaccent 0121 g dotaccent|gcommaaccent 0123 g commaabove|gcaron 01E7 g caron
hcircumflex 0125 h circumflex
igrave 00EC dotlessi grave|iacute 00ED dotlessi acute|icircumflex 00EE dotlessi circumflex|idieresis 00EF dotlessi dieresis
itilde 0129 dotlessi tilde|imacron 012B dotlessi macron|ibreve 012D dotlessi breve|iogonek 012F i ogonek
jcircumflex 0135 dotlessj circumflex|kcommaaccent 0137 k commaaccent
lacute 013A l acute|lcommaaccent 013C l commaaccent
ntilde 00F1 n tilde|nacute 0144 n acute|ncommaaccent 0146 n commaaccent|ncaron 0148 n caron
ograve 00F2 o grave|oacute 00F3 o acute|ocircumflex 00F4 o circumflex|otilde 00F5 o tilde|odieresis 00F6 o dieresis
omacron 014D o macron|obreve 014F o breve|ohungarumlaut 0151 o hungarumlaut|oslashacute 01FF oslash acute
racute 0155 r acute|rcommaaccent 0157 r commaaccent|rcaron 0159 r caron
sacute 015B s acute|scircumflex 015D s circumflex|scedilla 015F s cedilla|scaron 0161 s caron|scommaaccent 0219 s commaaccent
uni0163 0163 t cedilla|uni021B 021B t commaaccent
ugrave 00F9 u grave|uacute 00FA u acute|ucircumflex 00FB u circumflex|udieresis 00FC u dieresis
utilde 0169 u tilde|umacron 016B u macron|ubreve 016D u breve|uring 016F u ring|uhungarumlaut 0171 u hungarumlaut|uogonek 0173 u ogonek
wgrave 1E81 w grave|wacute 1E83 w acute|wcircumflex 0175 w circumflex|wdieresis 1E85 w dieresis
yacute 00FD y acute|ycircumflex 0177 y circumflex|ydieresis 00FF y dieresis
zacute 017A z acute|zdotaccent 017C z dotaccent|zcaron 017E z caron
"""

# Vietnamese block U+1EA0-U+1EF9, in code point order (upper, lower for each entry)
VIETNAMESE = [
    ("A", "dotbelow"), ("A", "hookabove"),
    ("A", "circumflex_acute"), ("A", "circumflex_grave"), ("A", "circumflex_hookabove"),
    ("A", "circumflex_tilde"), ("A", "circumflex+dotbelow"),
    ("A", "breve_acute"), ("A", "breve_grave"), ("A", "breve_hookabove"),
    ("A", "breve_tilde"), ("A", "breve+dotbelow"),
    ("E", "dotbelow"), ("E", "hookabove"), ("E", "tilde"),
    ("E", "circumflex_acute"), ("E", "circumflex_grave"), ("E", "circumflex_hookabove"),
    ("E", "circumflex_tilde"), ("E", "circumflex+dotbelow"),
    ("I", "hookabove"), ("I", "dotbelow"),
    ("O", "dotbelow"), ("O", "hookabove"),
    ("O", "circumflex_acute"), ("O", "circumflex_grave"), ("O", "circumflex_hookabove"),
    ("O", "circumflex_tilde"), ("O", "circumflex+dotbelow"),
    ("Ohorn", "acute"), ("Ohorn", "grave"), ("Ohorn", "hookabove"), ("Ohorn", "tilde"), ("Ohorn", "dotbelow"),
    ("U", "dotbelow"), ("U", "hookabove"),
    ("Uhorn", "acute"), ("Uhorn", "grave"), ("Uhorn", "hookabove"), ("Uhorn", "tilde"), ("Uhorn", "dotbelow"),
    ("Y", "grave"), ("Y", "dotbelow"), ("Y", "hookabove"), ("Y", "tilde"),
]

# Combining marks: name, code point, shared mark
COMBINING = [
    ("gravecomb", 0x0300, "grave"), ("acutecomb", 0x0301, "acute"), ("circumflexcomb", 0x0302, "circumflex"),
    ("tildecomb", 0x0303, "tilde"), ("macroncomb", 0x0304, "macron"), ("brevecomb", 0x0306, "breve"),
    ("dotaccentcomb", 0x0307, "dotaccent"), ("dieresiscomb", 0x0308, "dieresis"), ("hookabovecomb", 0x0309, "hookabove"),
    ("ringcomb", 0x030A, "ring"), ("hungarumlautcomb", 0x030B, "hungarumlaut"), ("caroncomb", 0x030C, "caron"),
    ("dotbelowcomb", 0x0323, "dotbelow"), ("commaaccentcomb", 0x0326, "commaaccent"),
    ("cedillacomb", 0x0327, "cedilla"), ("ogonekcomb", 0x0328, "ogonek"),
]
MARKS_BELOW = {"dotbelow", "commaaccent", "cedilla", "ogonek"}
LATIN_MARKS_ABOVE = [n for n, _, m in COMBINING if m not in MARKS_BELOW]
LATIN_MARKS_BELOW = [n for n, _, m in COMBINING if m in MARKS_BELOW]

# Letter -> every accented form of it, filled in by build_latin_ext (used for kerning classes)
Family = Dict[str, List[str]]


def composite_specs() -> List[Tuple[str, int, str, List[str]]]:
    specs = []
    for item in COMPOSITES.replace("\n", "|").split("|"):
        if item.strip():
            name, cp, base, marks = item.split()
            specs.append((name, int(cp, 16), base, marks.split("+")))
    cp = 0x1EA0
    lower = {"I": "dotlessi", "Ohorn": "ohorn", "Uhorn": "uhorn"}
    for base, marks in VIETNAMESE:
        lc = lower.get(base, base.lower())
        parts = marks.split("+")
        if base == "I" and marks == "dotbelow":
            lc = "i"
        suffix = marks.replace("+", "").replace("_", "")
        specs.append((base + suffix, cp, base, parts))
        specs.append((("i" if base == "I" else lc) + suffix, cp + 1, lc, parts))
        cp += 2
    assert cp == 0x1EFA, hex(cp)
    return specs


def build_latin_ext(S: StyleParams, glyphs: Dict[str, GlyphData]) -> Family:
    """Add the extended Latin glyphs to `glyphs`; return each letter's accented family."""
    pick = S.by
    wv, wh = S.l_stem, S.l_bar
    H, X, ASC, DESC, OV, SB = S.cap_h, S.x_h, S.asc_h, S.desc_h, S.overshoot, S.sb_latin

    RISE, FALL = f"cut:{CUT_DEG}", f"cut:{-CUT_DEG}"      # slanted stroke ends, as in glyphs_latin.py

    def stroke(pts, cap0="flat", cap1="flat", k=1.0, prof=None, join="round") -> List[Contour]:
        return expand_stroke(pts, wv * k, wh * k, cap0, cap1, width_profile=prof, join=join)

    def line(x0, y0, x1, y1, cap0="flat", cap1="flat", k=1.0) -> List[Contour]:
        return stroke(line_path((x0, y0), (x1, y1)), cap0, cap1, k)

    def box(name: str) -> Tuple[float, float, float, float]:
        return contours_bbox(glyphs[name].contours)

    def add(name: str, uni: Optional[int], contours, lsb: float, rsb: Optional[float] = None) -> None:
        glyphs[name] = fit_glyph(name, uni, contours, lsb, rsb)

    def put(name: str, uni: Optional[int], base: str, contours, dl: float = 0.0, dr: float = 0.0) -> None:
        """Base letter plus parts, with dl / dr extra room on the sides."""
        g = glyphs[base]
        glyphs[name] = GlyphData(
            name, uni, round(g.width + dl + dr), translate_contours(g.contours + contours, dl, 0.0),
        )

    # ------------------------------------------------------------------
    # SHARED MARKS (centred on x = 0)
    # ------------------------------------------------------------------
    aw, ah = S.l_stem * 0.74, S.l_bar * 0.74
    GAP = pick(66.0, 60.0)            # white between a flat letter top and the mark
    dot_d = box("i")[3] - (X + S.by(148.0, 142.0))
    dot_d = 2.0 * dot_d               # same dot as i j

    def mk(pts, cap0="flat", cap1="flat", k=1.0, join="round") -> List[Contour]:
        return expand_stroke(pts, aw * k, ah * k, cap0, cap1, join=join)

    def seat(c: List[Contour]) -> List[Contour]:
        """Rest the lowest point of a mark on y = 0."""
        return translate_contours(c, 0.0, -contours_bbox(c)[1])

    def wedge(flip: bool = False) -> List[Contour]:
        """Short slanted stroke: comma below, and the caron of ď ľ ť."""
        pts = line_path((16, 150), (-12, 0))
        return mk(pts, "horiz", "horiz", 1.02)

    def raw_mark(kind: str, narrow: float = 1.0) -> List[Contour]:
        n = narrow
        if kind == "acute":
            return mk(line_path((-34, 0), (42, 116)), "horiz", "horiz")
        if kind == "grave":
            return mk(line_path((34, 0), (-42, 116)), "horiz", "horiz")
        if kind == "circumflex":
            return mk(fillet_polyline([(-94 * n, 0), (0, 86), (94 * n, 0)], 0), "horiz", "horiz", 0.94, "miter")
        if kind == "caron":
            return mk(fillet_polyline([(-94 * n, 86), (0, 0), (94 * n, 86)], 0), "horiz", "horiz", 0.94, "miter")
        if kind == "dieresis":
            dx = 84.0 * n
            d = S.l_stem * pick(0.98, 0.88)
            return soft_dot(-dx, 0, d) + soft_dot(dx, 0, d)
        if kind == "dotaccent":
            return soft_dot(0, 0, dot_d)
        if kind == "macron":
            return mk(line_path((-104 * n, 0), (104 * n, 0)))
        if kind == "breve":
            r = 88.0 * n
            return mk(cubic_chain([
                ((-r, 92), (-r, 34), (-0.56 * r, 0), (0, 0)),
                ((0, 0), (0.56 * r, 0), (r, 34), (r, 92)),
            ]), "horiz", "horiz", 0.94)
        if kind == "tilde":
            # Even wave with upright ends: top and bottom edges are the same curve
            t, half = ah * 1.06, 116.0 * n
            wave = [
                ((-half, 10), (-0.80 * half, 36), (-0.66 * half, 48), (-0.46 * half, 48)),
                ((-0.46 * half, 48), (-0.16 * half, 48), (0.16 * half, 8), (0.46 * half, 8)),
                ((0.46 * half, 8), (0.66 * half, 8), (0.80 * half, 20), (half, 46)),
            ]
            top = [tuple((x, y + t) for x, y in seg) for seg in wave]
            (x0, y0), (x1, y1) = wave[0][0], wave[-1][3]
            def side(x, ya, yb):
                return ((x, ya), (x, ya + (yb - ya) / 3), (x, ya + 2 * (yb - ya) / 3), (x, yb))
            back = [tuple(reversed(seg)) for seg in reversed(top)]
            return [closed_cubic_contour(wave + [side(x1, y1, y1 + t)] + back + [side(x0, y0 + t, y0)], ccw=True)]
        if kind == "ring":
            r = pick(75.0, 88.0)
            return superellipse_ring(0, 0, r, r, aw * 0.60, aw * 0.60, 2.05, 2.0)
        if kind == "hungarumlaut":
            a = mk(line_path((-30, 0), (32, 116)), "horiz", "horiz", 0.94)
            d = pick(56.0, 66.0)
            return translate_contours(a, -d, 0) + translate_contours(a, d, 0)
        if kind == "hookabove":
            return mk(cubic_chain([
                ((-46, 110), (-32, 124), (-16, 130), (2, 130)),
                ((2, 130), (32, 130), (50, 114), (50, 90)),
                ((50, 90), (50, 58), (4, 56), (4, 0)),
            ]), k=0.9)
        if kind == "commaabove":
            return scale_contours(wedge(), 1.0, 0.86)
        raise KeyError(kind)

    def stacked(kind: str) -> List[Contour]:
        """Two marks as one: Vietnamese ấ ầ ẩ sit beside the roof, everything else on top."""
        low, high = kind.split("_")
        side_pair = low == "circumflex" and high in ("acute", "grave", "hookabove")
        base = seat(raw_mark(low, pick(0.96, 0.92, 0.88) if side_pair else 1.0))
        top = scale_contours(seat(raw_mark(high)), pick(0.92, 0.88, 0.84) if side_pair else pick(0.94, 0.90, 0.87), pick(0.90, 0.87, 0.85))
        _, _, bx1, by1 = contours_bbox(base)
        tx0, _, tx1, _ = contours_bbox(top)
        if low == "circumflex" and high in ("acute", "hookabove"):
            dx_b = -pick(22, 24, 24)
            dx_t = pick(84, 92, 96) - tx0
            return translate_contours(base, dx_b, 0) + translate_contours(top, dx_t, pick(62, 68, 72))
        if low == "circumflex" and high == "grave":
            dx_b = pick(22, 24, 24)
            dx_t = -pick(84, 92, 96) - tx1
            return translate_contours(base, dx_b, 0) + translate_contours(top, dx_t, pick(62, 68, 72))
        if low == "breve":            # close over the open bowl of the breve
            lift = by1 + {"tilde": pick(24, 24, 26), "hookabove": pick(10, 20, 22)}.get(high, pick(22, 24, 26))
            return base + translate_contours(top, 0, lift)
        return base + translate_contours(top, 0, by1 + pick(28, 28, 30))

    def mark(kind: str, narrow: float = 1.0) -> List[Contour]:
        return stacked(kind) if "_" in kind else seat(raw_mark(kind, narrow))

    def cedilla(x: float, y: float) -> List[Contour]:
        return mk(cubic_chain([
            ((x - 12, y + 44), (x - 2, y - 6), (x + 46, y - 46), (x + 46, y - 96)),
            ((x + 46, y - 96), (x + 46, y - 140), (x - 2, y - 160), (x - 54, y - 146)),
        ]), k=0.84)

    def ogonek(x: float, y: float) -> List[Contour]:
        return mk(cubic_chain([
            ((x + 12, y + 44), (x - 22, y + 6), (x - 62, y - 40), (x - 62, y - 92)),
            ((x - 62, y - 92), (x - 62, y - 138), (x - 26, y - 158), (x + 28, y - 144)),
        ]), k=0.90)

    dot_below = pick(-70.0, -62.0)    # top edge of the dot below

    # ------------------------------------------------------------------
    # NEW LETTERS
    # ------------------------------------------------------------------
    a0, _, a1, _ = box("n")
    stem_l = lambda n: box(n)[0] + 0.5 * wv
    stem_r = lambda n: box(n)[2] - 0.5 * wv

    # Dotless i and j
    add("dotlessi", 0x0131, line(0, X, 0, 0), SB * 0.96 * 1.15)
    j = glyphs["j"]
    glyphs["dotlessj"] = GlyphData("dotlessj", 0x0237, j.width, [c for c in j.contours if contours_bbox([c])[1] < X - 100])

    # Bars through a stem: Ð Đ đ Ħ ħ Ŧ ŧ
    bar_k = pick(0.84, 0.76, 0.72)
    x0 = box("D")[0]
    for name, uni in (("Eth", 0x00D0), ("Dcroat", 0x0110)):
        put(name, uni, "D", line(x0 - 54, H * 0.52, x0 + wv + pick(142, 128), H * 0.52, k=bar_k), dl=18)
    asc_bar = pick(651.0, 657.0)
    x1 = box("d")[2]
    put("dcroat", 0x0111, "d", line(x1 - wv - 128, asc_bar, x1 + 48, asc_bar, k=bar_k), dr=6)
    x0 = box("h")[0]
    put("hbar", 0x0127, "h", line(x0 - 48, asc_bar, x0 + wv + 128, asc_bar, k=bar_k), dl=6)
    x0, _, x1, _ = box("H")
    put("Hbar", 0x0126, "H", line(x0 - 48, 566, x1 + 48, 566, k=bar_k), dl=4, dr=4)
    cx = 0.5 * (box("T")[0] + box("T")[2])
    put("Tbar", 0x0166, "T", line(cx - 142, H * 0.42, cx + 142, H * 0.42, k=bar_k))
    cx = box("t")[0] + (115.0 * 0.96)
    put("tbar", 0x0167, "t", line(cx - 108, 268, cx + 124, 268, k=bar_k))

    # Slashed L l, and the Catalan middle dot
    cx = stem_l("L")
    put("Lslash", 0x0141, "L", line(cx - 104, H * 0.5 - 74, cx + 162, H * 0.5 + 84, "vert", "vert", 0.84), dl=22)
    cx = stem_l("l")
    put("lslash", 0x0142, "l", line(cx - 104, 328, cx + 104, 462, "vert", "vert", 0.84), dl=24, dr=14)
    dot = soft_dot(0, 0, wv * 1.15)
    put("Ldot", 0x013F, "L", translate_contours(dot, box("L")[2] - pick(80, 74), H * 0.5), dr=0)
    put("ldot", 0x0140, "l", translate_contours(dot, glyphs["l"].width + wv * 0.5, X * 0.55), dr=wv * 1.15 + 34)

    # Upright carons of ď ľ ť Ľ
    def hacek(name, uni, base, x, room):
        c = translate_contours(scale_contours(wedge(), 1.0, 1.10), x, ASC - 165)
        put(name, uni, base, c, dr=room)
    hacek("dcaron", 0x010F, "d", box("d")[2] + pick(76, 94, 102), pick(74, 98, 112))
    hacek("lcaron", 0x013E, "l", stem_l("l") + 0.5 * wv + pick(76, 94, 102), pick(62, 86, 98))
    hacek("tcaron", 0x0165, "t", stem_l("l") - box("l")[0] + box("t")[0] + 115 * 0.96 + pick(84, 92), pick(34, 60))
    hacek("Lcaron", 0x013D, "L", stem_l("L") + 0.5 * wv + pick(120, 124), 0)

    # Eng
    n_r = stem_r("n")
    hook = cubic_chain([
        ((n_r, 160), (n_r, 90), (n_r, 10), (n_r, -58)),
        ((n_r, -58), (n_r, -146), (n_r - 46, DESC + 0.5 * wh), (n_r - 128, DESC + 0.5 * wh)),
        ((n_r - 128, DESC + 0.5 * wh), (n_r - 142, DESC + 0.5 * wh), (n_r - 156, DESC + 0.5 * wh), (n_r - 170, DESC + 0.5 * wh)),
    ])
    put("eng", 0x014B, "n", stroke(hook, "flat", "vert"))
    N_r = stem_r("N")
    hook = cubic_chain([
        ((N_r, 160), (N_r, 100), (N_r, 50), (N_r, 10)),
        ((N_r, 10), (N_r, -92), (N_r - 52, -190 + 0.5 * wh), (N_r - 142, -190 + 0.5 * wh)),
        ((N_r - 142, -190 + 0.5 * wh), (N_r - 160, -190 + 0.5 * wh), (N_r - 178, -190 + 0.5 * wh), (N_r - 196, -190 + 0.5 * wh)),
    ])
    put("Eng", 0x014A, "N", stroke(hook, "flat", "vert"))

    # Horned O o U u. One horn: leaves the letter level, then turns up.
    def horn(x: float, y: float) -> List[Contour]:
        return mk(cubic_chain([
            ((x, y), (x + 60, y), (x + 92, y + 34), (x + 92, y + 106)),
        ]), "flat", "horiz", 0.96)
    o_room, u_room = pick(38, 42), pick(30, 36)
    x1 = box("O")[2]
    put("Ohorn", 0x01A0, "O", horn(x1 - pick(116, 128), H - 78), dr=o_room - 18)
    x1 = box("o")[2]
    put("ohorn", 0x01A1, "o", horn(x1 - pick(92, 100), X - 58), dr=o_room)
    x1 = box("U")[2]
    put("Uhorn", 0x01AF, "U", horn(x1 - 0.6 * wv, H - 0.5 * ah), dr=u_room)
    x1 = box("u")[2]
    put("uhorn", 0x01B0, "u", horn(x1 - 0.6 * wv, X - 0.5 * ah), dr=u_room)

    # Thorn: stem and the P / p bowls
    P = glyphs["P"]
    P_bowl = translate_contours(P.contours[1:], 0.0, -H * 0.17)
    glyphs["Thorn"] = GlyphData("Thorn", 0x00DE, P.width, P.contours[:1] + P_bowl)
    p = glyphs["p"]
    px = stem_l("p")
    glyphs["thorn"] = GlyphData("thorn", 0x00FE, p.width, line(px, ASC, px, DESC) + p.contours[1:])

    # eth: round bowl, bent ascender and a short cross stroke
    r = pick(235.0, 250.0)
    top_y = 474.0
    right = 2 * r - 0.5 * wv
    c = (
        superellipse_ring(r, 0.5 * (top_y - OV), r, 0.5 * (top_y + OV), wv, wh, 2.38, 2.28)
        + stroke(cubic_chain([
            ((right, 0.5 * top_y), (right, 440), (316, 640), (112, ASC - 0.5 * wh)),
        ]), "flat", "vert")
        + line(150, 570, 404, 704, "vert", "vert", 0.78)
    )
    add("eth", 0x00F0, c, SB * 0.86)

    # OE oe
    T_, B_ = H - 0.5 * wh, 0.5 * wh
    j_x = 356.0
    c = (
        stroke(cubic_chain([
            ((j_x, T_), (320, T_), (290, T_), (262, T_)),
            ((262, T_), (98, T_), (0, H - 76), (0, H * 0.5)),
            ((0, H * 0.5), (0, 76), (98, B_), (262, B_)),
            ((262, B_), (290, B_), (320, B_), (j_x, B_)),
        ]))
        + stroke(fillet_polyline([(j_x + 372, T_), (j_x, T_), (j_x, B_), (j_x + 386, B_)], 0), join="miter")
        + line(j_x, H * 0.52, j_x + 338, H * 0.52)
    )
    add("OE", 0x0152, c, SB * 0.86, SB * 0.70)

    r = pick(222.0, 236.0)
    e_rx, e_ry = pick(180.0, 176.0), X * 0.5 + OV - 0.5 * wh
    e_cx = 2 * r - 0.5 * wv + e_rx - pick(4, 10)
    bar_y = X * 0.52
    bar_y0 = bar_y - 0.5 * wh * 0.92
    c = (
        superellipse_ring(r, X * 0.5, r, X * 0.5 + OV, wv, wh, 2.38, 2.28)
        + stroke(concat_paths(
            line_path((e_cx + e_rx, bar_y0), (e_cx + e_rx, X * 0.5)),
            superellipse_arc_path(e_cx, X * 0.5, e_rx, e_ry, 0, 326, exp=2.38),
        ), "flat", FALL)
        + line(e_cx - e_rx, bar_y, e_cx + e_rx + 1, bar_y, k=0.92)
    )
    add("oe", 0x0153, c, SB * 0.86, SB * 0.70)

    # IJ ij, long s, kra, 'n
    def join2(name, uni, left, right_, dx):
        L, R = glyphs[left], glyphs[right_]
        glyphs[name] = GlyphData(name, uni, L.width + R.width + dx, L.contours + translate_contours(R.contours, L.width + dx, 0))
    join2("IJ", 0x0132, "I", "J", 0)
    join2("ij", 0x0133, "i", "j", 0)
    join2("napostrophe", 0x0149, "quoteright", "n", -24)
    f_top = ASC + 4 - 0.5 * wh
    c = stroke(cubic_chain([
        ((134, f_top), (124, f_top), (114, f_top), (106, f_top)),
        ((106, f_top), (30, f_top), (0, f_top - 50), (0, f_top - 132)),
        ((0, f_top - 132), (0, 480), (0, 260), (0, 0)),
    ]), "vert", "flat")
    add("longs", 0x017F, c, SB * 1.1, SB * 0.24)
    c = (
        line(0, X, 0, 0)
        + line(332, X, 0, 205, "horiz", "flat")
        + line(112, 302, 350, 0, "flat", "horiz")
    )
    add("kgreenlandic", 0x0138, c, SB * 1.1, SB * 0.48)

    # Schwa: e turned half a circle; the capital has the O width
    e = glyphs["e"]
    glyphs["schwa"] = GlyphData("schwa", 0x0259, e.width, [
        translate_contours([ct], e.width, X)[0] for ct in scale_contours(e.contours, -1.0, -1.0)
    ])
    r = pick(292.0, 306.0) - 0.5 * wv
    ry = H * 0.5 + OV - 0.5 * wh
    s_y = H * 0.47
    c = (
        stroke(concat_paths(
            line_path((-r, s_y + 0.5 * wh), (-r, H * 0.5)),
            line_path((-r, H * 0.5), (-r, H * 0.5 - 1)),
            superellipse_arc_path(0, H * 0.5, r, ry, 180, 506, exp=2.38),
        ), "flat", FALL)
        + line(-r, s_y, r, s_y)
    )
    add("Schwa", 0x018F, c, SB * 0.86)

    # Capital sharp s
    b_ = -OV + 0.5 * wh
    c = (
        stroke(cubic_chain([
            ((0, 0), (0, 160), (0, 320), (0, H - 236)),
            ((0, H - 236), (0, H - 96), (76, T_), (206, T_)),
            ((206, T_), (268, T_), (330, T_), (pick(392, 392, 392, light=414), T_)),
        ]), "flat", "flat")
        + line(440, H, 226, 412 - 0.5 * wh, "horiz", "horiz", 0.94)
        + stroke(cubic_chain([
            ((232, 412), (366, 412), (448, 334), (448, 206)),
            ((448, 206), (448, 74), (362, b_), (238, b_)),
            ((238, b_), (214, b_), (190, b_), (166, b_)),
        ]), "flat", "vert")
    )
    add("uni1E9E", 0x1E9E, c, SB * 1.1, SB * 0.86)

    # ------------------------------------------------------------------
    # MARK POSITIONS
    # ------------------------------------------------------------------
    narrow_i = {"dotlessi", "I", "i", "l", "dotlessj", "J"}

    def top_of(base: str) -> Tuple[float, float]:
        """x centre and height a mark above this letter starts from."""
        bx0, _, bx1, by1 = box(base)
        cx = 0.5 * (bx0 + bx1)
        if base == "h":
            return stem_l("h") + 46, ASC
        if base in ("l", "lslash"):
            return stem_l("l"), ASC
        if base == "L":
            return stem_l("L") + 40, H
        if base in ("J", "dotlessj"):
            return stem_r(base), H if base == "J" else X
        if base in ("Ohorn", "ohorn", "Uhorn", "uhorn", "Oslash", "oslash"):
            return top_of(base[0])
        if base in ("AE", "ae"):
            cx += 60 if base == "AE" else 0
        if base == "Eng":
            return top_of("N")
        if base == "r":
            cx += 6
        if base[0].isupper():
            return cx, H
        if base in ("b", "d", "f", "k", "t", "thorn", "germandbls"):
            return cx, ASC
        return cx, X

    def bottom_of(base: str, kind: str) -> Tuple[float, float]:
        bx0, by0, bx1, _ = box(base)
        cx = 0.5 * (bx0 + bx1)
        if base in ("Ohorn", "ohorn", "Uhorn", "uhorn"):
            return bottom_of(base[0], kind)
        if kind == "ogonek":
            edge = {"A": bx1 - 0.5 * wv, "a": bx1 - 0.5 * wv, "u": bx1 - 0.5 * wv, "U": cx + 40, "E": bx1 - 40, "e": cx + 86,
                    "i": cx + 10, "I": cx + 10}.get(base, cx)
            return edge, 0.0
        if base in ("r", "p", "P", "F", "f"):
            cx = stem_l(base) if base != "f" else cx
        if base in ("y", "g", "q", "j"):
            cx = {"y": bx1 - 60, "j": cx}.get(base, cx)
        if base == "t":
            cx = box("t")[0] + 115 * 0.96 + (34 if kind == "cedilla" else 22)
        if base in ("dotlessi", "i", "l"):
            cx = stem_l(base) if base == "l" else cx
        return cx, 0.0

    def above(base: str, kind: str) -> List[Contour]:
        cx, y = top_of(base)
        if base in narrow_i and base not in ("dotlessj", "J"):
            n = 0.80
        elif base == "r":
            n = 0.86
        else:
            n = 1.0
        return translate_contours(mark(kind, n), cx, y + GAP)

    def below(base: str, kind: str) -> List[Contour]:
        cx, y = bottom_of(base, kind)
        if kind == "cedilla":
            return cedilla(cx, -8.0 if base in "CcSs" else 0.0)
        if kind == "ogonek":
            return ogonek(cx, 0.0)
        if kind == "dotbelow":
            return soft_dot(cx, dot_below - 0.5 * dot_d, dot_d)
        c = scale_contours(wedge(), 1.0, 0.86)
        y0 = (DESC if base == "g" else 0.0) + pick(-58.0, -50.0)
        return translate_contours(c, cx, y0 - contours_bbox(c)[3])

    def compose(name: str, uni: Optional[int], base: str, marks: List[str]) -> None:
        g = glyphs[base]
        parts: List[Contour] = []
        for m in marks:
            parts += below(base, m) if m in MARKS_BELOW else above(base, m)
        # Marks wider than a narrow letter (ï î ĩ) get their own room instead of touching the neighbours
        mx0, _, mx1, _ = contours_bbox(parts)
        dl = dr = 0.0
        if base in narrow_i and marks[0] not in MARKS_BELOW:
            dl = max(0.0, 6.0 - mx0)
            dr = max(0.0, mx1 + 6.0 - g.width)
        put(name, uni, base, parts, dl, dr)

    family: Family = {}
    specs = composite_specs()
    for name, uni, base, marks in specs:
        compose(name, uni, base, marks)
        root = {"dotlessi": "i", "dotlessj": "j", "Ohorn": "O", "ohorn": "o", "Uhorn": "U", "uhorn": "u",
                "Oslash": "O", "oslash": "o"}.get(base, base)
        family.setdefault(root, []).append(name)
        if base == "a":               # keep the single-storey a of ss01 available with accents
            compose(name + ".ss01", None, "a.ss01", marks)
            family["a"].append(name + ".ss01")
    for root, extra in {
        "O": ["Ohorn", "OE"], "o": ["ohorn", "oe"], "U": ["Uhorn"], "u": ["uhorn"], "D": ["Eth", "Dcroat"],
        "d": ["dcroat"], "L": ["Lslash", "Ldot"], "l": ["lslash"], "T": ["Tbar"], "t": ["tbar"], "n": ["eng", "napostrophe"],
        "N": ["Eng"], "H": ["Hbar"], "h": ["hbar"], "i": ["dotlessi", "ij"], "j": ["dotlessj"],
    }.items():
        family.setdefault(root, []).extend(extra)

    # ------------------------------------------------------------------
    # COMBINING MARKS (zero width; attach through latnTop / latnBottom anchors)
    # ------------------------------------------------------------------
    MX = -260.0
    for name, uni, kind in COMBINING:
        if kind in MARKS_BELOW:
            c = {"cedilla": lambda: cedilla(MX, -4.0), "ogonek": lambda: ogonek(MX, 0.0),
                 "dotbelow": lambda: soft_dot(MX, dot_below - 0.5 * dot_d, dot_d),
                 "commaaccent": lambda: translate_contours(below("n", "commaaccent"), MX - bottom_of("n", "commaaccent")[0], 0.0)}[kind]()
            glyphs[name] = GlyphData(name, uni, 0, c, anchors={
                "_latnBottom": (MX, 0.0), "latnBottom": (MX, contours_bbox(c)[1])})
        else:
            c = translate_contours(mark(kind), MX, X + GAP)
            glyphs[name] = GlyphData(name, uni, 0, c, anchors={
                "_latnTop": (MX, X), "latnTop": (MX, contours_bbox(c)[3] - pick(38, 32))})
    letters = [chr(c) for c in range(65, 91)] + [chr(c) for c in range(97, 123)]
    plain = letters + ["dotlessi", "dotlessj", "a.ss01", "AE", "ae", "OE", "oe", "Oslash", "oslash", "Ohorn", "ohorn",
                       "Uhorn", "uhorn", "schwa", "Schwa", "eng", "Eng"]
    for base in plain:
        g = glyphs[base]
        g.anchors["latnTop"] = top_of(base)
        g.anchors["latnBottom"] = bottom_of(base, "dotbelow")
    for name, _, base, marks in specs:
        g = glyphs[name]
        shift = 0.5 * (g.width - glyphs[base].width)
        tx, ty = top_of(base)
        bx, by = bottom_of(base, "dotbelow")
        if any(m not in MARKS_BELOW for m in marks):
            ty = contours_bbox(g.contours)[3] - pick(38, 32)
        if any(m in MARKS_BELOW for m in marks):
            by = contours_bbox(g.contours)[1]
        g.anchors["latnTop"] = (tx + shift, ty)
        g.anchors["latnBottom"] = (bx + shift, by)
    glyphs["dottedCircle"].anchors["latnTop"] = (glyphs["dottedCircle"].width * 0.5, X)
    glyphs["dottedCircle"].anchors["latnBottom"] = (glyphs["dottedCircle"].width * 0.5, 0.0)

    # Spacing accents
    for name, uni, kind in [
        ("dieresis", 0x00A8, "dieresis"), ("macron", 0x00AF, "macron"), ("acute", 0x00B4, "acute"),
        ("circumflex", 0x02C6, "circumflex"), ("caron", 0x02C7, "caron"), ("breve", 0x02D8, "breve"),
        ("dotaccent", 0x02D9, "dotaccent"), ("ring", 0x02DA, "ring"), ("tilde", 0x02DC, "tilde"),
        ("hungarumlaut", 0x02DD, "hungarumlaut"),
    ]:
        add(name, uni, translate_contours(mark(kind), 0, X + GAP), SB * 0.7)
    add("cedilla", 0x00B8, cedilla(0, 0), SB * 0.7)
    add("ogonek", 0x02DB, ogonek(0, 0), SB * 0.7)

    # ------------------------------------------------------------------
    # SUPERIORS & FRACTIONS (drawn from a heavier cut so the strokes keep their weight)
    # ------------------------------------------------------------------
    k = 0.60
    target = pick(0.80, 0.76, 0.69)
    heavy = build_latin_glyphs(replace(S, l_stem=S.l_stem * target / k, l_bar=S.l_bar * target / k))

    def small(name: str, sc: float = k, y: float = 0.0) -> List[Contour]:
        return translate_contours(scale_contours(heavy[name].contours, sc, sc), 0.0, y)

    sup_y = H - 700.0 * k
    sup = {}
    for fig, name, uni in (("one", "onesuperior", 0x00B9), ("two", "twosuperior", 0x00B2), ("three", "threesuperior", 0x00B3)):
        sup[fig] = small(fig, y=sup_y)
        add(name, uni, sup[fig], SB * 0.62)
    for base, name, uni in (("a", "ordfeminine", 0x00AA), ("o", "ordmasculine", 0x00BA)):
        c = small(base, y=H - X * k)
        bx0, _, bx1, _ = contours_bbox(c)
        add(name, uni, c + line(bx0, H - X * k - pick(82, 92), bx1, H - X * k - pick(82, 92), k=0.72), SB * 0.62)

    slash = line(-150, 0, 150, H, "horiz", "horiz", 0.80)
    add("fraction", 0x2044, slash, -SB * 0.2)

    def frac(name: str, uni: int, num: str, den: str) -> None:
        def at_edge(c, x, right_edge):
            b = contours_bbox(c)
            return translate_contours(c, x - (b[2] if right_edge else b[0]), 0.0)
        gap = pick(24, 16)
        n = at_edge(small(num, y=sup_y), -pick(62, 78) - gap, True)
        d = at_edge(small(den), gap + (pick(16, 26) if den == "four" else pick(44, 58)), False)
        add(name, uni, n + slash + d, SB * 0.62)
    frac("onequarter", 0x00BC, "one", "four")
    frac("onehalf", 0x00BD, "one", "two")
    frac("threequarters", 0x00BE, "three", "four")

    # ------------------------------------------------------------------
    # PUNCTUATION & SYMBOLS USED WITH THESE LANGUAGES
    # ------------------------------------------------------------------
    def turned(name: str, uni: int, src: str, y_top: float) -> None:
        """Half-turn of a glyph, hung so its dot tops out at y_top."""
        g = glyphs[src]
        c = scale_contours(g.contours, -1.0, -1.0)
        b = contours_bbox(c)
        glyphs[name] = GlyphData(name, uni, g.width, translate_contours(c, g.width, y_top - b[3]))
    turned("exclamdown", 0x00A1, "exclam", X)
    turned("questiondown", 0x00BF, "question", X)

    ang_h, ang_w, y_m = pick(142.0, 142.0), pick(150.0, 152.0), 280.0
    def chevron(x: float, left: bool) -> List[Contour]:
        s = -1.0 if left else 1.0
        pts = [(x - 0.5 * s * ang_w, y_m + ang_h), (x + 0.5 * s * ang_w, y_m), (x - 0.5 * s * ang_w, y_m - ang_h)]
        return stroke(fillet_polyline(pts, 0), "vert", "vert", 0.82, join="miter")
    pitch = pick(158.0, 186.0)
    for name, uni, left, two in [
        ("guilsinglleft", 0x2039, True, False), ("guilsinglright", 0x203A, False, False),
        ("guillemotleft", 0x00AB, True, True), ("guillemotright", 0x00BB, False, True),
    ]:
        add(name, uni, chevron(0, left) + (chevron(pitch, left) if two else []), SB * 0.75)

    low = -(H - 43.0) + 56.0          # drop the ’ onto the baseline, where the comma sits
    for name, uni, src in [("quotesinglbase", 0x201A, "quoteright"), ("quotedblbase", 0x201E, "quotedblright")]:
        g = glyphs[src]
        glyphs[name] = GlyphData(name, uni, g.width, translate_contours(g.contours, 0.0, low))

    cx = 0.5 * (box("c")[0] + box("c")[2]) + 6
    put("cent", 0x00A2, "c", line(cx, X + 88, cx, -88, k=pick(0.82, 0.70, 0.64)), dr=10)
    d = glyphs["dcroat"]
    dx0, _, dx1, _ = box("dcroat")
    dong_y = pick(-116.0, -126.0, -134.0)
    glyphs["dong"] = GlyphData("dong", 0x20AB, d.width, d.contours + line(dx0 + 20, dong_y, dx1 - 48, dong_y, k=pick(0.82, 0.74, 0.68)))

    r = pick(140.0, 146.0)
    c = superellipse_ring(0, 360, r, r, wv * 0.8, wh * 0.8, 2.1, 2.0)
    q = r * 0.68
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        c = c + line(sx * q, 360 + sy * q, sx * (q + 92), 360 + sy * (q + 92), k=0.8)
    add("currency", 0x00A4, c, SB * 0.6)
    add("brokenbar", 0x00A6, line(0, ASC - 10, 0, 388, k=0.85) + line(0, 232, 0, -140, k=0.85), SB * 1.35)

    # Section sign: one stroke and its own half-turn (lighter & slightly wider in Bold so center eye stays open)
    sec_k = pick(0.88, 0.80, 0.74)
    t_s, y_c, w_s = H + OV - 0.5 * wh * sec_k, 312.0, pick(300.0, 314.0, 326.0)
    sec_e, sec_f = pick(172.0, 174.0, 176.0), 144.0   # ends inside the other half, so no corner shows
    half = [
        ((w_s - 22, t_s - 58), (w_s - 52, t_s - 16), (w_s - 100, t_s), (w_s * 0.5, t_s)),
        ((w_s * 0.5, t_s), (58, t_s), (8, t_s - 44), (8, t_s - 112)),
        ((8, t_s - 112), (8, t_s - 238), (w_s, t_s - 214), (w_s, y_c + 34)),
        ((w_s, y_c + 34), (w_s, y_c - 30), (w_s - sec_e + 94, y_c - 86), (w_s - sec_e, y_c - sec_f)),
    ]
    c = stroke(cubic_chain(half), RISE, k=sec_k) + stroke(cubic_chain(
        [tuple((w_s - x, 2 * y_c - y) for x, y in seg) for seg in half]), RISE, k=sec_k)
    add("section", 0x00A7, c, SB * 0.85)

    # Pilcrow: solid bowl on the left of two stems
    ps = pick(150.0, 176.0)
    bowl_y0, bowl_y1 = 330.0, H
    my, hy = 0.5 * (bowl_y0 + bowl_y1), 0.5 * (bowl_y1 - bowl_y0)
    bowl = closed_cubic_contour([
        ((0, bowl_y1), (0, bowl_y1 - 0.66 * hy), (0, bowl_y0 + 0.66 * hy), (0, bowl_y0)),
        ((0, bowl_y0), (-30, bowl_y0), (-34, bowl_y0), (-44, bowl_y0)),
        ((-44, bowl_y0), (-170, bowl_y0), (-240, my - 0.6 * hy), (-240, my)),
        ((-240, my), (-240, my + 0.6 * hy), (-170, bowl_y1), (-44, bowl_y1)),
        ((-44, bowl_y1), (-34, bowl_y1), (-30, bowl_y1), (0, bowl_y1)),
    ], ccw=True)
    c = [bowl] + line(0, H, 0, -110, k=0.8) + line(ps, H, ps, -110, k=0.8) + line(-20, H - 0.4 * wh, ps, H - 0.4 * wh, k=0.8)
    add("paragraph", 0x00B6, c, SB * 0.7, SB * 1.0)

    add("logicalnot", 0x00AC, stroke(fillet_polyline([(0, 350), (432, 350), (432, 160)], 0), k=0.92, join="miter"), SB * 0.92)
    add("plusminus", 0x00B1, line(0, 348, 432, 348, k=0.92) + line(216, 540, 216, 156, k=0.92) + line(0, 0.46 * wh, 432, 0.46 * wh, k=0.92), SB * 0.92)
    dd = wv * 1.12
    add("divide", 0x00F7, line(0, 290, 432, 290, k=0.92) + soft_dot(216, pick(474, 486), dd) + soft_dot(216, pick(106, 94), dd), SB * 0.92)

    u0 = box("u")[0] + 0.5 * wv
    put("mu", 0x00B5, "u", line(u0, 200, u0, DESC))

    # Dagger, double dagger, per mille
    add("dagger", 0x2020, line(0, H, 0, -110, k=0.88) + line(-150, 500, 150, 500, k=0.88), SB * 0.7)
    add("daggerdbl", 0x2021, line(0, H, 0, -110, k=0.88) + line(-150, 500, 150, 500, k=0.88) + line(-150, 110, 150, 110, k=0.88), SB * 0.7)
    pct = glyphs["percent"]
    ring2 = pct.contours[2:4]
    b = contours_bbox(ring2)
    step = (b[2] - b[0]) + pick(34, 28)
    glyphs["perthousand"] = GlyphData("perthousand", 0x2030, round(pct.width + step), pct.contours + translate_contours(ring2, step, 0.0))
    return family
