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


def build_latin_glyphs(S: StyleParams) -> Dict[str, GlyphData]:
    glyphs: Dict[str, GlyphData] = {}
    # Optical UI scale harmonized to common UI fonts:
    # Compiled Latin Cap = 720u (72.0%), x-height = 530u (53.0%), Asc = 760u, Desc = -240u.
    SX = 0.96
    SY = 1.00
    wv = S.l_stem / SX
    wh = S.l_bar / SY
    sb_ring = 0.0 if S.wght == 400 else 15.0
    cv = cap_ext(wv, "flat")
    ch = cap_ext(wh, "flat")
    H = S.cap_h
    X = S.x_h
    ASC = S.asc_h
    DESC = S.desc_h
    OV = S.overshoot
    SB = S.sb_latin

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
    sp_w = 296 if S.wght == 400 else 314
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
    reg(GlyphData("dottedCircle", 0x25CC, 560, dc, anchors={"top": (280.0, 595.0), "bottom": (280.0, -20.0)}))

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

    def bowl(rx: float, y_top: float, y_bot: float) -> List[Contour]:
        """Bowl shared by B P R: level top and bottom runs into one round side, like D."""
        ym, hy = 0.5 * (y_top + y_bot), 0.5 * (y_top - y_bot)
        xs = rx - 205.0
        return stroke(cubic_chain([
            ((0, y_top), (xs * 0.33, y_top), (xs * 0.66, y_top), (xs, y_top)),
            ((xs, y_top), (xs + 128.0, y_top), (rx, ym + 0.68 * hy), (rx, ym)),
            ((rx, ym), (rx, ym - 0.68 * hy), (xs + 128.0, y_bot), (xs, y_bot)),
            ((xs, y_bot), (xs * 0.66, y_bot), (xs * 0.33, y_bot), (0, y_bot)),
        ]), "flat", "flat")

    # B
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + bowl(362.0, H - 0.5 * wh, H * 0.52)
        + bowl(398.0, H * 0.52, 0.5 * wh)
    )
    reg(fit_glyph("B", ord("B"), c, SB * 1.15, SB * 0.9))

    # C
    c = stroke(
        _arc_superellipse(285, H * 0.5, 255, H * 0.5 + OV - 0.5 * wh, 40, 320, exp=2.38, n=42),
        "flat", "flat",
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
        stroke(_arc_superellipse(290, H * 0.5, 265, H * 0.5 + OV - 0.5 * wh, 38, 354, exp=2.38, n=44), "flat", "flat")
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

    # K
    c = (
        stroke(_line((0, cv), (0, H - cv)))
        + stroke(_line((425, H), (0, H * 0.383)), "horiz", "flat")
        + stroke(_line((142, H * 0.55), (445, 0)), "flat", "horiz")
    )
    reg(fit_glyph("K", ord("K"), c, SB * 1.15, SB * 0.45))

    # L
    c = stroke(fillet_polyline([(0, H - cv), (0, 0.5 * wh), (390, 0.5 * wh)], 0), join="miter")
    reg(fit_glyph("L", ord("L"), c, SB * 1.15, SB * 0.45))

    # M (crisp vertical stems + straight inner diagonals with flat bottom apex!)
    m_in = 0.16 * wv
    c = (
        stroke(_line((0, 0), (0, H)))
        + stroke(_line((m_in, H), (284, 88)), "horiz", "horiz", w_scale=0.92)
        + stroke(_line((306, 88), (590 - m_in, H)), "horiz", "horiz", w_scale=0.92)
        + stroke(_line((590, H), (590, 0)))
    )
    reg(fit_glyph("M", ord("M"), c, SB * 1.15))

    # N
    # Same parts as M: flat stems with a horizontally cut diagonal, level with H and I
    c = (
        stroke(_line((0, 0), (0, H)))
        + stroke(_line((m_in, H), (465 - m_in, 0)), "horiz", "horiz", w_scale=0.92)
        + stroke(_line((465, H), (465, 0)))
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
    c = stroke(cubic_chain([
        ((415, S_top - 67), (378, S_top - 16), (322, S_top), (246, S_top)),
        ((246, S_top), (134, S_top), (66, H - 100), (66, H - 190)),
        ((66, H - 190), (66, 430), (150, 402), (245, 366)),
        ((245, 366), (345, 328), (430, 288), (430, 192)),
        ((430, 192), (430, 96), (348, S_bot), (232, S_bot)),
        ((232, S_bot), (152, S_bot), (90, S_bot + 18), (45, S_bot + 63)),
    ]))
    reg(fit_glyph("S", ord("S"), c, SB * 0.78))

    # T
    c = (
        stroke(_line((0, H - 0.5 * wh), (470, H - 0.5 * wh)))
        + stroke(_line((235, H - 0.5 * wh), (235, cv)), "flat", "pillow")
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

    # W (crisp architectural 4-leg W with full cap-height center peak)
    c = (
        stroke(_line((0, H), (148, 0)), "horiz", "horiz", w_scale=0.96)
        + stroke(_line((170, 0), (324, H)), "horiz", "horiz", w_scale=0.94)
        + stroke(_line((346, H), (500, 0)), "horiz", "horiz", w_scale=0.94)
        + stroke(_line((522, 0), (670, H)), "horiz", "horiz", w_scale=0.96)
    )
    reg(fit_glyph("W", ord("W"), c, SB * 0.25))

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
    # a (crisp double-story 'a' — clean arch, taut bowl, straight stem!)
    a_top = X + OV - 0.5 * wh
    a_bot = -OV + 0.5 * wh
    c = (
        stroke(cubic_chain([
            ((64, a_top - 43), (104, a_top), (168, a_top), (222, a_top)),
            ((222, a_top), (338, a_top), (392, X - 66), (392, 330)),
            ((392, 330), (392, 220), (392, 110), (392, 0)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((392, 286), (310, 308), (225, 310), (168, 302)),
            ((168, 302), (62, 286), (22, 226), (22, 152)),
            ((22, 152), (22, 62), (96, a_bot), (195, a_bot)),
            ((195, a_bot), (290, a_bot), (356, 48), (392, 145)),
        ]), "flat", "flat", prof=[0.88, 1.0, 1.0, 1.0, 0.85])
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
        _arc_superellipse(215, X * 0.5, 200, X * 0.5 + OV - 0.5 * wh, 40, 320, exp=2.38, n=36),
        "flat", "flat",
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

    # e (flush right wall descending cleanly to crossbar bottom — zero step/notch on Regular & SemiBold!)
    e_cx, e_cy = 215.0, X * 0.5
    e_rx, e_ry = 208.0, X * 0.5 + OV - 0.5 * wh
    e_bar_y = X * 0.52
    e_bar_scale = 0.94
    e_right_bot = e_bar_y - 0.5 * wh * e_bar_scale
    e_arc = concat_paths(
        _line((e_cx + e_rx, e_right_bot), (e_cx + e_rx, e_cy)),
        _arc_superellipse(e_cx, e_cy, e_rx, e_ry, 0, 326, exp=2.38),
    )
    c_e_base = (
        stroke(e_arc, "flat", "flat")
        + stroke(_line((e_cx - e_rx + 2, e_bar_y), (e_cx + e_rx + 1, e_bar_y)), "flat", "flat", w_scale=e_bar_scale)
    )
    reg(fit_glyph("e", ord("e"), c_e_base, SB * 0.9, SB * 0.72))
    # é (eacute U+00E9 — handy for Café, Fiancé, Résumé in dating bios!)
    c_eacute = c_e_base + stroke(_line((190, X + 92), (275, X + 215)), "horiz", "horiz", w_scale=0.80)
    reg(fit_glyph("eacute", 0x00E9, c_eacute, SB * 0.9, SB * 0.72))

    # f (level hook + smooth shoulder + strictly vertical stem!)
    f_top = ASC + 4 - 0.5 * wh

    def f_stroke(x_end: float) -> List[Contour]:
        return stroke(cubic_chain([
            ((x_end, f_top), (x_end - 10, f_top), (x_end - 20, f_top), (x_end - 30, f_top)),
            ((x_end - 30, f_top), (118, f_top), (86, f_top - 50), (86, f_top - 132)),
            ((86, f_top - 132), (86, 480), (86, 260), (86, 0)),
        ]), "vert", "flat")

    c = f_stroke(226.0) + stroke(_line((0, X - 0.5 * wh), (225, X - 0.5 * wh)))
    reg(fit_glyph("f", ord("f"), c, SB * 0.38, SB * 0.25))

    # g (clean single-story descender with restrained formal hook!)
    c = (
        stroke(cubic_chain([
            ((385, 395), (348, X + OV - 0.5 * wh), (260, X + OV - 0.5 * wh), (190, X + OV - 0.5 * wh)),
            ((190, X + OV - 0.5 * wh), (60, X + OV - 0.5 * wh), (0, 415), (0, X * 0.5)),
            ((0, X * 0.5), (0, 115), (60, -OV + 0.5 * wh), (190, -OV + 0.5 * wh)),
            ((190, -OV + 0.5 * wh), (260, -OV + 0.5 * wh), (348, -OV + 0.5 * wh), (385, X - 395)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0, 0.84])
        + stroke(cubic_chain([
            ((395, X), (395, 240), (395, 10), (395, -66)),
            ((395, -66), (395, -160), (330, DESC + 0.5 * wh), (226, DESC + 0.5 * wh)),
            ((226, DESC + 0.5 * wh), (178, DESC + 0.5 * wh), (128, DESC + 0.5 * wh), (74, DESC + 0.5 * wh)),
        ]), "flat", "vert")
    )
    reg(fit_glyph("g", ord("g"), c, SB * 0.9, SB * 1.24))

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
    dot_d = wv * (1.10 if S.wght == 400 else 0.98)
    dot_y = X + (148.0 if S.wght == 400 else 142.0)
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

    # k
    c = (
        stroke(_line((0, ASC), (0, 0)))
        + stroke(_line((355, X), (0, 205)), "horiz", "flat")
        + stroke(_line((118, 308), (372, 0)), "flat", "horiz")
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
        ((188, s_bot), (122, s_bot), (70, s_bot + 14), (30, s_bot + 46)),
    ]), "flat", "flat")
    reg(fit_glyph("s", ord("s"), c, SB * 0.72))

    # t (compact crisp foot!)
    c = (
        build_l_stem(115.0, top=ASC - 58, foot=66.0 if S.wght == 400 else 56.0)
        + stroke(_line((0, X - 0.5 * wh), (248, X - 0.5 * wh)))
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

    # w (crisp 4-leg architectural w with full x-height center peak & airy SemiBold joints matching Thai พ!)
    c = (
        stroke(_line((0, X), (130, 0)), "horiz", "horiz", w_scale=0.96)
        + stroke(_line((154, 0), (280, X)), "horiz", "horiz", w_scale=0.92)
        + stroke(_line((306, X), (432, 0)), "horiz", "horiz", w_scale=0.92)
        + stroke(_line((456, 0), (586, X)), "horiz", "horiz", w_scale=0.96)
    )
    reg(fit_glyph("w", ord("w"), c, SB * 0.22))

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
        f_stroke(218.0)
        + stroke(_line((0, X - 0.5 * wh), (325, X - 0.5 * wh)))
        + stroke(_line((325, X), (325, 0)), "flat", "flat")
        + soft_dot(325, dot_y, dot_d, aspect=1.0)
    )
    reg(fit_glyph("f_i", None, c_fi, SB * 0.65, SB * 1.15))

    c_fl = (
        f_stroke(222.0)
        + stroke(_line((0, X - 0.5 * wh), (235, X - 0.5 * wh)))
        + build_l_stem(325.0)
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
    digit_contours.append(superellipse_ring(d0_rx, DH * 0.5, d0_rx, DH * 0.5 + OV, wv * 0.96, wh * 0.96, 2.38, 2.28))
    # 1 (clean straight stem + tucked angled flag — zero top apex bump!)
    f1_dx, f1_dy = 153.0, 84.0
    f1_half = 0.46 * math.hypot(wv * f1_dy, wh * f1_dx) / f1_dx      # vertical half thickness of the flag
    f1_y = DH - f1_half + 0.5 * wv * f1_dy / f1_dx                     # flag centre on the stem axis
    c_one = (
        stroke(_line((195, DH), (195, 0)))
        + stroke(_line((195 - f1_dx, f1_y - f1_dy), (196 - 0.5 * wv, f1_y - 0.5 * wv * f1_dy / f1_dx)), "vert", "vert", w_scale=0.92)
    )
    c_one_tnum = c_one + stroke(_line((42, 0.5 * wh), (348, 0.5 * wh)), "flat", "flat", w_scale=0.92)
    digit_contours.append(c_one)
    # 2 (dead-flat 'horiz' diagonal foot on y=0 + tucked horizontal bottom bar — zero step or overhang!)
    d2_xd = 68.0
    d_top = DH + OV - 0.5 * wh
    d_bot = -OV + 0.5 * wh
    digit_contours.append(
        stroke(cubic_chain([
            ((40, d_top - 114), (72, d_top - 37), (134, d_top), (212, d_top)),
            ((212, d_top), (322, d_top), (392, DH - 84), (392, DH - 192)),
            ((392, DH - 192), (392, 426), (352, 366), (306, 306)),
            ((306, 306), (254, 238), (146, 110), (d2_xd, 0.0)),
        ]), "flat", "horiz")
        + stroke(_line((d2_xd + 36.0, 0.5 * wh), (425, 0.5 * wh)), "flat", "flat")
    )
    # 3 (G1-smooth upper/lower bowls with exact horizontal/vertical extrema — zero corners or spurs!)
    d3_top = DH + OV - 0.5 * wh
    d3_bot = -OV + 0.5 * wh
    d3_mid = DH * 0.51
    digit_contours.append(stroke(cubic_chain([
        ((44, d3_top - 57), (86, d3_top - 14), (146, d3_top), (216, d3_top)),
        ((216, d3_top), (328, d3_top), (396, DH - 64), (396, DH * 0.74)),
        ((396, DH * 0.74), (396, d3_mid + 36), (324, d3_mid), (172, d3_mid)),
    ]), "pillow", "pillow") + stroke(cubic_chain([
        ((185, d3_mid), (338, d3_mid), (424, d3_mid - 38), (424, 198)),
        ((424, 198), (424, 64), (328, d3_bot), (206, d3_bot)),
        ((206, d3_bot), (136, d3_bot), (76, d3_bot + 14), (34, d3_bot + 57)),
    ]), "flat", "pillow"))
    # 4 (tuck diagonal top cleanly flush inside vertical stem right edge!)
    digit_contours.append(
        slant(374, DH, -22, 210 - 0.5 * wh)
        + stroke(_line((44, 210), (440, 210)))
        + stroke(_line((330, DH), (330, 0)))
    )
    # 5 (clean 'horiz'-cut left stem + tucked belly join — zero left-waist notch!)
    d5_y = 345.0 + 0.5 * wh
    digit_contours.append(
        stroke(fillet_polyline([(398, DH - 0.5 * wh), (78, DH - 0.5 * wh), (60, 345)], 0), "flat", "horiz", join="miter")
        + stroke(cubic_chain([
            ((54 + 0.5 * wv, d5_y), (92 + 0.5 * wv, d5_y), (164, d5_y + 18), (206, d5_y + 18)),
            ((206, d5_y + 18), (326, d5_y + 18), (404, 332), (404, 218)),
            ((404, 218), (404, 92), (318, d_bot), (194, d_bot)),
            ((194, d_bot), (128, d_bot), (76, d_bot + 14), (36, d_bot + 57)),
        ]), "flat", "flat")
    )
    # 6 (tucked inner tail — zero spur!)
    def six_path(rot: bool = False):
        pts = [
            ((358, d_top - 57), (316, d_top - 14), (276, d_top), (228, d_top)),
            ((228, d_top), (88, d_top), (20, 540), (20, 326)),
            ((20, 326), (20, 112), (92, d_bot), (210, d_bot)),
            ((210, d_bot), (324, d_bot), (396, 98), (396, 222)),
            ((396, 222), (396, 352), (322, 430), (214, 430)),
            ((214, 430), (134, 430), (66, 390), (28, 312)),
        ]
        if rot:  # 9 is the 6 turned half a circle about the digit centre
            pts = [tuple((416.0 - x, DH - y) for x, y in seg) for seg in pts]
        return stroke(cubic_chain(pts), "flat", "flat", prof=[1.0, 1.0, 1.0, 1.0, 1.0, 0.92, 0.80])

    digit_contours.append(six_path())
    # 7
    digit_contours.append(
        stroke(_line((12, DH - 0.5 * wh), (372, DH - 0.5 * wh)))
        + slant(450, DH, 88, 0)
    )
    # 8 (taut superellipse tension + open SemiBold counters)
    d8_cx = 222.0 + sb_ring
    digit_contours.append(
        superellipse_ring(d8_cx, DH * 0.74, 192.0 + sb_ring * 0.85, DH * 0.275, wv * 0.88, wh * 0.86, 2.34, 2.24)
        + superellipse_ring(d8_cx, DH * 0.255, 222.0 + sb_ring, DH * 0.275, wv * 0.92, wh * 0.88, 2.34, 2.24)
    )
    # 9 (exact half-turn of 6)
    digit_contours.append(six_path(rot=True))

    for idx, (dname, dc_list) in enumerate(zip(digit_names, digit_contours)):
        reg(fit_glyph(dname, ord(str(idx)), dc_list, SB * 0.95))
        tnum_c = c_one_tnum if dname == "one" else dc_list
        reg(fit_glyph(f"{dname}.tnum", None, tnum_c, SB, fixed_width=600.0))

    # ------------------------------------------------------------------
    # PUNCTUATION & EXTENDED DATING APP UI SYMBOLS
    # ------------------------------------------------------------------
    # period .
    reg(fit_glyph("period", ord("."), soft_dot(0, 52, wv * 1.24), SB * 1.15))
    # comma ,
    c_comma = soft_dot(40, 56, wv * 1.18) + stroke(cubic_chain([((74, 52), (76, -12), (52, -74), (10, -118))]), "flat", "flat", w_scale=0.60, prof=[1.0, 0.76])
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
            ((25, H + OV - 0.5 * wh - 100), (60, H + OV - 0.5 * wh - 21), (112, H + OV - 0.5 * wh), (182, H + OV - 0.5 * wh)),
            ((182, H + OV - 0.5 * wh), (284, H + OV - 0.5 * wh), (348, H - 84), (348, H - 172)),
            ((348, H - 172), (348, 452), (300, 404), (252, 362)),
            ((252, 362), (208, 324), (185, 292), (185, 225)),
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

    c_ql = soft_dot(40, H - 168, wv * 1.02) + stroke(cubic_chain([((6, H - 163), (2, H - 96), (24, H - 44), (66, H - 18))]), "flat", "flat", w_scale=0.54, prof=[1.0, 0.76])
    c_qr = soft_dot(40, H - 43, wv * 1.02) + stroke(cubic_chain([((74, H - 48), (78, H - 115), (56, H - 167), (14, H - 193))]), "flat", "flat", w_scale=0.54, prof=[1.0, 0.76])
    reg(fit_glyph("quoteleft", 0x2018, c_ql, SB * 0.95))
    reg(fit_glyph("quoteright", 0x2019, c_qr, SB * 0.95))
    reg(fit_glyph("quotedblleft", 0x201C, c_ql + translate_contours(c_ql, 145, 0), SB * 0.9))
    reg(fit_glyph("quotedblright", 0x201D, c_qr + translate_contours(c_qr, 145, 0), SB * 0.9))
    reg(fit_glyph("grave", ord("`"), stroke(_line((0, H - 30), (110, H - 140)), w_scale=0.8), SB * 1.1))

    # brackets ( ) [ ] { } < >
    reg(fit_glyph("parenleft", ord("("), stroke(cubic_chain([((165, ASC - 10), (45, 560), (45, 80), (165, -145))]), w_scale=0.9), SB * 0.9, SB * 0.7))
    reg(fit_glyph("parenright", ord(")"), stroke(cubic_chain([((0, ASC - 10), (120, 560), (120, 80), (0, -145))]), w_scale=0.9), SB * 0.7, SB * 0.9))
    reg(fit_glyph("bracketleft", ord("["), stroke(fillet_polyline([(165, ASC - 15), (0, ASC - 15), (0, -145), (165, -145)], 0), w_scale=0.88, join="miter"), SB * 1.0, SB * 0.7))
    reg(fit_glyph("bracketright", ord("]"), stroke(fillet_polyline([(0, ASC - 15), (165, ASC - 15), (165, -145), (0, -145)], 0), w_scale=0.88, join="miter"), SB * 0.7, SB * 1.0))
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
    reg(fit_glyph("less", ord("<"), stroke(fillet_polyline([(355, 505), (25, 290), (355, 75)], 0), w_scale=0.92, join="miter"), SB * 0.95))
    reg(fit_glyph("greater", ord(">"), stroke(fillet_polyline([(25, 505), (355, 290), (25, 75)], 0), w_scale=0.92, join="miter"), SB * 0.95))

    # math & operators + = * / \ | ^ ~ ×
    reg(fit_glyph("plus", ord("+"), stroke(_line((0, 290), (380, 290)), w_scale=0.92) + stroke(_line((190, 480), (190, 100)), w_scale=0.92), SB * 0.95))
    reg(fit_glyph("equal", ord("="), stroke(_line((0, 385), (380, 385)), w_scale=0.92) + stroke(_line((0, 195), (380, 195)), w_scale=0.92), SB * 0.95))
    reg(fit_glyph("multiply", 0x00D7, stroke(_line((35, 445), (345, 135)), w_scale=0.9) + stroke(_line((345, 445), (35, 135)), w_scale=0.9), SB * 0.95))
    reg(fit_glyph("slash", ord("/"), stroke(_line((285, ASC - 20), (0, -90)), "horiz", "horiz", w_scale=0.9), SB * 0.75))
    reg(fit_glyph("backslash", ord("\\"), stroke(_line((0, ASC - 20), (285, -90)), "horiz", "horiz", w_scale=0.9), SB * 0.75))
    reg(fit_glyph("bar", ord("|"), stroke(_line((0, ASC - 10), (0, -140)), w_scale=0.85), SB * 1.4))
    reg(fit_glyph("asciicircum", ord("^"), stroke(fillet_polyline([(0, 445), (165, H - 52), (330, 445)], 0), w_scale=0.88, join="miter"), SB * 0.9))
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

    pct_r = 125.0 + sb_ring * 0.55
    c_pct = (
        superellipse_ring(145, 555, pct_r, 138, wv * 0.70, wh * 0.70, 2.2, 2.1)
        + superellipse_ring(495 + sb_ring, 155, pct_r, 138, wv * 0.70, wh * 0.70, 2.2, 2.1)
        + stroke(_line((485 + sb_ring, H - 20), (155, 20)), w_scale=0.80)
    )
    reg(fit_glyph("percent", ord("%"), c_pct, SB * 0.8))

    # & (clean open lower-right crossing foot!)
    c_amp = stroke(cubic_chain([
        ((508, 22), (382, 148), (195, 340), (145, 458)),
        ((145, 458), (104, 560), (150, H - 10), (244, H - 10)),
        ((244, H - 10), (336, H - 10), (368, 565), (305, 472)),
        ((305, 472), (240, 380), (45, 290), (45, 154)),
        ((45, 154), (45, 54), (116, -OV + 0.5 * wh), (218, -OV + 0.5 * wh)),
        ((218, -OV + 0.5 * wh), (338, -OV + 0.5 * wh), (430, 144), (484, 292)),
    ]), w_scale=0.90)
    reg(fit_glyph("ampersand", ord("&"), c_amp, SB * 0.85))

    # @ (tucked round top-right stem start + generous bottom-right turn — ZERO square corners in Reg & SB!)
    at_r = 152.0 + sb_ring * 0.4
    at_sx = 365.0 + at_r - 0.36 * wv
    at_rx = 708.0 + sb_ring * 1.15
    c_at = (
        superellipse_ring(365, 350, at_r, 174, wv * 0.72, wh * 0.72, 2.2, 2.1)
        + stroke(cubic_chain([
            ((at_sx, 352), (at_sx, 326), (at_sx, 300), (at_sx, 275)),
            ((at_sx, 275), (at_sx, 206), (at_sx + 46, 174), (600, 174)),
            ((600, 174), (668, 174), (at_rx, 242), (at_rx, 380)),
            ((at_rx, 380), (at_rx, 585), (562, H - 12), (370, H - 12)),
            ((370, H - 12), (155, H - 12), (35, 555), (35, 355)),
            ((35, 355), (35, 115), (175, -42), (385, -42)),
            ((385, -42), (485, -42), (565, -14), (620, 24)),
        ]), "flat", "pillow", w_scale=0.72)
    )
    reg(fit_glyph("at", ord("@"), c_at, SB * 0.85))

    c_euro = (
        stroke(_arc_superellipse(315, H * 0.5, 245, H * 0.5 + OV - 0.5 * wh, 40, 320, exp=2.38, n=40), w_scale=0.95)
        + stroke(_line((0, H * 0.58), (385, H * 0.58)), w_scale=0.8)
        + stroke(_line((0, H * 0.40), (355, H * 0.40)), w_scale=0.8)
    )
    reg(fit_glyph("Euro", 0x20AC, c_euro, SB * 0.85))

    # Controlled SemiBold scaling on bullet & ellipsis (anchored cleanly on baseline, wide pitch!)
    bul_d = 176.0 if S.wght == 400 else 202.0
    reg(fit_glyph("bullet", 0x2022, soft_dot(0, 305, bul_d), SB * 1.3))
    ell_d = 108.0 if S.wght == 400 else 124.0
    ell_pitch = 224.0 if S.wght == 400 else 252.0
    ell_y = 0.5 * ell_d + 2.0
    reg(fit_glyph(
        "ellipsis", 0x2026,
        soft_dot(0, ell_y, ell_d) + soft_dot(ell_pitch, ell_y, ell_d) + soft_dot(2 * ell_pitch, ell_y, ell_d),
        SB * 1.0,
    ))

    # Non-breaking hyphen ‑ U+2011 & Minus − U+2212
    reg(fit_glyph("nbhyphen", 0x2011, stroke(_line((0, 280), (240, 280))), SB * 0.95))
    reg(fit_glyph("minus", 0x2212, stroke(_line((0, 280), (360, 280))), SB * 0.95))

    # Middle dot · U+00B7 & Degree ° U+00B0
    reg(fit_glyph("periodcentered", 0x00B7, soft_dot(0, 305, wv * 1.15), SB * 1.25))
    reg(fit_glyph("degree", 0x00B0, superellipse_ring(135, H - 125, 118, 118, wv * 0.58, wh * 0.58, 2.1, 2.0), SB * 0.85))

    # Currency £ U+00A3 & ¥ U+00A5
    c_sterling = (
        stroke(cubic_chain([
            ((360, H - 108), (328, H - 36), (286, H + OV - 0.5 * wh), (232, H + OV - 0.5 * wh)),
            ((232, H + OV - 0.5 * wh), (142, H + OV - 0.5 * wh), (99, H - 96), (99, H - 210)),
            ((99, H - 210), (99, 390), (99, 270), (99, 160)),
            ((99, 160), (99, 78), (62, 0.5 * wh), (12, 0.5 * wh)),
        ]), "pillow", "flat", w_scale=0.94)
        + stroke(_line((12, 0.5 * wh), (395, 0.5 * wh)), "flat", "pillow", w_scale=0.94)
        + stroke(_line((25, H * 0.48), (318, H * 0.48)), w_scale=0.80)
    )
    reg(fit_glyph("sterling", 0x00A3, c_sterling, SB * 0.85))
    c_yen = (
        stroke(_line((0, H), (220, 345)), "horiz", "flat", w_scale=0.94)
        + stroke(_line((440, H), (220, 345)), "horiz", "flat", w_scale=0.94)
        + stroke(_line((220, 365), (220, cv)), "flat", "pillow", w_scale=0.94)
        + stroke(_line((48, 305), (392, 305)), w_scale=0.78)
        + stroke(_line((48, 185), (392, 185)), w_scale=0.78)
    )
    reg(fit_glyph("yen", 0x00A5, c_yen, SB * 0.55))

    # Legal symbols © U+00A9, ® U+00AE, ™ U+2122
    c_copy = (
        superellipse_ring(285, H * 0.5, 275, 275, wv * 0.54, wh * 0.54, 2.1, 2.0)
        + stroke(_arc_superellipse(295, H * 0.5, 118, 128, 46, 314, exp=2.2, n=28), w_scale=0.62)
    )
    reg(fit_glyph("copyright", 0x00A9, c_copy, SB * 0.85))
    c_reg_sym = (
        superellipse_ring(285, H * 0.5, 275, 275, wv * 0.54, wh * 0.54, 2.1, 2.0)
        + stroke(_line((212, 232), (212, 488)), w_scale=0.58)
        + stroke(cubic_chain([
            ((212, 482), (310, 482), (362, 462), (362, 412)),
            ((362, 412), (362, 362), (310, 344), (212, 344)),
        ]), "flat", "flat", w_scale=0.56)
        + stroke(_line((292, 344), (366, 232)), "flat", "pillow", w_scale=0.58)
    )
    reg(fit_glyph("registered", 0x00AE, c_reg_sym, SB * 0.85))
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
    hsx = 1.0 if S.wght == 400 else 1.035
    heart_c = scale_contours([closed_cubic_contour([
        ((300, 38), (110, 175), (25, 315), (25, 455)),
        ((25, 455), (25, 610), (148, 675), (242, 622)),
        ((242, 622), (275, 602), (292, 568), (300, 540)),
        ((300, 540), (308, 568), (325, 602), (358, 622)),
        ((358, 622), (452, 675), (575, 610), (575, 455)),
        ((575, 455), (575, 315), (490, 175), (300, 38)),
    ], ccw=True)], hsx, 1.0, ox=300.0, oy=350.0)
    reg(fit_glyph("heart_ui", 0x2665, heart_c, SB * 0.9))
    reg(fit_glyph("heavyheart", 0x2764, heart_c, SB * 0.9))

    # 5-point soft UI star ★ U+2605 (exact 10-vertex polygon contour!)
    star_verts = []
    for k in range(10):
        ang = math.radians(90.0 + k * 36.0)
        r_s = 285.0 if k % 2 == 0 else 118.0
        star_verts.append((300.0 + r_s * math.cos(ang), 340.0 + r_s * math.sin(ang)))
    star_c = [polygon_contour(star_verts, ccw=True)]
    reg(fit_glyph("blackstar", 0x2605, star_c, SB * 0.8))

    # ------------------------------------------------------------------
    # LATIN-1 ACCENTED CHARACTERS (Western European coverage: À-ÿ, ß)
    # ------------------------------------------------------------------
    def _accent_contours(kind: str, cx: float, base_top: float) -> List[Contour]:
        y0 = base_top + 62.0
        aw = S.l_stem * 0.72
        ah = S.l_bar * 0.72
        if kind == "acute":
            return expand_stroke(_line((cx - 32, y0), (cx + 46, y0 + 112)), aw, ah, "horiz", "horiz")
        if kind == "grave":
            return expand_stroke(_line((cx + 32, y0), (cx - 46, y0 + 112)), aw, ah, "horiz", "horiz")
        if kind == "circumflex":
            pts = fillet_polyline([(cx - 88, y0), (cx, y0 + 92), (cx + 88, y0)], 0)
            return expand_stroke(pts, aw * 0.95, ah * 0.95, "horiz", "horiz", join="miter")
        if kind == "dieresis":
            d_dia = S.l_stem * (0.98 if S.wght == 400 else 0.88)
            return soft_dot(cx - 84, y0 + 48, d_dia, aspect=1.0) + soft_dot(cx + 84, y0 + 48, d_dia, aspect=1.0)
        if kind == "tilde":
            pts = cubic_chain([
                ((cx - 108, y0 + 26), (cx - 62, y0 + 96), (cx - 14, y0 + 82), (cx, y0 + 54)),
                ((cx, y0 + 54), (cx + 14, y0 + 26), (cx + 62, y0 + 12), (cx + 108, y0 + 82)),
            ])
            return expand_stroke(pts, aw * 0.88, ah * 0.88, "flat", "flat")
        if kind == "cedilla":
            pts = cubic_chain([
                ((cx, 6), (cx + 12, -32), (cx + 44, -52), (cx + 44, -92)),
                ((cx + 44, -92), (cx + 44, -138), (cx - 4, -158), (cx - 54, -142)),
            ])
            return expand_stroke(pts, aw * 0.80, ah * 0.80, "flat", "flat")
        if kind == "ring":
            r_out = 72.0 + (6.0 if S.wght > 400 else 0.0)
            rw = aw * 0.56
            return superellipse_ring(cx, y0 + 62.0, r_out, r_out, rw, rw, 2.05, 2.0)
        return []

    # Dotless i (for í ì î ï) — already scaled
    c_dotless_i = scale_contours(stroke(_line((0, X - cv), (0, cv))), SX, SY)
    glyphs["dotlessi"] = fit_glyph("dotlessi", 0x0131, c_dotless_i, SB * SX * 1.15)

    accent_specs = [
        ("Agrave", 0x00C0, "A", "grave"), ("Aacute", 0x00C1, "A", "acute"),
        ("Acircumflex", 0x00C2, "A", "circumflex"), ("Atilde", 0x00C3, "A", "tilde"),
        ("Adieresis", 0x00C4, "A", "dieresis"), ("Aring", 0x00C5, "A", "ring"),
        ("Ccedilla", 0x00C7, "C", "cedilla"),
        ("Egrave", 0x00C8, "E", "grave"), ("Eacute", 0x00C9, "E", "acute"),
        ("Ecircumflex", 0x00CA, "E", "circumflex"), ("Edieresis", 0x00CB, "E", "dieresis"),
        ("Igrave", 0x00CC, "I", "grave"), ("Iacute", 0x00CD, "I", "acute"),
        ("Icircumflex", 0x00CE, "I", "circumflex"), ("Idieresis", 0x00CF, "I", "dieresis"),
        ("Ntilde", 0x00D1, "N", "tilde"),
        ("Ograve", 0x00D2, "O", "grave"), ("Oacute", 0x00D3, "O", "acute"),
        ("Ocircumflex", 0x00D4, "O", "circumflex"), ("Otilde", 0x00D5, "O", "tilde"),
        ("Odieresis", 0x00D6, "O", "dieresis"),
        ("Ugrave", 0x00D9, "U", "grave"), ("Uacute", 0x00DA, "U", "acute"),
        ("Ucircumflex", 0x00DB, "U", "circumflex"), ("Udieresis", 0x00DC, "U", "dieresis"),
        ("agrave", 0x00E0, "a", "grave"), ("aacute", 0x00E1, "a", "acute"),
        ("acircumflex", 0x00E2, "a", "circumflex"), ("atilde", 0x00E3, "a", "tilde"),
        ("adieresis", 0x00E4, "a", "dieresis"), ("aring", 0x00E5, "a", "ring"),
        ("ccedilla", 0x00E7, "c", "cedilla"),
        ("egrave", 0x00E8, "e", "grave"),
        ("ecircumflex", 0x00EA, "e", "circumflex"), ("edieresis", 0x00EB, "e", "dieresis"),
        ("igrave", 0x00EC, "dotlessi", "grave"), ("iacute", 0x00ED, "dotlessi", "acute"),
        ("icircumflex", 0x00EE, "dotlessi", "circumflex"), ("idieresis", 0x00EF, "dotlessi", "dieresis"),
        ("ntilde", 0x00F1, "n", "tilde"),
        ("ograve", 0x00F2, "o", "grave"), ("oacute", 0x00F3, "o", "acute"),
        ("ocircumflex", 0x00F4, "o", "circumflex"), ("otilde", 0x00F5, "o", "tilde"),
        ("odieresis", 0x00F6, "o", "dieresis"),
        ("ugrave", 0x00F9, "u", "grave"), ("uacute", 0x00FA, "u", "acute"),
        ("ucircumflex", 0x00FB, "u", "circumflex"), ("udieresis", 0x00FC, "u", "dieresis"),
    ]
    for gname, uni, base_name, acc_kind in accent_specs:
        base_g = glyphs[base_name]
        bx0, _, bx1, by1 = contours_bbox(base_g.contours)
        cx = 0.5 * (bx0 + bx1)
        top_ref = min(by1, 725.0) if base_name[0].isupper() else 538.0
        acc_c = _accent_contours(acc_kind, cx, top_ref)
        glyphs[gname] = GlyphData(gname, uni, base_g.width, base_g.contours + acc_c)

    # Nordic Ø U+00D8 & ø U+00F8 (clean diagonal slash across O / o)
    for gname, uni, base_name, pad_x, pad_y in [
        ("Oslash", 0x00D8, "O", 22.0, 28.0),
        ("oslash", 0x00F8, "o", 18.0, 24.0),
    ]:
        bg = glyphs[base_name]
        bx0, by0, bx1, by1 = contours_bbox(bg.contours)
        slash = expand_stroke(
            _line((bx0 - pad_x, by0 - pad_y), (bx1 + pad_x, by1 + pad_y)),
            S.l_stem * 0.72, S.l_bar * 0.72, "horiz", "horiz",
        )
        glyphs[gname] = GlyphData(gname, uni, bg.width, bg.contours + slash)

    # Nordic/Latin Æ U+00C6 & æ U+00E6
    ae_mid = 395.0
    c_AE = (
        stroke(_line((25, 0), (ae_mid - 4, H)), "horiz", "horiz")
        + stroke(_line((110, 228), (ae_mid, 228)), "flat", "flat")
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
        ]))
        + stroke(cubic_chain([
            ((ae_j, 286), (295, 308), (210, 310), (156, 302)),
            ((156, 302), (56, 286), (20, 226), (20, 152)),
            ((20, 152), (20, 62), (90, ae_bot), (186, ae_bot)),
            ((186, ae_bot), (274, ae_bot), (336, 48), (ae_j, 145)),
        ]), "flat", "flat", prof=[0.88, 1.0, 1.0, 1.0, 0.85])
        + stroke(concat_paths(
            _line((e2_cx + e2_rx, e2_rbot), (e2_cx + e2_rx, X * 0.5)),
            _arc_superellipse(e2_cx, X * 0.5, e2_rx, e2_ry, 0, 326, exp=2.38),
        ), "flat", "flat")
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
