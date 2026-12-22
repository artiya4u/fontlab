"""
Aun Sans (อุ่น แซนส์) — Latin Glyph Builders

Covers Basic Latin (A-Z, a-z, 0-9), tabular numerals (.tnum), stylistic
alternates (.ss01), standard ligatures (f_i, f_l), ASCII punctuation, and
extended dating-app UI symbols (smart quotes, dashes, ellipsis, heart ♥).
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import numpy as np

from engine import (
    Contour,
    GlyphData,
    StyleParams,
    cap_ext,
    cubic_chain,
    eval_cubic,
    expand_stroke,
    fillet_polyline,
    fit_glyph,
    scale_contours,
    soft_dot,
    superellipse_points,
    superellipse_ring,
    translate_contours,
)


def _line(p0: Tuple[float, float], p1: Tuple[float, float], n: int = 8) -> np.ndarray:
    return np.column_stack([
        np.linspace(p0[0], p1[0], n),
        np.linspace(p0[1], p1[1], n),
    ])


def _arc_superellipse(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    deg0: float,
    deg1: float,
    exp: float = 2.25,
    n: int = 32,
) -> np.ndarray:
    a0 = math.radians(deg0)
    a1 = math.radians(deg1)
    angles = np.linspace(a0, a1, n)
    p = 2.0 / exp
    xs = cx + rx * np.sign(np.cos(angles)) * (np.abs(np.cos(angles)) ** p)
    ys = cy + ry * np.sign(np.sin(angles)) * (np.abs(np.sin(angles)) ** p)
    return np.column_stack([xs, ys])


def build_latin_glyphs(S: StyleParams) -> Dict[str, GlyphData]:
    glyphs: Dict[str, GlyphData] = {}
    # Optical Latin-to-Thai harmonization: scale Latin body by (SX=0.90, SY=0.935)
    # while pre-compensating stroke thickness so Latin matches Thai's visual size
    # and weight (Thai ก/น ~1.04x Latin n advance, ~1.10x x-height, matching MiSansTH).
    SX = 0.90
    SY = 0.935
    wv = (S.l_stem * 0.95) / SX
    wh = (S.l_bar * 0.96) / SY
    cv = cap_ext(wv, "pillow")
    ch = cap_ext(wh, "pillow")
    H = S.cap_h
    X = S.x_h
    ASC = S.asc_h
    DESC = S.desc_h
    OV = S.overshoot
    SB = S.sb_latin

    def stroke(pts, cap0="pillow", cap1="pillow", w_scale=1.0, prof=None, closed=False):
        return expand_stroke(
            pts,
            wv * w_scale,
            wh * w_scale,
            cap_start=cap0,
            cap_end=cap1,
            width_profile=prof,
            closed=closed,
        )

    _NO_SCALE = {".notdef", ".null", "CR", "dottedCircle", "heart_ui", "arrowright"}

    def reg(g: GlyphData) -> None:
        if g.name not in _NO_SCALE:
            g = GlyphData(
                g.name,
                g.unicode,
                round(g.width * SX),
                scale_contours(g.contours, SX, SY, ox=0.0, oy=0.0) if g.contours else [],
                anchors={k: (vx * SX, vy * SY) for k, (vx, vy) in g.anchors.items()},
            )
        glyphs[g.name] = g

    # ------------------------------------------------------------------
    # System & whitespace glyphs
    # ------------------------------------------------------------------
    # .notdef (soft rounded empty box with inner frame)
    nd_box = superellipse_ring(280, H * 0.5, 220, H * 0.46, wv * 0.65, wh * 0.65, exp_outer=5.0, exp_inner=4.5)
    reg(GlyphData(".notdef", None, 560, nd_box))
    reg(GlyphData(".null", None, 0, []))
    reg(GlyphData("CR", 0x000D, 0, []))
    reg(GlyphData("space", 0x0020, 270, []))
    reg(GlyphData("nbspace", 0x00A0, 270, []))

    # dottedCircle U+25CC (for standalone Thai combining mark fallback)
    dc: List[Contour] = []
    for i in range(12):
        ang = i * (2 * math.pi / 12)
        dc += soft_dot(280 + 210 * math.cos(ang), 280 + 210 * math.sin(ang), 58)
    reg(GlyphData("dottedCircle", 0x25CC, 560, dc, anchors={"top": (280.0, 595.0), "bottom": (280.0, -20.0)}))

    # ------------------------------------------------------------------
    # UPPERCASE A-Z
    # ------------------------------------------------------------------
    # A (compensate apex fillet drop so pointed top aligns cleanly with H, B, V, W, O)
    c = (
        stroke(fillet_polyline([(40, cv), (290, H + 22), (540, cv)], [0, 32, 0]))
        + stroke(_line((142, 240), (438, 240)), "flat", "flat")
    )
    reg(fit_glyph("A", ord("A"), c, SB * 0.25))

    # B
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(cubic_chain([
            ((0, H - 0.5 * wh), (240, H - 0.5 * wh), (360, H - 30), (360, H * 0.74)),
            ((360, H * 0.74), (360, H * 0.56), (255, H * 0.52), (0, H * 0.52)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((0, H * 0.52), (285, H * 0.52), (400, H * 0.44), (400, H * 0.25)),
            ((400, H * 0.25), (400, 35), (275, 0.5 * wh), (0, 0.5 * wh)),
        ]), "flat", "flat")
    )
    reg(fit_glyph("B", ord("B"), c, SB * 1.15, SB * 0.9))

    # C
    c = stroke(
        _arc_superellipse(285, H * 0.5, 255, H * 0.5 + OV - 0.5 * wh, 42, 318, exp=2.25, n=42),
        "pillow", "pillow",
    )
    reg(fit_glyph("C", ord("C"), c, SB * 0.9, SB * 0.85))

    # D
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(cubic_chain([
            ((0, H - 0.5 * wh), (290, H - 0.5 * wh), (445, H - 60), (445, H * 0.5)),
            ((445, H * 0.5), (445, 60), (290, 0.5 * wh), (0, 0.5 * wh)),
        ]), "flat", "flat")
    )
    reg(fit_glyph("D", ord("D"), c, SB * 1.15, SB * 0.85))

    # E
    c = (
        stroke(fillet_polyline([(385, H - 0.5 * wh), (0, H - 0.5 * wh), (0, 0.5 * wh), (405, 0.5 * wh)], [0, 34, 34, 0]))
        + stroke(_line((0, H * 0.52), (345, H * 0.52)), "flat", "pillow")
    )
    reg(fit_glyph("E", ord("E"), c, SB * 1.10, SB * 0.72))

    # F
    c = (
        stroke(fillet_polyline([(380, H - 0.5 * wh), (0, H - 0.5 * wh), (0, cv)], [0, 34, 0]))
        + stroke(_line((0, H * 0.50), (330, H * 0.50)), "flat", "pillow")
    )
    reg(fit_glyph("F", ord("F"), c, SB * 1.10, SB * 0.55))

    # G
    c = (
        stroke(_arc_superellipse(290, H * 0.5, 265, H * 0.5 + OV - 0.5 * wh, 38, 354, exp=2.25, n=44))
        + stroke(fillet_polyline([(325, H * 0.45), (555, H * 0.45), (555, cv)], [0, 28, 0]), "pillow", "pillow")
    )
    reg(fit_glyph("G", ord("G"), c, SB * 0.9, SB * 1.0))

    # H
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(_line((465, cv), (465, H - cv)))
        + stroke(_line((0, H * 0.52), (465, H * 0.52)), "flat", "flat")
    )
    reg(fit_glyph("H", ord("H"), c, SB * 1.2))

    # I
    c = stroke(_line((0, cv), (0, H - cv)))
    reg(fit_glyph("I", ord("I"), c, SB * 1.18))

    # J
    c = stroke(cubic_chain([
        ((270, H - cv), (270, 320), (270, 150), (245, 78)),
        ((245, 78), (218, 12), (145, -OV + 0.5 * wh), (55, 22)),
    ]))
    reg(fit_glyph("J", ord("J"), c, SB * 0.8, SB * 1.2))

    # K
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(_line((420, H - cv), (25, H * 0.42)), "pillow", "flat")
        + stroke(_line((140, H * 0.56), (440, cv)), "flat", "pillow")
    )
    reg(fit_glyph("K", ord("K"), c, SB * 1.10, SB * 0.45))

    # L
    c = stroke(fillet_polyline([(0, H - cv), (0, 0.5 * wh), (390, 0.5 * wh)], [0, 38, 0]))
    reg(fit_glyph("L", ord("L"), c, SB * 1.10, SB * 0.45))

    # M (clean full cap-height stems + crisp central V, zero acute-fillet height shrinkage)
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(_line((0, H - cv - 4), (295, 130)), "flat", "pillow", w_scale=0.94)
        + stroke(_line((295, 130), (590, H - cv - 4)), "pillow", "flat", w_scale=0.94)
        + stroke(_line((590, H - cv), (590, cv)))
    )
    reg(fit_glyph("M", ord("M"), c, SB * 1.15))

    # N
    c = stroke(fillet_polyline([(0, cv), (0, H - cv), (465, cv), (465, H - cv)], [0, 26, 26, 0]))
    reg(fit_glyph("N", ord("N"), c, SB * 1.15))

    # O
    c = superellipse_ring(305, H * 0.5, 305, H * 0.5 + OV, wv, wh, exp_outer=2.25, exp_inner=2.15)
    reg(fit_glyph("O", ord("O"), c, SB * 0.9))

    # P
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(cubic_chain([
            ((0, H - 0.5 * wh), (255, H - 0.5 * wh), (395, H - 40), (395, H * 0.70)),
            ((395, H * 0.70), (395, H * 0.47), (260, H * 0.43), (0, H * 0.43)),
        ]), "flat", "flat")
    )
    reg(fit_glyph("P", ord("P"), c, SB * 1.10, SB * 0.62))

    # Q
    c = (
        superellipse_ring(305, H * 0.5, 305, H * 0.5 + OV, wv, wh, exp_outer=2.25, exp_inner=2.15)
        + stroke(cubic_chain([((365, 165), (440, 100), (510, 20), (590, -55))]))
    )
    reg(fit_glyph("Q", ord("Q"), c, SB * 0.9, SB * 0.7))

    # R
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(cubic_chain([
            ((0, H - 0.5 * wh), (255, H - 0.5 * wh), (395, H - 40), (395, H * 0.71)),
            ((395, H * 0.71), (395, H * 0.49), (260, H * 0.45), (0, H * 0.45)),
        ]), "flat", "flat")
        + stroke(cubic_chain([((245, H * 0.45), (325, H * 0.30), (395, 130), (435, cv))]), "flat", "pillow")
    )
    reg(fit_glyph("R", ord("R"), c, SB * 1.10, SB * 0.55))

    # S
    c = stroke(cubic_chain([
        ((415, H - 92), (370, H + OV - 0.45 * wh), (260, H + OV - 0.45 * wh), (165, H - 22)),
        ((165, H - 22), (72, H - 55), (50, H - 155), (90, H - 238)),
        ((90, H - 238), (132, H - 315), (275, H * 0.50), (360, H * 0.41)),
        ((360, H * 0.41), (455, H * 0.32), (460, 148), (395, 68)),
        ((395, 68), (325, -OV + 0.4 * wh), (155, -OV + 0.45 * wh), (45, 88)),
    ]))
    reg(fit_glyph("S", ord("S"), c, SB * 0.78))

    # T
    c = (
        stroke(_line((0, H - 0.5 * wh), (470, H - 0.5 * wh)))
        + stroke(_line((235, H - 0.5 * wh), (235, cv)), "flat", "pillow")
    )
    reg(fit_glyph("T", ord("T"), c, SB * 0.35))

    # U
    c = stroke(cubic_chain([
        ((0, H - cv), (0, 320), (0, 210), (15, 130)),
        ((15, 130), (45, 15), (140, -OV + 0.5 * wh), (240, -OV + 0.5 * wh)),
        ((240, -OV + 0.5 * wh), (340, -OV + 0.5 * wh), (435, 15), (465, 130)),
        ((465, 130), (480, 210), (480, 320), (480, H - cv)),
    ]))
    reg(fit_glyph("U", ord("U"), c, SB * 1.15))

    # V
    c = (
        stroke(_line((0, H - cv), (255, cv)), "pillow", "pillow")
        + stroke(_line((255, cv), (510, H - cv)), "pillow", "pillow")
    )
    reg(fit_glyph("V", ord("V"), c, SB * 0.25))

    # W
    c = (
        stroke(_line((0, H - cv), (150, cv)), "pillow", "pillow")
        + stroke(_line((150, cv), (335, 505)), "pillow", "pillow", w_scale=0.94)
        + stroke(_line((335, 505), (520, cv)), "pillow", "pillow", w_scale=0.94)
        + stroke(_line((520, cv), (670, H - cv)), "pillow", "pillow")
    )
    reg(fit_glyph("W", ord("W"), c, SB * 0.25))

    # X
    c = (
        stroke(_line((0, H - cv), (445, cv)))
        + stroke(_line((445, H - cv), (0, cv)))
    )
    reg(fit_glyph("X", ord("X"), c, SB * 0.35))

    # Y
    c = (
        stroke(_line((0, H - cv), (245, H * 0.45)), "pillow", "flat")
        + stroke(_line((490, H - cv), (245, H * 0.45)), "pillow", "flat")
        + stroke(_line((245, H * 0.45), (245, cv)), "flat", "pillow")
    )
    reg(fit_glyph("Y", ord("Y"), c, SB * 0.25))

    # Z
    c = stroke(fillet_polyline([(20, H - 0.5 * wh), (455, H - 0.5 * wh), (15, 0.5 * wh), (465, 0.5 * wh)], [0, 26, 26, 0]))
    reg(fit_glyph("Z", ord("Z"), c, SB * 0.85))

    # ------------------------------------------------------------------
    # LOWERCASE a-z
    # ------------------------------------------------------------------
    # a (warm humanist double-story 'a')
    c = (
        stroke(cubic_chain([
            ((65, X - 68), (125, X + OV - 0.45 * wh), (245, X + OV - 0.45 * wh), (318, X - 22)),
            ((318, X - 22), (382, X - 62), (392, X - 140), (392, 260)),
            ((392, 260), (392, 140), (392, 70), (392, cv)),
        ]))
        + stroke(cubic_chain([
            ((392, 290), (305, 312), (165, 315), (90, 272)),
            ((90, 272), (18, 232), (10, 120), (62, 58)),
            ((62, 58), (112, -OV + 0.45 * wh), (235, -OV + 0.45 * wh), (315, 42)),
            ((315, 42), (355, 72), (380, 108), (392, 145)),
        ]), "flat", "flat", prof=[0.88, 1.0, 1.0, 1.0, 0.85])
    )
    reg(fit_glyph("a", ord("a"), c, SB * 0.9, SB * 1.05))

    # a.ss01 (romantic single-story soft 'a' stylistic alternate)
    c_a1 = (
        stroke(cubic_chain([
            ((395, 395), (355, X + OV - 0.45 * wh), (265, X + OV - 0.45 * wh), (195, X + OV - 0.45 * wh)),
            ((195, X + OV - 0.45 * wh), (65, X + OV - 0.45 * wh), (15, 415), (15, X * 0.5)),
            ((15, X * 0.5), (15, 115), (65, -OV + 0.45 * wh), (195, -OV + 0.45 * wh)),
            ((195, -OV + 0.45 * wh), (275, -OV + 0.45 * wh), (355, 25), (395, 120)),
        ]), "flat", "flat", prof=[0.86, 1.0, 1.0, 1.0, 0.86])
        + stroke(_line((395, X - cv), (395, cv)))
    )
    reg(fit_glyph("a.ss01", None, c_a1, SB * 0.9, SB * 1.1))

    # b
    c = (
        stroke(_line((0, ASC - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 395), (40, X + OV - 0.45 * wh), (135, X + OV - 0.45 * wh), (205, X + OV - 0.45 * wh)),
            ((205, X + OV - 0.45 * wh), (335, X + OV - 0.45 * wh), (395, 415), (395, X * 0.5)),
            ((395, X * 0.5), (395, 115), (335, -OV + 0.45 * wh), (205, -OV + 0.45 * wh)),
            ((205, -OV + 0.45 * wh), (130, -OV + 0.45 * wh), (40, 25), (0, 120)),
        ]), "flat", "flat", prof=[0.86, 1.0, 1.0, 1.0, 0.86])
    )
    reg(fit_glyph("b", ord("b"), c, SB * 1.15, SB * 0.9))

    # c
    c = stroke(
        _arc_superellipse(215, X * 0.5, 200, X * 0.5 + OV - 0.5 * wh, 40, 320, exp=2.25, n=36),
        "pillow", "pillow",
    )
    reg(fit_glyph("c", ord("c"), c, SB * 0.85, SB * 0.68))

    # d
    c = (
        stroke(cubic_chain([
            ((395, 395), (355, X + OV - 0.45 * wh), (260, X + OV - 0.45 * wh), (190, X + OV - 0.45 * wh)),
            ((190, X + OV - 0.45 * wh), (60, X + OV - 0.45 * wh), (0, 415), (0, X * 0.5)),
            ((0, X * 0.5), (0, 115), (60, -OV + 0.45 * wh), (190, -OV + 0.45 * wh)),
            ((190, -OV + 0.45 * wh), (265, -OV + 0.45 * wh), (355, 25), (395, 120)),
        ]), "flat", "flat", prof=[0.86, 1.0, 1.0, 1.0, 0.86])
        + stroke(_line((395, ASC - cv), (395, cv)))
    )
    reg(fit_glyph("d", ord("d"), c, SB * 0.9, SB * 1.18))

    # e (flush right wall descending cleanly to crossbar bottom — zero step/notch on Regular & SemiBold!)
    e_cx, e_cy = 215.0, X * 0.5
    e_rx, e_ry = 208.0, X * 0.5 + OV - 0.5 * wh
    e_bar_y = X * 0.52
    e_bar_scale = 0.94
    e_right_bot = e_bar_y - 0.5 * wh * e_bar_scale
    e_arc = np.vstack([
        _line((e_cx + e_rx, e_right_bot), (e_cx + e_rx, e_cy), n=4)[:-1],
        _arc_superellipse(e_cx, e_cy, e_rx, e_ry, 0, 326, exp=2.25, n=40),
    ])
    c_e_base = (
        stroke(e_arc, "flat", "pillow")
        + stroke(_line((e_cx - e_rx + 2, e_bar_y), (e_cx + e_rx + 1, e_bar_y)), "flat", "flat", w_scale=e_bar_scale)
    )
    reg(fit_glyph("e", ord("e"), c_e_base, SB * 0.85, SB * 0.72))
    # é (eacute U+00E9 — handy for Café, Fiancé, Résumé in dating bios!)
    c_eacute = c_e_base + stroke(_line((190, X + 92), (275, X + 215)), w_scale=0.80)
    reg(fit_glyph("eacute", 0x00E9, c_eacute, SB * 0.85, SB * 0.72))

    # f
    c = (
        stroke(cubic_chain([
            ((240, ASC - 22), (185, ASC + 6 - 0.45 * wh), (112, ASC - 10), (96, ASC - 95)),
            ((96, ASC - 95), (86, 595), (86, 460), (86, cv)),
        ]))
        + stroke(_line((0, X - 0.45 * wh), (235, X - 0.45 * wh)))
    )
    reg(fit_glyph("f", ord("f"), c, SB * 0.38, SB * 0.25))

    # g (single-story warm rounded descender)
    c = (
        stroke(cubic_chain([
            ((395, 395), (355, X + OV - 0.45 * wh), (260, X + OV - 0.45 * wh), (190, X + OV - 0.45 * wh)),
            ((190, X + OV - 0.45 * wh), (60, X + OV - 0.45 * wh), (0, 415), (0, X * 0.5)),
            ((0, X * 0.5), (0, 115), (60, -OV + 0.45 * wh), (190, -OV + 0.45 * wh)),
            ((190, -OV + 0.45 * wh), (265, -OV + 0.45 * wh), (355, 25), (395, 120)),
        ]), "flat", "flat", prof=[0.86, 1.0, 1.0, 1.0, 0.86])
        + stroke(cubic_chain([
            ((395, X - cv), (395, 240), (395, 10), (395, -80)),
            ((395, -80), (395, -195), (305, DESC + 0.45 * wh), (195, DESC + 0.45 * wh)),
            ((195, DESC + 0.45 * wh), (120, DESC + 0.45 * wh), (62, DESC + 30), (35, DESC + 72)),
        ]))
    )
    reg(fit_glyph("g", ord("g"), c, SB * 0.9, SB * 1.24))

    # h
    c = (
        stroke(_line((0, ASC - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 365), (42, X + OV - 0.45 * wh), (145, X + OV - 0.45 * wh), (225, X + OV - 0.45 * wh)),
            ((225, X + OV - 0.45 * wh), (340, X + OV - 0.45 * wh), (382, 430), (382, 310)),
            ((382, 310), (382, 180), (382, 90), (382, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg(fit_glyph("h", ord("h"), c, SB * 1.15, SB * 1.1))

    # i (measured from wider dot, so 1.05*SB puts stem right at ~1.18*SB — matches l & g-l cleanly!)
    dot_d = wv * 1.14
    c = stroke(_line((0, X - cv), (0, cv))) + soft_dot(0, X + 150, dot_d, aspect=1.06)
    reg(fit_glyph("i", ord("i"), c, SB * 1.05))

    # j (negative lsb lets descender tuck cleanly under preceding letter like MiSans!)
    c = (
        stroke(cubic_chain([
            ((140, X - cv), (140, 200), (140, -50), (132, -135)),
            ((132, -135), (122, -210), (75, DESC + 0.5 * wh), (10, DESC + 26)),
        ]))
        + soft_dot(140, X + 150, dot_d, aspect=1.06)
    )
    reg(fit_glyph("j", ord("j"), c, -SB * 0.55, SB * 0.88))

    # k
    c = (
        stroke(_line((0, ASC - cv), (0, cv)))
        + stroke(_line((355, X - cv), (22, 225)), "pillow", "flat")
        + stroke(_line((115, 310), (370, cv)), "flat", "pillow")
    )
    reg(fit_glyph("k", ord("k"), c, SB * 1.10, SB * 0.50))

    # l (full stem-to-stem breathing room matching g/d/n — crisp separation in English/Ploy/playful!)
    c = stroke(_line((0, ASC - cv), (0, cv)))
    reg(fit_glyph("l", ord("l"), c, SB * 1.24))

    # m
    c = (
        stroke(_line((0, X - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 375), (38, X + OV - 0.45 * wh), (125, X + OV - 0.45 * wh), (195, X + OV - 0.45 * wh)),
            ((195, X + OV - 0.45 * wh), (290, X + OV - 0.45 * wh), (328, 435), (328, 320)),
            ((328, 320), (328, 180), (328, 85), (328, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
        + stroke(cubic_chain([
            ((328, 375), (366, X + OV - 0.45 * wh), (455, X + OV - 0.45 * wh), (525, X + OV - 0.45 * wh)),
            ((525, X + OV - 0.45 * wh), (620, X + OV - 0.45 * wh), (656, 435), (656, 320)),
            ((656, 320), (656, 180), (656, 85), (656, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg(fit_glyph("m", ord("m"), c, SB * 1.1))

    # n
    c = (
        stroke(_line((0, X - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 365), (42, X + OV - 0.45 * wh), (145, X + OV - 0.45 * wh), (225, X + OV - 0.45 * wh)),
            ((225, X + OV - 0.45 * wh), (340, X + OV - 0.45 * wh), (382, 430), (382, 310)),
            ((382, 310), (382, 180), (382, 90), (382, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg(fit_glyph("n", ord("n"), c, SB * 1.15, SB * 1.1))

    # o
    c = superellipse_ring(245, X * 0.5, 245, X * 0.5 + OV, wv, wh, exp_outer=2.25, exp_inner=2.15)
    reg(fit_glyph("o", ord("o"), c, SB * 0.9))

    # p
    c = (
        stroke(_line((0, X - cv), (0, DESC + cv)))
        + stroke(cubic_chain([
            ((0, 395), (40, X + OV - 0.45 * wh), (135, X + OV - 0.45 * wh), (205, X + OV - 0.45 * wh)),
            ((205, X + OV - 0.45 * wh), (335, X + OV - 0.45 * wh), (395, 415), (395, X * 0.5)),
            ((395, X * 0.5), (395, 115), (335, -OV + 0.45 * wh), (205, -OV + 0.45 * wh)),
            ((205, -OV + 0.45 * wh), (130, -OV + 0.45 * wh), (40, 25), (0, 120)),
        ]), "flat", "flat", prof=[0.86, 1.0, 1.0, 1.0, 0.86])
    )
    reg(fit_glyph("p", ord("p"), c, SB * 1.15, SB * 0.9))

    # q
    c = (
        stroke(cubic_chain([
            ((395, 395), (355, X + OV - 0.45 * wh), (260, X + OV - 0.45 * wh), (190, X + OV - 0.45 * wh)),
            ((190, X + OV - 0.45 * wh), (60, X + OV - 0.45 * wh), (0, 415), (0, X * 0.5)),
            ((0, X * 0.5), (0, 115), (60, -OV + 0.45 * wh), (190, -OV + 0.45 * wh)),
            ((190, -OV + 0.45 * wh), (265, -OV + 0.45 * wh), (355, 25), (395, 120)),
        ]), "flat", "flat", prof=[0.86, 1.0, 1.0, 1.0, 0.86])
        + stroke(_line((395, X - cv), (395, DESC + cv)))
    )
    reg(fit_glyph("q", ord("q"), c, SB * 0.9, SB * 1.18))

    # r (warm drooping humanist ear echoing Thai petal loop softness)
    c = (
        stroke(_line((0, X - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 355), (35, X + OV - 0.45 * wh), (135, X + OV - 0.45 * wh), (220, X - 26)),
        ]), "flat", "pillow", prof=[0.85, 1.0, 1.04])
    )
    reg(fit_glyph("r", ord("r"), c, SB * 1.10, SB * 0.32))

    # s
    c = stroke(cubic_chain([
        ((340, X - 68), (295, X + OV - 0.45 * wh), (190, X + OV - 0.45 * wh), (112, X - 20)),
        ((112, X - 20), (34, X - 52), (24, X - 135), (66, X - 196)),
        ((66, X - 196), (112, X - 256), (235, X * 0.47), (305, X * 0.38)),
        ((305, X * 0.38), (382, X * 0.28), (378, 118), (320, 52)),
        ((320, 52), (255, -OV + 0.4 * wh), (115, -OV + 0.45 * wh), (30, 74)),
    ]))
    reg(fit_glyph("s", ord("s"), c, SB * 0.72))

    # t
    c = (
        stroke(cubic_chain([
            ((115, ASC - 65), (115, 360), (115, 195), (118, 118)),
            ((118, 118), (124, 24), (178, -OV + 0.45 * wh), (275, 14)),
        ]))
        + stroke(_line((0, X - 0.45 * wh), (270, X - 0.45 * wh)))
    )
    reg(fit_glyph("t", ord("t"), c, SB * 0.35, SB * 0.42))

    # u
    c = (
        stroke(cubic_chain([
            ((0, X + 12 - cv), (0, 290), (0, 190), (14, 115)),
            ((14, 115), (42, 12), (125, -OV + 0.45 * wh), (205, -OV + 0.45 * wh)),
            ((205, -OV + 0.45 * wh), (288, -OV + 0.45 * wh), (355, 42), (382, 165)),
        ]), "pillow", "flat", prof=[1.0, 1.0, 1.0, 0.84])
        + stroke(_line((382, X + 12 - cv), (382, cv)))
    )
    reg(fit_glyph("u", ord("u"), c, SB * 1.1, SB * 1.15))

    # v
    c = (
        stroke(_line((0, X + 8 - cv), (205, cv)), "pillow", "pillow")
        + stroke(_line((205, cv), (410, X + 8 - cv)), "pillow", "pillow")
    )
    reg(fit_glyph("v", ord("v"), c, SB * 0.22))

    # w
    c = (
        stroke(_line((0, X + 10 - cv), (130, cv)), "pillow", "pillow")
        + stroke(_line((130, cv), (285, 405)), "pillow", "pillow", w_scale=0.94)
        + stroke(_line((285, 405), (440, cv)), "pillow", "pillow", w_scale=0.94)
        + stroke(_line((440, cv), (570, X + 10 - cv)), "pillow", "pillow")
    )
    reg(fit_glyph("w", ord("w"), c, SB * 0.22))

    # x
    c = (
        stroke(_line((0, X + 6 - cv), (370, cv)))
        + stroke(_line((370, X + 6 - cv), (0, cv)))
    )
    reg(fit_glyph("x", ord("x"), c, SB * 0.35))

    # y
    c = (
        stroke(_line((0, X + 8 - cv), (195, 28)), "pillow", "flat")
        + stroke(cubic_chain([
            ((405, X + 8 - cv), (305, 250), (225, 40), (155, -130)),
            ((155, -130), (120, -205), (75, DESC + 0.45 * wh), (15, DESC + 24)),
        ]))
    )
    reg(fit_glyph("y", ord("y"), c, SB * 0.22))

    # z
    c = stroke(fillet_polyline([(10, X + 12 - 0.5 * wh), (375, X + 12 - 0.5 * wh), (10, 0.5 * wh), (385, 0.5 * wh)], [0, 24, 24, 0]))
    reg(fit_glyph("z", ord("z"), c, SB * 0.85))

    # Ligatures f_i, f_l
    c_fi = (
        stroke(cubic_chain([
            ((230, ASC - 22), (180, ASC + 6 - 0.45 * wh), (110, ASC - 10), (95, ASC - 95)),
            ((95, ASC - 95), (86, 595), (86, 460), (86, cv)),
        ]))
        + stroke(_line((0, X - 0.45 * wh), (325, X - 0.45 * wh)))
        + stroke(_line((325, X - 0.45 * wh), (325, cv)), "flat", "pillow")
        + soft_dot(325, X + 150, dot_d, aspect=1.06)
    )
    reg(fit_glyph("f_i", None, c_fi, SB * 0.65, SB * 1.15))

    c_fl = (
        stroke(cubic_chain([
            ((235, ASC - 22), (180, ASC + 6 - 0.45 * wh), (110, ASC - 10), (95, ASC - 95)),
            ((95, ASC - 95), (86, 595), (86, 460), (86, cv)),
        ]))
        + stroke(_line((0, X - 0.45 * wh), (240, X - 0.45 * wh)))
        + stroke(_line((340, ASC - cv), (340, cv)))
    )
    reg(fit_glyph("f_l", None, c_fl, SB * 0.65, SB * 1.15))

    # ------------------------------------------------------------------
    # DIGITS 0-9 (height 700u) + Tabular Numerals (.tnum, fixed width 600u)
    # ------------------------------------------------------------------
    DH = 700.0
    digit_names = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    digit_contours: List[List[Contour]] = []

    # 0
    digit_contours.append(superellipse_ring(245, DH * 0.5, 245, DH * 0.5 + OV, wv * 0.96, wh * 0.96, 2.25, 2.15))
    # 1
    digit_contours.append(
        stroke(fillet_polyline([(40, DH - 145), (195, DH - cv), (195, cv)], [0, 18, 0]))
    )
    # 2
    digit_contours.append(stroke(cubic_chain([
        ((40, DH - 135), (88, DH + OV - 0.45 * wh), (245, DH + OV - 0.45 * wh), (345, DH - 48)),
        ((345, DH - 48), (435, DH - 120), (425, DH - 265), (320, 330)),
        ((320, 330), (225, 225), (100, 115), (35, 0.5 * wh)),
    ]), "pillow", "flat") + stroke(_line((35, 0.5 * wh), (425, 0.5 * wh)), "flat", "pillow"))
    # 3
    digit_contours.append(stroke(cubic_chain([
        ((45, DH - 100), (105, DH + OV - 0.45 * wh), (275, DH + OV - 0.45 * wh), (355, DH - 55)),
        ((355, DH - 55), (425, DH - 115), (415, DH * 0.57), (305, DH * 0.53)),
        ((305, DH * 0.53), (245, DH * 0.51), (195, DH * 0.51), (175, DH * 0.51)),
    ])) + stroke(cubic_chain([
        ((175, DH * 0.51), (295, DH * 0.51), (425, DH * 0.44), (425, 200)),
        ((425, 200), (425, 62), (320, -OV + 0.45 * wh), (195, -OV + 0.45 * wh)),
        ((195, -OV + 0.45 * wh), (105, -OV + 0.45 * wh), (50, 32), (25, 86)),
    ]), "flat", "pillow"))
    # 4
    digit_contours.append(
        stroke(fillet_polyline([(330, DH - cv), (18, 210), (440, 210)], [0, 24, 0]))
        + stroke(_line((330, DH - cv), (330, cv)))
    )
    # 5
    digit_contours.append(
        stroke(fillet_polyline([(395, DH - 0.5 * wh), (72, DH - 0.5 * wh), (56, DH * 0.53)], [0, 24, 0]), "pillow", "flat")
        + stroke(cubic_chain([
            ((56, DH * 0.53), (125, DH * 0.59), (255, DH * 0.60), (342, DH * 0.53)),
            ((342, DH * 0.53), (432, DH * 0.46), (440, 195), (382, 86)),
            ((382, 86), (322, -OV + 0.45 * wh), (155, -OV + 0.45 * wh), (36, 76)),
        ]), "flat", "pillow")
    )
    # 6
    digit_contours.append(stroke(cubic_chain([
        ((355, DH - 72), (295, DH + OV - 0.45 * wh), (165, DH + OV - 0.45 * wh), (90, DH - 110)),
        ((90, DH - 110), (15, DH - 225), (10, 215), (42, 108)),
        ((42, 108), (85, -OV + 0.45 * wh), (245, -OV + 0.45 * wh), (345, 58)),
        ((345, 58), (435, 130), (425, 315), (335, 392)),
        ((335, 392), (250, 462), (105, 445), (32, 345)),
    ]), "pillow", "flat"))
    # 7
    digit_contours.append(
        stroke(fillet_polyline([(15, DH - 0.5 * wh), (415, DH - 0.5 * wh), (135, cv)], [0, 28, 0]))
    )
    # 8
    digit_contours.append(
        superellipse_ring(220, DH * 0.74, 192, DH * 0.275, wv * 0.90, wh * 0.88, 2.2, 2.1)
        + superellipse_ring(220, DH * 0.255, 222, DH * 0.275, wv * 0.94, wh * 0.90, 2.2, 2.1)
    )
    # 9
    digit_contours.append(stroke(cubic_chain([
        ((72, 72), (135, -OV + 0.45 * wh), (265, -OV + 0.45 * wh), (340, 110)),
        ((340, 110), (415, 225), (420, 485), (388, 592)),
        ((388, 592), (345, DH + OV - 0.45 * wh), (185, DH + OV - 0.45 * wh), (85, DH - 58)),
        ((85, DH - 58), (-5, DH - 130), (5, 385), (95, 308)),
        ((95, 308), (180, 238), (325, 255), (398, 355)),
    ]), "pillow", "flat"))

    for idx, (dname, dc_list) in enumerate(zip(digit_names, digit_contours)):
        reg(fit_glyph(dname, ord(str(idx)), dc_list, SB * 0.95))
        reg(fit_glyph(f"{dname}.tnum", None, dc_list, SB, fixed_width=600.0))

    # ------------------------------------------------------------------
    # PUNCTUATION & EXTENDED DATING APP UI SYMBOLS
    # ------------------------------------------------------------------
    # period .
    reg(fit_glyph("period", ord("."), soft_dot(0, 52, wv * 1.24), SB * 1.15))
    # comma ,
    c_comma = soft_dot(40, 62, wv * 1.2) + stroke(cubic_chain([((78, 55), (86, -15), (60, -82), (8, -125))]), "flat", "round", w_scale=0.62)
    reg(fit_glyph("comma", ord(","), c_comma, SB * 1.0))
    # colon :
    reg(fit_glyph("colon", ord(":"), soft_dot(0, 52, wv * 1.2) + soft_dot(0, 380, wv * 1.2), SB * 1.2))
    # semicolon ;
    reg(fit_glyph("semicolon", ord(";"), c_comma + soft_dot(40, 380, wv * 1.2), SB * 1.05))
    # exclam !
    reg(fit_glyph("exclam", ord("!"), stroke(_line((0, H - cv), (0, 220))) + soft_dot(0, 52, wv * 1.22), SB * 1.3))
    # question ?
    c_q = (
        stroke(cubic_chain([
            ((25, H - 125), (72, H + OV - 0.45 * wh), (245, H + OV - 0.45 * wh), (315, H - 55)),
            ((315, H - 55), (385, H - 125), (370, 445), (275, 375)),
            ((275, 375), (200, 322), (185, 290), (185, 225)),
        ]))
        + soft_dot(185, 52, wv * 1.22)
    )
    reg(fit_glyph("question", ord("?"), c_q, SB * 0.9))

    # hyphen -, endash –, emdash —
    reg(fit_glyph("hyphen", ord("-"), stroke(_line((0, 280), (240, 280))), SB * 0.95))
    reg(fit_glyph("endash", 0x2013, stroke(_line((0, 280), (420, 280))), SB * 0.95))
    reg(fit_glyph("emdash", 0x2014, stroke(_line((0, 280), (740, 280))), SB * 0.85))
    # underscore _
    reg(fit_glyph("underscore", ord("_"), stroke(_line((0, -110), (440, -110))), SB * 0.6))

    # quotes ' " ‘ ’ “ ” `
    reg(fit_glyph("quotesingle", ord("'"), stroke(_line((0, H - cv * 0.6), (0, H - 195)), w_scale=0.85), SB * 1.15))
    reg(fit_glyph("quotedbl", ord('"'), stroke(_line((0, H - cv * 0.6), (0, H - 195)), w_scale=0.82) + stroke(_line((145, H - cv * 0.6), (145, H - 195)), w_scale=0.82), SB * 1.0))

    c_ql = soft_dot(40, H - 168, wv * 1.05) + stroke(cubic_chain([((2, H - 163), (-6, H - 93), (20, H - 41), (68, H - 15))]), "flat", "round", w_scale=0.55)
    c_qr = soft_dot(40, H - 43, wv * 1.05) + stroke(cubic_chain([((78, H - 48), (86, H - 118), (60, H - 170), (12, H - 196))]), "flat", "round", w_scale=0.55)
    reg(fit_glyph("quoteleft", 0x2018, c_ql, SB * 0.95))
    reg(fit_glyph("quoteright", 0x2019, c_qr, SB * 0.95))
    reg(fit_glyph("quotedblleft", 0x201C, c_ql + translate_contours(c_ql, 145, 0), SB * 0.9))
    reg(fit_glyph("quotedblright", 0x201D, c_qr + translate_contours(c_qr, 145, 0), SB * 0.9))
    reg(fit_glyph("grave", ord("`"), stroke(_line((0, H - 30), (110, H - 140)), w_scale=0.8), SB * 1.1))

    # brackets ( ) [ ] { } < >
    reg(fit_glyph("parenleft", ord("("), stroke(cubic_chain([((165, ASC - 10), (45, 560), (45, 80), (165, -145))]), w_scale=0.9), SB * 0.9, SB * 0.7))
    reg(fit_glyph("parenright", ord(")"), stroke(cubic_chain([((0, ASC - 10), (120, 560), (120, 80), (0, -145))]), w_scale=0.9), SB * 0.7, SB * 0.9))
    reg(fit_glyph("bracketleft", ord("["), stroke(fillet_polyline([(165, ASC - 15), (0, ASC - 15), (0, -145), (165, -145)], [0, 24, 24, 0]), w_scale=0.88), SB * 1.0, SB * 0.7))
    reg(fit_glyph("bracketright", ord("]"), stroke(fillet_polyline([(0, ASC - 15), (165, ASC - 15), (165, -145), (0, -145)], [0, 24, 24, 0]), w_scale=0.88), SB * 0.7, SB * 1.0))
    reg(fit_glyph("braceleft", ord("{"), stroke(cubic_chain([
        ((175, ASC - 15), (90, ASC - 15), (78, 640), (78, 430)),
        ((78, 430), (78, 340), (45, 305), (0, 305)),
    ]), w_scale=0.86) + stroke(cubic_chain([
        ((0, 305), (45, 305), (78, 270), (78, 180)),
        ((78, 180), (78, -30), (90, -145), (175, -145)),
    ]), "flat", "pillow", w_scale=0.86), SB * 0.9, SB * 0.7))
    reg(fit_glyph("braceright", ord("}"), stroke(cubic_chain([
        ((0, ASC - 15), (85, ASC - 15), (97, 640), (97, 430)),
        ((97, 430), (97, 340), (130, 305), (175, 305)),
    ]), w_scale=0.86) + stroke(cubic_chain([
        ((175, 305), (130, 305), (97, 270), (97, 180)),
        ((97, 180), (97, -30), (85, -145), (0, -145)),
    ]), "flat", "pillow", w_scale=0.86), SB * 0.7, SB * 0.9))
    reg(fit_glyph("less", ord("<"), stroke(fillet_polyline([(355, 505), (25, 290), (355, 75)], [0, 20, 0]), w_scale=0.92), SB * 0.95))
    reg(fit_glyph("greater", ord(">"), stroke(fillet_polyline([(25, 505), (355, 290), (25, 75)], [0, 20, 0]), w_scale=0.92), SB * 0.95))

    # math & operators + = * / \ | ^ ~ ×
    reg(fit_glyph("plus", ord("+"), stroke(_line((0, 290), (380, 290)), w_scale=0.92) + stroke(_line((190, 480), (190, 100)), w_scale=0.92), SB * 0.95))
    reg(fit_glyph("equal", ord("="), stroke(_line((0, 385), (380, 385)), w_scale=0.92) + stroke(_line((0, 195), (380, 195)), w_scale=0.92), SB * 0.95))
    reg(fit_glyph("multiply", 0x00D7, stroke(_line((35, 445), (345, 135)), w_scale=0.9) + stroke(_line((345, 445), (35, 135)), w_scale=0.9), SB * 0.95))
    reg(fit_glyph("slash", ord("/"), stroke(_line((285, ASC - 20), (0, -90)), w_scale=0.9), SB * 0.75))
    reg(fit_glyph("backslash", ord("\\"), stroke(_line((0, ASC - 20), (285, -90)), w_scale=0.9), SB * 0.75))
    reg(fit_glyph("bar", ord("|"), stroke(_line((0, ASC - 10), (0, -140)), w_scale=0.85), SB * 1.4))
    reg(fit_glyph("asciicircum", ord("^"), stroke(fillet_polyline([(0, 445), (165, H - 20), (330, 445)], [0, 18, 0]), w_scale=0.88), SB * 0.9))
    reg(fit_glyph("asciitilde", ord("~"), stroke(cubic_chain([
        ((0, 270), (75, 375), (165, 375), (225, 295)),
        ((225, 295), (285, 215), (375, 215), (450, 320)),
    ]), w_scale=0.88), SB * 0.85))
    # asterisk *
    c_ast: List[Contour] = []
    for k in range(5):
        ang = math.radians(90 + k * 72)
        c_ast += stroke(_line((165, 535), (165 + 145 * math.cos(ang), 535 + 145 * math.sin(ang))), "flat", "pillow", w_scale=0.72)
    reg(fit_glyph("asterisk", ord("*"), c_ast, SB * 0.8))

    # # $ % & @ € • … ♥
    c_hash = (
        stroke(_line((120, H - 30), (50, 30)), w_scale=0.88)
        + stroke(_line((365, H - 30), (295, 30)), w_scale=0.88)
        + stroke(_line((15, 485), (425, 485)), w_scale=0.85)
        + stroke(_line((-10, 235), (400, 235)), w_scale=0.85)
    )
    reg(fit_glyph("numbersign", ord("#"), c_hash, SB * 0.85))

    c_dollar = (
        stroke(cubic_chain([
            ((385, H - 115), (335, H - 35), (225, H - 35), (145, H - 55)),
            ((145, H - 55), (58, H - 85), (42, H - 180), (85, H - 252)),
            ((85, H - 252), (128, H - 322), (265, H * 0.49), (345, H * 0.40)),
            ((345, H * 0.40), (435, H * 0.30), (435, 148), (372, 78)),
            ((372, 78), (305, 18), (150, 15), (42, 95)),
        ]), w_scale=0.92)
        + stroke(_line((225, H + 40), (225, -55)), w_scale=0.72)
    )
    reg(fit_glyph("dollar", ord("$"), c_dollar, SB * 0.85))

    c_pct = (
        superellipse_ring(145, 555, 125, 138, wv * 0.72, wh * 0.72, 2.2, 2.1)
        + superellipse_ring(495, 155, 125, 138, wv * 0.72, wh * 0.72, 2.2, 2.1)
        + stroke(_line((485, H - 20), (155, 20)), w_scale=0.82)
    )
    reg(fit_glyph("percent", ord("%"), c_pct, SB * 0.8))

    c_amp = stroke(cubic_chain([
        ((475, 25), (340, 165), (185, 340), (135, 455)),
        ((135, 455), (90, 560), (135, H - 10), (235, H - 10)),
        ((235, H - 10), (335, H - 10), (370, 565), (305, 470)),
        ((305, 470), (240, 375), (45, 285), (45, 150)),
        ((45, 150), (45, 28), (145, -OV + 0.45 * wh), (265, 12)),
        ((265, 12), (375, 32), (445, 140), (495, 285)),
    ]), w_scale=0.92)
    reg(fit_glyph("ampersand", ord("&"), c_amp, SB * 0.85))

    c_at = (
        superellipse_ring(375, 355, 160, 180, wv * 0.76, wh * 0.76, 2.2, 2.1)
        + stroke(cubic_chain([
            ((535, 515), (520, 320), (508, 225), (545, 195)),
            ((545, 195), (605, 160), (680, 235), (680, 375)),
            ((680, 375), (680, 585), (545, H - 15), (365, H - 15)),
            ((365, H - 15), (155, H - 15), (35, 555), (35, 355)),
            ((35, 355), (35, 115), (175, -45), (385, -45)),
            ((385, -45), (485, -45), (565, -15), (620, 25)),
        ]), w_scale=0.76)
    )
    reg(fit_glyph("at", ord("@"), c_at, SB * 0.85))

    c_euro = (
        stroke(_arc_superellipse(315, H * 0.5, 245, H * 0.5 + OV - 0.5 * wh, 40, 320, exp=2.25, n=40), w_scale=0.95)
        + stroke(_line((0, H * 0.58), (385, H * 0.58)), w_scale=0.8)
        + stroke(_line((0, H * 0.40), (355, H * 0.40)), w_scale=0.8)
    )
    reg(fit_glyph("Euro", 0x20AC, c_euro, SB * 0.85))

    reg(fit_glyph("bullet", 0x2022, soft_dot(0, 305, wv * 1.95), SB * 1.3))
    reg(fit_glyph("ellipsis", 0x2026, soft_dot(0, 52, wv * 1.18) + soft_dot(210, 52, wv * 1.18) + soft_dot(420, 52, wv * 1.18), SB * 1.0))

    # Right arrow → U+2192 (handy for dating app CTA buttons & specs)
    c_arr = (
        stroke(_line((0, 290), (495, 290)), w_scale=0.88)
        + stroke(fillet_polyline([(325, 455), (505, 290), (325, 125)], [0, 20, 0]), w_scale=0.88)
    )
    reg(fit_glyph("arrowright", 0x2192, c_arr, SB * 0.9))

    # Romantic rounded heart ♥ U+2665 (filled warm contour!)
    heart_pts = np.vstack([
        eval_cubic((300, 38), (110, 175), (25, 315), (25, 455), n=18),
        eval_cubic((25, 455), (25, 610), (148, 675), (242, 622), n=16)[1:],
        eval_cubic((242, 622), (275, 602), (292, 568), (300, 540), n=10)[1:],
        eval_cubic((300, 540), (308, 568), (325, 602), (358, 622), n=10)[1:],
        eval_cubic((358, 622), (452, 675), (575, 610), (575, 455), n=16)[1:],
        eval_cubic((575, 455), (575, 315), (490, 175), (300, 38), n=18)[1:],
    ])
    from engine import polyline_to_smooth_contour
    reg(fit_glyph("heart_ui", 0x2665, [polyline_to_smooth_contour(heart_pts, ccw=True, corner_angle_deg=45.0)], SB * 0.9))

    return glyphs
