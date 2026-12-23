"""
Aun Sans (อุ่น แซนส์) — Elegant Soft-Rounded Loopless Thai (ไม่มีหัว) v0.4

Refined for maximum native readability AND romantic editorial elegance:
  - Poised, graceful vertical proportions (standard width ~360-375u on 565u body,
    matching MiSans Thai / Sukhumvit / Noto Sans Thai rhythm)
  - Refined 15% humanist stroke modulation (vertical 78u / horizontal 66u Regular)
  - Authentic, unmistakable Thai vowels & tone marks:
      * ้ (maiTho): sleek arched sweep with graceful rising right tail
      * ๊ (maiTri): crisp compact twin-wave + tail
      * ั (maiHanAkat), ็ (maiTaikhu), ์ (thanthakhat): delicate authentic strokes
      * ิ ี ึ ื & ุ ู: crisp, balanced proportions
      * เ แ โ ใ ไ: clean straight vertical stems without clunky bottom feet
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np

from engine import (
    Contour,
    GlyphData,
    StyleParams,
    cap_ext,
    concat_paths,
    contours_bbox,
    cubic_chain,
    expand_stroke,
    fillet_polyline,
    fit_glyph,
    fit_mark,
    line_path,
    scale_contours,
    soft_dot,
    superellipse_arc_path,
    superellipse_ring,
    translate_contours,
)


def _line(p0: Tuple[float, float], p1: Tuple[float, float], n: int = 8):
    return line_path(p0, p1)


def build_thai_glyphs(S: StyleParams) -> Dict[str, GlyphData]:
    glyphs: Dict[str, GlyphData] = {}

    # Formal MiSansTH proportions: compiled Thai body = 570u (exact MiSansTH 570u vs Latin x-height 530u!)
    # with wide open formal counters (TH_SX = 1.13) and exact Latin-matched vertical stems (~85u Reg / ~122u SB)!
    TH_SX = 1.13
    TH_SY = 1.009
    CIRC_X = TH_SX / TH_SY

    wv = S.t_stem / CIRC_X  # pre-scale vertical stem so compiled vertical stem == S.t_stem * TH_SY
    wh = S.t_bar            # compiled horizontal bar == S.t_bar * TH_SY
    cv = cap_ext(wv, "flat")
    B = S.t_body_h         # 565u Thai body height (compiled ~585u)
    ASC = S.asc_h          # 760u tall tails (ป ฝ ฟ ฬ โ ใ ไ)
    DESC = S.desc_h        # -240u descending tails (ฎ ฏ ฤ ฦ)
    SB = S.sb_thai         # 66u Reg / 62u SB -> compiled 74.6u / 70.1u (exact MiSansTH rhythm!)

    def stroke(pts, cap0="flat", cap1="flat", w_scale=1.0, prof=None, closed=False):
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
        )

    def base_anchors(
        contours: List[Contour],
        top_right_inset: Optional[float] = None,
        bottom_ratio: float = 0.76,
        bottom_y: float = -20.0,
        top_y: float = 588.0,
    ) -> Dict[str, Tuple[float, float]]:
        """
        Compute Thai GPOS anchors.
        Standard Thai typography right-justifies ALL above-marks (ิ ี ึ ื ั ํ ็ ์ ่ ้ ๊ ๋)
        against the consonant's right vertical stem (`x1 - 0.58 * wv`).
        Pass a larger `top_right_inset` for tall-ascender (ป ฝ ฟ ฬ) or right-tail
        (ช ซ ศ ส ฮ) consonants so marks right-justify cleanly left of the tail.
        """
        x0, _, x1, _ = contours_bbox(contours)
        w = x1 - x0
        inset = (0.58 * wv) if top_right_inset is None else top_right_inset
        return {
            "top": (x1 - inset, top_y),
            "bottom": (x0 + bottom_ratio * w, bottom_y),
        }

    def reg(g: GlyphData) -> None:
        glyphs[g.name] = GlyphData(
            g.name,
            g.unicode,
            round(g.width * TH_SX) if g.width else 0.0,
            scale_contours(g.contours, TH_SX, TH_SY, ox=0.0, oy=0.0) if g.contours else [],
            anchors={k: (round(vx * TH_SX, 1), round(vy * TH_SY, 1)) for k, (vx, vy) in g.anchors.items()},
        )

    def reg_base(
        name: str,
        uni: Optional[int],
        c: List[Contour],
        lsb=None,
        rsb=None,
        top_right_inset=None,
        bottom_ratio=0.76,
        bottom_y=-20.0,
        top_y=588.0,
    ):
        l = SB if lsb is None else lsb
        r = l if rsb is None else rsb
        anc = base_anchors(c, top_right_inset=top_right_inset, bottom_ratio=bottom_ratio, bottom_y=bottom_y, top_y=top_y)
        reg(fit_glyph(name, uni, c, l, r, anchors=anc))

    # ------------------------------------------------------------------
    # Reusable Poised Loopless Thai Families (Standard width ~355-375u)
    # ------------------------------------------------------------------

    # 1) ก-family arch (harmonized top shoulder directly with Latin 'n' & exp=2.38 arch tension!)
    def ko_arch(
        x0: float = 40.0,
        x1: float = 392.0,
        left_bottom: Optional[float] = None,
        right_bottom: Optional[float] = None,
        cap_lb: str = "flat",
        cap_rb: str = "flat",
    ) -> List[Contour]:
        lb = cv if left_bottom is None else left_bottom
        rb = cv if right_bottom is None else right_bottom
        w = x1 - x0
        top_y = B + 6.0 - 0.45 * wh
        pts = cubic_chain([
            ((x0, lb), (x0, lb + 90), (x0, 250), (x0, 322)),
            ((x0, 322), (x0, 348), (x0 + 28, 366), (x0 + 52, 378)),
            ((x0 + 52, 378), (x0 + 22, 394), (x0 - 8, 412), (x0 - 18, 426)),
            ((x0 - 18, 426), (x0 + 18, 508), (x0 + 74, top_y), (x0 + 0.50 * w, top_y)),
            ((x0 + 0.50 * w, top_y), (x1 - 58, top_y), (x1, 514), (x1, 344)),
            ((x1, 344), (x1, 240), (x1, 120), (x1, rb)),
        ])
        return stroke(pts, cap_lb, cap_rb)

    # 2) ข / ฃ / ช / ซ family (unified smooth curved cup base across ข ฃ ช ซ + taut architectural tail!)
    def kho_khai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        if not tail:
            lx = 50.0
            rx = 342.0 if notched else 322.0
            mid = 0.5 * (lx + rx)
            yb = 0.46 * wh
            base_segs = [
                ((lx, 272), (lx, 94), (lx + 36, yb), (mid, yb)),
                ((mid, yb), (rx - 34, yb), (rx, 88), (rx, 272)),
                ((rx, 272), (rx, 380), (rx, 475), (rx, B - cv)),
            ]
            if not notched:
                segs = [
                    ((42, B - 22), (92, B - 0.34 * wh), (142, B - 28), (136, 472)),
                    ((136, 472), (128, 412), (lx, 365), (lx, 272)),
                ] + base_segs
                return stroke(cubic_chain(segs), "flat", "flat")
            else:
                segs = [
                    ((24, B - 30), (52, B - 0.34 * wh), (86, B - 0.34 * wh), (108, B - 84)),
                    ((108, B - 84), (132, B - 0.34 * wh), (168, B - 0.34 * wh), (166, 484)),
                    ((166, 484), (156, 418), (lx, 368), (lx, 272)),
                ] + base_segs
                return stroke(cubic_chain(segs), "flat", "flat", prof=[0.95, 0.78, 0.96, 1.0, 1.0, 1.0, 1.0])
        else:
            # Crisp high upper-left shoulder + taut squircle cup + clean formal rising tail!
            lx = 56.0
            rx = 344.0
            if not notched:
                pts = cubic_chain([
                    ((44, B - 32), (82, B - 0.34 * wh), (138, B - 28), (130, 492)),
                    ((130, 492), (120, 428), (lx, 378), (lx, 272)),
                ])
            else:
                rx_so = 366.0
                pts = cubic_chain([
                    ((16, B - 28), (44, B - 0.34 * wh), (84, B - 0.34 * wh), (114, B - 142)),
                    ((114, B - 142), (146, B - 0.34 * wh), (196, B - 0.34 * wh), (194, 476)),
                    ((194, 476), (180, 412), (lx + 10, 376), (lx, 260)),
                ])
                return stroke(pts, "flat", "flat", prof=[0.94, 0.66, 0.94, 0.98]) + stroke(cubic_chain([
                    ((lx, 272), (lx, 94), (lx + 36, 0.46 * wh), (0.5 * (lx + rx_so), 0.46 * wh)),
                    ((0.5 * (lx + rx_so), 0.46 * wh), (rx_so - 34, 0.46 * wh), (rx_so, 88), (rx_so, 272)),
                ]), "flat", "flat") + stroke(cubic_chain([
                    ((rx_so, 260), (rx_so, 410), (rx_so - 24, 468), (rx_so - 24, 490)),
                    ((rx_so - 24, 490), (rx_so - 2, B - 12), (rx_so + 50, B + 26), (rx_so + 84, B + 44)),
                ]), "flat", "flat")
            cup = cubic_chain([
                ((lx, 272), (lx, 94), (lx + 36, 0.46 * wh), (0.5 * (lx + rx), 0.46 * wh)),
                ((0.5 * (lx + rx), 0.46 * wh), (rx - 34, 0.46 * wh), (rx, 88), (rx, 272)),
            ])
            tail_pts = cubic_chain([
                ((rx, 260), (rx, 410), (rx - 24, 468), (rx - 24, 490)),
                ((rx - 24, 490), (rx - 2, B - 12), (rx + 50, B + 26), (rx + 84, B + 44)),
            ])
            return stroke(pts, "flat", "flat") + stroke(cup, "flat", "flat") + stroke(tail_pts, "flat", "flat")

    # 3) ค / ฅ / ศ family (exact Latin 'n'/superellipse dome + straight vertical lower stems!)
    def kho_khwai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        lx = 42.0
        rx = 392.0
        top_y = B + 6.0 - 0.45 * wh
        if not notched:
            dome = cubic_chain([
                ((lx, 0), (lx, 120), (lx, 240), (lx, 344)),
                ((lx, 344), (lx, 492), (lx + 66, top_y), (0.5 * (lx + rx), top_y)),
                ((0.5 * (lx + rx), top_y), (rx - 66, top_y), (rx, 492), (rx, 344)),
                ((rx, 344), (rx, 240), (rx, 120), (rx, 0)),
            ])
        else:
            mid = 0.5 * (lx + rx)
            dome = cubic_chain([
                ((lx, 0), (lx, 120), (lx, 240), (lx, 344)),
                ((lx, 344), (lx, 492), (lx + 52, top_y), (mid - 42, top_y)),
                ((mid - 42, top_y), (mid - 16, top_y), (mid - 6, B - 60), (mid, B - 96)),
                ((mid, B - 96), (mid + 6, B - 60), (mid + 16, top_y), (mid + 42, top_y)),
                ((mid + 42, top_y), (rx - 52, top_y), (rx, 492), (rx, 344)),
                ((rx, 344), (rx, 240), (rx, 120), (rx, 0)),
            ])
        # Crisp high taut MiSansTH inner notch on ค/ฅ/ศ (zero dangling calligraphic comma!)
        inner_ear = stroke(cubic_chain([
            ((lx, 268), (lx + 36, 332), (lx + 104, 344), (lx + 148, 304)),
        ]), "flat", "flat", w_scale=0.86)
        c = stroke(dome) + inner_ear
        if tail:
            c += stroke(cubic_chain([
                ((rx - 34, B - 54), (rx + 10, B + 6), (rx + 56, B + 56), (rx + 102, B + 94)),
            ]), "flat", "flat", w_scale=0.84)
        return c

    # 4) ด / ต family (smooth round inner bowl harmonized with Latin 'd' + crisp deep notch on ต!)
    def do_dek_body(notched: bool = False) -> List[Contour]:
        lx = 40.0
        rx = 402.0
        bowl = stroke(cubic_chain([
            ((lx + 6, 206), (lx + 52, 250), (lx + 152, 248), (lx + 180, 178)),
            ((lx + 180, 178), (lx + 194, 128), (lx + 182, 54), (lx + 138, 16)),
            ((lx + 138, 16), (lx + 96, 0.46 * wh), (lx + 36, 16), (lx + 6, 68)),
        ]), "flat", "flat", w_scale=0.84)
        if not notched:
            dome = cubic_chain([
                ((lx + 6, cv + 16), (lx + 6, 130), (lx + 6, 240), (lx + 6, 355)),
                ((lx + 6, 355), (lx + 6, 476), (lx + 72, B - 0.34 * wh), (0.5 * (lx + 6 + rx), B - 0.34 * wh)),
                ((0.5 * (lx + 6 + rx), B - 0.34 * wh), (rx - 68, B - 0.34 * wh), (rx, 476), (rx, 355)),
                ((rx, 355), (rx, 240), (rx, 130), (rx, cv)),
            ])
            return bowl + stroke(dome, "pillow", "pillow")
        else:
            mid = 0.5 * (lx + rx)
            dome = cubic_chain([
                ((lx + 6, cv + 16), (lx + 6, 130), (lx + 6, 240), (lx + 6, 355)),
                ((lx + 6, 355), (lx + 6, 482), (lx + 62, B - 0.34 * wh), (mid - 42, B - 0.34 * wh)),
                ((mid - 42, B - 0.34 * wh), (mid - 16, B - 0.34 * wh), (mid - 6, B - 80), (mid, B - 134)),
                ((mid, B - 134), (mid + 6, B - 80), (mid + 16, B - 0.34 * wh), (mid + 42, B - 0.34 * wh)),
                ((mid + 42, B - 0.34 * wh), (rx - 56, B - 0.34 * wh), (rx, 482), (rx, 355)),
                ((rx, 355), (rx, 240), (rx, 130), (rx, cv)),
            ])
            return bowl + stroke(dome, "pillow", "pillow", prof=[1.0, 0.98, 0.78, 0.98, 1.0])

    # 5) บ / ป / ษ family (continuous smooth superellipse U-curve harmonized directly to Latin 'U' & MiSans บ/ป!)
    def bo_box(right_top: Optional[float] = None) -> List[Contour]:
        rt = (B - cv) if right_top is None else right_top
        lx = 48.0
        rx = 398.0
        mid = 0.5 * (lx + rx)
        hw_u = 0.5 * (rx - lx)
        yb = -6.0 + 0.46 * wh
        pts = cubic_chain([
            ((lx, B), (lx, 360), (lx, 270), (lx, yb + 192)),
            ((lx, yb + 192), (lx, yb + 58), (mid - hw_u * 0.60, yb), (mid, yb)),
            ((mid, yb), (mid + hw_u * 0.60, yb), (rx, yb + 58), (rx, yb + 192)),
            ((rx, yb + 192), (rx, 280), (rx, 380), (rx, rt)),
        ])
        return stroke(pts, "flat", "flat")

    # 6) ผ / ฝ / พ / ฟ family (crisp tucked leg joins & inner diagonals matched to Latin w!)
    def pho_w_body(low_peak: bool, right_top: float) -> List[Contour]:
        top_y = B - 0.50 * wh
        if low_peak:
            lx = 48.0
            rx = 438.0
            mid = 0.5 * (lx + rx)
            peak_h = 252.0
            left_leg = stroke(
                fillet_polyline([(lx + 72, top_y), (lx, top_y), (lx, 0)], [0, 8, 0]),
                "flat",
                "flat",
            )
            diag_l = stroke(_line((lx + 10, 16), (mid - 4, peak_h)), "flat", "horiz", w_scale=0.90)
            diag_r = stroke(_line((mid + 4, peak_h), (rx - 10, 16)), "horiz", "flat", w_scale=0.90)
            right_leg = stroke(_line((rx, 0), (rx, right_top)), "flat", "flat")
            return left_leg + diag_l + diag_r + right_leg
        else:
            # Pure sleek 4-leg slanted W matching Latin 'w' & MiSansTH พ/ฟ/ฬ (straight right tail on ฟ/ฬ — zero elbow kink!)
            lx = 36.0
            rx = 508.0
            blx = lx + 104.0
            brx = rx - 104.0
            mid = 0.5 * (lx + rx)
            peak_h = B
            left_leg = stroke(_line((lx, B), (blx - 10, 0)), "horiz", "horiz", w_scale=0.97)
            diag_l = stroke(_line((blx + 12, 0), (mid - 10, peak_h)), "horiz", "horiz", w_scale=0.92)
            diag_r = stroke(_line((mid + 10, peak_h), (brx - 12, 0)), "horiz", "horiz", w_scale=0.92)
            right_top_x = (brx + 10.0) + (rx - (brx + 10.0)) * (right_top / B)
            right_leg = stroke(
                _line((brx + 10, 0), (right_top_x, right_top)),
                "horiz",
                "horiz",
                w_scale=0.97,
            )
            return left_leg + diag_l + diag_r + right_leg

    # 7) ล / ส family (derived directly from Latin 'a' top arch + lower bowl curve ratios!)
    def lo_ling_body(tail: bool = False, ss01: bool = False) -> List[Contour]:
        rx = 386.0
        top_y = B + 6.0 - 0.45 * wh
        yb = -6.0 + 0.45 * wh
        left_end_y = 390.0 if ss01 else (B - 72.0)
        left_end_x = 50.0 if ss01 else 62.0
        outer = cubic_chain([
            ((left_end_x, left_end_y), (104, top_y), (168, top_y), (222, top_y)),
            ((222, top_y), (334, top_y), (rx, B - 72.0), (rx, 344)),
            ((rx, 344), (rx, 220), (rx, 110), (rx, 0)),
        ])
        # Exact Latin 'a' lower bowl curve proportions scaled to Thai body!
        inner = cubic_chain([
            ((rx, 266), (308, 294), (222, 298), (166, 290)),
            ((166, 290), (66, 274), (36, 212), (36, 146)),
            ((36, 146), (36, 56), (92, yb), (176, yb)),
        ])
        c = stroke(outer, "flat", "flat") + stroke(inner, "flat", "flat", w_scale=0.92, prof=[0.84, 1.0, 1.0, 1.0])
        if tail:
            end_x = 482.0 if ss01 else 454.0
            end_y = (B + 78.0) if ss01 else (B + 58.0 if S.wght == 400 else B + 46.0)
            tw = 0.82 if S.wght == 400 else 0.78
            c += stroke(cubic_chain([
                ((rx - 32, B - 50), (rx + 8, B - 4), (rx + 42, B + 30), (end_x, end_y)),
            ]), "flat", "flat", w_scale=tw)
        return c

    # 8) อ / ฮ family (built directly from Latin 'o'/'c' exact exp=2.38 superellipse with exact 0.0-deg G1 join at 180 deg!)
    def o_ang_body(tail: bool = False) -> List[Contour]:
        o_cx = 222.0
        o_cy = B * 0.5
        o_rx = 182.0
        o_ry = B * 0.5 + 8.0 - 0.5 * wh
        lx = o_cx - o_rx
        # Exact G1 join at 180 deg = (lx, o_cy) with vertical-down tangent (0, -1)!
        tongue = cubic_chain([
            ((o_cx + 10.0, o_cy + 28.0), (o_cx - 82.0, o_cy + 28.0), (lx, o_cy + 28.0), (lx, o_cy)),
        ])
        arc_o = superellipse_arc_path(o_cx, o_cy, o_rx, o_ry, 180.0, 496.0, exp=2.38)
        c = stroke(concat_paths(tongue, arc_o), "flat", "flat")
        if tail:
            rx = o_cx + o_rx
            c += stroke(cubic_chain([
                ((rx - 34, B - 54), (rx + 16, B + 12), (rx + 62, B + 72), (rx + 106, B + 74)),
            ]), "flat", "flat", w_scale=0.86)
        return c

    # ------------------------------------------------------------------
    # ALL 44 POISED LOOPLESS THAI CONSONANTS (U+0E01 - U+0E2E)
    # ------------------------------------------------------------------

    reg_base("koKai-thai", 0x0E01, ko_arch(), lsb=SB * 0.68, rsb=SB)
    reg_base("khoKhai-thai", 0x0E02, kho_khai_body(notched=False, tail=False))
    reg_base("khoKhuat-thai", 0x0E03, kho_khai_body(notched=True, tail=False))
    reg_base("khoKhwai-thai", 0x0E04, kho_khwai_body(notched=False, tail=False))
    reg_base("khoKhon-thai", 0x0E05, kho_khwai_body(notched=True, tail=False))

    # 6. ฆ khoRakhang U+0E06 (sleek poised top-left V-notch + vertical left drop + wide airy ม-style right counter!)
    c_kr = (
        stroke(cubic_chain([
            ((24, 494), (48, B - 0.34 * wh), (82, B - 0.34 * wh), (108, B - 134)),
            ((108, B - 134), (136, B - 0.34 * wh), (180, B - 0.34 * wh), (186, 474)),
            ((186, 474), (184, 408), (124, 348), (82, 290)),
            ((82, 290), (54, 246), (52, 150), (52, cv)),
        ]), "pillow", "pillow", prof=[0.94, 0.68, 0.94, 0.96, 1.0])
        + stroke(cubic_chain([
            ((66, 242), (128, 108), (218, 0.46 * wh), (324, 0.46 * wh)),
            ((324, 0.46 * wh), (406, 0.46 * wh), (438, 58), (438, 175)),
            ((438, 175), (438, 320), (438, 445), (438, B - cv)),
        ]), "flat", "pillow", prof=[0.84, 0.98, 1.0, 1.0])
    )
    reg_base("khoRakhang-thai", 0x0E06, c_kr, lsb=SB * 0.72, rsb=SB)

    # 7. ง ngoNgu U+0E07 (derived directly from Latin 'U'/'J' smooth superellipse U-bottom!)
    ng_yb = -6.0 + 0.46 * wh
    c_ng = stroke(cubic_chain([
        ((268, B), (268, 360), (268, 250), (268, ng_yb + 186)),
        ((268, ng_yb + 186), (268, ng_yb + 56), (220, ng_yb), (154, ng_yb)),
        ((154, ng_yb), (88, ng_yb), (42, ng_yb + 62), (34, 206)),
        ((34, 206), (30, 244), (26, 276), (24, 306)),
    ]), "flat", "flat")
    reg_base("ngoNgu-thai", 0x0E07, c_ng, lsb=SB * 0.56, rsb=SB * 0.90, bottom_ratio=0.74)

    # 8. จ choChan U+0E08 (exact exp=2.38 Latin 'o'/'c' outer arch with exact 0.0-deg G1 join at -90 deg!)
    j_cx, j_cy = 186.0, B * 0.5
    j_rx, j_ry = 172.0, B * 0.5 + 8.0 - 0.5 * wh
    j_yb = j_cy - j_ry
    c_ch = stroke(concat_paths(
        cubic_chain([
            ((24, 272), (78, 272), (118, 272), (144, 268)),
            ((144, 268), (160, 264), (160, 234), (160, 178)),
            ((160, 178), (160, 74), (166, j_yb), (j_cx, j_yb)),
        ]),
        superellipse_arc_path(j_cx, j_cy, j_rx, j_ry, -90.0, 140.0, exp=2.38),
    ), "flat", "flat")
    reg_base("choChan-thai", 0x0E08, c_ch, lsb=SB * 0.78, rsb=SB * 0.88)

    # 9. ฉ choChing U+0E09 (exact exp=2.38 superellipse top arch & smooth lower bowl matching Latin 'c'/'o'!)
    rx_ch = 390.0
    ch_top = B + 6.0 - 0.45 * wh
    ch_yb = -6.0 + 0.46 * wh
    c_ching = (
        stroke(cubic_chain([
            ((72, B - 72.0), (114, ch_top), (178, ch_top), (230, ch_top)),
            ((230, ch_top), (334, ch_top), (rx_ch, B - 72.0), (rx_ch, 344)),
            ((rx_ch, 344), (rx_ch, 220), (rx_ch, 110), (rx_ch, 0)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((60, 236), (60, 82), (122, ch_yb), (218, ch_yb)),
            ((218, ch_yb), (rx_ch - 64, ch_yb), (rx_ch - 18, 102), (rx_ch, 226)),
        ]), "flat", "flat", prof=[0.92, 0.96, 0.84])
    )
    reg_base("choChing-thai", 0x0E09, c_ching, lsb=SB * 1.10, rsb=SB)

    reg_base("choChang-thai", 0x0E0A, kho_khai_body(notched=False, tail=True), rsb=SB * 0.45, top_right_inset=116.0 + 0.35 * wv)
    reg_base("soSo-thai", 0x0E0B, kho_khai_body(notched=True, tail=True), rsb=SB * 0.45, top_right_inset=116.0 + 0.35 * wv)

    # 12. ฌ choChoe U+0E0C (compact ก-arch + generous airy ม-style right loop that stays wide open in SemiBold!)
    c_zh = (
        ko_arch(x0=40.0, x1=292.0, right_bottom=cv, cap_rb="pillow")
        + stroke(cubic_chain([
            ((292, 224), (340, 102), (414, 0.46 * wh), (508, 0.46 * wh)),
            ((508, 0.46 * wh), (582, 0.46 * wh), (612, 64), (612, 178)),
            ((612, 178), (612, 315), (612, 445), (612, B - cv)),
        ]), "flat", "pillow", prof=[0.84, 0.98, 1.0, 1.0])
    )
    reg_base("choChoe-thai", 0x0E0C, c_zh, lsb=SB * 0.68, rsb=SB)

    # 13. ญ yoYing U+0E0D + yoYing-thai.less
    c_yy_top = (
        ko_arch(x0=40.0, x1=305.0, right_bottom=72.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((305, 118), (305, 42), (355, 0.46 * wh), (420, 0.46 * wh)),
            ((420, 0.46 * wh), (485, 0.46 * wh), (532, 58), (532, 165)),
            ((532, 165), (532, 315), (532, 445), (532, B - cv)),
        ]), "flat", "pillow")
    )
    c_yy_foot = stroke(cubic_chain([
        ((435, -108), (408, -168), (318, -178), (222, -155)),
    ]), "pillow", "pillow", w_scale=0.78)
    reg_base("yoYing-thai", 0x0E0D, c_yy_top + c_yy_foot, lsb=SB * 0.68, rsb=SB, bottom_y=-245.0)
    reg_base("yoYing-thai.less", None, c_yy_top, lsb=SB * 0.68, rsb=SB, bottom_y=-20.0)

    # 14. ฎ doChada U+0E0E (authentic Thai outward ภ-foot + clean curved descender)
    c_dc = (
        ko_arch(x0=88.0, x1=422.0, left_bottom=115.0, right_bottom=-75.0, cap_lb="flat", cap_rb="flat")
        + stroke(cubic_chain([((88, 128), (88, 48), (58, 0.48 * wh), (12, 0.48 * wh))]), "flat", "pillow")
        + stroke(cubic_chain([
            ((422, -70), (422, -195), (356, -210 + 0.44 * wh), (282, -210 + 0.44 * wh)),
            ((282, -210 + 0.44 * wh), (219, -210 + 0.44 * wh), (194, -155), (226, -96)),
        ]), "flat", "pillow", w_scale=0.82)
    )
    reg_base("doChada-thai", 0x0E0E, c_dc, lsb=SB * 0.60, rsb=SB, bottom_y=-176.0)

    # 15. ฏ toPatak U+0E0F (authentic Thai outward ภ-foot + wide open double-wave ω descender, crisp in SemiBold & small UI!)
    yb_tp = -192.0 + 0.44 * wh
    c_tp = (
        ko_arch(x0=88.0, x1=422.0, left_bottom=115.0, right_bottom=-75.0, cap_lb="flat", cap_rb="flat")
        + stroke(cubic_chain([((88, 128), (88, 48), (58, 0.48 * wh), (12, 0.48 * wh))]), "flat", "pillow")
        + stroke(cubic_chain([
            ((422, -70), (422, yb_tp - 4), (376, yb_tp), (336, yb_tp)),
            ((336, yb_tp), (298, yb_tp), (278, yb_tp + 38), (262, -88)),
            ((262, -88), (246, yb_tp + 38), (226, yb_tp), (186, yb_tp)),
            ((186, yb_tp), (138, yb_tp), (124, yb_tp + 44), (154, -84)),
        ]), "flat", "pillow", w_scale=0.72, prof=[0.96, 1.0, 0.78, 1.0, 0.94])
    )
    reg_base("toPatak-thai", 0x0E0F, c_tp, lsb=SB * 0.60, rsb=SB, bottom_y=-176.0)

    # 16. ฐ thoThan U+0E10 + thoThan-thai.less (MiSans-inspired loopless ฐ: crisp จ-body + compact top-right flick + open downward-cupped ω ฐาน!)
    def tho_than_top(y_lift: float = 0.0) -> List[Contour]:
        yb = y_lift + 0.46 * wh
        return (
            stroke(cubic_chain([
                ((48, 294 + 0.35 * y_lift), (98, 294 + 0.35 * y_lift), (132, 294 + 0.35 * y_lift), (154, 290 + 0.35 * y_lift)),
                ((154, 290 + 0.35 * y_lift), (170, 286 + 0.35 * y_lift), (170, 258 + 0.35 * y_lift), (170, 206 + 0.50 * y_lift)),
                ((170, 206 + 0.50 * y_lift), (170, 102 + 0.85 * y_lift), (194, yb), (254, yb)),
                ((254, yb), (336, yb), (374, 88 + 0.85 * y_lift), (374, 258 + 0.40 * y_lift)),
                ((374, 258 + 0.40 * y_lift), (374, 438), (330, B - 0.36 * wh), (214, B - 0.36 * wh)),
                ((214, B - 0.36 * wh), (124, B - 0.36 * wh), (72, B - 44), (46, B - 96)),
            ]))
            + stroke(cubic_chain([
                ((340, B - 44), (372, B - 14), (394, B + 4), (412, B + 16)),
            ]), "flat", "pillow", w_scale=0.80)
        )

    c_tt_base = stroke(cubic_chain([
        ((50, -68), (72, -138), (104, -162), (140, -162)),
        ((140, -162), (176, -162), (200, -124), (218, -68)),
        ((218, -68), (236, -124), (262, -162), (300, -162)),
        ((300, -162), (340, -162), (370, -128), (394, -62)),
    ]), "pillow", "pillow", w_scale=0.72, prof=[0.95, 1.0, 0.78, 1.0, 0.95])
    tt_top_y = 602.0 if S.wght == 400 else 616.0
    reg_base(
        "thoThan-thai", 0x0E10, tho_than_top(26.0) + c_tt_base,
        lsb=SB * 0.78, rsb=-4.0, bottom_y=-196.0,
        top_right_inset=104.0 + 0.40 * wv, bottom_ratio=0.46, top_y=tt_top_y,
    )
    reg_base(
        "thoThan-thai.less", None, tho_than_top(0.0),
        lsb=SB * 0.78, rsb=-4.0, bottom_y=-20.0,
        top_right_inset=104.0 + 0.40 * wv, bottom_ratio=0.46, top_y=tt_top_y,
    )

    # 17. ฑ thoNangmontho U+0E11 (crisp wide deep top-left M-notch that stays unmistakable even in SemiBold!)
    c_tn = (
        stroke(cubic_chain([
            ((18, 480), (44, B - 0.34 * wh), (86, B - 0.34 * wh), (112, B - 116)),
            ((112, B - 116), (140, B - 0.34 * wh), (188, B - 0.36 * wh), (198, 452)),
            ((198, 452), (198, 275), (198, 125), (198, cv)),
        ]), "pillow", "pillow", prof=[0.95, 0.78, 0.96, 1.0])
        + stroke(cubic_chain([
            ((198, 336), (242, B - 0.36 * wh), (308, B - 0.36 * wh), (366, B - 0.36 * wh)),
            ((366, B - 0.36 * wh), (426, B - 0.36 * wh), (444, 466), (444, 336)),
            ((444, 336), (444, 195), (444, 95), (444, 0)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg_base("thoNangmontho-thai", 0x0E11, c_tn)

    # 18. ฒ thoPhuthao U+0E12 (ต-left + exact ม/ฌ-style lower-middle loop: center stem to y=0, smooth curve from y=210!)
    lx_t = 40.0
    mx_t = 385.0
    mid_t = 0.5 * (lx_t + mx_t)
    c_tph = (
        stroke(cubic_chain([
            ((lx_t + 6, 206), (lx_t + 52, 250), (lx_t + 152, 248), (lx_t + 180, 178)),
            ((lx_t + 180, 178), (lx_t + 194, 128), (lx_t + 182, 54), (lx_t + 138, 0.46 * wh)),
            ((lx_t + 138, 0.46 * wh), (lx_t + 96, 0.46 * wh), (lx_t + 36, 18), (lx_t + 6, 68)),
        ]), "flat", "flat", w_scale=0.84)
        + stroke(cubic_chain([
            ((lx_t + 6, cv + 18), (lx_t + 6, 220), (lx_t + 10, 448), (lx_t + 58, 515)),
            ((lx_t + 58, 515), (lx_t + 96, B - 0.36 * wh), (mid_t - 26, B - 0.36 * wh), (mid_t, B - 102)),
            ((mid_t, B - 102), (mid_t + 26, B - 0.36 * wh), (mx_t - 68, B - 0.36 * wh), (mx_t - 26, 480)),
            ((mx_t - 26, 480), (mx_t, 405), (mx_t, 215), (mx_t, cv)),
        ]), "pillow", "pillow")
        + stroke(cubic_chain([
            ((mx_t, 210), (mx_t + 38, 95), (mx_t + 98, 0.46 * wh), (mx_t + 180, 0.46 * wh)),
            ((mx_t + 180, 0.46 * wh), (mx_t + 245, 0.46 * wh), (mx_t + 275, 62), (mx_t + 275, 175)),
            ((mx_t + 275, 175), (mx_t + 275, 315), (mx_t + 275, 445), (mx_t + 275, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoPhuthao-thai", 0x0E12, c_tph)

    # 19. ณ noNen U+0E13 (ก-arch + harmonized น-style lower right curve!)
    c_nn = (
        ko_arch(x0=40.0, x1=305.0, right_bottom=92.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((305, 118), (305, 42), (350, 0.46 * wh), (412, 0.46 * wh)),
            ((412, 0.46 * wh), (478, 0.46 * wh), (528, 72), (548, 178)),
        ]), "flat", "flat", prof=[1.0, 1.0, 0.84])
        + stroke(_line((548, B - cv), (548, cv)))
    )
    reg_base("noNen-thai", 0x0E13, c_nn, lsb=SB * 0.68, rsb=SB)

    reg_base("doDek-thai", 0x0E14, do_dek_body(notched=False), lsb=SB * 0.90, rsb=SB * 0.98)
    reg_base("toTao-thai", 0x0E15, do_dek_body(notched=True), lsb=SB * 0.90, rsb=SB * 0.98)

    # 22. ถ thoThung U+0E16
    c_th = (
        ko_arch(x0=40.0, x1=395.0, left_bottom=115.0, cap_lb="flat")
        + stroke(cubic_chain([((40, 128), (40, 48), (80, 0.48 * wh), (148, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("thoThung-thai", 0x0E16, c_th, lsb=SB * 0.68, rsb=SB)

    # 23. ท thoThahan U+0E17 (harmonized directly to Latin 'n' arch geometry & join taper!)
    c_t1 = (
        stroke(_line((48, B), (48, 0)))
        + stroke(cubic_chain([
            ((48, 344), (94, B - 0.36 * wh), (176, B - 0.36 * wh), (244, B - 0.36 * wh)),
            ((244, B - 0.36 * wh), (344, B - 0.36 * wh), (382, 466), (382, 336)),
            ((382, 336), (382, 195), (382, 95), (382, 0)),
        ]), "flat", "flat", prof=[0.84, 1.0, 1.0, 1.0])
    )
    reg_base("thoThahan-thai", 0x0E17, c_t1)

    # 24. ธ thoThong U+0E18 (authentic MiSansTH loopless ธ: open left gap separating top hood/waist from upright lower-left leg!)
    th_wy = 392.0
    c_thong = (
        stroke(cubic_chain([
            ((346, B - 50), (294, B - 0.34 * wh), (210, B - 0.34 * wh), (144, B - 0.34 * wh)),
            ((144, B - 0.34 * wh), (72, B - 0.34 * wh), (48, 496), (48, 424)),
            ((48, 424), (48, 400), (48, 382), (48, th_wy - 0.48 * wh)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((48 - 0.48 * wv, th_wy), (124, th_wy - 4), (218, 376), (274, 362)),
            ((274, 362), (358, 338), (366, 266), (366, 182)),
            ((366, 182), (366, 62), (310, 0.46 * wh), (206, 0.46 * wh)),
            ((206, 0.46 * wh), (104, 0.46 * wh), (56, 56), (56, 152)),
            ((56, 152), (56, 196), (56, 230), (56, 262)),
        ]), "flat", "flat")
    )
    reg_base("thoThong-thai", 0x0E18, c_thong)

    # 25. น noNu U+0E19 (harmonized directly to Latin 'u': identical curve, exact -14u baseline overshoot & flat stems!)
    yb_no = -14.0 / TH_SY + 0.50 * wh
    c_no = (
        stroke(cubic_chain([
            ((46, B), (46, 415), (46, 300), (46, 208)),
            ((46, 208), (46, 52), (128, yb_no), (224, yb_no)),
            ((224, yb_no), (300, yb_no), (358, 46), (382, 176)),
        ]), "flat", "flat", prof=[1.0, 1.0, 1.0, 0.84])
        + stroke(_line((382, B), (382, 0)), "flat", "flat")
    )
    reg_base("noNu-thai", 0x0E19, c_no)

    reg_base("boBaimai-thai", 0x0E1A, bo_box())
    reg_base("poPla-thai", 0x0E1B, bo_box(right_top=744.0 - cv), top_right_inset=134.0 + 0.85 * wv)
    reg_base("phoPhung-thai", 0x0E1C, pho_w_body(low_peak=True, right_top=B - cv))
    reg_base("foFa-thai", 0x0E1D, pho_w_body(low_peak=True, right_top=744.0 - cv), top_right_inset=134.0 + 0.85 * wv)
    reg_base("phoPhan-thai", 0x0E1E, pho_w_body(low_peak=False, right_top=B - cv), lsb=SB * 0.52, rsb=SB * 0.62)
    reg_base("foFan-thai", 0x0E1F, pho_w_body(low_peak=False, right_top=744.0 - cv), lsb=SB * 0.52, rsb=SB * 0.62, top_right_inset=168.0 + 0.85 * wv)

    # 32. ภ phoSamphao U+0E20
    c_ps = (
        ko_arch(x0=88.0, x1=442.0, left_bottom=115.0, cap_lb="flat")
        + stroke(cubic_chain([((88, 128), (88, 48), (58, 0.48 * wh), (12, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("phoSamphao-thai", 0x0E20, c_ps, lsb=SB * 0.60, rsb=SB)

    # 33. ม moMa U+0E21 (poised 365u width: straight left stem + smooth diagonal curve across bottom to right stem!)
    c_mo = (
        stroke(_line((48, B - cv), (48, cv)))
        + stroke(cubic_chain([
            ((48, 210), (88, 95), (160, 0.46 * wh), (258, 0.46 * wh)),
            ((258, 0.46 * wh), (345, 0.46 * wh), (382, 62), (382, 175)),
            ((382, 175), (382, 315), (382, 445), (382, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("moMa-thai", 0x0E21, c_mo)

    # 34. ย yoYak U+0E22 (exact identical บ/ป/ษ superellipse U-bottom & width + crisp elevated two-tier waist!)
    lx_y = 48.0
    rx_y = 398.0
    mid_y = 0.5 * (lx_y + rx_y)
    hw_y = 0.5 * (rx_y - lx_y)
    yb_y = -6.0 + 0.46 * wh
    y_u = yb_y + 192.0
    if S.wght == 400:
        y_indent, y_mid = 176.0, 362.0
    else:
        y_indent, y_mid = 176.0, 368.0
    c_yo = (
        stroke(cubic_chain([
            ((66, B), (66, 464), (86, 396), (y_indent, y_mid)),
        ]), "flat", "flat", prof=[1.0, 0.88])
        + stroke(cubic_chain([
            ((y_indent, y_mid), (lx_y + 18.0, y_mid - 16.0), (lx_y, y_u + 84.0), (lx_y, y_u)),
            ((lx_y, y_u), (lx_y, yb_y + 58.0), (mid_y - hw_y * 0.60, yb_y), (mid_y, yb_y)),
            ((mid_y, yb_y), (mid_y + hw_y * 0.60, yb_y), (rx_y, yb_y + 58.0), (rx_y, y_u)),
            ((rx_y, y_u), (rx_y, 280.0), (rx_y, 380.0), (rx_y, B)),
        ]), "flat", "flat", prof=[0.88, 1.0, 1.0, 1.0, 1.0])
    )
    reg_base("yoYak-thai", 0x0E22, c_yo)

    # 35. ร roRua U+0E23 (+ roRua-thai.ss01) — exact isotropic proportion of Latin 's' (identical curve, flat cuts & exact +14/-14u overshoot!)
    def build_ro_rua(ss01: bool = False) -> List[Contour]:
        # Exact isotropic aspect ratio matching compiled Latin 's' (kx=0.915 so compiled ร bw=430u on 584u, identical to MiSans ร!)
        kx = 0.94 if ss01 else 0.915
        ky = B / 530.0
        top_y = B + 14.0 / TH_SY - 0.50 * wh
        bot_cp = (-14.0 / TH_SY + 0.50 * wh - 0.125 * (52.0 + 74.0) * ky) / 0.75
        def sp(x: float, y: float) -> Tuple[float, float]:
            return (x * kx, y * ky)
        top_end_x = 344.0 * kx if ss01 else 334.0 * kx
        pts = cubic_chain([
            # Exact Latin 's' 5-cubic curve with crisp Thai ร high top-right finish (zero kink!)
            ((top_end_x, top_y - 22.0), (288.0 * kx, top_y + 4.0), (190.0 * kx, top_y + 6.0), (112.0 * kx, top_y - 10.0)),
            ((112.0 * kx, top_y - 10.0), sp(34.0, 530.0 - 52.0), sp(24.0, 530.0 - 135.0), sp(66.0, 530.0 - 196.0)),
            (sp(66.0, 530.0 - 196.0), sp(112.0, 530.0 - 256.0), sp(235.0, 530.0 * 0.47), sp(305.0, 530.0 * 0.38)),
            (sp(305.0, 530.0 * 0.38), sp(382.0, 530.0 * 0.28), sp(378.0, 118.0), sp(320.0, 52.0)),
            (sp(320.0, 52.0), (255.0 * kx, bot_cp), (115.0 * kx, bot_cp), (30.0 * kx, 74.0 * ky)),
        ])
        return stroke(pts, "flat", "flat")

    reg_base("roRua-thai", 0x0E23, build_ro_rua(False), lsb=SB * 0.72, rsb=SB * 0.78)
    reg_base("roRua-thai.ss01", None, build_ro_rua(True), lsb=SB * 0.72, rsb=SB * 0.70)

    reg_base("loLing-thai", 0x0E25, lo_ling_body(tail=False, ss01=False))
    reg_base("loLing-thai.ss01", None, lo_ling_body(tail=False, ss01=True))

    # 37. ว woWaen U+0E27 (exact horizontal mirror of Latin 'c' using exp=2.38 superellipse_arc_path!)
    w_ry = B * 0.5 + 8.0 - 0.5 * wh
    c_wo = stroke(
        superellipse_arc_path(140.0, B * 0.5, 184.0, w_ry, 134.0, -130.0, exp=2.38),
        "flat", "flat",
    )
    reg_base("woWaen-thai", 0x0E27, c_wo, lsb=SB * 0.65, rsb=SB * 0.88)

    tail_top_y = 594.0 if S.wght == 400 else 606.0
    reg_base("soSala-thai", 0x0E28, kho_khwai_body(notched=False, tail=True), rsb=12.0, top_right_inset=156.0 + 0.52 * wv, top_y=tail_top_y)

    # 39. ษ soRusi U+0E29 (บ-box + unmistakable crisp mid-right inward bar ไส้ ษ!)
    c_sr = bo_box() + stroke(_line((175, 290), (398, 290)), "pillow", "flat", w_scale=0.88)
    reg_base("soRusi-thai", 0x0E29, c_sr)

    reg_base("soSua-thai", 0x0E2A, lo_ling_body(tail=True, ss01=False), rsb=14.0, top_right_inset=124.0 + 0.48 * wv, top_y=tail_top_y)
    reg_base("soSua-thai.ss01", None, lo_ling_body(tail=True, ss01=True), rsb=8.0, top_right_inset=142.0 + 0.48 * wv, top_y=tail_top_y)

    # 41. ห hoHip U+0E2B (formal MiSansTH loopless ห: crisp vertical legs + clean taut arch + compact flat top-right bar!)
    c_ho = (
        stroke(_line((48, B), (48, 0)))
        + stroke(cubic_chain([
            ((48, 180), (112, 338), (206, 440), (302, 440)),
            ((302, 440), (362, 440), (386, 402), (386, 310)),
            ((386, 310), (386, 185), (386, 95), (386, 0)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((232, 424), (242, 512), (294, B - 0.38 * wh), (388, B - 0.44 * wh)),
        ]), "flat", "flat", w_scale=0.86)
    )
    reg_base("hoHip-thai", 0x0E2B, c_ho)

    # 42. ฬ loChula U+0E2C (straight slanted right tail matching ฟ + crisp waving top flag with SemiBold clearance for ฬี่!)
    lc_top = ASC - 15.0
    rx_lc = 414.0 + 94.0 * (lc_top / B)
    c_lc = (
        pho_w_body(low_peak=False, right_top=lc_top)
        + stroke(cubic_chain([
            ((rx_lc, ASC - 20), (rx_lc + 6, ASC + 38), (rx_lc - 26, ASC + 54), (rx_lc - 54, ASC + 26)),
            ((rx_lc - 54, ASC + 26), (rx_lc - 66, ASC + 8), (rx_lc - 46, ASC - 22), (rx_lc - 8, ASC - 14)),
            ((rx_lc - 8, ASC - 14), (rx_lc + 30, ASC - 2), (rx_lc + 56, ASC + 26), (rx_lc + 74, ASC + 56)),
        ]), "flat", "pillow", w_scale=0.75 if S.wght == 400 else 0.70)
    )
    reg_base("loChula-thai", 0x0E2C, c_lc, lsb=SB * 0.72, rsb=-4.0, top_right_inset=272.0 + 0.88 * wv)

    reg_base("oAng-thai", 0x0E2D, o_ang_body(tail=False), lsb=SB, rsb=SB * 0.92, top_right_inset=0.68 * wv)
    reg_base("hoNokhuk-thai", 0x0E2E, o_ang_body(tail=True), rsb=16.0, top_right_inset=156.0 + 0.35 * wv, bottom_ratio=0.60)

    # ------------------------------------------------------------------
    # LEADING VOWELS (เ แ โ ใ ไ) — Crisp vertical stems + sleek MiSansTH virtual-head bottom foot!
    # ------------------------------------------------------------------
    lv_yb = 0.50 * wh
    lv_y_turn = lv_yb + 76.0
    lv_foot_dx = 0.50 * wv + 54.0

    def sara_e_shape(dx: float = 0.0) -> List[Contour]:
        sx = 40.0 + dx
        return stroke(cubic_chain([
            ((sx, B), (sx, 410.0), (sx, 260.0), (sx, lv_y_turn)),
            ((sx, lv_y_turn), (sx, lv_yb + 18.0), (sx + 24.0, lv_yb), (sx + lv_foot_dx, lv_yb)),
        ]), "flat", "vert")

    reg(fit_glyph("saraE-thai", 0x0E40, sara_e_shape(0.0), SB * 1.05, SB * 0.52))
    reg(fit_glyph("saraAe-thai", 0x0E41, sara_e_shape(0.0) + sara_e_shape(216.0), SB * 1.00, SB * 0.52))

    # โ U+0E42 (poised formal MiSansTH โ: sleek bottom virtual-head foot + straight stem + restrained top arch!)
    c_so = stroke(cubic_chain([
        ((116 + lv_foot_dx, lv_yb), (116 + 24.0, lv_yb), (116, lv_yb + 18.0), (116, lv_y_turn)),
        ((116, lv_y_turn), (116, 280), (116, 480), (114, 608)),
        ((114, 608), (110, 678), (38, 704), (40, 744)),
        ((40, 744), (42, 782), (124, 784), (208, 766)),
    ]), "vert", "vert")
    reg(fit_glyph("saraO-thai", 0x0E42, c_so, SB * 0.15, 6.0))

    # ใ U+0E43 (poised formal MiSansTH ใ: sleek bottom virtual-head foot + straight stem + crisp circular top hook!)
    sx_mm = 228.0
    c_mm = stroke(cubic_chain([
        ((sx_mm + lv_foot_dx, lv_yb), (sx_mm + 24.0, lv_yb), (sx_mm, lv_yb + 18.0), (sx_mm, lv_y_turn)),
        ((sx_mm, lv_y_turn), (sx_mm, 280), (sx_mm, 460), (sx_mm, 646)),
        ((sx_mm, 646), (sx_mm, 774), (sx_mm - 88, 782), (sx_mm - 156, 738)),
        ((sx_mm - 156, 738), (sx_mm - 196, 690), (sx_mm - 178, 596), (sx_mm - 94, 590)),
        ((sx_mm - 94, 590), (sx_mm - 44, 588), (sx_mm - 18, 622), (sx_mm - 38, 662)),
    ]), "vert", "flat", prof=[1.0, 1.0, 0.96, 0.80, 0.72, 0.66])
    reg(fit_glyph("saraAiMaimuan-thai", 0x0E43, c_mm, -8.0, SB * 0.32))

    # ไ U+0E44 (formal MiSansTH ไ: sleek bottom virtual-head foot + straight stem + crisp architectural top!)
    sx_ml = 115.0
    c_ml = stroke(concat_paths(
        cubic_chain([
            ((sx_ml + lv_foot_dx, lv_yb), (sx_ml + 24.0, lv_yb), (sx_ml, lv_yb + 18.0), (sx_ml, lv_y_turn)),
        ]),
        fillet_polyline([
            (sx_ml, lv_y_turn),
            (sx_ml, 628),
            (sx_ml + 78, 766),
            (sx_ml - 92, 766),
        ], [0, 8, 8, 0]),
    ), "vert", "flat")
    reg(fit_glyph("saraAiMaimalai-thai", 0x0E44, c_ml, SB * 0.15, 6.0))

    # ------------------------------------------------------------------
    # FOLLOWING VOWELS (ะ า ำ ๅ ฤ ฦ)
    # ------------------------------------------------------------------
    # ะ U+0E30 (crisp MiSansTH twin architectural L-hooks centered vertically across Thai body y≈48..530u!)
    sa_ws = 0.94
    sa_h = wh * sa_ws
    def half_sara_a(dy: float) -> List[Contour]:
        yb_a = 48.0 + dy + 0.5 * sa_h
        yt_a = 216.0 + dy
        return stroke(cubic_chain([
            ((40.0, yt_a), (40.0, yt_a - 24.0), (40.0, yb_a + 64.0), (40.0, yb_a + 54.0)),
            ((40.0, yb_a + 54.0), (40.0, yb_a + 14.0), (74.0, yb_a), (124.0, yb_a)),
            ((124.0, yb_a), (164.0, yb_a), (196.0, yb_a), (222.0, yb_a)),
        ]), "flat", "flat", w_scale=sa_ws)

    reg(fit_glyph("saraA-thai", 0x0E30, half_sara_a(0.0) + half_sara_a(310.0), SB * 0.85))

    def sara_aa_shape(bottom_y: Optional[float] = None) -> List[Contour]:
        by = 0.0 if bottom_y is None else bottom_y
        top_y = B + 6.0 - 0.45 * wh
        return stroke(cubic_chain([
            ((24, B - 56), (76, top_y), (156, top_y), (206, top_y)),
            ((206, top_y), (266, top_y), (288, 486), (288, 344)),
            ((288, 344), (288, 230), (288, 120), (288, by)),
        ]), "flat", "flat")

    reg(fit_glyph("saraAa-thai", 0x0E32, sara_aa_shape(), SB * 0.70, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai", 0x0E45, sara_aa_shape(bottom_y=-165.0), SB * 0.70, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai.lig", None, sara_aa_shape(bottom_y=-165.0), SB * 0.42, SB * 1.0))

    nik_ry = 86.0 if S.wght == 400 else 92.0
    nik_sw = 52.0 if S.wght == 400 else 60.0
    c_am = superellipse_ring(-55.0, 728.0, nik_ry / CIRC_X, nik_ry, nik_sw / CIRC_X, nik_sw, 2.02, 2.0) + sara_aa_shape()
    c_am_tr = translate_contours(c_am, 22.0, 0.0)
    _, _, am_x1, _ = contours_bbox(c_am_tr)
    reg(GlyphData("saraAm-thai", 0x0E33, round(am_x1 + SB), c_am_tr))

    c_ru = (
        ko_arch(x0=40.0, x1=335.0, left_bottom=115.0, right_bottom=DESC + cv, cap_lb="flat")
        + stroke(cubic_chain([((40, 128), (40, 48), (78, 0.48 * wh), (142, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("ru-thai", 0x0E24, c_ru, lsb=SB * 0.68, rsb=SB, bottom_y=-188.0)

    c_lu = (
        ko_arch(x0=88.0, x1=385.0, left_bottom=115.0, right_bottom=DESC + cv, cap_lb="flat")
        + stroke(cubic_chain([((88, 128), (88, 48), (58, 0.48 * wh), (12, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("lu-thai", 0x0E26, c_lu, lsb=SB * 0.60, rsb=SB, bottom_y=-188.0)

    # ------------------------------------------------------------------
    # ABOVE-BASE COMBINING VOWELS & MARKS — Unified Right-Justified System!
    # Every above-mark anchors its OWN right edge (`x1 - right_inset`) to the
    # consonant's right vertical stem (`top`), so ALL 12 marks right-justify
    # cleanly on narrow (ก), wide (พ ณ ฒ), and tall-tail (ป ฝ ฟ ฬ) consonants.
    # ------------------------------------------------------------------
    # Native anchor X for zero-width above-marks = -(SB + 0.58*wv) so GPOS dx ≈ 0u on standard
    # consonants (บ น ก ม ล พ ค ย), preventing FreeType ±1px subpixel drift at 14–24px UI sizes!
    native_top_x = -(SB + 0.58 * wv)
    sb_mkmk_lift = 12.0 if S.wght == 600 else 0.0

    def reg_above(
        name: str,
        uni: Optional[int],
        c: List[Contour],
        top_y: float = 782.0,
        make_left: bool = False,
        make_narrow: bool = False,
        right_inset: float = 36.0,
        host_right_inset: Optional[float] = None,
        left_scale_x: float = 0.76,
        left_scale_y: float = 0.96,
        left_shift_x: float = 0.0,
        narrow_scale_x: float = 0.66,
    ):
        x0, _, x1, _ = contours_bbox(c)
        ax = x1 - right_inset
        hx = (x1 - host_right_inset) if host_right_inset is not None else ax
        anc = {"_top": (ax, 588.0), "top": (hx, top_y + sb_mkmk_lift)}
        reg(fit_mark(name, uni, c, anc, anchor_x_target=("_top", native_top_x)))
        if make_left:
            c_left = scale_contours(c, left_scale_x, left_scale_y, ox=x1, oy=645.0)
            lx0, _, lx1, _ = contours_bbox(c_left)
            lax = lx1 - right_inset * left_scale_x + left_shift_x
            lhx = (lx1 - host_right_inset * left_scale_x + left_shift_x) if host_right_inset is not None else lax
            anc_l = {"_top": (lax, 588.0), "top": (lhx, top_y + sb_mkmk_lift)}
            reg(fit_mark(f"{name}.left", None, c_left, anc_l, anchor_x_target=("_top", native_top_x - 126.0)))
        if make_narrow:
            # Compact above-vowel for narrow ร/ง so ริ/รี/รึ/รือ stay inside ร's span (clears ศรี/ศิริ/ฟรี/ปริญญา/ชรี/สริ/ไงี่!)
            c_nar = scale_contours(c, narrow_scale_x, 0.96, ox=x1, oy=645.0)
            nx0, _, nx1, _ = contours_bbox(c_nar)
            nax = nx1 - right_inset * narrow_scale_x - 36.0
            nhx = (nx1 - host_right_inset * narrow_scale_x) if host_right_inset is not None else (nx1 - right_inset * narrow_scale_x)
            anc_n = {"_top": (nax, 588.0), "top": (nhx, top_y + sb_mkmk_lift)}
            reg(fit_mark(f"{name}.narrow", None, c_nar, anc_n, anchor_x_target=("_top", native_top_x)))

    # ิ / ี / ึ / ื — Razor-clean MiSansTH architectural geometry (100% flush bar-to-tick joins, zero steps or clogged slits!)
    si_w = 358.0 if S.wght == 400 else 378.0
    si_h = 0.88 * wh
    si_yb = 648.0 if S.wght == 400 else 642.0
    si_ym = si_yb + 0.5 * si_h
    si_yt = si_yb + si_h

    def sara_i_bar(end_x: float = si_w) -> List[Contour]:
        return stroke(_line((0.0, si_ym), (end_x, si_ym)), "flat", "flat", w_scale=0.88)

    c_i = sara_i_bar()
    reg_above("saraI-thai", 0x0E34, c_i, top_y=772.0, make_left=True, make_narrow=True, right_inset=0.54 * wv, host_right_inset=0.44 * wv, left_scale_x=0.92, left_scale_y=1.0)

    # ี saraIi U+0E35 (bar + 100% right-flush vertical tick — merges cleanly into 1 razor-sharp contour!)
    ii_w_scale = 0.78
    ii_tick_w = wv * ii_w_scale
    ii_tick_x = si_w - 0.5 * ii_tick_w
    c_ii = c_i + stroke(_line((ii_tick_x, si_yb), (ii_tick_x, 808.0)), "flat", "flat", w_scale=ii_w_scale)
    reg_above("saraIi-thai", 0x0E35, c_ii, top_y=834.0, make_left=True, make_narrow=True, right_inset=0.54 * wv, host_right_inset=0.44 * wv, left_scale_x=0.92, left_scale_y=1.0)

    # ึ saraUe U+0E36 (bar tucked seamlessly into open circular ring — zero stub & open counter in SemiBold!)
    ue_ry = 64.0 if S.wght == 400 else 73.0
    ue_rx = ue_ry / CIRC_X
    ue_sw = 40.0 if S.wght == 400 else 48.0
    ue_cx = si_w - ue_rx + 14.0
    ue_cy = si_yt + ue_ry - (18.0 if S.wght == 400 else 28.0)
    c_ue = (
        sara_i_bar(ue_cx)
        + superellipse_ring(ue_cx, ue_cy, ue_rx, ue_ry, ue_sw / CIRC_X, ue_sw, 2.02, 2.0)
    )
    reg_above("saraUe-thai", 0x0E36, c_ue, top_y=832.0, make_left=True, make_narrow=True, right_inset=0.64 * wv, host_right_inset=0.54 * wv, left_scale_x=0.92, left_scale_y=1.0)

    # ื saraUee U+0E37 (bar + twin parallel vertical ticks, right tick 100% flush with bar right edge!)
    uee_w_scale = 0.66
    uee_tick_w = wv * uee_w_scale
    uee_rx = si_w - 0.5 * uee_tick_w
    uee_lx = uee_rx - (1.42 * wv if S.wght == 400 else 1.24 * wv)
    c_uee = (
        c_i
        + stroke(_line((uee_lx, si_yb), (uee_lx, 808.0)), "flat", "flat", w_scale=uee_w_scale)
        + stroke(_line((uee_rx, si_yb), (uee_rx, 808.0)), "flat", "flat", w_scale=uee_w_scale)
    )
    reg_above("saraUee-thai", 0x0E37, c_uee, top_y=834.0, make_left=True, make_narrow=True, right_inset=0.54 * wv, host_right_inset=0.44 * wv, left_scale_x=0.92, left_scale_y=1.0)

    # ั maiHanAkat U+0E31 (crisp MiSansTH architectural L-bar — compact ~280u width & clear upturned left hook!)
    mha_ws = 0.80 if S.wght == 400 else 0.76
    mha_h = wh * mha_ws
    mha_yb = (650.0 if S.wght == 400 else 644.0) + 0.5 * mha_h
    mha_yt = 812.0 if S.wght == 400 else 820.0
    mha_end = 204.0 if S.wght == 400 else 218.0
    c_mha = stroke(cubic_chain([
        ((0.0, mha_yt), (0.0, mha_yt - 24.0), (0.0, mha_yb + 54.0), (0.0, mha_yb + 44.0)),
        ((0.0, mha_yb + 44.0), (0.0, mha_yb + 10.0), (28.0, mha_yb), (68.0, mha_yb)),
        ((68.0, mha_yb), (118.0, mha_yb), (164.0, mha_yb), (mha_end, mha_yb)),
    ]), "flat", "flat", w_scale=mha_ws)
    reg_above("maiHanAkat-thai", 0x0E31, c_mha, top_y=828.0, make_left=True, right_inset=0.48 * wv, host_right_inset=0.46 * wv, left_scale_x=0.88, left_scale_y=1.0)

    # ํ nikhahit U+0E4D (crisp confident geometric MiSansTH open circle matching ึ!)
    c_nik = superellipse_ring(0.0, 728.0, nik_ry / CIRC_X, nik_ry, nik_sw / CIRC_X, nik_sw, 2.02, 2.0)
    reg_above("nikhahit-thai", 0x0E4D, c_nik, top_y=830.0, make_left=True, right_inset=0.68 * wv, host_right_inset=0.68 * wv, left_scale_x=0.96, left_scale_y=1.0)

    # ็ maiTaikhu U+0E47 (crisp structured MiSansTH open-counter ไม้ไต่คู้ — stays 100% open & razor-clean in SemiBold!)
    mtk_ws = 0.72 if S.wght == 400 else 0.62
    mtk_h = wh * mtk_ws
    mtk_yb = (650.0 if S.wght == 400 else 644.0) + 0.5 * mtk_h
    mtk_yt = (848.0 if S.wght == 400 else 860.0) - 0.5 * mtk_h
    mtk_ym = 0.5 * (mtk_yb + mtk_yt)
    mtk_hump = mtk_yb + (52.0 if S.wght == 400 else 56.0)
    mtk_rx = 266.0 if S.wght == 400 else 284.0
    c_mtk = stroke(cubic_chain([
        ((mtk_rx, mtk_yt), (200.0, mtk_yt), (144.0, mtk_yt), (96.0, mtk_yt)),
        ((96.0, mtk_yt), (44.0, mtk_yt), (18.0, mtk_ym + 34.0), (18.0, mtk_ym)),
        ((18.0, mtk_ym), (18.0, mtk_ym - 34.0), (44.0, mtk_yb), (92.0, mtk_yb)),
        ((92.0, mtk_yb), (122.0, mtk_yb), (138.0, mtk_hump), (156.0, mtk_hump)),
        ((156.0, mtk_hump), (174.0, mtk_hump), (188.0, mtk_yb), (218.0, mtk_yb)),
        ((218.0, mtk_yb), (238.0, mtk_yb), (254.0, mtk_yb), (mtk_rx, mtk_yb)),
    ]), "flat", "flat", w_scale=mtk_ws, prof=[1.0, 1.0, 0.96, 0.96, 0.92, 1.0, 1.0])
    reg_above("maiTaikhu-thai", 0x0E47, c_mtk, top_y=860.0, make_left=True, right_inset=54.0, left_scale_x=0.96, left_scale_y=1.0, left_shift_x=24.0)

    # ์ thanthakhat U+0E4C (crisp MiSansTH architectural r-hook — flat-cut vertical foot & horizontal top bar!)
    tm_yb = 650.0 if S.wght == 400 else 644.0
    thk_ws = 0.82 if S.wght == 400 else 0.78
    thk_h = wh * thk_ws
    thk_top = (788.0 if S.wght == 400 else 800.0) - 0.5 * thk_h
    thk_end_x = 158.0 if S.wght == 400 else 174.0
    c_thk = stroke(cubic_chain([
        ((0.0, tm_yb), (0.0, tm_yb + 26.0), (0.0, thk_top - 48.0), (0.0, thk_top - 40.0)),
        ((0.0, thk_top - 40.0), (0.0, thk_top - 10.0), (26.0, thk_top), (64.0, thk_top)),
        ((64.0, thk_top), (104.0, thk_top), (132.0, thk_top), (thk_end_x, thk_top)),
    ]), "flat", "flat", w_scale=thk_ws)
    x0, _, x1, _ = contours_bbox(c_thk)
    reg(fit_mark("thanthakhat-thai", 0x0E4C, c_thk, {"_top": (x1 - 54.0, 592.0)}, anchor_x_target=("_top", native_top_x)))
    c_thk_hi = scale_contours(c_thk, 0.92, 0.90, ox=x1, oy=tm_yb)
    _, _, x1h, _ = contours_bbox(c_thk_hi)
    reg(fit_mark("thanthakhat-thai.high", None, c_thk_hi, {"_top": (x1h - 50.0, 616.0)}, anchor_x_target=("_top", native_top_x)))

    # ๎ yamakkan U+0E4E (+ .left alternate for tall-tail consonants)
    c_yam = stroke(cubic_chain([
        ((0, 678), (50, 744), (110, 744), (150, 694)),
        ((150, 694), (190, 646), (245, 646), (285, 708)),
    ]), "flat", "flat", w_scale=0.70)
    reg_above("yamakkan-thai", 0x0E4E, c_yam, top_y=796.0, make_left=True, right_inset=70.0, left_scale_x=0.84)

    # ------------------------------------------------------------------
    # 4 THAI TONE MARKS (่ ้ ๊ ๋) — Razor-Clean MiSansTH Architectural Forms!
    # ------------------------------------------------------------------
    def reg_tone(name: str, uni: int, c: List[Contour], right_inset: float):
        x0, _, x1, _ = contours_bbox(c)
        reg(fit_mark(name, uni, c, {"_top": (x1 - right_inset, 592.0)}, anchor_x_target=("_top", native_top_x)))
        c_hi = scale_contours(c, 0.92, 0.88, ox=x1, oy=tm_yb)
        _, _, x1h, _ = contours_bbox(c_hi)
        reg(fit_mark(f"{name}.high", None, c_hi, {"_top": (x1h - right_inset * 0.92, 622.0)}, anchor_x_target=("_top", native_top_x)))

    # ่ maiEk U+0E48 (crisp flat-cut column flush with consonant right stem!)
    c_ek = stroke(_line((0.0, tm_yb), (0.0, 822.0 if S.wght == 400 else 832.0)), "flat", "flat", w_scale=0.86)
    reg(fit_mark("maiEk-thai", 0x0E48, c_ek, {"_top": (-0.13 * wv, 592.0)}, anchor_x_target=("_top", native_top_x)))
    reg(fit_mark("maiEk-thai.high", None, scale_contours(c_ek, 0.92, 0.86, ox=0.0, oy=tm_yb), {"_top": (0.0, 620.0)}, anchor_x_target=("_top", native_top_x)))

    # ้ maiTho U+0E49 (crisp MiSansTH architectural step-hook: smooth top-left shoulder + 100% flush flat bottom bar!)
    tho_ws = 0.82 if S.wght == 400 else 0.78
    tho_w = wv * tho_ws
    tho_h = wh * tho_ws
    tho_ybar = tm_yb + 0.5 * tho_h
    tho_ytop = (816.0 if S.wght == 400 else 834.0) - 0.5 * tho_h
    tho_kx = 76.0 if S.wght == 400 else 86.0
    tho_end = 278.0 if S.wght == 400 else 300.0
    c_tho = (
        stroke(cubic_chain([
            ((0.0, tho_ytop), (44.0, tho_ytop), (tho_kx, tho_ytop - 8.0), (tho_kx, tho_ybar)),
            ((tho_kx, tho_ybar), (tho_kx, tho_ybar - 8.0), (tho_kx, tm_yb + 8.0), (tho_kx, tm_yb)),
        ]), "flat", "flat", w_scale=tho_ws)
        + stroke(_line((tho_kx - 0.5 * tho_w, tho_ybar), (tho_end, tho_ybar)), "flat", "flat", w_scale=tho_ws)
    )
    reg_tone("maiTho-thai", 0x0E49, c_tho, right_inset=78.0 if S.wght == 400 else 84.0)

    # ๊ maiTri U+0E4A (crisp MiSansTH structured double-arch + 100% flush right horizontal foot!)
    tri_ws = 0.72 if S.wght == 400 else 0.64
    tri_w = wv * tri_ws
    tri_h = wh * tri_ws
    tri_ybar = tm_yb + 0.5 * tri_h
    tri_top = (824.0 if S.wght == 400 else 838.0) - 0.5 * tri_h
    tri_val = tri_top - (64.0 if S.wght == 400 else 56.0)
    tri_mid = 112.0 if S.wght == 400 else 122.0
    tri_rx = 2.0 * tri_mid
    tri_end = tri_rx + (78.0 if S.wght == 400 else 84.0)
    c_tri = (
        stroke(cubic_chain([
            ((0.0, tm_yb), (0.0, tm_yb + 46.0), (0.0, tri_top - 48.0), (0.0, tri_top - 36.0)),
            ((0.0, tri_top - 36.0), (0.0, tri_top), (30.0, tri_top), (tri_mid * 0.50, tri_top)),
            ((tri_mid * 0.50, tri_top), (tri_mid * 0.84, tri_top), (tri_mid, tri_top - 12.0), (tri_mid, tri_val)),
            ((tri_mid, tri_val), (tri_mid, tri_top - 12.0), (tri_mid * 1.16, tri_top), (tri_mid * 1.50, tri_top)),
            ((tri_mid * 1.50, tri_top), (tri_rx - 30.0, tri_top), (tri_rx, tri_top), (tri_rx, tri_top - 36.0)),
            ((tri_rx, tri_top - 36.0), (tri_rx, tri_top - 48.0), (tri_rx, tm_yb + 46.0), (tri_rx, tm_yb)),
        ]), "flat", "flat", w_scale=tri_ws, prof=[1.0, 1.0, 0.96, 0.86, 0.96, 1.0, 1.0])
        + stroke(_line((tri_rx - 0.5 * tri_w, tri_ybar), (tri_end, tri_ybar)), "flat", "flat", w_scale=tri_ws)
    )
    reg_tone("maiTri-thai", 0x0E4A, c_tri, right_inset=108.0 if S.wght == 400 else 114.0)

    # ๋ maiChattawa U+0E4B (crisp flat-cut architectural + cross matched to MiSansTH!)
    ch_ws = 0.78 if S.wght == 400 else 0.74
    ch_span = 204.0 if S.wght == 400 else 224.0
    ch_h = 188.0 if S.wght == 400 else 202.0
    ch_yc = tm_yb + 0.5 * ch_h
    c_chatt = (
        stroke(_line((0.0, ch_yc), (ch_span, ch_yc)), "flat", "flat", w_scale=ch_ws)
        + stroke(_line((0.5 * ch_span, tm_yb), (0.5 * ch_span, tm_yb + ch_h)), "flat", "flat", w_scale=ch_ws)
    )
    reg_tone("maiChattawa-thai", 0x0E4B, c_chatt, right_inset=0.5 * ch_span)

    # ------------------------------------------------------------------
    # BELOW-BASE VOWELS (ุ ู ฺ) — CRISP White Gap & Zero-Clip .low Variants!
    # ------------------------------------------------------------------
    def reg_below(name: str, uni: int, c: List[Contour], make_low: bool = False):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        reg(fit_mark(name, uni, c, {"_bottom": (cx, -20.0)}))
        if make_low:
            # Compact .low shifted upward by +38u so ฎุ/ฎู/ฏุ/ฏู/ฤุ stay cleanly inside -360 sTypoDescender!
            c_lo = translate_contours(scale_contours(c, 0.86, 0.78, ox=cx, oy=-90.0), 0.0, 38.0)
            reg(fit_mark(f"{name}.low", None, c_lo, {"_bottom": (cx, -20.0)}))

    # ุ saraU U+0E38 (crisp flat-cut MiSansTH architectural ┐ hook — 100% flush top-right corner!)
    su_ws = 0.84 if S.wght == 400 else 0.80
    su_w = wv * su_ws
    su_h = wh * su_ws
    su_yt = -84.0
    su_ybar = su_yt - 0.5 * su_h
    su_rx = 128.0 if S.wght == 400 else 148.0
    su_vx = su_rx - 0.5 * su_w
    c_u = (
        stroke(_line((0.0, su_ybar), (su_rx, su_ybar)), "flat", "flat", w_scale=su_ws)
        + stroke(_line((su_vx, su_yt), (su_vx, -252.0)), "flat", "flat", w_scale=su_ws)
    )
    reg_below("saraU-thai", 0x0E38, c_u, make_low=True)

    # ู saraUu U+0E39 (sleek MiSansTH smooth U-cup matching บ/ย/น + flush top-left horizontal lip!)
    suu_ws = 0.78 if S.wght == 400 else 0.72
    suu_w = wv * suu_ws
    suu_h = wh * suu_ws
    suu_yt = -84.0
    suu_ybar = suu_yt - 0.5 * suu_h
    suu_lx = 72.0 if S.wght == 400 else 78.0
    suu_rx = 220.0 if S.wght == 400 else 236.0
    suu_mid = 0.5 * (suu_lx + suu_rx)
    suu_hw = 0.5 * (suu_rx - suu_lx)
    suu_yb = -266.0 + 0.5 * suu_h
    c_uu = (
        stroke(_line((0.0, suu_ybar), (suu_lx + 0.5 * suu_w, suu_ybar)), "flat", "flat", w_scale=suu_ws)
        + stroke(cubic_chain([
            ((suu_lx, suu_yt), (suu_lx, suu_yt - 24.0), (suu_lx, -148.0), (suu_lx, -162.0)),
            ((suu_lx, -162.0), (suu_lx, suu_yb + 26.0), (suu_mid - suu_hw * 0.62, suu_yb), (suu_mid, suu_yb)),
            ((suu_mid, suu_yb), (suu_mid + suu_hw * 0.62, suu_yb), (suu_rx, suu_yb + 26.0), (suu_rx, -162.0)),
            ((suu_rx, -162.0), (suu_rx, -148.0), (suu_rx, suu_yt - 24.0), (suu_rx, suu_yt)),
        ]), "flat", "flat", w_scale=suu_ws)
    )
    reg_below("saraUu-thai", 0x0E39, c_uu, make_low=True)
    reg_below("phinthu-thai", 0x0E3A, soft_dot(0.0, -134.0, wv * (1.10 if S.wght == 400 else 0.98), aspect=1.0 / CIRC_X), make_low=False)

    # ------------------------------------------------------------------
    # THAI PUNCTUATION & CURRENCY (ฯ ๆ ฿ ๏ ๚ ๛) — Sleek Modern Forms
    # ------------------------------------------------------------------
    # ฯ paiyannoi U+0E2F (poised formal MiSansTH ฯ with smooth curve matching ๆ!)
    c_pyn = stroke(fillet_polyline([(40, 482), (40, 354), (218, 354), (218, 0)], [0, 58, 34, 0]), "flat", "flat")
    reg(fit_glyph("paiyannoi-thai", 0x0E2F, c_pyn, SB))

    # ๆ maiyamok U+0E46 (formal MiSansTH ๆ: compact crisp upper-left head + straight vertical descending leg!)
    c_mym = (
        stroke(cubic_chain([
            ((146, 352), (70, 352), (42, 392), (46, 466)),
            ((46, 466), (50, B - 0.36 * wh), (144, B - 0.36 * wh), (204, 498)),
            ((204, 498), (238, 456), (238, 378), (238, 265)),
            ((238, 265), (238, 120), (238, 20), (238, -95)),
        ]), "flat", "flat")
    )
    reg(fit_glyph("maiyamok-thai", 0x0E46, c_mym, SB))

    # ฿ baht U+0E3F (matched to compiled 720u Latin cap height + lighter SemiBold bars so 12-15px counters stay open!)
    BH = S.cap_h / TH_SY
    b_y0 = 16.0
    b_y1 = BH - 16.0
    b_h = b_y1 - b_y0
    b_ws = 0.88 if S.wght == 400 else 0.78
    b_bar_ws = 0.66 if S.wght == 400 else 0.56
    b_dx = 0.0 if S.wght == 400 else 18.0
    b_wh = wh * b_ws
    c_baht = (
        stroke(_line((0, b_y0 + cv * 0.82), (0, b_y1 - cv * 0.82)), w_scale=b_ws)
        + stroke(cubic_chain([
            ((0, b_y1 - 0.48 * b_wh), (210 + b_dx, b_y1 - 0.48 * b_wh), (316 + b_dx, b_y1 - 24), (316 + b_dx, b_y0 + b_h * 0.74)),
            ((316 + b_dx, b_y0 + b_h * 0.74), (316 + b_dx, b_y0 + b_h * 0.56), (222 + b_dx, b_y0 + b_h * 0.52), (0, b_y0 + b_h * 0.52)),
        ]), "flat", "flat", w_scale=b_ws)
        + stroke(cubic_chain([
            ((0, b_y0 + b_h * 0.52), (246 + b_dx, b_y0 + b_h * 0.52), (352 + b_dx, b_y0 + b_h * 0.44), (352 + b_dx, b_y0 + b_h * 0.25)),
            ((352 + b_dx, b_y0 + b_h * 0.25), (352 + b_dx, b_y0 + 28), (240 + b_dx, b_y0 + 0.48 * b_wh), (0, b_y0 + 0.48 * b_wh)),
        ]), "flat", "flat", w_scale=b_ws)
        + stroke(_line((176 + 0.5 * b_dx, BH + 38), (176 + 0.5 * b_dx, -40)), w_scale=b_bar_ws)
    )
    reg(fit_glyph("baht-thai", 0x0E3F, c_baht, SB * 0.92, SB * 0.78))

    sb_ring_t = 0.0 if S.wght == 400 else 13.0
    fm_r = 160.0 + sb_ring_t
    c_fm = superellipse_ring(185 + sb_ring_t, 285, fm_r / CIRC_X, fm_r, wv * 0.66, wh * 0.66, 2.1, 2.0) + soft_dot(185 + sb_ring_t, 285, wv * 0.96, aspect=1.0 / CIRC_X)
    reg(fit_glyph("fongman-thai", 0x0E4F, c_fm, SB))

    # ๚ angkhankhu U+0E5A (authentic doubled ฯฯ matching paiyannoi-thai!)
    c_ak = c_pyn + translate_contours(c_pyn, 232.0, 0.0)
    reg(fit_glyph("angkhankhu-thai", 0x0E5A, c_ak, SB))

    # ๛ khomut U+0E5B (authentic Thai spiral ขมวด flourish!)
    c_km = stroke(cubic_chain([
        ((152, 240), (96, 240), (62, 286), (72, 344)),
        ((72, 344), (86, 408), (174, 418), (218, 368)),
        ((218, 368), (264, 314), (242, 212), (166, 178)),
        ((166, 178), (90, 146), (32, 214), (42, 312)),
        ((42, 312), (56, 434), (192, 466), (288, 386)),
        ((288, 386), (344, 338), (398, 256), (478, 282)),
        ((478, 282), (528, 298), (558, 342), (576, 396)),
    ]), "pillow", "pillow", w_scale=0.72)
    reg(fit_glyph("khomut-thai", 0x0E5B, c_km, SB * 0.85))

    # ------------------------------------------------------------------
    # THAI DIGITS (๐-๙, U+0E50-U+0E59) + Tabular Thai Digits (.tnum)
    # ------------------------------------------------------------------
    yb_d = 0.46 * wh
    thai_digit_list: List[Tuple[str, int, List[Contour], float, float]] = []

    # ๐ (0) — crisp taut superellipse ring
    z_rx = 230.0 + sb_ring_t
    c_d0 = superellipse_ring(z_rx, 232, z_rx, 234, wv * 0.90, wh * 0.90, 2.38, 2.28)
    thai_digit_list.append(("zero-thai", 0x0E50, c_d0, SB, SB))

    # ๑ (1)
    c_d1 = stroke(cubic_chain([
        ((204, 152), (104, 152), (56, 218), (56, 308)),
        ((56, 308), (56, 412), (138, 468), (242, 468)),
        ((242, 468), (356, 468), (422, 394), (422, 268)),
        ((422, 268), (422, 132), (356, 26), (192, 0.40 * wh - 18)),
    ]), "pillow", "pillow", w_scale=0.92)
    thai_digit_list.append(("one-thai", 0x0E51, c_d1, SB * 0.85, SB * 0.85))

    # ๒ (2)
    c_d2 = stroke(cubic_chain([
        ((48, 610), (48, 440), (48, 270), (48, 168)),
        ((48, 168), (48, 48), (118, yb_d), (258, yb_d)),
        ((258, yb_d), (402, yb_d), (464, 48), (464, 178)),
        ((464, 178), (464, 315), (446, 444), (382, 444)),
        ((382, 444), (340, 444), (320, 392), (304, 342)),
        ((304, 342), (288, 392), (268, 442), (224, 442)),
        ((224, 442), (176, 442), (176, 340), (196, 246)),
        ((196, 246), (208, 198), (234, 184), (274, 184)),
    ]), "pillow", "pillow", w_scale=0.84, prof=[0.98, 1.0, 1.0, 0.96, 0.78, 0.94, 0.90, 0.86, 0.86])
    thai_digit_list.append(("two-thai", 0x0E52, c_d2, SB * 0.85, SB * 0.85))

    # ๓ (3)
    c_d3 = (
        stroke(cubic_chain([
            ((194, yb_d), (92, yb_d), (48, 56), (48, 185)),
            ((48, 185), (48, 355), (86, 466), (166, 466)),
            ((166, 466), (228, 466), (252, 392), (252, 265)),
            ((252, 265), (252, 215), (252, 182), (252, 152)),
        ]), "pillow", "pillow", w_scale=0.90)
        + stroke(cubic_chain([
            ((252, 290), (262, 405), (302, 466), (366, 466)),
            ((366, 466), (430, 466), (456, 385), (456, 245)),
            ((456, 245), (456, 145), (456, 72), (456, cv)),
        ]), "flat", "pillow", w_scale=0.90)
    )
    thai_digit_list.append(("three-thai", 0x0E53, c_d3, SB * 0.85, SB * 0.85))

    # ๔ (4)
    c_d4_main = (
        stroke(cubic_chain([
            ((420, 610), (410, 505), (376, 456), (270, 446)),
            ((270, 446), (112, 434), (48, 376), (48, 224)),
            ((48, 224), (48, 72), (110, yb_d), (235, yb_d)),
            ((235, yb_d), (320, yb_d), (382, yb_d), (434, yb_d)),
        ]), "pillow", "pillow", w_scale=0.90)
        + stroke(cubic_chain([
            ((384, yb_d), (318, yb_d + 14), (278, 66), (284, 134)),
            ((284, 134), (290, 202), (344, 228), (402, 222)),
        ]), "flat", "pillow", w_scale=0.80)
    )
    thai_digit_list.append(("four-thai", 0x0E54, c_d4_main, SB * 0.85, SB * 0.78))

    # ๕ (5)
    c_d5 = (
        stroke(cubic_chain([
            ((444, 610), (434, 505), (392, 456), (274, 446)),
            ((274, 446), (112, 434), (48, 376), (48, 224)),
            ((48, 224), (48, 72), (110, yb_d), (235, yb_d)),
            ((235, yb_d), (320, yb_d), (382, yb_d), (438, yb_d)),
        ]), "pillow", "pillow", w_scale=0.90)
        + stroke(cubic_chain([
            ((388, yb_d), (320, yb_d + 14), (280, 66), (286, 134)),
            ((286, 134), (292, 202), (346, 228), (404, 222)),
        ]), "flat", "pillow", w_scale=0.80)
        + stroke(cubic_chain([
            ((212, 446), (154, 476), (152, 594), (236, 612)),
            ((236, 612), (324, 626), (342, 514), (264, 448)),
        ]), "flat", "flat", w_scale=0.66)
    )
    thai_digit_list.append(("five-thai", 0x0E55, c_d5, SB * 0.85, SB * 0.78))

    # ๖ (6)
    c_d6 = (
        stroke(cubic_chain([
            ((52, 610), (62, 505), (86, 408), (118, 326)),
        ]), "pillow", "flat", w_scale=0.90)
        + stroke(cubic_chain([
            ((104, 344), (160, 412), (242, 432), (324, 412)),
            ((324, 412), (406, 386), (436, 306), (436, 204)),
            ((436, 204), (436, 74), (358, yb_d), (244, yb_d)),
            ((244, yb_d), (144, yb_d), (94, 44), (96, 148)),
            ((96, 148), (98, 178), (104, 198), (112, 212)),
        ]), "flat", "pillow", w_scale=0.90, prof=[0.84, 0.96, 1.0, 1.0, 0.96, 0.94])
    )
    thai_digit_list.append(("six-thai", 0x0E56, c_d6, SB * 0.85, SB * 0.85))

    # ๗ (7) — slightly tightened horizontal span (532u) for smooth rhythm alongside other Thai digits
    c_d7 = (
        stroke(cubic_chain([
            ((170, yb_d), (84, yb_d), (48, 56), (48, 185)),
            ((48, 185), (48, 355), (82, 464), (154, 464)),
            ((154, 464), (208, 464), (232, 392), (232, 265)),
            ((232, 265), (232, 215), (232, 182), (232, 152)),
        ]), "pillow", "pillow", w_scale=0.84)
        + stroke(cubic_chain([
            ((232, 290), (242, 405), (280, 464), (334, 464)),
            ((334, 464), (382, 464), (396, 395), (396, 255)),
            ((396, 255), (396, 128), (396, yb_d), (454, yb_d)),
            ((454, yb_d), (508, yb_d), (532, 64), (532, 188)),
            ((532, 188), (532, 345), (532, 495), (532, 610)),
        ]), "flat", "pillow", w_scale=0.84)
    )
    thai_digit_list.append(("seven-thai", 0x0E57, c_d7, SB * 0.80, SB * 0.80))

    # ๘ (8)
    c_d8 = stroke(cubic_chain([
        ((444, 610), (434, 505), (394, 456), (278, 446)),
        ((278, 446), (116, 434), (48, 376), (48, 222)),
        ((48, 222), (48, 66), (92, yb_d), (160, yb_d)),
        ((160, yb_d), (212, yb_d), (234, 68), (252, 152)),
        ((252, 152), (270, 68), (296, yb_d), (362, yb_d)),
        ((362, yb_d), (438, yb_d), (468, 66), (464, 154)),
        ((464, 154), (460, 226), (406, 256), (336, 246)),
    ]), "pillow", "pillow", w_scale=0.84, prof=[0.96, 1.0, 1.0, 0.96, 0.76, 0.96, 0.92, 0.88])
    thai_digit_list.append(("eight-thai", 0x0E58, c_d8, SB * 0.85, SB * 0.82))

    # ๙ (9)
    c_d9 = (
        stroke(cubic_chain([
            ((196, yb_d), (90, yb_d), (48, 58), (48, 195)),
            ((48, 195), (48, 365), (96, 466), (186, 466)),
            ((186, 466), (246, 466), (278, 396), (304, 265)),
            ((304, 265), (326, 152), (350, 74), (376, cv)),
        ]), "pillow", "pillow", w_scale=0.90)
        + stroke(cubic_chain([
            ((282, 344), (352, 386), (418, 446), (424, 610)),
        ]), "flat", "pillow", w_scale=0.86)
    )
    thai_digit_list.append(("nine-thai", 0x0E59, c_d9, SB * 0.85, SB * 0.80))

    for dname, uni, dc, dl, dr in thai_digit_list:
        reg(fit_glyph(dname, uni, dc, dl, dr))
        reg(fit_glyph(f"{dname}.tnum", None, dc, SB, fixed_width=620.0))

    return glyphs
