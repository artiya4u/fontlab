"""
Aun Sans (อุ่น แซนส์) — Modern Soft-Rounded Loopless Thai (ไม่มีหัว) Glyph Builders

Harmonized directly with Aun Sans Soft-Rounded Humanist Latin (MiSans / Noto Sans Thai
cross-script philosophy):
  - Clean, open, ultra-readable loopless Thai (ไม่มีหัว) for 11pt-48pt dating app UI
  - Shared superellipse (n = 2.25) bowls & 42% pillowed soft terminals across scripts
  - Complete 44 Thai consonants (ก-ฮ), 43 vowels/tone marks/punctuation/digits, and
    19 OpenType shaping alternates (.less, .left, .high, .low, .lig, .ss01)
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np

from engine import (
    Contour,
    GlyphData,
    StyleParams,
    cap_ext,
    contours_bbox,
    cubic_chain,
    expand_stroke,
    fillet_polyline,
    fit_glyph,
    fit_mark,
    scale_contours,
    soft_dot,
    superellipse_ring,
    translate_contours,
)


def _line(p0: Tuple[float, float], p1: Tuple[float, float], n: int = 8) -> np.ndarray:
    return np.column_stack([
        np.linspace(p0[0], p1[0], n),
        np.linspace(p0[1], p1[1], n),
    ])


def build_thai_glyphs(S: StyleParams) -> Dict[str, GlyphData]:
    glyphs: Dict[str, GlyphData] = {}

    # Loopless Thai matches Latin weight closely (~96%) for seamless mixed paragraphs
    wv = S.l_stem * 0.96   # ~81u Regular, ~119u SemiBold
    wh = S.l_bar * 0.96    # ~71u Regular, ~102u SemiBold
    cv = cap_ext(wv, "pillow")
    B = S.t_body_h         # 565u Thai body height (106.6% of Latin 530u x-height)
    ASC = S.asc_h          # 760u tall tails (ป ฝ ฟ ฬ โ ใ ไ)
    DESC = S.desc_h        # -240u descending tails (ฎ ฏ ฤ ฦ)
    SB = S.sb_thai         # 46u Regular, 42u SemiBold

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

    def base_anchors(contours: List[Contour], top_ratio: float = 0.52, bottom_y: float = -20.0) -> Dict[str, Tuple[float, float]]:
        x0, _, x1, _ = contours_bbox(contours)
        w = x1 - x0
        return {
            "top": (x0 + top_ratio * w, 595.0),
            "bottom": (x0 + 0.52 * w, bottom_y),
        }

    def reg(g: GlyphData) -> None:
        glyphs[g.name] = g

    def reg_base(name: str, uni: Optional[int], c: List[Contour], lsb=None, rsb=None, top_ratio=0.52, bottom_y=-20.0):
        l = SB if lsb is None else lsb
        r = l if rsb is None else rsb
        anc = base_anchors(c, top_ratio=top_ratio, bottom_y=bottom_y)
        reg(fit_glyph(name, uni, c, l, r, anchors=anc))

    # ------------------------------------------------------------------
    # Reusable Loopless Thai Structural Families
    # ------------------------------------------------------------------

    # 1) ก-family arch (soft outward-left beak ปากไก่ -> wide dome -> straight right leg)
    def ko_arch(
        x0: float = 40.0,
        x1: float = 420.0,
        left_bottom: Optional[float] = None,
        right_bottom: Optional[float] = None,
        cap_lb: str = "pillow",
        cap_rb: str = "pillow",
    ) -> List[Contour]:
        lb = cv if left_bottom is None else left_bottom
        rb = cv if right_bottom is None else right_bottom
        w = x1 - x0
        pts = cubic_chain([
            ((x0, lb), (x0, lb + 100), (x0, 260), (x0, 315)),
            ((x0, 315), (x0, 348), (x0 + 28, 368), (x0 + 54, 384)),
            ((x0 + 54, 384), (x0 + 18, 405), (x0 - 20, 424), (x0 - 30, 438)),
            ((x0 - 30, 438), (x0 + 8, 496), (x0 + 72, B - 0.38 * wh), (x0 + 0.46 * w, B - 0.38 * wh)),
            ((x0 + 0.46 * w, B - 0.38 * wh), (x1 - 72, B - 0.38 * wh), (x1, 515), (x1, 415)),
            ((x1, 415), (x1, 280), (x1, 130), (x1, rb)),
        ])
        return stroke(pts, cap_lb, cap_rb)

    # 2) ข / ฃ / ช / ซ family (loopless soft hook -> inward left waist -> rounded U-base -> right stem)
    def kho_khai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        lx = 62.0
        rx = 415.0
        if not notched:
            pts = cubic_chain([
                ((38, 478), (68, B - 0.36 * wh), (155, B - 0.36 * wh), (195, 500)),
                ((195, 500), (225, 452), (175, 392), (112, 355)),
                ((112, 355), (lx, 325), (lx, 265), (lx, 175)),
            ])
        else:
            pts = cubic_chain([
                ((26, 488), (52, B - 0.34 * wh), (98, B - 0.34 * wh), (122, B - 76)),
                ((122, B - 76), (148, B - 0.34 * wh), (202, B - 0.36 * wh), (218, 495)),
                ((218, 495), (235, 448), (178, 392), (118, 355)),
                ((118, 355), (lx, 325), (lx, 265), (lx, 175)),
            ])
        base = cubic_chain([
            ((lx, 185), (lx, 85), (lx + 38, 0.46 * wh), (lx + 118, 0.46 * wh)),
            ((lx + 118, 0.46 * wh), (rx - 108, 0.46 * wh), (rx, 58), (rx, 170)),
            ((rx, 170), (rx, 310), (rx, 435), (rx, B - cv)),
        ])
        c = stroke(pts, "pillow", "flat") + stroke(base, "flat", "pillow")
        if tail:
            c += stroke(cubic_chain([
                ((rx, B - 65), (rx + 18, B - 2), (rx + 56, B + 56), (rx + 96, B + 84)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # 3) ค / ฅ / ศ family (clean wide dome with distinct mid-left inward hook distinguishing ค from ก/ด)
    def kho_khwai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        lx = 40.0
        rx = 420.0
        # Distinct loopless ค inner curved spur on the left leg around y=250
        hook = stroke(cubic_chain([
            ((lx, 235), (lx + 42, 268), (lx + 102, 272), (lx + 148, 250)),
        ]), "flat", "pillow", w_scale=0.84)
        if not notched:
            dome = cubic_chain([
                ((lx, cv), (lx, 185), (lx, 365), (lx + 32, 472)),
                ((lx + 32, 472), (lx + 75, B - 0.36 * wh), (rx - 75, B - 0.36 * wh), (rx - 32, 472)),
                ((rx - 32, 472), (rx, 365), (rx, 185), (rx, cv)),
            ])
        else:
            mid = 0.5 * (lx + rx)
            dome = cubic_chain([
                ((lx, cv), (lx, 185), (lx, 365), (lx + 26, 475)),
                ((lx + 26, 475), (lx + 65, B - 0.36 * wh), (mid - 35, B - 0.36 * wh), (mid, B - 84)),
                ((mid, B - 84), (mid + 35, B - 0.36 * wh), (rx - 65, B - 0.36 * wh), (rx - 26, 475)),
                ((rx - 26, 475), (rx, 365), (rx, 185), (rx, cv)),
            ])
        c = stroke(dome) + hook
        if tail:
            c += stroke(cubic_chain([
                ((rx - 28, B - 48), (rx + 18, B + 12), (rx + 56, B + 56), (rx + 96, B + 86)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # 4) ด / ต family (classic loopless ด: crisp CLOSED lower-left rounded bowl like MiSans ด — 100% distinct from ค!)
    def do_dek_body(notched: bool = False) -> List[Contour]:
        lx = 40.0
        rx = 428.0
        # Clean closed lower-left rounded bowl (y = 0..275) merging smoothly into the left wall
        bowl = stroke(cubic_chain([
            ((lx + 4, 232), (lx + 48, 285), (lx + 152, 282), (lx + 185, 222)),
            ((lx + 185, 222), (lx + 212, 168), (lx + 205, 72), (lx + 155, 26)),
            ((lx + 155, 26), (lx + 108, -6 + 0.48 * wh), (lx + 38, 12), (lx + 4, 72)),
        ]), "flat", "flat", w_scale=0.90)
        # Main dome sweeping from bottom-left up left wall over top and down right leg
        if not notched:
            dome = cubic_chain([
                ((lx + 4, cv + 20), (lx + 4, 215), (lx + 6, 445), (lx + 62, 515)),
                ((lx + 62, 515), (lx + 125, B - 0.36 * wh), (rx - 88, B - 0.36 * wh), (rx - 32, 478)),
                ((rx - 32, 478), (rx, 405), (rx, 240), (rx, cv)),
            ])
        else:
            mid = 0.5 * (lx + rx)
            dome = cubic_chain([
                ((lx + 4, cv + 20), (lx + 4, 215), (lx + 6, 448), (lx + 54, 515)),
                ((lx + 54, 515), (lx + 96, B - 0.36 * wh), (mid - 32, B - 0.36 * wh), (mid, B - 84)),
                ((mid, B - 84), (mid + 32, B - 0.36 * wh), (rx - 75, B - 0.36 * wh), (rx - 28, 480)),
                ((rx - 28, 480), (rx, 405), (rx, 240), (rx, cv)),
            ])
        return bowl + stroke(dome, "pillow", "pillow")

    # 5) บ / ป family (clean square-soft U-box with gentle top-left out-tick clearly separating บ from น!)
    def bo_box(right_top: Optional[float] = None) -> List[Contour]:
        rt = (B - cv) if right_top is None else right_top
        lx = 62.0
        rx = 422.0
        pts = fillet_polyline([
            (lx - 42, B - 0.48 * wh),
            (lx, B - 0.48 * wh),
            (lx, 0.48 * wh),
            (rx, 0.48 * wh),
            (rx, rt),
        ], [0, 18, 48, 48, 0])
        return stroke(pts)

    # 6) ผ / ฝ / พ / ฟ family (clean W-form; ผ/ฝ low center peak + slight top-left inward tick; พ/ฟ full center peak)
    def pho_w_body(low_peak: bool, right_top: float) -> List[Contour]:
        lx = 52.0
        rx = 455.0
        mid = 0.5 * (lx + rx)
        peak_h = 335.0 if low_peak else (B - 18.0)
        if low_peak:
            # ผ/ฝ: gentle top-left inward shoulder hint + low center peak
            pts = fillet_polyline([
                (lx + 42, B - 0.46 * wh),
                (lx, B - 0.46 * wh),
                (lx, 0.52 * wh),
                (mid, peak_h),
                (rx, 0.52 * wh),
                (rx, right_top),
            ], [0, 18, 22, 24, 22, 0])
        else:
            # พ/ฟ: sleek open W with subtle outward top-left tip + full-height center peak
            pts = fillet_polyline([
                (lx - 32, B - 0.46 * wh),
                (lx, B - 0.46 * wh),
                (lx, 0.52 * wh),
                (mid, peak_h),
                (rx, 0.52 * wh),
                (rx, right_top),
            ], [0, 18, 22, 24, 22, 0])
        return stroke(pts)

    # 7) ล / ส family (ultra-clean loopless ล: full dome over soft lower-left rising belly into right stem!)
    def lo_ling_body(tail: bool = False, ss01: bool = False) -> List[Contour]:
        rx = 415.0
        left_end_y = 335.0 if ss01 else 380.0
        # Outer arch from baseline right up right wall, over top dome, curving softly down left
        outer = cubic_chain([
            ((rx, cv), (rx, 185), (rx, 345), (rx, 435)),
            ((rx, 435), (rx, 520), (345, B - 0.36 * wh), (225, B - 0.36 * wh)),
            ((225, B - 0.36 * wh), (110, B - 0.36 * wh), (45, 515), (42, 435)),
            ((42, 435), (40, 412), (40, 398), (40, left_end_y)),
        ])
        # Iconic loopless ล inner wave: curves from lower-left bottom (85, 28) up into a warm arch hitting right stem at y=225
        inner = cubic_chain([
            ((118, 0.48 * wh), (62, 52), (58, 165), (105, 245)),
            ((105, 245), (155, 322), (275, 330), (355, 275)),
            ((355, 275), (392, 248), (rx, 210), (rx, 165)),
        ])
        c = stroke(outer) + stroke(inner, "pillow", "flat", w_scale=0.94)
        if tail:
            end_x = 528.0 if ss01 else 505.0
            end_y = B + 104.0 if ss01 else B + 86.0
            c += stroke(cubic_chain([
                ((rx - 36, B - 48), (rx + 12, B + 14), (rx + 48, B + 56), (end_x, end_y)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # 8) อ / ฮ family (loopless อ: shared Latin 'o' superellipse + clean mid-left inward tongue!)
    def o_ang_body(tail: bool = False) -> List[Contour]:
        lx = 48.0
        rx = 435.0
        # Open-left superellipse bowl starting from mid-left tongue (195, 285)
        pts = cubic_chain([
            ((210, 290), (125, 290), (lx, 265), (lx, 175)),
            ((lx, 175), (lx, 68), (lx + 58, 0.46 * wh), (240, 0.46 * wh)),
            ((240, 0.46 * wh), (372, 0.46 * wh), (rx, 72), (rx, 245)),
            ((rx, 245), (rx, 435), (rx - 48, B - 0.36 * wh), (255, B - 0.36 * wh)),
            ((255, B - 0.36 * wh), (145, B - 0.36 * wh), (78, B - 32), (48, B - 88)),
        ])
        c = stroke(pts)
        if tail:
            c += stroke(cubic_chain([
                ((rx - 45, B - 46), (rx + 14, B + 18), (rx + 48, B + 74), (rx + 96, B + 68)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # ------------------------------------------------------------------
    # ALL 44 LOOPLESS THAI CONSONANTS (U+0E01 - U+0E2E)
    # ------------------------------------------------------------------

    # 1. ก koKai U+0E01
    reg_base("koKai-thai", 0x0E01, ko_arch())

    # 2. ข khoKhai U+0E02
    reg_base("khoKhai-thai", 0x0E02, kho_khai_body(notched=False, tail=False))

    # 3. ฃ khoKhuat U+0E03
    reg_base("khoKhuat-thai", 0x0E03, kho_khai_body(notched=True, tail=False))

    # 4. ค khoKhwai U+0E04
    reg_base("khoKhwai-thai", 0x0E04, kho_khwai_body(notched=False, tail=False))

    # 5. ฅ khoKhon U+0E05
    reg_base("khoKhon-thai", 0x0E05, kho_khwai_body(notched=True, tail=False))

    # 6. ฆ khoRakhang U+0E06 (notched ข left + descending middle stem curving into open right bowl)
    c_kr = (
        stroke(cubic_chain([
            ((26, 488), (52, B - 0.34 * wh), (98, B - 0.34 * wh), (122, B - 76)),
            ((122, B - 76), (148, B - 0.34 * wh), (202, B - 0.36 * wh), (218, 495)),
            ((218, 495), (235, 448), (165, 385), (105, 345)),
            ((105, 345), (58, 312), (58, 195), (58, cv)),
        ]), "pillow", "pillow")
        + stroke(cubic_chain([
            ((58, 165), (125, 65), (215, 0.46 * wh), (335, 0.46 * wh)),
            ((335, 0.46 * wh), (425, 0.46 * wh), (465, 65), (465, 185)),
            ((465, 185), (465, 325), (465, 445), (465, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("khoRakhang-thai", 0x0E06, c_kr)

    # 7. ง ngoNgu U+0E07 (sleek right vertical stem + crisp diagonal sweep up-left)
    c_ng = stroke(fillet_polyline([(245, B - cv), (245, 0.52 * wh), (22, 225)], [0, 26, 0]))
    reg_base("ngoNgu-thai", 0x0E07, c_ng, SB * 1.05)

    # 8. จ choChan U+0E08 (unmistakable loopless จ: narrower, diagonal lower-left slant + open left side — 100% distinct from อ!)
    c_ch = stroke(cubic_chain([
        ((185, 255), (125, 255), (85, 255), (65, 242)),
        ((65, 242), (105, 152), (168, 52), (218, 0.48 * wh)),
        ((218, 0.48 * wh), (305, 0.48 * wh), (368, 82), (368, 245)),
        ((368, 245), (368, 435), (322, B - 0.36 * wh), (205, B - 0.36 * wh)),
        ((205, B - 0.36 * wh), (112, B - 0.36 * wh), (55, B - 48), (32, B - 115)),
    ]))
    reg_base("choChan-thai", 0x0E08, c_ch, SB * 0.95)

    # 9. ฉ choChing U+0E09 (clean loopless ฉ: left stem down to rounded U-base curving up right & arching left over top!)
    c_ching = stroke(cubic_chain([
        ((48, B - cv), (48, 310), (48, 175), (48, 125)),
        ((48, 125), (48, 42), (118, 0.46 * wh), (235, 0.46 * wh)),
        ((235, 0.46 * wh), (365, 0.46 * wh), (425, 78), (425, 235)),
        ((425, 235), (425, 425), (378, B - 0.36 * wh), (268, B - 0.36 * wh)),
        ((268, B - 0.36 * wh), (208, B - 0.36 * wh), (168, B - 48), (152, B - 102)),
    ]))
    reg_base("choChing-thai", 0x0E09, c_ching)

    # 10. ช choChang U+0E0A
    reg_base("choChang-thai", 0x0E0A, kho_khai_body(notched=False, tail=True), top_ratio=0.44)

    # 11. ซ soSo U+0E0B
    reg_base("soSo-thai", 0x0E0B, kho_khai_body(notched=True, tail=True), top_ratio=0.44)

    # 12. ฌ choChoe U+0E0C (ท-left + right U-bowl)
    c_zh = (
        stroke(_line((42, B - cv), (42, cv)))
        + stroke(cubic_chain([
            ((42, 235), (92, 425), (155, B - 0.36 * wh), (235, B - 0.36 * wh)),
            ((235, B - 0.36 * wh), (315, B - 0.36 * wh), (332, 472), (332, 345)),
            ((332, 345), (332, 185), (332, 95), (332, 58)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((332, 115), (332, 38), (392, 0.46 * wh), (468, 0.46 * wh)),
            ((468, 0.46 * wh), (545, 0.46 * wh), (595, 58), (595, 165)),
            ((595, 165), (595, 315), (595, 445), (595, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("choChoe-thai", 0x0E0C, c_zh)

    # 13. ญ yoYing U+0E0D + yoYing-thai.less (ก-arch + right U-bowl + graceful curved foot underneath)
    c_yy_top = (
        ko_arch(x0=40.0, x1=332.0, right_bottom=72.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((332, 118), (332, 42), (388, 0.46 * wh), (462, 0.46 * wh)),
            ((462, 0.46 * wh), (538, 0.46 * wh), (588, 58), (588, 165)),
            ((588, 165), (588, 315), (588, 445), (588, B - cv)),
        ]), "flat", "pillow")
    )
    c_yy_foot = stroke(cubic_chain([
        ((472, -108), (442, -172), (345, -182), (242, -158)),
    ]), "pillow", "pillow", w_scale=0.80)
    reg_base("yoYing-thai", 0x0E0D, c_yy_top + c_yy_foot, bottom_y=-245.0)
    reg_base("yoYing-thai.less", None, c_yy_top, bottom_y=-20.0)

    # 14. ฎ doChada U+0E0E (ก-arch + crisp descending single bottom curl)
    c_dc = (
        ko_arch(x0=40.0, x1=395.0, right_bottom=-115.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((395, -110), (395, -208), (322, DESC + 0.48 * wh), (242, DESC + 0.48 * wh)),
            ((242, DESC + 0.48 * wh), (175, DESC + 0.48 * wh), (138, -172), (168, -125)),
        ]), "flat", "pillow", w_scale=0.86)
    )
    reg_base("doChada-thai", 0x0E0E, c_dc, bottom_y=-255.0)

    # 15. ฏ toPatak U+0E0F (ก-arch + crisp descending double-wave foot)
    c_tp = (
        ko_arch(x0=40.0, x1=400.0, right_bottom=-88.0, cap_rb="flat")
        + stroke(fillet_polyline([
            (400, -82), (400, -175), (325, -112), (252, -205), (175, -112), (118, -185), (195, DESC + 0.46 * wh), (318, DESC + 0.46 * wh)
        ], [0, 18, 14, 16, 14, 18, 22, 0]), "flat", "pillow", w_scale=0.78)
    )
    reg_base("toPatak-thai", 0x0E0F, c_tp, bottom_y=-255.0)

    # 16. ฐ thoThan U+0E10 + thoThan-thai.less (clean loopless ฐ arch + detached double-wave base)
    c_tt_top = stroke(cubic_chain([
        ((85, B - 88), (135, B - 0.36 * wh), (295, B - 0.36 * wh), (362, 505)),
        ((362, 505), (412, 445), (415, 295), (405, 135)),
        ((405, 135), (398, 42), (325, 0.48 * wh), (195, 0.48 * wh)),
        ((195, 0.48 * wh), (125, 0.48 * wh), (82, 0.48 * wh), (52, 0.48 * wh)),
    ]))
    c_tt_base = stroke(fillet_polyline([
        (72, -165), (155, -110), (238, -185), (322, -110), (408, -182)
    ], [0, 18, 18, 18, 0]), "pillow", "pillow", w_scale=0.76)
    reg_base("thoThan-thai", 0x0E10, c_tt_top + c_tt_base, bottom_y=-245.0)
    reg_base("thoThan-thai.less", None, c_tt_top, bottom_y=-20.0)

    # 17. ฑ thoNangmontho U+0E11 (notched top-left crest + left leg + ท-arch right leg)
    c_tn = (
        stroke(cubic_chain([
            ((26, 488), (52, B - 0.34 * wh), (98, B - 0.34 * wh), (122, B - 76)),
            ((122, B - 76), (148, B - 0.34 * wh), (202, B - 0.36 * wh), (212, 462)),
            ((212, 462), (212, 275), (212, 125), (212, cv)),
        ]), "pillow", "pillow")
        + stroke(cubic_chain([
            ((212, 225), (272, 415), (338, B - 0.36 * wh), (415, B - 0.36 * wh)),
            ((415, B - 0.36 * wh), (492, B - 0.36 * wh), (508, 472), (508, 345)),
            ((508, 345), (508, 195), (508, 95), (508, cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoNangmontho-thai", 0x0E11, c_tn)

    # 18. ฒ thoPhuthao U+0E12 (ต-notched left half + right U-bowl)
    lx_t = 40.0
    mx_t = 355.0
    mid_t = 0.5 * (lx_t + mx_t)
    c_tph = (
        stroke(cubic_chain([
            ((lx_t + 140, 215), (lx_t + 102, 272), (lx_t + 32, 272), (lx_t + 6, 210)),
            ((lx_t + 6, 210), (lx_t - 4, 148), (lx_t + 8, 52), (lx_t + 65, 0.48 * wh)),
            ((lx_t + 65, 0.48 * wh), (lx_t + 132, 0.48 * wh), (lx_t + 158, 82), (lx_t + 150, 168)),
        ]), "pillow", "flat", w_scale=0.84)
        + stroke(cubic_chain([
            ((lx_t + 8, 190), (lx_t + 8, 340), (lx_t + 20, 472), (lx_t + 58, 515)),
            ((lx_t + 58, 515), (lx_t + 92, B - 0.36 * wh), (mid_t - 28, B - 0.36 * wh), (mid_t, B - 78)),
            ((mid_t, B - 78), (mid_t + 28, B - 0.36 * wh), (mx_t - 62, B - 0.36 * wh), (mx_t - 24, 480)),
            ((mx_t - 24, 480), (mx_t, 405), (mx_t, 215), (mx_t, 68)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((mx_t, 118), (mx_t, 42), (mx_t + 55, 0.46 * wh), (mx_t + 128, 0.46 * wh)),
            ((mx_t + 128, 0.46 * wh), (mx_t + 205, 0.46 * wh), (mx_t + 252, 58), (mx_t + 252, 165)),
            ((mx_t + 252, 165), (mx_t + 252, 315), (mx_t + 252, 445), (mx_t + 252, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoPhuthao-thai", 0x0E12, c_tph)

    # 19. ณ noNen U+0E13 (ก-arch + right น U-bowl + subtle right foot)
    c_nn = (
        ko_arch(x0=40.0, x1=332.0, right_bottom=72.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((332, 118), (332, 42), (388, 0.46 * wh), (462, 0.46 * wh)),
            ((462, 0.46 * wh), (538, 0.46 * wh), (588, 58), (588, 165)),
        ]), "flat", "flat")
        + stroke(_line((588, B - cv), (588, cv)))
    )
    reg_base("noNen-thai", 0x0E13, c_nn)

    # 20. ด doDek U+0E14
    reg_base("doDek-thai", 0x0E14, do_dek_body(notched=False))

    # 21. ต toTao U+0E15
    reg_base("toTao-thai", 0x0E15, do_dek_body(notched=True))

    # 22. ถ thoThung U+0E16 (clean loopless ถ: ก-arch with crisp inward bottom-left curved foot!)
    c_th = (
        ko_arch(x0=40.0, x1=420.0, left_bottom=115.0, cap_lb="flat")
        + stroke(cubic_chain([
            ((40, 128), (40, 48), (82, 0.48 * wh), (155, 0.48 * wh)),
        ]), "flat", "pillow")
    )
    reg_base("thoThung-thai", 0x0E16, c_th)

    # 23. ท thoThahan U+0E17 (sleek modern loopless ท: subtle top-left outward tip + humanist arch)
    c_t1 = (
        stroke(fillet_polyline([(14, B - 0.48 * wh), (52, B - 0.48 * wh), (52, cv)], [0, 18, 0]))
        + stroke(cubic_chain([
            ((52, 235), (105, 430), (175, B - 0.36 * wh), (268, B - 0.36 * wh)),
            ((268, B - 0.36 * wh), (368, B - 0.36 * wh), (392, 472), (392, 345)),
            ((392, 345), (392, 195), (392, 95), (392, cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoThahan-thai", 0x0E17, c_t1)

    # 24. ธ thoThong U+0E18 (clean loopless ธ: flat top bar -> left leg -> flat base -> right leg tucking in)
    lx_th = 45.0
    rx_th = 392.0
    c_thong = (
        stroke(fillet_polyline([(rx_th - 18, B - 0.48 * wh), (lx_th, B - 0.48 * wh), (lx_th, 0.48 * wh), (rx_th, 0.48 * wh), (rx_th, 325)], [0, 34, 42, 42, 0]), "pillow", "flat")
        + stroke(cubic_chain([
            ((rx_th, 315), (rx_th, 392), (rx_th - 48, 412), (rx_th - 135, 412)),
            ((rx_th - 135, 412), (lx_th + 65, 412), (lx_th + 20, 412), (lx_th, 412)),
        ]), "flat", "flat")
    )
    reg_base("thoThong-thai", 0x0E18, c_thong)

    # 25. น noNu U+0E19 (ultra-readable loopless น: sleek Latin-u curved bottom with clean right vertical leg descending to baseline!)
    c_no = (
        stroke(cubic_chain([
            ((48, B - cv), (48, 295), (48, 175), (60, 108)),
            ((60, 108), (88, 24), (168, 0.46 * wh), (242, 0.46 * wh)),
            ((242, 0.46 * wh), (318, 0.46 * wh), (378, 52), (402, 165)),
        ]), "pillow", "flat", prof=[1.0, 1.0, 1.0, 0.88])
        + stroke(_line((402, B - cv), (402, cv)))
    )
    reg_base("noNu-thai", 0x0E19, c_no)

    # 26. บ boBaimai U+0E1A
    reg_base("boBaimai-thai", 0x0E1A, bo_box())

    # 27. ป poPla U+0E1B (tall ascending right stem to +760, left-shifted top anchor)
    reg_base("poPla-thai", 0x0E1B, bo_box(right_top=ASC - cv), top_ratio=0.34)

    # 28. ผ phoPhung U+0E1C
    reg_base("phoPhung-thai", 0x0E1C, pho_w_body(low_peak=True, right_top=B - cv))

    # 29. ฝ foFa U+0E1D
    reg_base("foFa-thai", 0x0E1D, pho_w_body(low_peak=True, right_top=ASC - cv), top_ratio=0.34)

    # 30. พ phoPhan U+0E1E
    reg_base("phoPhan-thai", 0x0E1E, pho_w_body(low_peak=False, right_top=B - cv))

    # 31. ฟ foFan U+0E1F
    reg_base("foFan-thai", 0x0E1F, pho_w_body(low_peak=False, right_top=ASC - cv), top_ratio=0.34)

    # 32. ภ phoSamphao U+0E20 (clean loopless ภ: ก-arch with gentle outward bottom-left curve mirroring ถ!)
    c_ps = (
        ko_arch(x0=95.0, x1=475.0, left_bottom=115.0, cap_lb="flat")
        + stroke(cubic_chain([
            ((95, 128), (95, 48), (62, 0.48 * wh), (12, 0.48 * wh)),
        ]), "flat", "pillow")
    )
    reg_base("phoSamphao-thai", 0x0E20, c_ps)

    # 33. ม moMa U+0E21 (clean MiSans-style loopless ม: straight left vertical leg to baseline + smooth sweeping curved U-belly from y=195 to right vertical stem!)
    c_mo = (
        stroke(_line((52, B - cv), (52, cv)))
        + stroke(cubic_chain([
            ((52, 205), (92, 95), (168, 0.46 * wh), (275, 0.46 * wh)),
            ((275, 0.46 * wh), (368, 0.46 * wh), (408, 62), (408, 175)),
            ((408, 175), (408, 315), (408, 445), (408, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("moMa-thai", 0x0E21, c_mo)

    # 34. ย yoYak U+0E22 (unmistakable crisp inward waist pinch เอว ย + soft U-base + right stem)
    lx_y = 52.0
    rx_y = 418.0
    c_yo = (
        stroke(cubic_chain([
            ((lx_y, B - cv), (lx_y, 385), (lx_y + 28, 338), (lx_y + 128, 305)),
            ((lx_y + 128, 305), (lx_y + 25, 275), (lx_y - 8, 215), (lx_y - 8, 145)),
        ]), "pillow", "flat")
        + stroke(fillet_polyline([(lx_y - 8, 155), (lx_y - 8, 0.48 * wh), (rx_y, 0.48 * wh), (rx_y, B - cv)], [0, 46, 46, 0]), "flat", "pillow")
    )
    reg_base("yoYak-thai", 0x0E22, c_yo)

    # 35. ร roRua U+0E23 (+ roRua-thai.ss01) — sleek romantic loopless S-wave!
    def build_ro_rua(ss01: bool = False) -> List[Contour]:
        top_end_x = 295.0 if ss01 else 268.0
        pts = cubic_chain([
            ((48, 32), (105, 0.46 * wh), (205, 15), (218, 118)),
            ((218, 118), (232, 225), (165, 315), (92, 378)),
            ((92, 378), (28, 432), (48, B - 0.36 * wh), (155, B - 0.36 * wh)),
            ((155, B - 0.36 * wh), (218, B - 0.36 * wh), (top_end_x - 28, B - 12), (top_end_x, B - 4)),
        ])
        return stroke(pts)

    reg_base("roRua-thai", 0x0E23, build_ro_rua(False))
    reg_base("roRua-thai.ss01", None, build_ro_rua(True))

    # 36. ล loLing U+0E25 (+ loLing-thai.ss01)
    reg_base("loLing-thai", 0x0E25, lo_ling_body(tail=False, ss01=False))
    reg_base("loLing-thai.ss01", None, lo_ling_body(tail=False, ss01=True))

    # 37. ว woWaen U+0E27 (clean modern crescent arch)
    c_wo = stroke(cubic_chain([
        ((38, B - 68), (115, B - 0.36 * wh), (255, B - 0.36 * wh), (318, 488)),
        ((318, 488), (368, 425), (368, 225), (332, 118)),
        ((332, 118), (298, 22), (205, 0.46 * wh), (102, 28)),
    ]))
    reg_base("woWaen-thai", 0x0E27, c_wo, SB * 0.95)

    # 38. ศ soSala U+0E28
    reg_base("soSala-thai", 0x0E28, kho_khwai_body(notched=False, tail=True), top_ratio=0.44)

    # 39. ษ soRusi U+0E29 (บ-box + crisp mid-right inward bar ไส้ ษ)
    c_sr = bo_box() + stroke(_line((255, 290), (422, 290)), "pillow", "flat", w_scale=0.84)
    reg_base("soRusi-thai", 0x0E29, c_sr)

    # 40. ส soSua U+0E2A (+ soSua-thai.ss01)
    reg_base("soSua-thai", 0x0E2A, lo_ling_body(tail=True, ss01=False), top_ratio=0.44)
    reg_base("soSua-thai.ss01", None, lo_ling_body(tail=True, ss01=True), top_ratio=0.44)

    # 41. ห hoHip U+0E2B (unmistakable MiSans-style loopless ห: left leg + rising diagonal into crisp open upper-right curved hook & right leg!)
    c_ho = (
        stroke(_line((48, B - cv), (48, cv)))
        + stroke(cubic_chain([
            ((48, 185), (118, 335), (212, 435), (305, 435)),
            ((305, 435), (385, 435), (412, 378), (412, 265)),
            ((412, 265), (412, 155), (412, 85), (412, cv)),
        ]), "flat", "pillow")
        + stroke(cubic_chain([
            ((228, B - 0.38 * wh), (295, B - 0.38 * wh), (382, B - 48), (412, 425)),
        ]), "pillow", "flat", w_scale=0.88)
    )
    reg_base("hoHip-thai", 0x0E2B, c_ho)

    # 42. ฬ loChula U+0E2C (พ-W + tall rising right stem with graceful soft top-left curl!)
    rx_lc = 455.0
    c_lc = (
        pho_w_body(low_peak=False, right_top=ASC - 72.0)
        + stroke(cubic_chain([
            ((rx_lc, ASC - 78), (rx_lc, ASC - 12), (rx_lc - 45, ASC + 12), (rx_lc - 95, ASC - 18)),
            ((rx_lc - 95, ASC - 18), (rx_lc - 130, ASC - 42), (rx_lc - 115, ASC - 88), (rx_lc - 68, ASC - 82)),
        ]), "flat", "pillow", w_scale=0.82)
    )
    reg_base("loChula-thai", 0x0E2C, c_lc, top_ratio=0.34)

    # 43. อ oAng U+0E2D
    reg_base("oAng-thai", 0x0E2D, o_ang_body(tail=False))

    # 44. ฮ hoNokhuk U+0E2E
    reg_base("hoNokhuk-thai", 0x0E2E, o_ang_body(tail=True), top_ratio=0.44)

    # ------------------------------------------------------------------
    # LEADING VOWELS (เ แ โ ใ ไ) — Pure sleek loopless forms
    # ------------------------------------------------------------------
    def sara_e_shape(dx: float = 0.0) -> List[Contour]:
        return stroke(cubic_chain([
            ((40 + dx, B - cv), (40 + dx, 290), (40 + dx, 115), (44 + dx, 62)),
            ((44 + dx, 62), (48 + dx, 18), (78 + dx, 0.46 * wh), (118 + dx, 0.46 * wh)),
        ]))

    reg(fit_glyph("saraE-thai", 0x0E40, sara_e_shape(0.0), SB * 1.1, SB * 0.85))
    reg(fit_glyph("saraAe-thai", 0x0E41, sara_e_shape(0.0) + sara_e_shape(185.0), SB * 1.0, SB * 0.85))

    # โ U+0E42 (tall stem curving smoothly OVER-LEFT into shepherd's crook)
    sx_o = 195.0
    c_so = stroke(cubic_chain([
        ((sx_o + 55, 0.46 * wh), (sx_o + 15, 0.46 * wh), (sx_o, 22), (sx_o, 85)),
        ((sx_o, 85), (sx_o, 320), (sx_o, 540), (sx_o, 665)),
        ((sx_o, 665), (sx_o, ASC + 6), (sx_o - 78, ASC + 12), (sx_o - 135, ASC - 28)),
        ((sx_o - 135, ASC - 28), (sx_o - 175, ASC - 58), (sx_o - 175, ASC - 102), (sx_o - 148, ASC - 132)),
    ]))
    reg(fit_glyph("saraO-thai", 0x0E42, c_so, SB * 0.75, SB * 0.85))

    # ใ U+0E43 (tall stem curving OVER-LEFT into open modern spiral ไม้ม้วน)
    sx_mm = 195.0
    c_mm = stroke(cubic_chain([
        ((sx_mm + 55, 0.46 * wh), (sx_mm + 15, 0.46 * wh), (sx_mm, 22), (sx_mm, 85)),
        ((sx_mm, 85), (sx_mm, 320), (sx_mm, 540), (sx_mm, 665)),
        ((sx_mm, 665), (sx_mm, ASC + 6), (sx_mm - 82, ASC + 12), (sx_mm - 138, ASC - 35)),
        ((sx_mm - 138, ASC - 35), (sx_mm - 178, ASC - 85), (sx_mm - 145, ASC - 165), (sx_mm - 75, ASC - 165)),
        ((sx_mm - 75, ASC - 165), (sx_mm - 18, ASC - 165), (sx_mm - 12, ASC - 95), (sx_mm - 62, ASC - 78)),
    ]))
    reg(fit_glyph("saraAiMaimuan-thai", 0x0E43, c_mm, SB * 0.75, SB * 0.85))

    # ไ U+0E44 (tall stem + crisp wide-open diagonal zig-zag ไม้มลาย)
    sx_ml = 215.0
    c_ml = stroke(fillet_polyline([
        (sx_ml + 52, 0.46 * wh),
        (sx_ml, 0.46 * wh),
        (sx_ml, 555),
        (sx_ml - 145, 645),
        (sx_ml - 15, 692),
        (sx_ml - 145, ASC + 18),
    ], [0, 26, 16, 12, 12, 0]))
    reg(fit_glyph("saraAiMaimalai-thai", 0x0E44, c_ml, SB * 0.70, SB * 0.85))

    # ------------------------------------------------------------------
    # FOLLOWING VOWELS (ะ า ำ ๅ ฤ ฦ)
    # ------------------------------------------------------------------
    def half_sara_a(dy: float) -> List[Contour]:
        return stroke(cubic_chain([
            ((35, 165 + dy), (75, 85 + dy), (185, 65 + dy), (255, 118 + dy)),
            ((255, 118 + dy), (295, 148 + dy), (308, 195 + dy), (295, 228 + dy)),
        ]), w_scale=0.86)

    reg(fit_glyph("saraA-thai", 0x0E30, half_sara_a(0.0) + half_sara_a(275.0), SB * 0.9))

    def sara_aa_shape(bottom_y: Optional[float] = None) -> List[Contour]:
        by = cv if bottom_y is None else bottom_y
        return stroke(cubic_chain([
            ((25, B - 88), (82, B - 0.36 * wh), (205, B - 0.36 * wh), (272, B - 55)),
            ((272, B - 55), (322, 465), (322, 355), (322, 220)),
            ((322, 220), (322, 130), (322, 70), (322, by)),
        ]))

    reg(fit_glyph("saraAa-thai", 0x0E32, sara_aa_shape(), SB * 0.75, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai", 0x0E45, sara_aa_shape(bottom_y=-165.0), SB * 0.75, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai.lig", None, sara_aa_shape(bottom_y=-165.0), SB * 0.45, SB * 1.0))

    c_am = superellipse_ring(-55.0, 688.0, 56.0, 56.0, wv * 0.56, wh * 0.56, 2.1, 2.0) + sara_aa_shape()
    reg(GlyphData("saraAm-thai", 0x0E33, 410.0, translate_contours(c_am, 25.0, 0.0)))

    # ฤ U+0E24 (loopless ถ + long descending right leg)
    c_ru = (
        ko_arch(x0=40.0, x1=355.0, left_bottom=115.0, right_bottom=DESC + cv, cap_lb="flat")
        + stroke(cubic_chain([((40, 128), (40, 48), (82, 0.48 * wh), (150, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("ru-thai", 0x0E24, c_ru, bottom_y=-255.0)

    # ฦ U+0E26 (loopless ภ + long descending right leg)
    c_lu = (
        ko_arch(x0=95.0, x1=410.0, left_bottom=115.0, right_bottom=DESC + cv, cap_lb="flat")
        + stroke(cubic_chain([((95, 128), (95, 48), (62, 0.48 * wh), (12, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("lu-thai", 0x0E26, c_lu, bottom_y=-255.0)

    # ------------------------------------------------------------------
    # ABOVE-BASE COMBINING VOWELS & MARKS (zero width, crisp loopless)
    # ------------------------------------------------------------------
    def reg_above(name: str, uni: Optional[int], c: List[Contour], top_y: float = 795.0, make_left: bool = False):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        anc = {"_top": (cx, 595.0), "top": (cx, top_y)}
        reg(fit_mark(name, uni, c, anc, center_x_offset=0.0))
        if make_left:
            c_left = scale_contours(c, 0.86, 0.96, ox=cx, oy=625.0)
            anc_l = {"_top": (cx + 18.0, 595.0), "top": (cx - 12.0, top_y)}
            reg(fit_mark(f"{name}.left", None, c_left, anc_l, center_x_offset=-42.0))

    def sara_i_base() -> List[Contour]:
        return (
            stroke(cubic_chain([
                ((0, 635), (15, 722), (85, 756), (165, 756)),
                ((165, 756), (245, 756), (305, 722), (318, 635)),
            ]), "flat", "flat", w_scale=0.68)
            + stroke(_line((0, 635), (318, 635)), "pillow", "pillow", w_scale=0.66)
        )

    c_i = sara_i_base()
    reg_above("saraI-thai", 0x0E34, c_i, make_left=True)

    c_ii = c_i + stroke(_line((308, 638), (308, 790)), "flat", "pillow", w_scale=0.66)
    reg_above("saraIi-thai", 0x0E35, c_ii, top_y=810.0, make_left=True)

    c_ue = c_i + superellipse_ring(280.0, 756.0, 44.0, 44.0, wv * 0.44, wh * 0.44, 2.1, 2.0)
    reg_above("saraUe-thai", 0x0E36, c_ue, top_y=812.0, make_left=True)

    c_uee = (
        c_i
        + stroke(_line((235, 645), (235, 790)), "flat", "pillow", w_scale=0.62)
        + stroke(_line((312, 638), (312, 790)), "flat", "pillow", w_scale=0.62)
    )
    reg_above("saraUee-thai", 0x0E37, c_uee, top_y=810.0, make_left=True)

    # ั maiHanAkat U+0E31 (sleek loopless sweeping arc!)
    c_mha = stroke(cubic_chain([
        ((42, 718), (85, 635), (195, 624), (268, 672)),
        ((268, 672), (308, 702), (318, 748), (302, 788)),
    ]), w_scale=0.70)
    reg_above("maiHanAkat-thai", 0x0E31, c_mha, top_y=805.0, make_left=True)

    c_nik = superellipse_ring(0.0, 688.0, 56.0, 56.0, wv * 0.56, wh * 0.56, 2.1, 2.0)
    reg_above("nikhahit-thai", 0x0E4D, c_nik, top_y=795.0, make_left=True)

    # ็ maiTaikhu U+0E47 (clean loopless small ๘-wave with rising tail)
    c_mtk = stroke(cubic_chain([
        ((38, 668), (58, 748), (138, 756), (178, 712)),
        ((178, 712), (208, 672), (178, 635), (132, 635)),
    ]), "pillow", "flat", w_scale=0.60) + stroke(cubic_chain([
        ((132, 635), (205, 635), (262, 668), (295, 730)),
        ((295, 730), (312, 758), (328, 782), (348, 798)),
    ]), "flat", "pillow", w_scale=0.60)
    reg_above("maiTaikhu-thai", 0x0E47, c_mtk, top_y=808.0, make_left=False)

    # ์ thanthakhat U+0E4C (clean loopless การันต์!)
    c_thk = stroke(cubic_chain([
        ((45, 715), (78, 638), (155, 642), (178, 715)),
        ((178, 715), (195, 765), (235, 790), (282, 772)),
    ]), w_scale=0.66)
    reg_above("thanthakhat-thai", 0x0E4C, c_thk, top_y=805.0, make_left=False)
    x0, _, x1, _ = contours_bbox(c_thk)
    cx_t = 0.5 * (x0 + x1)
    reg(fit_mark("thanthakhat-thai.high", None, scale_contours(c_thk, 0.88, 0.85, ox=cx_t, oy=635.0), {"_top": (cx_t, 605.0)}))

    # ๎ yamakkan U+0E4E
    c_yam = stroke(cubic_chain([
        ((0, 670), (55, 740), (120, 740), (165, 685)),
        ((165, 685), (210, 635), (270, 635), (315, 705)),
    ]), w_scale=0.62)
    reg_above("yamakkan-thai", 0x0E4E, c_yam, top_y=795.0, make_left=False)

    # ------------------------------------------------------------------
    # 4 THAI TONE MARKS (่ ้ ๊ ๋) — Clean modern loopless + .high alternates
    # ------------------------------------------------------------------
    def reg_tone(name: str, uni: int, c: List[Contour]):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        reg(fit_mark(name, uni, c, {"_top": (cx, 605.0)}))
        c_hi = scale_contours(c, 0.90, 0.84, ox=cx, oy=630.0)
        reg(fit_mark(f"{name}.high", None, c_hi, {"_top": (cx, 610.0)}))

    # ่ maiEk U+0E48
    reg_tone("maiEk-thai", 0x0E48, stroke(_line((0, 642), (0, 775)), "pillow", "pillow", w_scale=0.68, prof=[0.86, 1.0, 1.08]))

    # ้ maiTho U+0E49 (clean loopless ไม้โท: soft inverted-U arch with rising right flick!)
    c_tho = (
        stroke(cubic_chain([
            ((35, 648), (35, 738), (85, 768), (145, 745)),
            ((145, 745), (175, 732), (178, 688), (178, 642)),
        ]), "pillow", "pillow", w_scale=0.60)
        + stroke(cubic_chain([
            ((165, 738), (205, 745), (238, 768), (265, 795)),
        ]), "flat", "pillow", w_scale=0.58)
    )
    reg_tone("maiTho-thai", 0x0E49, c_tho)

    # ๊ maiTri U+0E4A (clean loopless miniature ๗!)
    c_tri = (
        stroke(cubic_chain([
            ((35, 648), (38, 742), (82, 756), (118, 715)),
            ((118, 715), (152, 756), (205, 756), (218, 705)),
            ((218, 705), (222, 672), (218, 650), (218, 636)),
        ]), "pillow", "pillow", w_scale=0.56)
        + stroke(cubic_chain([
            ((212, 735), (238, 762), (258, 782), (278, 798)),
        ]), "flat", "pillow", w_scale=0.54)
    )
    reg_tone("maiTri-thai", 0x0E4A, c_tri)

    # ๋ maiChattawa U+0E4B
    reg_tone("maiChattawa-thai", 0x0E4B, stroke(_line((0, 708), (156, 708)), w_scale=0.58) + stroke(_line((78, 634), (78, 782)), w_scale=0.58))

    # ------------------------------------------------------------------
    # BELOW-BASE VOWELS (ุ ู ฺ) — Clean loopless + .low alternates
    # ------------------------------------------------------------------
    def reg_below(name: str, uni: int, c: List[Contour], make_low: bool = False):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        reg(fit_mark(name, uni, c, {"_bottom": (cx, -20.0)}))
        if make_low:
            c_lo = scale_contours(c, 0.90, 0.88, ox=cx, oy=-45.0)
            reg(fit_mark(f"{name}.low", None, c_lo, {"_bottom": (cx, -20.0)}))

    # ุ saraU U+0E38 (clean loopless short top-left tick + vertical stem)
    c_u = stroke(fillet_polyline([(12, -72), (68, -72), (68, -202)], [0, 14, 0]), w_scale=0.66)
    reg_below("saraU-thai", 0x0E38, c_u, make_low=True)

    # ู saraUu U+0E39 (clean loopless small soft U-bowl below baseline)
    c_uu = stroke(fillet_polyline([(18, -72), (62, -72), (62, -196), (218, -196), (218, -62)], [0, 14, 34, 34, 0]), w_scale=0.66)
    reg_below("saraUu-thai", 0x0E39, c_uu, make_low=True)
    reg_below("phinthu-thai", 0x0E3A, soft_dot(0.0, -125.0, wv * 0.92), make_low=False)

    # ------------------------------------------------------------------
    # THAI PUNCTUATION & CURRENCY (ฯ ๆ ฿ ๏ ๚ ๛)
    # ------------------------------------------------------------------
    # ฯ paiyannoi U+0E2F
    c_pyn = stroke(cubic_chain([
        ((48, B - 28), (145, B - 0.36 * wh), (248, B - 38), (255, 455)),
        ((255, 455), (262, 355), (185, 315), (125, 335)),
        ((125, 335), (205, 295), (252, 205), (252, 40)),
        ((252, 40), (252, -65), (252, -130), (252, -185)),
    ]))
    reg(fit_glyph("paiyannoi-thai", 0x0E2F, c_pyn, SB))

    # ๆ maiyamok U+0E46
    c_mym = stroke(cubic_chain([
        ((48, B - 28), (155, B - 0.36 * wh), (258, B - 38), (258, 455)),
        ((258, 455), (258, 355), (178, 325), (132, 340)),
        ((132, 340), (215, 308), (258, 232), (258, 130)),
        ((258, 130), (258, 65), (258, 35), (258, cv)),
    ]))
    reg(fit_glyph("maiyamok-thai", 0x0E46, c_mym, SB))

    # ฿ baht U+0E3F
    BH = S.cap_h
    c_baht = (
        stroke(_line((0, cv), (0, BH - cv)), w_scale=0.98)
        + stroke(cubic_chain([
            ((0, BH - 0.5 * wh), (240, BH - 0.5 * wh), (355, BH - 30), (355, BH * 0.74)),
            ((355, BH * 0.74), (355, BH * 0.56), (250, BH * 0.52), (0, BH * 0.52)),
        ]), "flat", "flat", w_scale=0.98)
        + stroke(cubic_chain([
            ((0, BH * 0.52), (280, BH * 0.52), (395, BH * 0.44), (395, BH * 0.25)),
            ((395, BH * 0.25), (395, 35), (270, 0.5 * wh), (0, 0.5 * wh)),
        ]), "flat", "flat", w_scale=0.98)
        + stroke(_line((195, BH + 55), (195, -65)), w_scale=0.72)
    )
    reg(fit_glyph("baht-thai", 0x0E3F, c_baht, SB * 1.05))

    c_fm = superellipse_ring(190, 285, 165, 165, wv * 0.72, wh * 0.72, 2.1, 2.0) + soft_dot(190, 285, wv * 1.15)
    reg(fit_glyph("fongman-thai", 0x0E4F, c_fm, SB))

    c_ak = (
        stroke(cubic_chain([((25, B - 60), (95, B - 0.36 * wh), (165, B - 50), (165, 290)), ((165, 290), (165, 120), (165, 50), (165, cv))]), w_scale=0.88)
        + stroke(cubic_chain([((265, B - 60), (335, B - 0.36 * wh), (405, B - 50), (405, 290)), ((405, 290), (405, 120), (405, 50), (405, cv))]), w_scale=0.88)
    )
    reg(fit_glyph("angkhankhu-thai", 0x0E5A, c_ak, SB))

    c_km = stroke(cubic_chain([
        ((48, 285), (135, 375), (235, 375), (305, 285)),
        ((305, 285), (375, 195), (465, 215), (505, 315)),
    ]), w_scale=0.86)
    reg(fit_glyph("khomut-thai", 0x0E5B, c_km, SB))

    # ------------------------------------------------------------------
    # THAI DIGITS ๐-๙ (U+0E50-U+0E59) — Clean modern loopless forms
    # ------------------------------------------------------------------
    reg(fit_glyph("zero-thai", 0x0E50, superellipse_ring(195, 200, 185, 200, wv * 0.90, wh * 0.90, 2.2, 2.1), SB))

    # ๑ one-thai U+0E51
    c_d1 = stroke(cubic_chain([
        ((155, 195), (95, 205), (62, 285), (105, 375)),
        ((105, 375), (158, 465), (325, 472), (392, 395)),
        ((392, 395), (448, 325), (442, 165), (388, 92)),
        ((388, 92), (335, 25), (238, 25), (185, 65)),
    ]), w_scale=0.90)
    reg(fit_glyph("one-thai", 0x0E51, c_d1, SB))

    # ๒ two-thai U+0E52
    c_d2 = (
        stroke(cubic_chain([
            ((48, 385), (85, 462), (145, 462), (175, 405)),
            ((175, 405), (208, 462), (268, 462), (282, 392)),
            ((282, 392), (295, 318), (95, 235), (95, 118)),
        ]), "pillow", "flat", w_scale=0.86)
        + stroke(fillet_polyline([(95, 128), (95, 0.48 * wh), (405, 0.48 * wh), (405, 425)], [0, 32, 32, 0]), "flat", "flat", w_scale=0.86)
        + stroke(cubic_chain([((405, 415), (405, 495), (438, 535), (478, 558))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("two-thai", 0x0E52, c_d2, SB))

    # ๓ three-thai U+0E53
    c_d3 = stroke(cubic_chain([
        ((65, cv), (65, 275), (98, 435), (188, 435)),
        ((188, 435), (255, 435), (272, 345), (272, 205)),
        ((272, 205), (272, 345), (322, 435), (392, 435)),
        ((392, 435), (455, 435), (472, 345), (472, cv)),
    ]), w_scale=0.88)
    reg(fit_glyph("three-thai", 0x0E53, c_d3, SB))

    # ๔ four-thai U+0E54
    c_d4 = stroke(cubic_chain([
        ((72, 315), (52, 185), (65, 65), (165, 0.48 * wh)),
        ((165, 0.48 * wh), (285, 0.48 * wh), (378, 48), (392, 165)),
        ((392, 165), (402, 265), (332, 345), (242, 365)),
        ((242, 365), (338, 395), (425, 465), (468, 545)),
    ]), w_scale=0.88)
    reg(fit_glyph("four-thai", 0x0E54, c_d4, SB))

    # ๕ five-thai U+0E55
    c_d5 = c_d4 + stroke(cubic_chain([((315, 425), (355, 495), (415, 485), (405, 415))]), w_scale=0.72)
    reg(fit_glyph("five-thai", 0x0E55, c_d5, SB))

    # ๖ six-thai U+0E56
    c_d6 = (
        stroke(cubic_chain([
            ((145, 138), (85, 165), (75, 275), (175, 315)),
            ((175, 315), (275, 335), (368, 285), (378, 175)),
            ((378, 175), (388, 72), (315, 0.48 * wh), (195, 0.48 * wh)),
        ]), w_scale=0.88)
        + stroke(cubic_chain([((348, 275), (395, 385), (412, 485), (355, 558))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("six-thai", 0x0E56, c_d6, SB))

    # ๗ seven-thai U+0E57
    c_d7 = c_d3 + stroke(cubic_chain([((442, 395), (478, 475), (512, 525), (548, 558))]), "flat", "pillow", w_scale=0.82)
    reg(fit_glyph("seven-thai", 0x0E57, c_d7, SB))

    # ๘ eight-thai U+0E58
    c_d8 = (
        stroke(cubic_chain([
            ((65, 295), (108, 405), (202, 405), (245, 315)),
            ((245, 315), (285, 225), (95, 165), (95, 82)),
        ]), "pillow", "flat", w_scale=0.86)
        + stroke(fillet_polyline([(95, 92), (95, 0.48 * wh), (392, 0.48 * wh), (392, 345)], [0, 30, 30, 0]), "flat", "flat", w_scale=0.86)
        + stroke(cubic_chain([((392, 335), (395, 445), (432, 515), (482, 558))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("eight-thai", 0x0E58, c_d8, SB))

    # ๙ nine-thai U+0E59
    c_d9 = (
        stroke(cubic_chain([
            ((75, 95), (92, 295), (155, 395), (258, 395)),
            ((258, 395), (355, 395), (392, 305), (392, 185)),
            ((392, 185), (392, 72), (322, 0.48 * wh), (222, 0.48 * wh)),
        ]), w_scale=0.88)
        + stroke(cubic_chain([((358, 335), (402, 435), (422, 505), (368, 565))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("nine-thai", 0x0E59, c_d9, SB))

    return glyphs
