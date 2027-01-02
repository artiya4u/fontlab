"""
Aun Sans (อุ่น แซนส์) — Latin Glyph Builders

Covers Basic Latin (A-Z, a-z, 0-9), tabular numerals (.tnum), stylistic
alternates (.ss01), standard ligatures (f_i, f_l), ASCII punctuation, and
extended dating-app UI symbols (smart quotes, dashes, ellipsis, heart ♥).
Accented and other extended letters are added by glyphs_latin_ext.py.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import numpy as np

from engine import (
    CUT_DEG,
    Contour,
    GlyphData,
    StyleParams,
    cap_ext,
    closed_cubic_contour,
    concat_paths,
    contours_bbox,
    cubic_chain,
    eval_cubic,
    expand_stroke,
    fillet_polyline,
    fit_glyph,
    line_path,
    polygon_contour,
    scale_contours,
    soft_dot,
    superellipse_arc_path,
    superellipse_points,
    superellipse_ring,
    translate_contours,
)


def _line(p0: Tuple[float, float], p1: Tuple[float, float], n: int = 8):
    return line_path(p0, p1)


def _arc_superellipse(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    deg0: float,
    deg1: float,
    exp: float = 2.38,
    n: int = 32,
):
    return superellipse_arc_path(cx, cy, rx, ry, deg0, deg1, exp=exp)


# C G c e € æ are pen strokes, and the outer edge of a stroke runs rounder than its centre line.
# A little more tension puts it on the curve of the rings O and o.
ROUND_EXP = 2.52


def build_latin_glyphs(S: StyleParams) -> Dict[str, GlyphData]:
    glyphs: Dict[str, GlyphData] = {}
    # Optical UI scale harmonized to common UI fonts:
    # Compiled Latin Cap = 720u (72.0%), x-height = 530u (53.0%), Asc = 760u, Desc = -240u.
    SX = 0.96
    SY = 1.00
    wv = S.l_stem / SX
    wh = S.l_bar / SY
    sb_ring = S.by(0.0, 15.0)
    cv = cap_ext(wv, "flat")
    ch = cap_ext(wh, "flat")
    H = S.cap_h
    X = S.x_h
    ASC = S.asc_h
    DESC = S.desc_h
    OV = S.overshoot
    SB = S.sb_latin

    # Every slanted stroke end is cut at the same angle as in the Thai (see glyphs_thai.py)
    _cut = math.degrees(math.atan(math.tan(math.radians(CUT_DEG)) * SX / SY))
    RISE, FALL = f"cut:{_cut}", f"cut:{-_cut}"

    def stroke(pts, cap0="flat", cap1="flat", w_scale=1.0, prof=None, closed=False, join="round"):
        c0 = "flat" if cap0 == "pillow" else cap0
        c1 = "flat" if cap1 == "pillow" else cap1
        return expand_stroke(
            pts,
            wv * w_scale,
            wh * w_scale,
            cap_start=c0,
            cap_end=c1,
            width_profile=prof,
            closed=closed,
            join=join,
        )

    def slant(edge_top: float, y1: float, edge_bot: float, y0: float, w_scale: float = 1.0) -> List[Contour]:
        """Diagonal with level cuts whose right edge meets edge_top at y1 and left edge meets edge_bot at y0."""
        x1, x0 = edge_top, edge_bot
        for _ in range(12):
            d = math.hypot(x1 - x0, y1 - y0)
            tx, ty = (x1 - x0) / d, (y1 - y0) / d
            half = 0.5 * math.hypot(wv * ty, wh * tx) * w_scale / ty
            x1, x0 = edge_top - half, edge_bot + half
        return stroke(_line((x1, y1), (x0, y0)), "horiz", "horiz", w_scale=w_scale)

    _NO_SCALE = {
        ".notdef", ".null", "CR", "dottedCircle", "heart_ui", "heavyheart", "blackstar", "arrowright",
        "uni200B", "uni200C", "uni200D", "uni2060", "uni00AD",
    }

    # Bold draws the densest letters 5% wider with the same stem, so their inner spaces stay open
    room = S.by(1.0, 1.0, 1.05)
    thin = 1.0 / room

    def airy(c: List[Contour]) -> List[Contour]:
        return c if room == 1.0 else scale_contours(c, room, 1.0)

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
    # System, whitespace & Thai word-wrapping control glyphs
    # ------------------------------------------------------------------
    # .notdef (soft rounded empty box with inner frame)
    nd_box = superellipse_ring(280, H * 0.5, 220, H * 0.46, wv * 0.65, wh * 0.65, exp_outer=5.0, exp_inner=4.5)
    reg(GlyphData(".notdef", None, 560, nd_box))
    reg(GlyphData(".null", None, 0, []))
    reg(GlyphData("CR", 0x000D, 0, []))
    sp_w = S.by(296, 314)
    reg(GlyphData("space", 0x0020, sp_w, []))
    reg(GlyphData("nbspace", 0x00A0, sp_w, []))
    reg(GlyphData("uni00AD", 0x00AD, 0, []))   # SOFT HYPHEN
    reg(GlyphData("uni200B", 0x200B, 0, []))   # ZERO WIDTH SPACE (mandatory for Thai line wrapping!)
    reg(GlyphData("uni200C", 0x200C, 0, []))   # ZERO WIDTH NON-JOINER
    reg(GlyphData("uni200D", 0x200D, 0, []))   # ZERO WIDTH JOINER
    reg(GlyphData("uni2060", 0x2060, 0, []))   # WORD JOINER

    # dottedCircle U+25CC (for standalone Thai combining mark fallback)
    dc: List[Contour] = []
    for i in range(12):
        ang = i * (2 * math.pi / 12)
        dc += soft_dot(280 + 210 * math.cos(ang), 280 + 210 * math.sin(ang), 58)
    reg(GlyphData("dottedCircle", 0x25CC, 560, dc, anchors={"top": (280.0, 595.0), "mid": (280.0, 595.0), "bottom": (280.0, -20.0)}))

    # ------------------------------------------------------------------
    # UPPERCASE A-Z
    # ------------------------------------------------------------------
    # A (crisp flat-topped apex + horizontal baseline feet!)
    c = (
        stroke(_line((38, 0), (278, H)), "horiz", "horiz")
        + stroke(_line((302, H), (542, 0)), "horiz", "horiz")
        + stroke(_line((138, 238), (442, 238)), "flat", "flat")
    )
    reg(fit_glyph("A", ord("A"), c, SB * 0.25))

    def bowl(rx: float, y_top: float, y_bot: float, w_scale: float = 1.0) -> List[Contour]:
        """Bowl shared by B P R: level top and bottom runs into one round side, like D."""
        ym, hy = 0.5 * (y_top + y_bot), 0.5 * (y_top - y_bot)
        xs = rx - 205.0
        return stroke(cubic_chain([
            ((0, y_top), (xs * 0.33, y_top), (xs * 0.66, y_top), (xs, y_top)),
            ((xs, y_top), (xs + 128.0, y_top), (rx, ym + 0.68 * hy), (rx, ym)),
            ((rx, ym), (rx, ym - 0.68 * hy), (xs + 128.0, y_bot), (xs, y_bot)),
            ((xs, y_bot), (xs * 0.66, y_bot), (xs * 0.33, y_bot), (0, y_bot)),
        ]), "flat", "flat", w_scale=w_scale)

    # B (balanced upper/lower counters and slightly lighter/wider bowls in Bold)
    b_mid = H * S.by(0.515, 0.508, 0.502)
    b_w = S.by(0.0, 12.0, 22.0)
    b_ws = S.by(1.0, 0.96, 0.93)
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + bowl(362.0 + b_w, H - 0.5 * wh * b_ws, b_mid, w_scale=b_ws)
        + bowl(398.0 + b_w, b_mid, 0.5 * wh * b_ws, w_scale=b_ws)
    )
    reg(fit_glyph("B", ord("B"), c, SB * 1.15, SB * 0.9))

    # C
    c = stroke(
        _arc_superellipse(285, H * 0.5, 255, H * 0.5 + OV - 0.5 * wh, 40, 320, exp=ROUND_EXP, n=42),
        RISE, FALL,
    )
    reg(fit_glyph("C", ord("C"), c, SB * 0.9, SB * 0.85))

    # D (level flat horizontal top & bottom runs before smooth right curve)
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(cubic_chain([
            ((0, H - 0.5 * wh), (90, H - 0.5 * wh), (155, H - 0.5 * wh), (205, H - 0.5 * wh)),
            ((205, H - 0.5 * wh), (355, H - 0.5 * wh), (452, H - 72), (452, H * 0.5)),
            ((452, H * 0.5), (452, 72), (355, 0.5 * wh), (205, 0.5 * wh)),
            ((205, 0.5 * wh), (155, 0.5 * wh), (90, 0.5 * wh), (0, 0.5 * wh)),
        ]), "flat", "flat")
    )
    reg(fit_glyph("D", ord("D"), c, SB * 1.15, SB * 0.85))

    # E
    c = (
        stroke(fillet_polyline([(385, H - 0.5 * wh), (0, H - 0.5 * wh), (0, 0.5 * wh), (405, 0.5 * wh)], 0), join="miter")
        + stroke(_line((0, H * 0.52), (345, H * 0.52)), "flat", "flat")
    )
    reg(fit_glyph("E", ord("E"), c, SB * 1.15, SB * 0.72))

    # F
    c = (
        stroke(fillet_polyline([(380, H - 0.5 * wh), (0, H - 0.5 * wh), (0, cv)], 0), join="miter")
        + stroke(_line((0, H * 0.50), (330, H * 0.50)), "flat", "flat")
    )
    reg(fit_glyph("F", ord("F"), c, SB * 1.15, SB * 0.55))

    # G (crisp formal spur & sharp right-angle crossbar — zero throat protrusion!)
    c = (
        stroke(_arc_superellipse(290, H * 0.5, 265, H * 0.5 + OV - 0.5 * wh, 38, 354, exp=ROUND_EXP, n=44), RISE, "flat")
        + stroke(fillet_polyline([(320, H * 0.45), (555, H * 0.45), (555, cv)], 0), "flat", "flat", join="miter")
    )
    reg(fit_glyph("G", ord("G"), c, SB * 0.9, SB * 1.0))

    # H
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(_line((465, cv), (465, H - cv)))
        + stroke(_line((0, H * 0.52), (465, H * 0.52)), "flat", "flat")
    )
    reg(fit_glyph("H", ord("H"), c, SB * 1.15))

    # I
    c = stroke(_line((0, cv), (0, H - cv)))
    reg(fit_glyph("I", ord("I"), c, SB * 1.15))

    # J (straight stem into one even quarter-turn; foot ends level on the overshoot line)
    j_bot = -OV + 0.5 * wh
    c = stroke(cubic_chain([
        ((270, H - cv), (270, 480), (270, 340), (270, 205)),
        ((270, 205), (270, 78), (218, j_bot), (122, j_bot)),
        ((122, j_bot), (102, j_bot), (82, j_bot), (62, j_bot)),
    ]), "flat", "vert")
    reg(fit_glyph("J", ord("J"), c, SB * 0.8, SB * 1.15))

    # K (uniform diagonal strokes; slightly wider in Bold so joins stay open without wedging)
    k_jx = S.by(142.0, 150.0, 156.0)
    k_w = S.by(0.0, 10.0, 18.0)
    k_dw = S.by(1.0, 0.96, 0.94)
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(_line((425 + k_w, H), (0, H * 0.383)), "horiz", "flat", w_scale=k_dw)
        + stroke(_line((k_jx, H * 0.55), (445 + k_w, 0)), "flat", "horiz", w_scale=k_dw)
    )
    reg(fit_glyph("K", ord("K"), c, SB * 1.15, SB * 0.45))

    # L
    c = stroke(fillet_polyline([(0, H - cv), (0, 0.5 * wh), (390, 0.5 * wh)], 0), join="miter")
    reg(fit_glyph("L", ord("L"), c, SB * 1.15, SB * 0.45))

    # M (crisp vertical stems + uniform straight inner diagonals; slightly wider in Bold)
    m_in = 0.16 * wv
    m_rx = S.by(590.0, 606.0, 618.0)
    m_mid = 0.5 * m_rx
    m_dw = S.by(0.92, 0.89, 0.87)
    c = (
        stroke(_line((0, 0), (0, H)))
        + stroke(_line((m_in, H), (m_mid - 11, 88)), "horiz", "horiz", w_scale=m_dw)
        + stroke(_line((m_mid + 11, 88), (m_rx - m_in, H)), "horiz", "horiz", w_scale=m_dw)
        + stroke(_line((m_rx, H), (m_rx, 0)))
    )
    reg(fit_glyph("M", ord("M"), c, SB * 1.15))

    # N (same parts as M: uniform straight diagonal, slightly wider in Bold so inner corners stay open)
    n_rx = S.by(465.0, 476.0, 484.0)
    c = (
        stroke(_line((0, 0), (0, H)))
        + stroke(_line((m_in, H), (n_rx - m_in, 0)), "horiz", "horiz", w_scale=m_dw)
        + stroke(_line((n_rx, H), (n_rx, 0)))
    )
    reg(fit_glyph("N", ord("N"), c, SB * 1.15))

    # O (taut superellipse tension)
    o_rx = 305.0 + sb_ring
    c = superellipse_ring(o_rx, H * 0.5, o_rx, H * 0.5 + OV, wv, wh, exp_outer=2.38, exp_inner=2.28)
    reg(fit_glyph("O", ord("O"), c, SB * 0.9))

    # P
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + bowl(392.0, H - 0.5 * wh, H * 0.44)
    )
    reg(fit_glyph("P", ord("P"), c, SB * 1.15, SB * 0.62))

    # Q (crisp straight architectural diagonal tail starting inside solid rim — zero counter crossing!)
    q_rx = 305.0 + sb_ring
    q_x0 = q_rx + (q_rx - 0.52 * wv) * 0.72
    q_y0 = H * 0.5 - (H * 0.5 + OV - 0.52 * wh) * 0.72
    c = (
        superellipse_ring(q_rx, H * 0.5, q_rx, H * 0.5 + OV, wv, wh, exp_outer=2.38, exp_inner=2.28)
        + stroke(_line((q_x0, q_y0), (q_x0 + 106, -58)), "flat", "horiz", w_scale=0.92)
    )
    reg(fit_glyph("Q", ord("Q"), c, SB * 0.9, SB * 0.7))

    # R (straight leg with a level baseline cut, like K)
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + bowl(392.0, H - 0.5 * wh, H * 0.44)
        + stroke(_line((226, H * 0.46), (430, 0)), "flat", "horiz")
    )
    reg(fit_glyph("R", ord("R"), c, SB * 1.15, SB * 0.55))

    # S (nodes on the true extrema, tangents continuous through the spine)
    S_top = H + OV - 0.5 * wh
    S_bot = -OV + 0.5 * wh
    s_curve = [
        ((415, S_top - 67), (378, S_top - 16), (322, S_top), (246, S_top)),
        ((246, S_top), (134, S_top), (66, H - 100), (66, H - 190)),
        ((66, H - 190), (66, 430), (150, 402), (245, 366)),
        ((245, 366), (345, 328), (430, 288), (430, 192)),
        ((430, 192), (430, 96), (348, S_bot), (232, S_bot)),
        ((232, S_bot), (152, S_bot), (84, S_bot + 12), (45, S_bot + 63)),
    ]
    c = stroke(cubic_chain(s_curve), RISE, RISE)
    reg(fit_glyph("S", ord("S"), c, SB * 0.78))

    # T
    c = (
        stroke(_line((0, H - 0.5 * wh), (530, H - 0.5 * wh)))
        + stroke(_line((265, H - 0.5 * wh), (265, cv)), "flat", "pillow")
    )
    reg(fit_glyph("T", ord("T"), c, SB * 0.35))

    # U (strictly vertical left/right stems transitioning cleanly into superellipse base!)
    c = stroke(cubic_chain([
        ((0, H - cv), (0, 520), (0, 360), (0, 235)),
        ((0, 235), (0, 75), (96, -OV + 0.5 * wh), (240, -OV + 0.5 * wh)),
        ((240, -OV + 0.5 * wh), (384, -OV + 0.5 * wh), (480, 75), (480, 235)),
        ((480, 235), (480, 360), (480, 520), (480, H - cv)),
    ]))
    reg(fit_glyph("U", ord("U"), c, SB * 1.15))

    # V (crisp flat-bottomed V with horizontal caps)
    c = (
        stroke(_line((0, H), (243, 0)), "horiz", "horiz")
        + stroke(_line((267, 0), (510, H)), "horiz", "horiz")
    )
    reg(fit_glyph("V", ord("V"), c, SB * 0.25))

    # W (crisp architectural 4-leg W with full cap-height center peak & open Bold vertices)
    w_in = S.by(0.94, 0.90, 0.87) * thin
    c = (
        stroke(_line((0, H), (172, 0)), "horiz", "horiz", w_scale=0.96 * thin)
        + stroke(_line((194, 0), (372, H)), "horiz", "horiz", w_scale=w_in)
        + stroke(_line((394, H), (572, 0)), "horiz", "horiz", w_scale=w_in)
        + stroke(_line((594, 0), (766, H)), "horiz", "horiz", w_scale=0.96 * thin)
    )
    reg(fit_glyph("W", ord("W"), airy(c), SB * 0.25))

    # X
    c = (
        stroke(_line((0, H), (445, 0)), "horiz", "horiz")
        + stroke(_line((445, H), (0, 0)), "horiz", "horiz")
    )
    reg(fit_glyph("X", ord("X"), c, SB * 0.35))

    # Y
    c = (
        stroke(_line((0, H), (245, H * 0.44)), "horiz", "flat")
        + stroke(_line((490, H), (245, H * 0.44)), "horiz", "flat")
        + stroke(_line((245, H * 0.46), (245, 0)), "flat", "flat")
    )
    reg(fit_glyph("Y", ord("Y"), c, SB * 0.25))

    # Z
    c = (
        stroke(_line((16, H - 0.5 * wh), (400, H - 0.5 * wh)))
        + slant(488, H, -20, 0)
        + stroke(_line((68, 0.5 * wh), (494, 0.5 * wh)))
    )
    reg(fit_glyph("Z", ord("Z"), c, SB * 0.85))

    # ------------------------------------------------------------------
    # LOWERCASE a-z
    # ------------------------------------------------------------------
    # a (crisp double-story 'a' — open eye and upper aperture across Regular to Bold)
    a_top = X + OV - 0.5 * wh
    a_bot = -OV + 0.5 * wh
    a_by = S.by(286.0, 278.0, 272.0)
    a_btop = S.by(306.0, 300.0, 294.0)
    c = (
        stroke(cubic_chain([
            ((64, a_top - 43.0), (104, a_top), (168, a_top), (222, a_top)),
            ((222, a_top), (338, a_top), (392, X - 66), (392, 330)),
            ((392, 330), (392, 220), (392, 110), (392, 0)),
        ]), FALL, "flat")
        + stroke(cubic_chain([
            ((392, a_by), (310, a_btop + 2.0), (225, a_btop + 4.0), (168, a_btop - 4.0)),
            ((168, a_btop - 4.0), (62, a_btop - 20.0), (22, 224), (22, 150)),
            ((22, 150), (22, 62), (96, a_bot), (195, a_bot)),
            ((195, a_bot), (290, a_bot), (356, 48), (392, 145)),
        ]), "flat", "flat", prof=[S.by(0.88, 0.84, 0.82), S.by(0.98, 0.96, 0.94), 1.0, 1.0, S.by(0.85, 0.83, 0.81)])
    )
    reg(fit_glyph("a", ord("a"), c, SB * 0.9, SB * 1.05))

    # a.ss01 (romantic single-story soft 'a' stylistic alternate — inset bowl joins cleanly inside right stem!)
    c_a1 = (
        stroke(cubic_chain([
            ((385, 395), (348, X + OV - 0.5 * wh), (265, X + OV - 0.5 * wh), (195, X + OV - 0.5 * wh)),
            ((195, X + OV - 0.5 * wh), (65, X + OV - 0.5 * wh), (15, 415), (15, X * 0.5)),
            ((15, X * 0.5), (15, 115), (65, -OV + 0.5 * wh), (195, -OV + 0.5 * wh)),
            ((195, -OV + 0.5 * wh), (265, -OV + 0.5 * wh), (348, -OV + 0.5 * wh), (385, X - 395)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0, 0.84])
        + stroke(_line((395, X - cv), (395, cv)))
    )
    reg(fit_glyph("a.ss01", None, c_a1, SB * 0.9, SB * 1.1))

    # b
    c = (
        stroke(_line((0, ASC - cv), (0, cv)))
        + stroke(cubic_chain([
            ((10, 395), (48, X + OV - 0.5 * wh), (135, X + OV - 0.5 * wh), (205, X + OV - 0.5 * wh)),
            ((205, X + OV - 0.5 * wh), (335, X + OV - 0.5 * wh), (395, 415), (395, X * 0.5)),
            ((395, X * 0.5), (395, 115), (335, -OV + 0.5 * wh), (205, -OV + 0.5 * wh)),
            ((205, -OV + 0.5 * wh), (135, -OV + 0.5 * wh), (48, -OV + 0.5 * wh), (10, X - 395)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0, 0.84])
    )
    reg(fit_glyph("b", ord("b"), c, SB * 1.15, SB * 0.9))

    # c
    c = stroke(
        _arc_superellipse(215, X * 0.5, 200, X * 0.5 + OV - 0.5 * wh, 40, 320, exp=ROUND_EXP, n=36),
        RISE, FALL,
    )
    reg(fit_glyph("c", ord("c"), c, SB * 0.9, SB * 0.68))

    # d
    c = (
        stroke(cubic_chain([
            ((385, 395), (348, X + OV - 0.5 * wh), (260, X + OV - 0.5 * wh), (190, X + OV - 0.5 * wh)),
            ((190, X + OV - 0.5 * wh), (60, X + OV - 0.5 * wh), (0, 415), (0, X * 0.5)),
            ((0, X * 0.5), (0, 115), (60, -OV + 0.5 * wh), (190, -OV + 0.5 * wh)),
            ((190, -OV + 0.5 * wh), (260, -OV + 0.5 * wh), (348, -OV + 0.5 * wh), (385, X - 395)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0, 0.84])
        + stroke(_line((395, ASC - cv), (395, cv)))
    )
    reg(fit_glyph("d", ord("d"), c, SB * 0.9, SB * 1.15))

    # e (flush right wall descending cleanly to crossbar bottom; balanced upper/lower counters in Bold)
    e_cx, e_cy = 215.0, X * 0.5
    e_rx, e_ry = 208.0, X * 0.5 + OV - 0.5 * wh
    e_bar_y = X * S.by(0.52, 0.506, 0.496)
    e_bar_scale = S.by(0.94, 0.88, 0.84)
    e_right_bot = e_bar_y - 0.5 * wh * e_bar_scale
    e_arc = concat_paths(
        _line((e_cx + e_rx, e_right_bot), (e_cx + e_rx, e_cy)),
        _arc_superellipse(e_cx, e_cy, e_rx, e_ry, 0, 326, exp=ROUND_EXP),
    )
    c_e_base = (
        stroke(e_arc, "flat", FALL)
        + stroke(_line((e_cx - e_rx + 2, e_bar_y), (e_cx + e_rx + 1, e_bar_y)), "flat", "flat", w_scale=e_bar_scale)
    )
    reg(fit_glyph("e", ord("e"), c_e_base, SB * 0.9, SB * 0.72))

    # f (level hook + smooth shoulder + strictly vertical stem!)
    f_top = ASC + 4 - 0.5 * wh

    def f_stroke(x_end: float) -> List[Contour]:
        return stroke(cubic_chain([
            ((x_end, f_top), (x_end - 10, f_top), (x_end - 20, f_top), (x_end - 30, f_top)),
            ((x_end - 30, f_top), (118, f_top), (86, f_top - 50), (86, f_top - 132)),
            ((86, f_top - 132), (86, 480), (86, 260), (86, 0)),
        ]), "vert", "flat")

    c = f_stroke(268.0) + stroke(_line((-10, X - 0.5 * wh), (262, X - 0.5 * wh)))
    reg(fit_glyph("f", ord("f"), c, SB * 0.38, SB * 0.25))

    # g (clean single-story descender with smooth turn and level upright-cut hook matching J/j/l/t)
    g_bot = DESC + 0.5 * wh
    g_jt = S.by(0.84, 0.82, 0.80)
    c = (
        stroke(cubic_chain([
            ((385, 395), (348, X + OV - 0.5 * wh), (260, X + OV - 0.5 * wh), (190, X + OV - 0.5 * wh)),
            ((190, X + OV - 0.5 * wh), (60, X + OV - 0.5 * wh), (0, 415), (0, X * 0.5)),
            ((0, X * 0.5), (0, 115), (60, -OV + 0.5 * wh), (190, -OV + 0.5 * wh)),
            ((190, -OV + 0.5 * wh), (260, -OV + 0.5 * wh), (348, -OV + 0.5 * wh), (385, X - 395)),
        ]), "flat", "flat", prof=[g_jt, 1.0, 1.0, 1.0, g_jt])
        + stroke(cubic_chain([
            ((395, X), (395, 240), (395, 20), (395, -52)),
            ((395, -52), (395, -158), (324, g_bot), (206, g_bot)),
            ((206, g_bot), (162, g_bot), (118, g_bot), (74, g_bot)),
        ]), "flat", "vert")
    )
    reg(fit_glyph("g", ord("g"), c, SB * 0.9, SB * 1.15))

    # h
    c = (
        stroke(_line((0, ASC - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 365), (42, X + OV - 0.5 * wh), (145, X + OV - 0.5 * wh), (225, X + OV - 0.5 * wh)),
            ((225, X + OV - 0.5 * wh), (340, X + OV - 0.5 * wh), (382, 430), (382, 310)),
            ((382, 310), (382, 180), (382, 90), (382, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg(fit_glyph("h", ord("h"), c, SB * 1.15, SB * 1.1))

    # i (crisp geometric circular dot)
    dot_d = wv * S.by(1.10, 0.98)
    dot_y = X + S.by(148.0, 142.0)
    c = stroke(_line((0, X), (0, 0))) + soft_dot(0, dot_y, dot_d, aspect=1.0)
    reg(fit_glyph("i", ord("i"), c, SB * 1.05))

    # j (crisp vertical stem + restrained descender hook!)
    c = (
        stroke(cubic_chain([
            ((140, X), (140, 340), (140, 140), (140, -50)),
            ((140, -50), (140, -126), (106, DESC + 0.5 * wh), (36, DESC + 0.5 * wh)),
            ((36, DESC + 0.5 * wh), (28, DESC + 0.5 * wh), (20, DESC + 0.5 * wh), (12, DESC + 0.5 * wh)),
        ]), "flat", "vert")
        + soft_dot(140, dot_y, dot_d, aspect=1.0)
    )
    reg(fit_glyph("j", ord("j"), c, -SB * 0.55, SB * 0.88))

    # k (uniform diagonal arms; slightly wider in Bold so stem-diagonal junction stays open)
    lk_jx = S.by(118.0, 126.0, 132.0)
    lk_w = S.by(0.0, 10.0, 18.0)
    lk_dw = S.by(1.0, 0.96, 0.94)
    c = (
        stroke(_line((0, ASC), (0, 0)))
        + stroke(_line((355 + lk_w, X), (0, 205)), "horiz", "flat", w_scale=lk_dw)
        + stroke(_line((lk_jx, 308), (372 + lk_w, 0)), "flat", "horiz", w_scale=lk_dw)
    )
    reg(fit_glyph("k", ord("k"), c, SB * 1.15, SB * 0.50))

    # l (crisp compact short foot — unmistakable from I/1, zero cursive swoop!)
    def build_l_stem(dx: float = 0.0, top: float = ASC, foot: float = 30.0) -> List[Contour]:
        """Stem with a short level foot, shared by l and t."""
        # Foot projects a constant amount past the stem edge so SemiBold keeps a real foot too
        l_bot = 0.5 * wh
        l_rx, l_ry = 0.5 * wv + 12.0, 0.5 * wh + 26.0
        l_y = l_bot + l_ry
        l_end = dx + 0.5 * wv + foot
        return stroke(cubic_chain([
            ((dx, top), (dx, 500), (dx, 260), (dx, l_y)),
            ((dx, l_y), (dx, l_y - 0.62 * l_ry), (dx + 0.38 * l_rx, l_bot), (dx + l_rx, l_bot)),
            ((dx + l_rx, l_bot), (dx + l_rx + 5.0, l_bot), (l_end - 5.0, l_bot), (l_end, l_bot)),
        ]), "flat", "vert")

    reg(fit_glyph("l", ord("l"), build_l_stem(0.0), SB * 1.15, SB * 0.72))

    # m
    c = (
        stroke(_line((0, X - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 375), (38, X + OV - 0.5 * wh), (125, X + OV - 0.5 * wh), (195, X + OV - 0.5 * wh)),
            ((195, X + OV - 0.5 * wh), (290, X + OV - 0.5 * wh), (328, 435), (328, 320)),
            ((328, 320), (328, 180), (328, 85), (328, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
        + stroke(cubic_chain([
            ((328, 375), (366, X + OV - 0.5 * wh), (455, X + OV - 0.5 * wh), (525, X + OV - 0.5 * wh)),
            ((525, X + OV - 0.5 * wh), (620, X + OV - 0.5 * wh), (656, 435), (656, 320)),
            ((656, 320), (656, 180), (656, 85), (656, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg(fit_glyph("m", ord("m"), c, SB * 1.15, SB * 1.1))

    # n
    c = (
        stroke(_line((0, X - cv), (0, cv)))
        + stroke(cubic_chain([
            ((0, 365), (42, X + OV - 0.5 * wh), (145, X + OV - 0.5 * wh), (225, X + OV - 0.5 * wh)),
            ((225, X + OV - 0.5 * wh), (340, X + OV - 0.5 * wh), (382, 430), (382, 310)),
            ((382, 310), (382, 180), (382, 90), (382, cv)),
        ]), "flat", "pillow", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg(fit_glyph("n", ord("n"), c, SB * 1.15, SB * 1.1))

    # o (taut superellipse tension)
    lo_rx = 245.0 + sb_ring
    c = superellipse_ring(lo_rx, X * 0.5, lo_rx, X * 0.5 + OV, wv, wh, exp_outer=2.38, exp_inner=2.28)
    reg(fit_glyph("o", ord("o"), c, SB * 0.9))

    # p
    c = (
        stroke(_line((0, X - cv), (0, DESC + cv)))
        + stroke(cubic_chain([
            ((10, 395), (48, X + OV - 0.5 * wh), (135, X + OV - 0.5 * wh), (205, X + OV - 0.5 * wh)),
            ((205, X + OV - 0.5 * wh), (335, X + OV - 0.5 * wh), (395, 415), (395, X * 0.5)),
            ((395, X * 0.5), (395, 115), (335, -OV + 0.5 * wh), (205, -OV + 0.5 * wh)),
            ((205, -OV + 0.5 * wh), (135, -OV + 0.5 * wh), (48, -OV + 0.5 * wh), (10, X - 395)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0, 0.84])
    )
    reg(fit_glyph("p", ord("p"), c, SB * 1.15, SB * 0.9))

    # q
    c = (
        stroke(cubic_chain([
            ((385, 395), (348, X + OV - 0.5 * wh), (260, X + OV - 0.5 * wh), (190, X + OV - 0.5 * wh)),
            ((190, X + OV - 0.5 * wh), (60, X + OV - 0.5 * wh), (0, 415), (0, X * 0.5)),
            ((0, X * 0.5), (0, 115), (60, -OV + 0.5 * wh), (190, -OV + 0.5 * wh)),
            ((190, -OV + 0.5 * wh), (260, -OV + 0.5 * wh), (348, -OV + 0.5 * wh), (385, X - 395)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0, 0.84])
        + stroke(_line((395, X - cv), (395, DESC + cv)))
    )
    reg(fit_glyph("q", ord("q"), c, SB * 0.9, SB * 1.15))

    # r (the shoulder of n, cut vertically at its level top)
    c = (
        stroke(_line((0, X), (0, 0)))
        + stroke(cubic_chain([
            ((0, 365), (42, X + OV - 0.5 * wh), (132, X + OV - 0.5 * wh), (206, X + OV - 0.5 * wh)),
        ]), "flat", "vert", prof=[0.84, 1.0])
    )
    reg(fit_glyph("r", ord("r"), c, SB * 1.15, SB * 0.36))

    # s (crisp flat-cut sans terminals, exact +14/-14 optical overshoot in Regular & SemiBold, matching Thai ร!)
    s_top = X + 14.0 - 0.50 * wh
    s_bot = -14.0 + 0.50 * wh
    c = stroke(cubic_chain([
        ((338, s_top - 48.0), (306, s_top - 14.0), (258, s_top), (194, s_top)),
        ((194, s_top), (98, s_top), (45, s_top - 46), (45, 384)),
        ((45, 384), (45, 314), (104, 298), (190, 270)),
        ((190, 270), (282, 240), (345, 218), (345, 145)),
        ((345, 145), (345, s_bot + 46), (288, s_bot), (188, s_bot)),
        ((188, s_bot), (122, s_bot), (64, s_bot + 9), (30, s_bot + 46)),
    ]), RISE, RISE)
    reg(fit_glyph("s", ord("s"), c, SB * 0.72))

    # t (compact crisp foot!)
    c = (
        build_l_stem(115.0, top=ASC - 58, foot=S.by(88.0, 78.0))
        + stroke(_line((0, X - 0.5 * wh), (276, X - 0.5 * wh)))
    )
    reg(fit_glyph("t", ord("t"), c, SB * 0.35, SB * 0.42))

    # u (strictly vertical left/right stems, crisp flat cuts & exact -14u baseline overshoot matching น!)
    yb_u = -14.0 + 0.50 * wh
    c = (
        stroke(cubic_chain([
            ((0, X), (0, X - 90), (0, X - 180), (0, X - 310)),
            ((0, X - 310), (0, X - 430), (42, yb_u), (157, yb_u)),
            ((157, yb_u), (237, yb_u), (340, yb_u), (382, X - 365)),
        ]), "flat", "flat", prof=[1.0, 1.0, 1.0, 0.84])
        + stroke(_line((382, X), (382, 0)), "flat", "flat")
    )
    reg(fit_glyph("u", ord("u"), c, SB * 1.15))

    # v (crisp flat-bottomed v)
    c = (
        stroke(_line((0, X), (194, 0)), "horiz", "horiz")
        + stroke(_line((216, 0), (410, X)), "horiz", "horiz")
    )
    reg(fit_glyph("v", ord("v"), c, SB * 0.22))

    # w (crisp 4-leg architectural w with full x-height center peak & open Bold joints matching Thai พ!)
    lw_in = S.by(0.92, 0.88, 0.85) * thin
    c = (
        stroke(_line((0, X), (142, 0)), "horiz", "horiz", w_scale=0.96 * thin)
        + stroke(_line((166, 0), (304, X)), "horiz", "horiz", w_scale=lw_in)
        + stroke(_line((330, X), (468, 0)), "horiz", "horiz", w_scale=lw_in)
        + stroke(_line((492, 0), (634, X)), "horiz", "horiz", w_scale=0.96 * thin)
    )
    reg(fit_glyph("w", ord("w"), airy(c), SB * 0.22))

    # x
    c = (
        stroke(_line((0, X), (370, 0)), "horiz", "horiz")
        + stroke(_line((370, X), (0, 0)), "horiz", "horiz")
    )
    reg(fit_glyph("x", ord("x"), c, SB * 0.35))

    # y (crisp straight-legged y with flat horizontal descender cut!)
    c = (
        stroke(_line((0, X), (206, 20)), "horiz", "flat")
        + stroke(_line((405, X), (105, DESC)), "horiz", "horiz")
    )
    reg(fit_glyph("y", ord("y"), c, SB * 0.22))

    # z
    c = (
        stroke(_line((8, X - 0.5 * wh), (318, X - 0.5 * wh)))
        + slant(408, X, -24, 0)
        + stroke(_line((66, 0.5 * wh), (412, 0.5 * wh)))
    )
    reg(fit_glyph("z", ord("z"), c, SB * 0.85))

    # Ligatures f_i, f_l
    c_fi = (
        f_stroke(238.0)
        + stroke(_line((-10, X - 0.5 * wh), (350, X - 0.5 * wh)))
        + stroke(_line((350, X), (350, 0)), "flat", "flat")
        + soft_dot(350, dot_y, dot_d, aspect=1.0)
    )
    reg(fit_glyph("f_i", None, c_fi, SB * 0.65, SB * 1.15))

    c_fl = (
        f_stroke(244.0)
        + stroke(_line((-10, X - 0.5 * wh), (250, X - 0.5 * wh)))
        + build_l_stem(S.by(350.0, 360.0, 368.0))
    )
    reg(fit_glyph("f_l", None, c_fl, SB * 0.65, SB * 0.72))

    # ------------------------------------------------------------------
    # DIGITS 0-9 (height 700u) + Tabular Numerals (.tnum, fixed width 600u)
    # ------------------------------------------------------------------
    DH = 700.0
    digit_names = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    digit_contours: List[List[Contour]] = []

    # 0 (taut superellipse tension)
    d0_rx = 245.0 + sb_ring
    digit_contours.append(superellipse_ring(d0_rx, DH * 0.5, d0_rx, DH * 0.5 + OV, wv * 0.99, wh * 0.99, 2.38, 2.28))
    # 1 (clean straight stem + tucked angled flag — zero top apex bump!)
    f1_dx, f1_dy = S.by(222.0, 232.0, 238.0), S.by(122.0, 127.0, 130.0)
    f1_half = 0.46 * math.hypot(wv * f1_dy, wh * f1_dx) / f1_dx      # vertical half thickness of the flag
    f1_y = DH - f1_half + 0.5 * wv * f1_dy / f1_dx                     # flag centre on the stem axis
    c_one = (
        stroke(_line((195, DH), (195, 0)))
        + stroke(_line((195 - f1_dx, f1_y - f1_dy), (196 - 0.5 * wv, f1_y - 0.5 * wv * f1_dy / f1_dx)), "vert", "vert", w_scale=0.92)
    )
    c_one_tnum = c_one + stroke(_line((42, 0.5 * wh), (348, 0.5 * wh)), "flat", "flat", w_scale=0.92)
    digit_contours.append(c_one)
    # 2 (dead-flat 'horiz' diagonal foot on y=0 + tucked horizontal bottom bar — zero step or overhang!)
    d2_xd = 70.0
    d2_k = S.by(1.13, 1.12, 1.11)
    x2 = lambda x: 40.0 + (x - 40.0) * d2_k
    d_top = DH + OV - 0.5 * wh
    d_bot = -OV + 0.5 * wh
    digit_contours.append(
        stroke(cubic_chain([
            ((x2(40), d_top - 114), (x2(72), d_top - 37), (x2(134), d_top), (x2(212), d_top)),
            ((x2(212), d_top), (x2(322), d_top), (x2(392), DH - 84), (x2(392), DH - 192)),
            ((x2(392), DH - 192), (x2(392), 426), (x2(352), 366), (x2(306), 306)),
            ((x2(306), 306), (x2(254), 238), (x2(146), 110), (d2_xd, 0.0)),
        ]), FALL, "horiz")
        + stroke(_line((d2_xd + 36.0, 0.5 * wh), (x2(425), 0.5 * wh)), "flat", "flat")
    )
    # 3 (G1-smooth upper/lower bowls with exact horizontal/vertical extrema — zero corners or spurs!)
    d3_top = DH + OV - 0.5 * wh
    d3_bot = -OV + 0.5 * wh
    d3_mid = DH * 0.51
    digit_contours.append(stroke(cubic_chain([
        ((44, d3_top - 57), (86, d3_top - 14), (146, d3_top), (216, d3_top)),
        ((216, d3_top), (328, d3_top), (396, DH - 64), (396, DH * 0.74)),
        ((396, DH * 0.74), (396, d3_mid + 36), (324, d3_mid), (172, d3_mid)),
    ]), FALL, "pillow") + stroke(cubic_chain([
        ((185, d3_mid), (338, d3_mid), (424, d3_mid - 38), (424, 198)),
        ((424, 198), (424, 64), (328, d3_bot), (206, d3_bot)),
        ((206, d3_bot), (136, d3_bot), (76, d3_bot + 14), (34, d3_bot + 57)),
    ]), "flat", RISE))
    # 4 (tuck diagonal top cleanly flush inside vertical stem right edge!)
    d4_l = S.by(-78.0, -94.0, -104.0)
    digit_contours.append(
        slant(S.by(374.0, 374.0, 374.0, light=363.0), DH, d4_l, 210 - 0.5 * wh)
        + stroke(_line((d4_l + 66, 210), (452, 210)))
        + stroke(_line((330, DH), (330, 0)))
    )
    # 5 (clean 'horiz'-cut left stem + tucked belly join — zero left-waist notch!)
    d5_w = S.by(24.0, 24.0, 22.0)
    d5_y = 345.0 + 0.5 * wh
    digit_contours.append(
        stroke(fillet_polyline([(398 + d5_w, DH - 0.5 * wh), (78, DH - 0.5 * wh), (60, 345)], 0), "flat", "horiz", join="miter")
        + stroke(cubic_chain([
            ((54 + 0.5 * wv, d5_y), (92 + 0.5 * wv, d5_y), (164, d5_y + 18), (206, d5_y + 18)),
            ((206, d5_y + 18), (326 + d5_w, d5_y + 18), (404 + d5_w, 332), (404 + d5_w, 218)),
            ((404 + d5_w, 218), (404 + d5_w, 92), (318 + d5_w, d_bot), (194 + 0.5 * d5_w, d_bot)),
            ((194 + 0.5 * d5_w, d_bot), (128, d_bot), (76, d_bot + 14), (36, d_bot + 57)),
        ]), "flat", RISE)
    )
    # 6 (tucked inner tail — clean outer back without inner pinch!)
    def six_path(rot: bool = False):
        pts = [
            ((362, d_top - 58), (318, d_top - 14), (276, d_top), (228, d_top)),
            ((228, d_top), (88, d_top), (20, 540), (20, 326)),
            ((20, 326), (20, 112), (92, d_bot), (210, d_bot)),
            ((210, d_bot), (324, d_bot), (396, 98), (396, 222)),
            ((396, 222), (396, 352), (322, 430), (214, 430)),
            ((214, 430), (136, 430), (70, 388), (34, 308)),
        ]
        if rot:  # 9 is the 6 turned half a circle about the digit centre
            pts = [tuple((416.0 - x, DH - y) for x, y in seg) for seg in pts]
        return stroke(cubic_chain(pts), RISE, "flat", prof=[1.0, 1.0, 1.0, 1.0, 1.0, 0.92, 0.80])

    digit_contours.append(six_path())
    # 7
    d7_w = S.by(54.0, 72.0, 82.0)
    digit_contours.append(
        stroke(_line((12, DH - 0.5 * wh), (372 + d7_w, DH - 0.5 * wh)))
        + slant(450 + d7_w, DH, 88 + 0.45 * d7_w, 0)
    )
    # 8 (weight-calibrated overlap so Regular stays smooth without a harsh V-pinch and Bold stays open!)
    d8_w = S.by(20.0, 22.0, 22.0)
    d8_cx = 222.0 + sb_ring + d8_w
    d8_ty = DH * S.by(0.739, 0.735, 0.732)
    d8_tr = DH * S.by(0.277, 0.281, 0.283)
    d8_by = DH * S.by(0.257, 0.261, 0.265)
    d8_br = DH * S.by(0.277, 0.281, 0.285)
    digit_contours.append(
        superellipse_ring(d8_cx, d8_ty, 198.0 + sb_ring * 0.85 + d8_w * 0.9, d8_tr, wv * S.by(0.97, 0.93, 0.90), wh * S.by(0.94, 0.88, 0.83), 2.34, 2.24)
        + superellipse_ring(d8_cx, d8_by, 222.0 + sb_ring + d8_w, d8_br, wv * S.by(1.0, 0.96, 0.93), wh * S.by(0.95, 0.89, 0.84), 2.34, 2.24)
    )
    # 9 (exact half-turn of 6)
    digit_contours.append(six_path(rot=True))

    for idx, (dname, dc_list) in enumerate(zip(digit_names, digit_contours)):
        side = {"two": 0.86, "three": 0.82, "four": 0.74, "seven": 0.72}.get(dname, 0.90)      # open shapes sit closer
        reg(fit_glyph(dname, ord(str(idx)), dc_list, SB * side))
        tnum_c = c_one_tnum if dname == "one" else dc_list
        reg(fit_glyph(f"{dname}.tnum", None, tnum_c, SB, fixed_width=600.0))

    # ------------------------------------------------------------------
    # PUNCTUATION & EXTENDED DATING APP UI SYMBOLS
    # ------------------------------------------------------------------
    # period .
    reg(fit_glyph("period", ord("."), soft_dot(0, 52, wv * 1.24), SB * 1.15))
    # comma ,
    cm = S.by(0.0, 0.0, 0.0, light=12.0)            # a thin dot is smaller, so the tail starts further in, flush with it
    c_comma = soft_dot(40, 56, wv * 1.18) + stroke(cubic_chain([((74 - cm, 52), (76 - cm, -12), (52 - 0.5 * cm, -74), (10, -118))]), "flat", "flat", w_scale=0.60, prof=[1.0, 0.76])
    reg(fit_glyph("comma", ord(","), c_comma, SB * 1.0))
    # colon :
    reg(fit_glyph("colon", ord(":"), soft_dot(0, 52, wv * 1.2) + soft_dot(0, X - 62, wv * 1.2), SB * 1.2))
    # semicolon ;
    reg(fit_glyph("semicolon", ord(";"), c_comma + soft_dot(40, X - 62, wv * 1.2), SB * 1.05))
    # exclam !
    reg(fit_glyph("exclam", ord("!"), stroke(_line((0, H - cv), (0, 220))) + soft_dot(0, 52, wv * 1.22), SB * 1.3))
    # question ?
    c_q = (
        stroke(cubic_chain([
            ((25, H + OV - 0.5 * wh - 100), (60, H + OV - 0.5 * wh - 21), (112, H + OV - 0.5 * wh), (182, H + OV - 0.5 * wh)),
            ((182, H + OV - 0.5 * wh), (284, H + OV - 0.5 * wh), (348, H - 84), (348, H - 172)),
            ((348, H - 172), (348, 452), (300, 404), (252, 362)),
            ((252, 362), (208, 324), (185, 292), (185, 225)),
        ]), FALL)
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

    c_ql = soft_dot(40, H - 168, wv * 1.02) + stroke(cubic_chain([((6 + cm, H - 163), (2 + cm, H - 96), (24 + 0.5 * cm, H - 44), (66, H - 18))]), "flat", "flat", w_scale=0.54, prof=[1.0, 0.76])
    c_qr = soft_dot(40, H - 43, wv * 1.02) + stroke(cubic_chain([((74 - cm, H - 48), (78 - cm, H - 115), (56 - 0.5 * cm, H - 167), (14, H - 193))]), "flat", "flat", w_scale=0.54, prof=[1.0, 0.76])
    c_ql = scale_contours(c_ql, 1.18, 1.18, ox=40.0, oy=H - 6.0)
    c_qr = scale_contours(c_qr, 1.18, 1.18, ox=40.0, oy=H + 6.0)
    reg(fit_glyph("quoteleft", 0x2018, c_ql, SB * 0.95))
    reg(fit_glyph("quoteright", 0x2019, c_qr, SB * 0.95))
    reg(fit_glyph("quotedblleft", 0x201C, c_ql + translate_contours(c_ql, 168, 0), SB * 0.9))
    reg(fit_glyph("quotedblright", 0x201D, c_qr + translate_contours(c_qr, 168, 0), SB * 0.9))
    reg(fit_glyph("grave", ord("`"), stroke(_line((0, H - 30), (110, H - 140)), w_scale=0.8), SB * 1.1))

    # brackets ( ) [ ] { } < >
    reg(fit_glyph("parenleft", ord("("), stroke(cubic_chain([((180, ASC - 10), (22, 560), (22, 80), (180, -145))]), FALL, RISE, w_scale=0.9), SB * 0.9, SB * 0.7))
    reg(fit_glyph("parenright", ord(")"), stroke(cubic_chain([((0, ASC - 10), (158, 560), (158, 80), (0, -145))]), RISE, FALL, w_scale=0.9), SB * 0.7, SB * 0.9))
    reg(fit_glyph("bracketleft", ord("["), stroke(fillet_polyline([(165, ASC - 15), (0, ASC - 15), (0, -145), (165, -145)], 0), w_scale=0.88, join="miter"), SB * 1.0, SB * 0.7))
    reg(fit_glyph("bracketright", ord("]"), stroke(fillet_polyline([(0, ASC - 15), (165, ASC - 15), (165, -145), (0, -145)], 0), w_scale=0.88, join="miter"), SB * 0.7, SB * 1.0))
    def brace(turn: bool) -> List[Contour]:
        def px(seg):
            return tuple((248.0 - x, y) if turn else (x, y) for x, y in seg)
        return stroke(cubic_chain([
            px(((248, ASC - 15), (138, ASC - 15), (108, 650), (108, 470))),
            px(((108, 470), (108, 350), (72, 305), (0, 305))),
        ]), w_scale=0.86) + stroke(cubic_chain([
            px(((0, 305), (72, 305), (108, 260), (108, 140))),
            px(((108, 140), (108, -40), (138, -145), (248, -145))),
        ]), w_scale=0.86)
    reg(fit_glyph("braceleft", ord("{"), brace(False), SB * 0.7, SB * 0.7))
    reg(fit_glyph("braceright", ord("}"), brace(True), SB * 0.7, SB * 0.7))
    reg(fit_glyph("less", ord("<"), stroke(fillet_polyline([(355, 505), (25, 290), (355, 75)], 0), w_scale=0.92, join="miter"), SB * 0.95))
    reg(fit_glyph("greater", ord(">"), stroke(fillet_polyline([(25, 505), (355, 290), (25, 75)], 0), w_scale=0.92, join="miter"), SB * 0.95))

    # math & operators + = * / \ | ^ ~ ×
    reg(fit_glyph("plus", ord("+"), stroke(_line((0, 290), (450, 290)), w_scale=0.92) + stroke(_line((225, 515), (225, 65)), w_scale=0.92), SB * 0.95))
    reg(fit_glyph("equal", ord("="), stroke(_line((0, 390), (450, 390)), w_scale=0.92) + stroke(_line((0, 190), (450, 190)), w_scale=0.92), SB * 0.95))
    reg(fit_glyph("multiply", 0x00D7, stroke(_line((0, 475), (370, 105)), w_scale=0.9) + stroke(_line((370, 475), (0, 105)), w_scale=0.9), SB * 0.95))
    reg(fit_glyph("slash", ord("/"), stroke(_line((285, ASC - 20), (0, -90)), "horiz", "horiz", w_scale=0.9), SB * 0.75))
    reg(fit_glyph("backslash", ord("\\"), stroke(_line((0, ASC - 20), (285, -90)), "horiz", "horiz", w_scale=0.9), SB * 0.75))
    reg(fit_glyph("bar", ord("|"), stroke(_line((0, ASC - 10), (0, -140)), w_scale=0.85), SB * 1.4))
    reg(fit_glyph("asciicircum", ord("^"), stroke(fillet_polyline([(0, 445), (165, H - 52), (330, 445)], 0), w_scale=0.88, join="miter"), SB * 0.9))
    reg(fit_glyph("asciitilde", ord("~"), stroke(cubic_chain([
        ((0, 270), (75, 375), (165, 375), (225, 295)),
        ((225, 295), (285, 215), (375, 215), (450, 320)),
    ]), FALL, FALL, w_scale=0.88), SB * 0.85))
    # asterisk *
    c_ast: List[Contour] = []
    for k in range(5):
        ang = math.radians(90 + k * 72)
        c_ast += stroke(_line((165, 548), (165 + 178 * math.cos(ang), 548 + 178 * math.sin(ang))), "flat", "pillow", w_scale=0.72)
    reg(fit_glyph("asterisk", ord("*"), c_ast, SB * 0.8))

    # # $ % & @ € • … ♥
    c_hash = (
        stroke(_line((168, H - 30), (92, 30)), w_scale=0.88 * thin)
        + stroke(_line((432, H - 30), (356, 30)), w_scale=0.88 * thin)
        + stroke(_line((14, 490), (530, 490)), w_scale=0.85 * thin)
        + stroke(_line((-16, 230), (500, 230)), w_scale=0.85 * thin)
    )
    reg(fit_glyph("numbersign", ord("#"), airy(c_hash), SB * 0.85))

    # $ (the curve of S with a bar through it)
    bar_sw = S.by(0.82, 0.70, 0.64)                        # lighter in heavy weights so the white inside stays open
    c_dollar = (
        scale_contours(stroke(cubic_chain(s_curve), RISE, RISE, w_scale=S.by(1.0, 0.96, 0.94)), S.by(1.0, 1.03, 1.05), 1.0, ox=238.0)
        + stroke(_line((238, H + 88), (238, -88)), w_scale=bar_sw)
    )
    reg(fit_glyph("dollar", ord("$"), c_dollar, SB * 0.85))

    pct_r = 125.0 + sb_ring * 0.55
    pct_ws = S.by(0.80, 0.73, 0.70)                        # small rings: stronger in Regular, open in Bold
    c_pct = (
        superellipse_ring(145, 555, pct_r + 8.0, 144, wv * pct_ws, wh * pct_ws, 2.2, 2.1)
        + superellipse_ring(600 + sb_ring, 155, pct_r + 8.0, 144, wv * pct_ws, wh * pct_ws, 2.2, 2.1)
        + stroke(_line((560 + sb_ring, H), (185, 0)), w_scale=S.by(0.84, 0.81, 0.80))
    )
    reg(fit_glyph("percent", ord("%"), c_pct, SB * 0.8))

    # & (round top loop, wide lower bowl, and a leg with the level foot of R and K)
    a_t, a_b = H + 8.0 - 0.5 * wh, -OV + 0.5 * wh          # top and bottom of the skeleton
    c_amp = scale_contours(stroke(cubic_chain([
        ((566, 0), (436, 143), (226, 373), (166, 439)),
        ((166, 439), (126, 480), (108, 514), (108, 560)),
        ((108, 560), (108, 638), (170, a_t), (254, a_t)),
        ((254, a_t), (338, a_t), (398, 642), (398, 568)),
        ((398, 568), (398, 482), (328, 430), (240, 380)),
        ((240, 380), (118, 309), (46, 262), (46, 168)),
        ((46, 168), (46, 64), (126, a_b), (234, a_b)),
        ((234, a_b), (388, a_b), (488, 142), (502, 340)),
    ]), "horiz", "cut:0", w_scale=S.by(0.97, 0.93, 0.90)), S.by(1.0, 1.04, 1.07), 1.0)
    reg(fit_glyph("ampersand", ord("&"), c_amp, SB * 0.85))

    # @ (tucked round top-right stem start + generous bottom-right turn — open channel in Bold!)
    at_ws = S.by(0.81, 0.73, 0.69)
    at_r = 152.0 + sb_ring * 0.4
    at_sx = 365.0 + at_r - 0.5 * at_ws * wv                 # flush with the right side of the ring
    at_rx = 708.0 + sb_ring * 1.45
    c_at = (
        superellipse_ring(365, 350, at_r, 174, wv * at_ws, wh * at_ws, 2.2, 2.1)
        + stroke(cubic_chain([
            ((at_sx, 352), (at_sx, 326), (at_sx, 300), (at_sx, 275)),
            ((at_sx, 275), (at_sx, 206), (at_sx + 46, 174), (600, 174)),
            ((600, 174), (674, 174), (at_rx, 242), (at_rx, 380)),
            ((at_rx, 380), (at_rx, 585), (566, H - 12), (370, H - 12)),
            ((370, H - 12), (155, H - 12), (30, 555), (30, 355)),
            ((30, 355), (30, 115), (175, -42), (385, -42)),
            ((385, -42), (485, -42), (565, -14), (620, 24)),
        ]), "flat", FALL, w_scale=at_ws)
    )
    reg(fit_glyph("at", ord("@"), c_at, SB * 0.85))

    # € £ ¥ use the line of the capitals, like $; their bars are lighter, and the pairs sit further apart in heavy weights
    cur_ws, cur_bar = S.by(1.0, 0.97, 0.95), S.by(0.86, 0.75, 0.69)
    eu_d = S.by(65.0, 70.0, 74.0)
    c_euro = (
        stroke(_arc_superellipse(315, H * 0.5, 245, H * 0.5 + OV - 0.5 * wh, 40, 320, exp=ROUND_EXP, n=40), RISE, FALL, w_scale=cur_ws)
        + stroke(_line((0, H * 0.49 + eu_d), (385, H * 0.49 + eu_d)), w_scale=cur_bar)
        + stroke(_line((0, H * 0.49 - eu_d), (355, H * 0.49 - eu_d)), w_scale=cur_bar)
    )
    reg(fit_glyph("Euro", 0x20AC, c_euro, SB * 0.85))

    # Controlled SemiBold scaling on bullet & ellipsis (anchored cleanly on baseline, wide pitch!)
    bul_d = S.by(176.0, 202.0)
    reg(fit_glyph("bullet", 0x2022, soft_dot(0, 305, bul_d), SB * 1.3))
    ell_d = S.by(108.0, 124.0)
    ell_pitch = S.by(224.0, 252.0)
    ell_y = 0.5 * ell_d + 2.0
    reg(fit_glyph(
        "ellipsis", 0x2026,
        soft_dot(0, ell_y, ell_d) + soft_dot(ell_pitch, ell_y, ell_d) + soft_dot(2 * ell_pitch, ell_y, ell_d),
        SB * 1.0,
    ))

    # Non-breaking hyphen ‑ U+2011 & Minus − U+2212
    reg(fit_glyph("nbhyphen", 0x2011, stroke(_line((0, 280), (240, 280))), SB * 0.95))
    reg(fit_glyph("minus", 0x2212, stroke(_line((0, 290), (450, 290)), w_scale=0.92), SB * 0.95))

    # Middle dot · U+00B7 & Degree ° U+00B0
    reg(fit_glyph("periodcentered", 0x00B7, soft_dot(0, 305, wv * 1.15), SB * 1.25))
    reg(fit_glyph("degree", 0x00B0, superellipse_ring(135, H - 125, 118, 118, wv * 0.58, wh * 0.58, 2.1, 2.0), SB * 0.85))

    # Currency £ U+00A3 & ¥ U+00A5
    c_sterling = (
        stroke(cubic_chain([
            ((421, H + OV - 0.5 * wh - 64), (382, H + OV - 0.5 * wh - 15), (335, H + OV - 0.5 * wh), (271, H + OV - 0.5 * wh)),
            ((271, H + OV - 0.5 * wh), (166, H + OV - 0.5 * wh), (116, H - 96), (116, H - 210)),
            ((116, H - 210), (116, 390), (116, 270), (116, 160)),
            ((116, 160), (116, 78), (73, 0.5 * wh), (14, 0.5 * wh)),
        ]), RISE, "flat", w_scale=cur_ws)
        + stroke(_line((14, 0.5 * wh), (462, 0.5 * wh)), "flat", "pillow", w_scale=cur_ws)
        + stroke(_line((29, H * 0.48), (372, H * 0.48)), w_scale=cur_bar)
    )
    reg(fit_glyph("sterling", 0x00A3, c_sterling, SB * 0.85))
    ye_y, ye_d = 243.0, S.by(62.0, 68.0, 72.0)
    c_yen = (
        stroke(_line((0, H), (220, 345)), "horiz", "flat", w_scale=cur_ws)
        + stroke(_line((440, H), (220, 345)), "horiz", "flat", w_scale=cur_ws)
        + stroke(_line((220, 365), (220, cv)), "flat", "pillow", w_scale=cur_ws)
        + stroke(_line((48, ye_y + ye_d), (392, ye_y + ye_d)), w_scale=cur_bar)
        + stroke(_line((48, ye_y - ye_d), (392, ye_y - ye_d)), w_scale=cur_bar)
    )
    reg(fit_glyph("yen", 0x00A5, c_yen, SB * 0.55))

    # Legal symbols © U+00A9, ® U+00AE, ™ U+2122
    big = 1.25                         # circle as tall as the capitals, stroke weight kept
    c_copy = (
        superellipse_ring(285, H * 0.5, 275, 275, wv * 0.62 / big, wh * 0.62 / big, 2.1, 2.0)
        + stroke(_arc_superellipse(295, H * 0.5, 118, 128, 46, 314, exp=2.2, n=28), w_scale=0.62 / big)
    )
    reg(fit_glyph("copyright", 0x00A9, scale_contours(c_copy, big, big, oy=H * 0.5), SB * 0.85))
    c_reg_sym = (
        superellipse_ring(285, H * 0.5, 275, 275, wv * 0.62 / big, wh * 0.62 / big, 2.1, 2.0)
        + stroke(_line((212, 232), (212, 488)), w_scale=0.58 / big)
        + stroke(cubic_chain([
            ((212, 482), (310, 482), (362, 462), (362, 412)),
            ((362, 412), (362, 362), (310, 344), (212, 344)),
        ]), "flat", "flat", w_scale=0.56 / big)
        + stroke(_line((292, 344), (366, 232)), "flat", "pillow", w_scale=0.58 / big)
    )
    reg(fit_glyph("registered", 0x00AE, scale_contours(c_reg_sym, big, big, oy=H * 0.5), SB * 0.85))
    c_tm = (
        stroke(_line((0, H - 0.35 * wh), (210, H - 0.35 * wh)), w_scale=0.60)
        + stroke(_line((105, H - 0.35 * wh), (105, H - 275)), "flat", "pillow", w_scale=0.60)
        + stroke(_line((280, H - 275), (280, H - 24)), w_scale=0.58)
        + stroke(_line((286, H - 28), (402, H - 205)), "flat", "pillow", w_scale=0.54)
        + stroke(_line((402, H - 205), (518, H - 28)), "pillow", "flat", w_scale=0.54)
        + stroke(_line((524, H - 24), (524, H - 275)), w_scale=0.58)
    )
    reg(fit_glyph("trademark", 0x2122, c_tm, SB * 0.70))

    # Right arrow → U+2192 (handy for dating app CTA buttons & specs)
    c_arr = (
        stroke(_line((0, 290), (480, 290)), w_scale=0.88)
        + stroke(fillet_polyline([(325, 455), (485, 290), (325, 125)], 0), w_scale=0.88, join="miter")
    )
    reg(fit_glyph("arrowright", 0x2192, c_arr, SB * 0.9))

    # Romantic rounded heart ♥ U+2665 & ❤ U+2764 (exact 6-cubic analytical contour!)
    hsx = S.by(1.0, 1.035)
    heart_c = scale_contours([closed_cubic_contour([
        ((300, 38), (110, 175), (25, 315), (25, 455)),
        ((25, 455), (25, 610), (148, 675), (242, 622)),
        ((242, 622), (275, 602), (292, 568), (300, 540)),
        ((300, 540), (308, 568), (325, 602), (358, 622)),
        ((358, 622), (452, 675), (575, 610), (575, 455)),
        ((575, 455), (575, 315), (490, 175), (300, 38)),
    ], ccw=True)], hsx * 1.235, 1.235, ox=300.0, oy=259.0)      # as tall as O, so it holds its own next to capitals
    reg(fit_glyph("heart_ui", 0x2665, heart_c, SB * 0.9))
    reg(fit_glyph("heavyheart", 0x2764, heart_c, SB * 0.9))

    # 5-point soft UI star ★ U+2605 (exact 10-vertex polygon contour!)
    star_verts = []
    for k in range(10):
        ang = math.radians(90.0 + k * 36.0)
        r_s = 384.0 if k % 2 == 0 else 159.0                      # as tall as the capitals
        star_verts.append((300.0 + r_s * math.cos(ang), 325.0 + r_s * math.sin(ang)))
    star_c = [polygon_contour(star_verts, ccw=True)]
    reg(fit_glyph("blackstar", 0x2605, star_c, SB * 0.8))

    # ------------------------------------------------------------------
    # LETTERS WITH THEIR OWN DRAWING (Ø Æ ß); accented letters are in glyphs_latin_ext.py
    # ------------------------------------------------------------------
    # Nordic Ø U+00D8 & ø U+00F8 (clean diagonal slash across O / o, keeping positive sidebearings in every weight)
    for gname, uni, base_name, edge_pad_x, pad_y in [
        ("Oslash", 0x00D8, "O", S.by(18.0, 14.0, 12.0), 28.0),
        ("oslash", 0x00F8, "o", S.by(14.0, 12.0, 10.0), 24.0),
    ]:
        bg = glyphs[base_name]
        bx0, by0, bx1, by1 = contours_bbox(bg.contours)
        y0, y1 = by0 - pad_y, by1 + pad_y
        sw_v, sw_h = S.l_stem * 0.72, S.l_bar * 0.72
        # Solve centerline x endpoints so the outer corners of the horizontal-cut diagonal stay at bx0 - edge_pad_x / bx1 + edge_pad_x
        x0, x1 = bx0 - edge_pad_x, bx1 + edge_pad_x
        for _ in range(12):
            d = math.hypot(x1 - x0, y1 - y0)
            tx, ty = (x1 - x0) / d, (y1 - y0) / d
            half = 0.5 * math.hypot(sw_v * ty, sw_h * tx) / ty
            x0, x1 = (bx0 - edge_pad_x) + half, (bx1 + edge_pad_x) - half
        slash = expand_stroke(_line((x0, y0), (x1, y1)), sw_v, sw_h, "horiz", "horiz")
        glyphs[gname] = GlyphData(gname, uni, bg.width, bg.contours + slash)

    # Nordic/Latin Æ U+00C6 & æ U+00E6
    ae_mid = 395.0
    c_AE = (
        stroke(_line((25, 0), (ae_mid - 4, H)), "horiz", "horiz")
        + stroke(_line((S.by(110.0, 110.0, 110.0, light=128.0), 228), (ae_mid, 228)), "flat", "flat")
        + stroke(fillet_polyline([(765, H - 0.5 * wh), (ae_mid, H - 0.5 * wh), (ae_mid, 0.5 * wh), (775, 0.5 * wh)], 0), join="miter")
        + stroke(_line((ae_mid, H * 0.52), (735, H * 0.52)), "flat", "flat")
    )
    reg(fit_glyph("AE", 0x00C6, c_AE, SB * 0.55, SB * 0.75))

    ae_top = X + OV - 0.5 * wh
    ae_bot = -OV + 0.5 * wh
    ae_j = 368.0
    e2_cx = ae_j + 178.0
    e2_rx = 182.0
    e2_ry = X * 0.5 + OV - 0.5 * wh
    e2_bar_y = X * 0.52
    e2_rbot = e2_bar_y - 0.5 * wh * 0.92
    c_ae = (
        stroke(cubic_chain([
            ((55, ae_top - 43), (96, ae_top), (158, ae_top), (210, ae_top)),
            ((210, ae_top), (318, ae_top), (ae_j, X - 66), (ae_j, 330)),
            ((ae_j, 330), (ae_j, 220), (ae_j, 110), (ae_j, 0)),
        ]), FALL)
        + stroke(cubic_chain([
            ((ae_j, 286), (295, 308), (210, 310), (156, 302)),
            ((156, 302), (56, 286), (20, 226), (20, 152)),
            ((20, 152), (20, 62), (90, ae_bot), (186, ae_bot)),
            ((186, ae_bot), (274, ae_bot), (336, 48), (ae_j, 145)),
        ]), "flat", "flat", prof=[0.88, 1.0, 1.0, 1.0, 0.85])
        + stroke(concat_paths(
            _line((e2_cx + e2_rx, e2_rbot), (e2_cx + e2_rx, X * 0.5)),
            _arc_superellipse(e2_cx, X * 0.5, e2_rx, e2_ry, 0, 326, exp=ROUND_EXP),
        ), "flat", FALL)
        + stroke(_line((ae_j + 4, e2_bar_y), (e2_cx + e2_rx + 1, e2_bar_y)), "flat", "flat", w_scale=0.92)
    )
    reg(fit_glyph("ae", 0x00E6, c_ae, SB * 0.85, SB * 0.72))

    # German eszett ß U+00DF
    c_ss = (
        stroke(cubic_chain([
            ((0, cv), (0, 200), (0, 380), (0, 545)),
            ((0, 545), (0, 690), (66, f_top), (166, f_top)),
            ((166, f_top), (262, f_top), (314, 676), (314, 590)),
            ((314, 590), (314, 490), (264, 424), (180, 424)),
        ]), "pillow", "flat", w_scale=0.94)
        + stroke(cubic_chain([
            ((180, 424), (330, 424), (398, 316), (398, 182)),
            ((398, 182), (398, 48), (318, -OV + 0.5 * wh), (212, -OV + 0.5 * wh)),
            ((212, -OV + 0.5 * wh), (188, -OV + 0.5 * wh), (164, -OV + 0.5 * wh), (142, -OV + 0.5 * wh)),
        ]), "flat", "pillow", w_scale=0.94)
    )
    reg(fit_glyph("germandbls", 0x00DF, c_ss, SB * 1.05, SB * 0.85))

    return glyphs
