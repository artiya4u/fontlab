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

    wv = S.t_stem          # 78u Regular, 114u SemiBold
    wh = S.t_bar           # 66u Regular, 94u SemiBold (~15% humanist elegance)
    cv = cap_ext(wv, "pillow")
    B = S.t_body_h         # 565u Thai body height
    ASC = S.asc_h          # 760u tall tails (ป ฝ ฟ ฬ โ ใ ไ)
    DESC = S.desc_h        # -240u descending tails (ฎ ฏ ฤ ฦ)
    SB = S.sb_thai         # 42u Regular, 38u SemiBold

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

    def base_anchors(
        contours: List[Contour],
        top_ratio: float = 0.62,
        bottom_ratio: float = 0.66,
        bottom_y: float = -20.0,
    ) -> Dict[str, Tuple[float, float]]:
        x0, _, x1, _ = contours_bbox(contours)
        w = x1 - x0
        return {
            "top": (x0 + top_ratio * w, 588.0),
            "bottom": (x0 + bottom_ratio * w, bottom_y),
        }

    def reg(g: GlyphData) -> None:
        glyphs[g.name] = g

    def reg_base(
        name: str,
        uni: Optional[int],
        c: List[Contour],
        lsb=None,
        rsb=None,
        top_ratio=0.62,
        bottom_ratio=0.66,
        bottom_y=-20.0,
    ):
        l = SB if lsb is None else lsb
        r = l if rsb is None else rsb
        anc = base_anchors(c, top_ratio=top_ratio, bottom_ratio=bottom_ratio, bottom_y=bottom_y)
        reg(fit_glyph(name, uni, c, l, r, anchors=anc))

    # ------------------------------------------------------------------
    # Reusable Poised Loopless Thai Families (Standard width ~355-375u)
    # ------------------------------------------------------------------

    # 1) ก-family arch (crisp articulated softened beak ปากไก่ clearly distinct from smooth rounded ค!)
    def ko_arch(
        x0: float = 40.0,
        x1: float = 390.0,
        left_bottom: Optional[float] = None,
        right_bottom: Optional[float] = None,
        cap_lb: str = "pillow",
        cap_rb: str = "pillow",
    ) -> List[Contour]:
        lb = cv if left_bottom is None else left_bottom
        rb = cv if right_bottom is None else right_bottom
        w = x1 - x0
        pts = cubic_chain([
            ((x0, lb), (x0, lb + 90), (x0, 245), (x0, 295)),
            ((x0, 295), (x0, 332), (x0 + 44, 355), (x0 + 78, 376)),
            ((x0 + 78, 376), (x0 + 28, 396), (x0 - 22, 418), (x0 - 36, 434)),
            ((x0 - 36, 434), (x0 + 8, 502), (x0 + 74, B - 0.36 * wh), (x0 + 0.48 * w, B - 0.36 * wh)),
            ((x0 + 0.48 * w, B - 0.36 * wh), (x1 - 68, B - 0.36 * wh), (x1, 515), (x1, 415)),
            ((x1, 415), (x1, 280), (x1, 130), (x1, rb)),
        ])
        return stroke(pts, cap_lb, cap_rb)

    # 2) ข / ฃ / ช / ซ family (poised width, crisp waist, unmistakable high sweeping tail on ช/ซ!)
    def kho_khai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        lx = 58.0
        rx = 378.0
        if not notched:
            pts = cubic_chain([
                ((36, 488), (68, B - 0.36 * wh), (146, B - 0.36 * wh), (176, 502)),
                ((176, 502), (198, 456), (154, 396), (102, 358)),
                ((102, 358), (lx, 326), (lx, 265), (lx, 175)),
            ])
        else:
            pts = cubic_chain([
                ((26, 492), (50, B - 0.34 * wh), (92, B - 0.34 * wh), (114, B - 72)),
                ((114, B - 72), (138, B - 0.34 * wh), (186, B - 0.36 * wh), (200, 498)),
                ((200, 498), (216, 450), (160, 395), (108, 358)),
                ((108, 358), (lx, 326), (lx, 265), (lx, 175)),
            ])
        base = cubic_chain([
            ((lx, 185), (lx, 85), (lx + 36, 0.46 * wh), (lx + 108, 0.46 * wh)),
            ((lx + 108, 0.46 * wh), (rx - 96, 0.46 * wh), (rx, 58), (rx, 170)),
            ((rx, 170), (rx, 310), (rx, 435), (rx, B - cv)),
        ])
        c = stroke(pts, "pillow", "flat") + stroke(base, "flat", "pillow")
        if tail:
            # Crisp unmistakable sweeping diagonal tail rising cleanly above body height (+118u)
            c += stroke(cubic_chain([
                ((rx, B - 72), (rx + 18, B + 8), (rx + 64, B + 78), (rx + 112, B + 115)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # 3) ค / ฅ / ศ family (authentic MiSans loopless ค: left stem actually recesses INWARD at y=285 leaving clear white C-cutout on left — 100% distinct from ก!)
    def kho_khwai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        lx = 40.0
        rx = 390.0
        # Left leg rises cleanly then bends INWARD to (lx+108, 285), with smooth upper dome sweeping from (lx+45, 355) over full round arch!
        leg_l = stroke(cubic_chain([
            ((lx, cv), (lx, 125), (lx + 6, 205), (lx + 52, 248)),
            ((lx + 52, 248), (lx + 88, 282), (lx + 115, 298), (lx + 142, 298)),
        ]), "pillow", "pillow", w_scale=0.92)
        if not notched:
            dome = cubic_chain([
                ((lx + 24, 215), (lx + 24, 345), (lx + 42, 472), (lx + 92, 515)),
                ((lx + 92, 515), (lx + 148, B - 0.36 * wh), (rx - 75, B - 0.36 * wh), (rx - 26, 478)),
                ((rx - 26, 478), (rx, 365), (rx, 185), (rx, cv)),
            ])
        else:
            mid = 0.5 * (lx + 24 + rx)
            dome = cubic_chain([
                ((lx + 24, 215), (lx + 24, 345), (lx + 40, 475), (lx + 78, 515)),
                ((lx + 78, 515), (lx + 112, B - 0.36 * wh), (mid - 30, B - 0.36 * wh), (mid, B - 84)),
                ((mid, B - 84), (mid + 30, B - 0.36 * wh), (rx - 60, B - 0.36 * wh), (rx - 24, 480)),
                ((rx - 24, 480), (rx, 365), (rx, 185), (rx, cv)),
            ])
        c = leg_l + stroke(dome, "flat", "pillow")
        if tail:
            c += stroke(cubic_chain([
                ((rx - 24, B - 48), (rx + 22, B + 18), (rx + 62, B + 68), (rx + 104, B + 102)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # 4) ด / ต family (poised 365u width + proportional closed lower-left oval counter — 100% refined & clear!)
    def do_dek_body(notched: bool = False) -> List[Contour]:
        lx = 40.0
        rx = 395.0
        bowl = stroke(cubic_chain([
            ((lx + 4, 218), (lx + 42, 268), (lx + 132, 265), (lx + 162, 208)),
            ((lx + 162, 208), (lx + 185, 158), (lx + 178, 68), (lx + 135, 24)),
            ((lx + 135, 24), (lx + 92, -4 + 0.48 * wh), (lx + 34, 14), (lx + 4, 68)),
        ]), "flat", "flat", w_scale=0.88)
        if not notched:
            dome = cubic_chain([
                ((lx + 4, cv + 16), (lx + 4, 210), (lx + 6, 445), (lx + 56, 515)),
                ((lx + 56, 515), (lx + 115, B - 0.36 * wh), (rx - 82, B - 0.36 * wh), (rx - 30, 478)),
                ((rx - 30, 478), (rx, 405), (rx, 240), (rx, cv)),
            ])
        else:
            mid = 0.5 * (lx + rx)
            dome = cubic_chain([
                ((lx + 4, cv + 16), (lx + 4, 210), (lx + 6, 448), (lx + 50, 515)),
                ((lx + 50, 515), (lx + 88, B - 0.36 * wh), (mid - 30, B - 0.36 * wh), (mid, B - 80)),
                ((mid, B - 80), (mid + 30, B - 0.36 * wh), (rx - 72, B - 0.36 * wh), (rx - 26, 480)),
                ((rx - 26, 480), (rx, 405), (rx, 240), (rx, cv)),
            ])
        return bowl + stroke(dome, "pillow", "pillow")

    # 5) บ / ป family (elegant MiSans-style บ: symmetrical warm rounded U-bowl with subtle top-left corner, zero spiky stick!)
    def bo_box(right_top: Optional[float] = None) -> List[Contour]:
        rt = (B - cv) if right_top is None else right_top
        lx = 48.0
        rx = 398.0
        pts = cubic_chain([
            ((lx, B - cv), (lx, 320), (lx, 185), (lx, 128)),
            ((lx, 128), (lx, 38), (lx + 62, 0.46 * wh), (223, 0.46 * wh)),
            ((223, 0.46 * wh), (rx - 62, 0.46 * wh), (rx, 38), (rx, 128)),
            ((rx, 128), (rx, 240), (rx, 380), (rx, rt)),
        ])
        return stroke(pts)

    # 6) ผ / ฝ / พ / ฟ family (clear peak separation: ผ/ฝ at 290u (51%) vs พ/ฟ at 547u (97%)!)
    def pho_w_body(low_peak: bool, right_top: float) -> List[Contour]:
        lx = 48.0
        rx = 428.0
        mid = 0.5 * (lx + rx)
        peak_h = 290.0 if low_peak else (B - 18.0)
        if low_peak:
            pts = fillet_polyline([
                (lx + 36, B - 0.46 * wh),
                (lx, B - 0.46 * wh),
                (lx, 0.52 * wh),
                (mid, peak_h),
                (rx, 0.52 * wh),
                (rx, right_top),
            ], [0, 16, 20, 22, 20, 0])
        else:
            pts = fillet_polyline([
                (lx - 26, B - 0.46 * wh),
                (lx, B - 0.46 * wh),
                (lx, 0.52 * wh),
                (mid, peak_h),
                (rx, 0.52 * wh),
                (rx, right_top),
            ], [0, 16, 20, 22, 20, 0])
        return stroke(pts)

    # 7) ล / ส family (poised 365u width: ล has fuller closed left shoulder; ส has crisp high sweeping tail)
    def lo_ling_body(tail: bool = False, ss01: bool = False) -> List[Contour]:
        rx = 382.0
        left_end_y = 315.0 if ss01 else 340.0
        outer = cubic_chain([
            ((rx, cv), (rx, 185), (rx, 345), (rx, 435)),
            ((rx, 435), (rx, 520), (318, B - 0.36 * wh), (210, B - 0.36 * wh)),
            ((210, B - 0.36 * wh), (102, B - 0.36 * wh), (44, 515), (42, 435)),
            ((42, 435), (40, 395), (40, 368), (40, left_end_y)),
        ])
        inner = cubic_chain([
            ((98, 0.46 * wh), (52, 52), (50, 168), (96, 245)),
            ((96, 245), (144, 320), (255, 326), (328, 272)),
            ((328, 272), (362, 245), (rx, 208), (rx, 165)),
        ])
        c = stroke(outer) + stroke(inner, "pillow", "flat", w_scale=0.92)
        if tail:
            end_x = 505.0 if ss01 else 486.0
            end_y = B + 115.0 if ss01 else B + 102.0
            c += stroke(cubic_chain([
                ((rx - 28, B - 48), (rx + 18, B + 18), (rx + 56, B + 68), (end_x, end_y)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # 8) อ / ฮ family (poised 365u width matching Latin 'o' superellipse + refined mid-left tongue)
    def o_ang_body(tail: bool = False) -> List[Contour]:
        lx = 46.0
        rx = 398.0
        pts = cubic_chain([
            ((195, 290), (118, 290), (lx, 265), (lx, 175)),
            ((lx, 175), (lx, 68), (lx + 54, 0.46 * wh), (222, 0.46 * wh)),
            ((222, 0.46 * wh), (342, 0.46 * wh), (rx, 72), (rx, 245)),
            ((rx, 245), (rx, 435), (rx - 44, B - 0.36 * wh), (238, B - 0.36 * wh)),
            ((238, B - 0.36 * wh), (138, B - 0.36 * wh), (76, B - 32), (48, B - 88)),
        ])
        c = stroke(pts)
        if tail:
            c += stroke(cubic_chain([
                ((rx - 42, B - 46), (rx + 14, B + 18), (rx + 46, B + 72), (rx + 92, B + 66)),
            ]), "flat", "pillow", w_scale=0.86)
        return c

    # ------------------------------------------------------------------
    # ALL 44 POISED LOOPLESS THAI CONSONANTS (U+0E01 - U+0E2E)
    # ------------------------------------------------------------------

    reg_base("koKai-thai", 0x0E01, ko_arch())
    reg_base("khoKhai-thai", 0x0E02, kho_khai_body(notched=False, tail=False))
    reg_base("khoKhuat-thai", 0x0E03, kho_khai_body(notched=True, tail=False))
    reg_base("khoKhwai-thai", 0x0E04, kho_khwai_body(notched=False, tail=False))
    reg_base("khoKhon-thai", 0x0E05, kho_khwai_body(notched=True, tail=False))

    # 6. ฆ khoRakhang U+0E06
    c_kr = (
        stroke(cubic_chain([
            ((26, 492), (50, B - 0.34 * wh), (92, B - 0.34 * wh), (114, B - 72)),
            ((114, B - 72), (138, B - 0.34 * wh), (188, B - 0.36 * wh), (202, 495)),
            ((202, 495), (218, 448), (155, 385), (98, 345)),
            ((98, 345), (56, 312), (56, 195), (56, cv)),
        ]), "pillow", "pillow")
        + stroke(cubic_chain([
            ((56, 170), (112, 65), (195, 0.46 * wh), (305, 0.46 * wh)),
            ((305, 0.46 * wh), (392, 0.46 * wh), (428, 65), (428, 185)),
            ((428, 185), (428, 325), (428, 445), (428, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("khoRakhang-thai", 0x0E06, c_kr)

    # 7. ง ngoNgu U+0E07 (graceful smooth bottom curve sweeping diagonally up-left!)
    c_ng = stroke(cubic_chain([
        ((242, B - cv), (242, 325), (242, 165), (242, 92)),
        ((242, 92), (242, 18), (202, 0.46 * wh), (152, 48)),
        ((152, 48), (105, 95), (62, 165), (24, 232)),
    ]))
    reg_base("ngoNgu-thai", 0x0E07, c_ng, SB * 1.0)

    # 8. จ choChan U+0E08 (poised 335u narrow graceful จ — unmistakably distinct from อ!)
    c_ch = stroke(cubic_chain([
        ((178, 258), (122, 258), (82, 258), (64, 245)),
        ((64, 245), (98, 152), (155, 52), (205, 0.48 * wh)),
        ((205, 0.48 * wh), (288, 0.48 * wh), (345, 82), (345, 245)),
        ((345, 245), (345, 435), (302, B - 0.36 * wh), (195, B - 0.36 * wh)),
        ((195, B - 0.36 * wh), (108, B - 0.36 * wh), (55, B - 48), (32, B - 112)),
    ]))
    reg_base("choChan-thai", 0x0E08, c_ch, SB * 0.95)

    # 9. ฉ choChing U+0E09 (crisp straight left leg + open rounded base + sleek top-right hook clearly open on top-left!)
    c_ching = (
        stroke(fillet_polyline([(46, B - cv), (46, 0.48 * wh), (240, 0.48 * wh)], [0, 48, 0]), "pillow", "flat")
        + stroke(cubic_chain([
            ((220, 0.48 * wh), (332, 0.48 * wh), (378, 88), (378, 245)),
            ((378, 245), (378, 420), (340, B - 0.36 * wh), (262, B - 0.36 * wh)),
            ((262, B - 0.36 * wh), (218, B - 0.36 * wh), (192, B - 48), (182, B - 96)),
        ]), "flat", "pillow")
    )
    reg_base("choChing-thai", 0x0E09, c_ching)

    reg_base("choChang-thai", 0x0E0A, kho_khai_body(notched=False, tail=True), top_ratio=0.44)
    reg_base("soSo-thai", 0x0E0B, kho_khai_body(notched=True, tail=True), top_ratio=0.44)

    # 12. ฌ choChoe U+0E0C (poised 525u wide)
    c_zh = (
        stroke(_line((42, B - cv), (42, cv)))
        + stroke(cubic_chain([
            ((42, 235), (86, 425), (142, B - 0.36 * wh), (212, B - 0.36 * wh)),
            ((212, B - 0.36 * wh), (282, B - 0.36 * wh), (298, 472), (298, 345)),
            ((298, 345), (298, 185), (298, 95), (298, 58)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((298, 115), (298, 38), (352, 0.46 * wh), (418, 0.46 * wh)),
            ((418, 0.46 * wh), (485, 0.46 * wh), (532, 58), (532, 165)),
            ((532, 165), (532, 315), (532, 445), (532, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("choChoe-thai", 0x0E0C, c_zh)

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
    reg_base("yoYing-thai", 0x0E0D, c_yy_top + c_yy_foot, bottom_y=-245.0)
    reg_base("yoYing-thai.less", None, c_yy_top, bottom_y=-20.0)

    # 14. ฎ doChada U+0E0E
    c_dc = (
        ko_arch(x0=40.0, x1=368.0, right_bottom=-115.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((368, -110), (368, -205), (302, DESC + 0.48 * wh), (228, DESC + 0.48 * wh)),
            ((228, DESC + 0.48 * wh), (165, DESC + 0.48 * wh), (132, -172), (160, -125)),
        ]), "flat", "pillow", w_scale=0.84)
    )
    reg_base("doChada-thai", 0x0E0E, c_dc, bottom_y=-255.0)

    # 15. ฏ toPatak U+0E0F
    c_tp = (
        ko_arch(x0=40.0, x1=372.0, right_bottom=-88.0, cap_rb="flat")
        + stroke(fillet_polyline([
            (372, -82), (372, -172), (305, -112), (238, -202), (168, -112), (115, -182), (185, DESC + 0.46 * wh), (298, DESC + 0.46 * wh)
        ], [0, 18, 14, 16, 14, 18, 22, 0]), "flat", "pillow", w_scale=0.76)
    )
    reg_base("toPatak-thai", 0x0E0F, c_tp, bottom_y=-255.0)

    # 16. ฐ thoThan U+0E10 + thoThan-thai.less (crisp arched ฐ + distinct flat bottom & clean ฐาน)
    c_tt_top = (
        stroke(cubic_chain([
            ((82, B - 88), (128, B - 0.36 * wh), (275, B - 0.36 * wh), (338, 502)),
            ((338, 502), (378, 442), (378, 295), (378, 125)),
        ]), "pillow", "flat")
        + stroke(fillet_polyline([(378, 145), (378, 0.48 * wh), (46, 0.48 * wh)], [0, 32, 0]), "flat", "pillow")
    )
    c_tt_base = stroke(fillet_polyline([
        (68, -162), (145, -108), (222, -182), (298, -108), (375, -178)
    ], [0, 14, 14, 14, 0]), "pillow", "pillow", w_scale=0.76)
    reg_base("thoThan-thai", 0x0E10, c_tt_top + c_tt_base, bottom_y=-245.0)
    reg_base("thoThan-thai.less", None, c_tt_top, bottom_y=-20.0)

    # 17. ฑ thoNangmontho U+0E11
    c_tn = (
        stroke(cubic_chain([
            ((26, 492), (50, B - 0.34 * wh), (92, B - 0.34 * wh), (114, B - 72)),
            ((114, B - 72), (138, B - 0.34 * wh), (188, B - 0.36 * wh), (198, 462)),
            ((198, 462), (198, 275), (198, 125), (198, cv)),
        ]), "pillow", "pillow")
        + stroke(cubic_chain([
            ((198, 225), (252, 415), (312, B - 0.36 * wh), (382, B - 0.36 * wh)),
            ((382, B - 0.36 * wh), (452, B - 0.36 * wh), (468, 472), (468, 345)),
            ((468, 345), (468, 195), (468, 95), (468, cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoNangmontho-thai", 0x0E11, c_tn)

    # 18. ฒ thoPhuthao U+0E12
    lx_t = 40.0
    mx_t = 325.0
    mid_t = 0.5 * (lx_t + mx_t)
    c_tph = (
        stroke(cubic_chain([
            ((lx_t + 4, 208), (lx_t + 36, 255), (lx_t + 115, 252), (lx_t + 142, 198)),
            ((lx_t + 142, 198), (lx_t + 162, 150), (lx_t + 155, 65), (lx_t + 118, 24)),
            ((lx_t + 118, 24), (lx_t + 80, -2 + 0.48 * wh), (lx_t + 30, 14), (lx_t + 4, 65)),
        ]), "flat", "flat", w_scale=0.84)
        + stroke(cubic_chain([
            ((lx_t + 4, cv + 16), (lx_t + 4, 210), (lx_t + 6, 448), (lx_t + 48, 515)),
            ((lx_t + 48, 515), (lx_t + 82, B - 0.36 * wh), (mid_t - 26, B - 0.36 * wh), (mid_t, B - 76)),
            ((mid_t, B - 76), (mid_t + 26, B - 0.36 * wh), (mx_t - 58, B - 0.36 * wh), (mx_t - 22, 480)),
            ((mx_t - 22, 480), (mx_t, 405), (mx_t, 215), (mx_t, 68)),
        ]), "pillow", "flat")
        + stroke(cubic_chain([
            ((mx_t, 118), (mx_t, 42), (mx_t + 50, 0.46 * wh), (mx_t + 118, 0.46 * wh)),
            ((mx_t + 118, 0.46 * wh), (mx_t + 188, 0.46 * wh), (mx_t + 230, 58), (mx_t + 230, 165)),
            ((mx_t + 230, 165), (mx_t + 230, 315), (mx_t + 230, 445), (mx_t + 230, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoPhuthao-thai", 0x0E12, c_tph)

    # 19. ณ noNen U+0E13
    c_nn = (
        ko_arch(x0=40.0, x1=305.0, right_bottom=72.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((305, 118), (305, 42), (355, 0.46 * wh), (420, 0.46 * wh)),
            ((420, 0.46 * wh), (485, 0.46 * wh), (532, 58), (532, 165)),
        ]), "flat", "flat")
        + stroke(_line((532, B - cv), (532, cv)))
    )
    reg_base("noNen-thai", 0x0E13, c_nn)

    reg_base("doDek-thai", 0x0E14, do_dek_body(notched=False))
    reg_base("toTao-thai", 0x0E15, do_dek_body(notched=True))

    # 22. ถ thoThung U+0E16
    c_th = (
        ko_arch(x0=40.0, x1=395.0, left_bottom=115.0, cap_lb="flat")
        + stroke(cubic_chain([((40, 128), (40, 48), (80, 0.48 * wh), (148, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("thoThung-thai", 0x0E16, c_th)

    # 23. ท thoThahan U+0E17 (poised, clean, zero awkward flag — pure modern humanist elegance!)
    c_t1 = (
        stroke(_line((48, B - cv), (48, cv)))
        + stroke(cubic_chain([
            ((48, 240), (96, 430), (162, B - 0.36 * wh), (245, B - 0.36 * wh)),
            ((245, B - 0.36 * wh), (338, B - 0.36 * wh), (362, 472), (362, 345)),
            ((362, 345), (362, 195), (362, 95), (362, cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoThahan-thai", 0x0E17, c_t1)

    # 24. ธ thoThong U+0E18 (elegant curved loopless ธ — graceful flow, not boxy!)
    c_thong = (
        stroke(cubic_chain([
            ((345, B - 0.44 * wh), (205, B - 0.44 * wh), (115, B - 0.44 * wh), (72, B - 48)),
            ((72, B - 48), (42, 485), (42, 415), (92, 392)),
        ]), "pillow", "flat")
        + stroke(cubic_chain([
            ((92, 392), (48, 355), (42, 265), (42, 165)),
            ((42, 165), (42, 58), (102, 0.46 * wh), (212, 0.46 * wh)),
            ((212, 0.46 * wh), (322, 0.46 * wh), (362, 68), (362, 198)),
            ((362, 198), (362, 325), (318, 392), (225, 392)),
            ((225, 392), (165, 392), (118, 392), (92, 392)),
        ]), "flat", "flat")
    )
    reg_base("thoThong-thai", 0x0E18, c_thong)

    # 25. น noNu U+0E19 (elegant MiSans-style น: crisp straight left stem with tight L-corner -> flat base curving smoothly into right vertical leg extending to baseline!)
    c_no = (
        stroke(fillet_polyline([(46, B - cv), (46, 0.48 * wh), (242, 0.48 * wh)], [0, 22, 0]), "pillow", "flat")
        + stroke(cubic_chain([
            ((225, 0.48 * wh), (305, 0.48 * wh), (350, 56), (368, 162)),
        ]), "flat", "flat", prof=[1.0, 1.0, 0.88])
        + stroke(_line((368, B - cv), (368, cv)))
    )
    reg_base("noNu-thai", 0x0E19, c_no)

    reg_base("boBaimai-thai", 0x0E1A, bo_box())
    reg_base("poPla-thai", 0x0E1B, bo_box(right_top=ASC - cv), top_ratio=0.34)
    reg_base("phoPhung-thai", 0x0E1C, pho_w_body(low_peak=True, right_top=B - cv))
    reg_base("foFa-thai", 0x0E1D, pho_w_body(low_peak=True, right_top=ASC - cv), top_ratio=0.34)
    reg_base("phoPhan-thai", 0x0E1E, pho_w_body(low_peak=False, right_top=B - cv))
    reg_base("foFan-thai", 0x0E1F, pho_w_body(low_peak=False, right_top=ASC - cv), top_ratio=0.34)

    # 32. ภ phoSamphao U+0E20
    c_ps = (
        ko_arch(x0=88.0, x1=442.0, left_bottom=115.0, cap_lb="flat")
        + stroke(cubic_chain([((88, 128), (88, 48), (58, 0.48 * wh), (12, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("phoSamphao-thai", 0x0E20, c_ps)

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

    # 34. ย yoYak U+0E22 (unmistakable crisp 102u waist pinch on left + flat-soft base — 100% distinct from บ and ม!)
    lx_y = 54.0
    rx_y = 385.0
    c_yo = (
        stroke(cubic_chain([
            ((lx_y, B - cv), (lx_y, 405), (lx_y + 22, 348), (lx_y + 104, 312)),
            ((lx_y + 104, 312), (lx_y + 18, 276), (lx_y - 8, 215), (lx_y - 8, 140)),
        ]), "pillow", "flat")
        + stroke(fillet_polyline([(lx_y - 8, 152), (lx_y - 8, 0.48 * wh), (rx_y, 0.48 * wh), (rx_y, B - cv)], [0, 34, 34, 0]), "flat", "pillow")
    )
    reg_base("yoYak-thai", 0x0E22, c_yo)

    # 35. ร roRua U+0E23 (+ roRua-thai.ss01) — romantic graceful S-flow!
    def build_ro_rua(ss01: bool = False) -> List[Contour]:
        top_end_x = 285.0 if ss01 else 258.0
        pts = cubic_chain([
            ((46, 36), (102, 0.44 * wh), (202, 14), (218, 118)),
            ((218, 118), (232, 222), (162, 315), (92, 378)),
            ((92, 378), (28, 432), (48, B - 0.36 * wh), (150, B - 0.36 * wh)),
            ((150, B - 0.36 * wh), (212, B - 0.36 * wh), (top_end_x - 24, B - 12), (top_end_x, B - 4)),
        ])
        return stroke(pts)

    reg_base("roRua-thai", 0x0E23, build_ro_rua(False))
    reg_base("roRua-thai.ss01", None, build_ro_rua(True))

    reg_base("loLing-thai", 0x0E25, lo_ling_body(tail=False, ss01=False))
    reg_base("loLing-thai.ss01", None, lo_ling_body(tail=False, ss01=True))

    # 37. ว woWaen U+0E27 (poised 305u crescent arch)
    c_wo = stroke(cubic_chain([
        ((38, B - 65), (108, B - 0.36 * wh), (238, B - 0.36 * wh), (298, 488)),
        ((298, 488), (345, 425), (345, 225), (312, 118)),
        ((312, 118), (278, 22), (192, 0.46 * wh), (96, 28)),
    ]))
    reg_base("woWaen-thai", 0x0E27, c_wo, SB * 0.95)

    reg_base("soSala-thai", 0x0E28, kho_khwai_body(notched=False, tail=True), top_ratio=0.44)

    # 39. ษ soRusi U+0E29
    c_sr = bo_box() + stroke(_line((235, 290), (392, 290)), "pillow", "flat", w_scale=0.82)
    reg_base("soRusi-thai", 0x0E29, c_sr)

    reg_base("soSua-thai", 0x0E2A, lo_ling_body(tail=True, ss01=False), top_ratio=0.44)
    reg_base("soSua-thai.ss01", None, lo_ling_body(tail=True, ss01=True), top_ratio=0.44)

    # 41. ห hoHip U+0E2B (elegant MiSans-style loopless ห: sleek left leg + diagonal bridge rising to graceful top-right open cup + straight right leg!)
    c_ho = (
        stroke(_line((46, B - cv), (46, cv)))
        + stroke(cubic_chain([
            ((46, 165), (118, 325), (212, 445), (305, 445)),
            ((305, 445), (362, 445), (382, 405), (382, 315)),
            ((382, 315), (382, 185), (382, 95), (382, cv)),
        ]), "flat", "pillow")
        + stroke(cubic_chain([
            ((245, 422), (245, 512), (305, B - 0.36 * wh), (382, B - 52)),
        ]), "flat", "pillow", w_scale=0.84)
    )
    reg_base("hoHip-thai", 0x0E2B, c_ho)

    # 42. ฬ loChula U+0E2C
    rx_lc = 428.0
    c_lc = (
        pho_w_body(low_peak=False, right_top=ASC - 72.0)
        + stroke(cubic_chain([
            ((rx_lc, ASC - 78), (rx_lc, ASC - 12), (rx_lc - 42, ASC + 12), (rx_lc - 90, ASC - 18)),
            ((rx_lc - 90, ASC - 18), (rx_lc - 122, ASC - 42), (rx_lc - 108, ASC - 86), (rx_lc - 64, ASC - 80)),
        ]), "flat", "pillow", w_scale=0.80)
    )
    reg_base("loChula-thai", 0x0E2C, c_lc, top_ratio=0.34)

    reg_base("oAng-thai", 0x0E2D, o_ang_body(tail=False))
    reg_base("hoNokhuk-thai", 0x0E2E, o_ang_body(tail=True), top_ratio=0.44)

    # ------------------------------------------------------------------
    # LEADING VOWELS (เ แ โ ใ ไ) — Ultra-clean, poised, ZERO clunky bottom feet!
    # ------------------------------------------------------------------
    def sara_e_shape(dx: float = 0.0) -> List[Contour]:
        # Sleek straight stem with whisper-soft subtle bottom-right bevel (~24u, like MiSans เ!)
        return stroke(cubic_chain([
            ((40 + dx, B - cv), (40 + dx, 290), (40 + dx, 115), (42 + dx, 52)),
            ((42 + dx, 52), (44 + dx, 16), (62 + dx, 0.44 * wh), (86 + dx, 0.44 * wh)),
        ]))

    reg(fit_glyph("saraE-thai", 0x0E40, sara_e_shape(0.0), SB * 1.15, SB * 0.90))
    reg(fit_glyph("saraAe-thai", 0x0E41, sara_e_shape(0.0) + sara_e_shape(168.0), SB * 1.05, SB * 0.90))

    # โ U+0E42 (bold unmistakable horizontal leftward top arch + sleek straight vertical stem — 100% distinct from ใ!)
    sx_o = 205.0
    c_so = stroke(cubic_chain([
        ((sx_o + 28, 0.46 * wh), (sx_o + 8, 0.46 * wh), (sx_o, 22), (sx_o, 80)),
        ((sx_o, 80), (sx_o, 320), (sx_o, 540), (sx_o, 668)),
        ((sx_o, 668), (sx_o, ASC + 4), (sx_o - 52, ASC + 8), (sx_o - 118, ASC + 4)),
        ((sx_o - 118, ASC + 4), (sx_o - 155, ASC), (sx_o - 182, ASC - 14), (sx_o - 196, ASC - 36)),
    ]))
    reg(fit_glyph("saraO-thai", 0x0E42, c_so, SB * 0.65, SB * 0.90))

    # ใ U+0E43 (clean straight vertical stem + tight distinct spiral curl ไม้ม้วน!)
    sx_mm = 195.0
    c_mm = stroke(cubic_chain([
        ((sx_mm + 28, 0.46 * wh), (sx_mm + 8, 0.46 * wh), (sx_mm, 22), (sx_mm, 80)),
        ((sx_mm, 80), (sx_mm, 320), (sx_mm, 520), (sx_mm, 660)),
        ((sx_mm, 660), (sx_mm, ASC + 4), (sx_mm - 78, ASC + 10), (sx_mm - 132, ASC - 35)),
        ((sx_mm - 132, ASC - 35), (sx_mm - 168, ASC - 82), (sx_mm - 138, ASC - 155), (sx_mm - 72, ASC - 155)),
        ((sx_mm - 72, ASC - 155), (sx_mm - 20, ASC - 155), (sx_mm - 14, ASC - 92), (sx_mm - 62, ASC - 76)),
    ]))
    reg(fit_glyph("saraAiMaimuan-thai", 0x0E43, c_mm, SB * 0.65, SB * 0.90))

    # ไ U+0E44 (unmistakable crisp open zig-zag ไม้มลาย with generous vertical spacing so strokes NEVER merge!)
    sx_ml = 175.0
    c_ml = (
        stroke(cubic_chain([
            ((sx_ml + 26, 0.46 * wh), (sx_ml + 6, 0.46 * wh), (sx_ml, 22), (sx_ml, 80)),
            ((sx_ml, 80), (sx_ml, 320), (sx_ml, 480), (sx_ml, 575)),
        ]), "pillow", "flat")
        + stroke(fillet_polyline([
            (sx_ml, 570),
            (sx_ml - 148, 648),
            (sx_ml - 32, 706),
            (sx_ml - 155, ASC + 26),
        ], [0, 8, 8, 0]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("saraAiMaimalai-thai", 0x0E44, c_ml, SB * 0.65, SB * 0.85))

    # ------------------------------------------------------------------
    # FOLLOWING VOWELS (ะ า ำ ๅ ฤ ฦ)
    # ------------------------------------------------------------------
    # ะ U+0E30 (delicate, compact, graceful double flicks!)
    def half_sara_a(dy: float) -> List[Contour]:
        return stroke(cubic_chain([
            ((35, 138 + dy), (68, 72 + dy), (155, 62 + dy), (205, 102 + dy)),
            ((205, 102 + dy), (235, 128 + dy), (242, 162 + dy), (228, 192 + dy)),
        ]), w_scale=0.84)

    reg(fit_glyph("saraA-thai", 0x0E30, half_sara_a(0.0) + half_sara_a(265.0), SB * 0.95))

    def sara_aa_shape(bottom_y: Optional[float] = None) -> List[Contour]:
        by = cv if bottom_y is None else bottom_y
        return stroke(cubic_chain([
            ((22, B - 84), (78, B - 0.36 * wh), (195, B - 0.36 * wh), (255, B - 52)),
            ((255, B - 52), (302, 465), (302, 355), (302, 220)),
            ((302, 220), (302, 130), (302, 70), (302, by)),
        ]))

    reg(fit_glyph("saraAa-thai", 0x0E32, sara_aa_shape(), SB * 0.70, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai", 0x0E45, sara_aa_shape(bottom_y=-165.0), SB * 0.70, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai.lig", None, sara_aa_shape(bottom_y=-165.0), SB * 0.42, SB * 1.0))

    c_am = superellipse_ring(-55.0, 688.0, 52.0, 52.0, wv * 0.52, wh * 0.52, 2.1, 2.0) + sara_aa_shape()
    reg(GlyphData("saraAm-thai", 0x0E33, 388.0, translate_contours(c_am, 22.0, 0.0)))

    c_ru = (
        ko_arch(x0=40.0, x1=335.0, left_bottom=115.0, right_bottom=DESC + cv, cap_lb="flat")
        + stroke(cubic_chain([((40, 128), (40, 48), (78, 0.48 * wh), (142, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("ru-thai", 0x0E24, c_ru, bottom_y=-255.0)

    c_lu = (
        ko_arch(x0=88.0, x1=385.0, left_bottom=115.0, right_bottom=DESC + cv, cap_lb="flat")
        + stroke(cubic_chain([((88, 128), (88, 48), (58, 0.48 * wh), (12, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("lu-thai", 0x0E26, c_lu, bottom_y=-255.0)

    # ------------------------------------------------------------------
    # ABOVE-BASE COMBINING VOWELS & MARKS (Tighter vertical proximity, MiSans-grade clarity!)
    # ------------------------------------------------------------------
    def reg_above(name: str, uni: Optional[int], c: List[Contour], top_y: float = 768.0, make_left: bool = False, x_bias: float = 0.0):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        anc = {"_top": (cx - x_bias, 588.0), "top": (cx + 22.0, top_y)}
        reg(fit_mark(name, uni, c, anc, center_x_offset=0.0))
        if make_left:
            c_left = scale_contours(c, 0.86, 0.96, ox=cx, oy=605.0)
            anc_l = {"_top": (cx + 18.0, 588.0), "top": (cx, top_y)}
            reg(fit_mark(f"{name}.left", None, c_left, anc_l, center_x_offset=-42.0))

    # ิ saraI U+0E34 (compact, poised 268u dome sitting closely at y=608..728!)
    def sara_i_base() -> List[Contour]:
        return (
            stroke(cubic_chain([
                ((0, 612), (14, 694), (72, 728), (138, 728)),
                ((138, 728), (204, 728), (254, 694), (268, 612)),
            ]), "flat", "flat", w_scale=0.68)
            + stroke(_line((0, 612), (268, 612)), "pillow", "pillow", w_scale=0.64)
        )

    c_i = sara_i_base()
    reg_above("saraI-thai", 0x0E34, c_i, top_y=762.0, make_left=True, x_bias=-24.0)

    # ี saraIi U+0E35 (crisp rising right stem)
    c_ii = c_i + stroke(_line((258, 616), (258, 774)), "flat", "pillow", w_scale=0.66)
    reg_above("saraIi-thai", 0x0E35, c_ii, top_y=784.0, make_left=True, x_bias=-24.0)

    # ึ saraUe U+0E36 (crisp delicate top-right circle)
    c_ue = c_i + superellipse_ring(236.0, 735.0, 42.0, 42.0, wv * 0.44, wh * 0.44, 2.1, 2.0)
    reg_above("saraUe-thai", 0x0E36, c_ue, top_y=784.0, make_left=True, x_bias=-24.0)

    # ื saraUee U+0E37 (two crisp parallel right ticks)
    c_uee = (
        c_i
        + stroke(_line((192, 624), (192, 774)), "flat", "pillow", w_scale=0.62)
        + stroke(_line((262, 616), (262, 774)), "flat", "pillow", w_scale=0.62)
    )
    reg_above("saraUee-thai", 0x0E37, c_uee, top_y=784.0, make_left=True, x_bias=-24.0)

    # ั maiHanAkat U+0E31 (AUTHENTIC Thai ไม้หันอากาศ: low curved left-to-right belly sweeping UP on right & curling inward-left at top!)
    c_mha = stroke(cubic_chain([
        ((32, 668), (58, 622), (145, 616), (205, 652)),
        ((205, 652), (242, 678), (242, 738), (192, 764)),
    ]), w_scale=0.70)
    reg_above("maiHanAkat-thai", 0x0E31, c_mha, top_y=782.0, make_left=True)

    # ํ nikhahit U+0E4D (delicate clean open circle sitting closely at y=612..716)
    c_nik = superellipse_ring(0.0, 664.0, 52.0, 52.0, wv * 0.54, wh * 0.54, 2.1, 2.0)
    reg_above("nikhahit-thai", 0x0E4D, c_nik, top_y=760.0, make_left=True)

    # ็ maiTaikhu U+0E47 (authentic sleek MiSans ็!)
    c_mtk = (
        stroke(cubic_chain([
            ((65, 628), (38, 656), (42, 712), (98, 722)),
            ((98, 722), (148, 730), (172, 692), (148, 655)),
            ((148, 655), (118, 622), (72, 618), (65, 628)),
        ]), "flat", "flat", w_scale=0.56)
        + stroke(cubic_chain([
            ((138, 640), (188, 642), (225, 675), (248, 735)),
            ((248, 735), (258, 758), (272, 775), (288, 785)),
        ]), "flat", "pillow", w_scale=0.58)
    )
    reg_above("maiTaikhu-thai", 0x0E47, c_mtk, top_y=785.0, make_left=False)

    # ์ thanthakhat U+0E4C (AUTHENTIC MiSans การันต์: slender vertical rising stem curving gracefully right at top!)
    c_thk = stroke(cubic_chain([
        ((62, 614), (62, 672), (66, 728), (112, 755)),
        ((112, 755), (145, 774), (185, 768), (218, 745)),
    ]), w_scale=0.66)
    reg_above("thanthakhat-thai", 0x0E4C, c_thk, top_y=785.0, make_left=False)
    x0, _, x1, _ = contours_bbox(c_thk)
    cx_t = 0.5 * (x0 + x1)
    reg(fit_mark("thanthakhat-thai.high", None, scale_contours(c_thk, 0.88, 0.85, ox=cx_t, oy=615.0), {"_top": (cx_t, 592.0)}))

    # ๎ yamakkan U+0E4E
    c_yam = stroke(cubic_chain([
        ((0, 648), (50, 715), (110, 715), (150, 665)),
        ((150, 665), (190, 615), (245, 615), (285, 680)),
    ]), w_scale=0.60)
    reg_above("yamakkan-thai", 0x0E4E, c_yam, top_y=768.0, make_left=False)

    # ------------------------------------------------------------------
    # 4 THAI TONE MARKS (่ ้ ๊ ๋) — Authentic, Crisp, Bolder for 100% Readability!
    # ------------------------------------------------------------------
    def reg_tone(name: str, uni: int, c: List[Contour]):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        reg(fit_mark(name, uni, c, {"_top": (cx, 592.0)}))
        c_hi = scale_contours(c, 0.92, 0.86, ox=cx, oy=612.0)
        reg(fit_mark(f"{name}.high", None, c_hi, {"_top": (cx, 598.0)}))

    # ่ maiEk U+0E48 (crisp vertical teardrop bar aligned over right stem)
    reg_tone("maiEk-thai", 0x0E48, stroke(_line((0, 618), (0, 756)), "pillow", "pillow", w_scale=0.72, prof=[0.86, 1.0, 1.08]))

    # ้ maiTho U+0E49 (AUTHENTIC MiSans ไม้โท: crisp arch dropping to middle foot + graceful sweeping right tail!)
    c_tho = (
        stroke(cubic_chain([
            ((22, 636), (28, 708), (68, 738), (105, 706)),
            ((105, 706), (125, 688), (122, 648), (115, 618)),
        ]), "pillow", "pillow", w_scale=0.66)
        + stroke(cubic_chain([
            ((115, 634), (148, 678), (188, 718), (236, 754)),
        ]), "flat", "pillow", w_scale=0.66)
    )
    reg_tone("maiTho-thai", 0x0E49, c_tho)

    # ๊ maiTri U+0E4A (compact crisp twin-wave + rising right tail)
    c_tri = (
        stroke(cubic_chain([
            ((22, 640), (28, 708), (62, 722), (90, 684)),
            ((90, 684), (118, 722), (160, 722), (168, 675)),
            ((168, 675), (172, 648), (166, 628), (162, 616)),
        ]), "pillow", "pillow", w_scale=0.58)
        + stroke(cubic_chain([
            ((165, 702), (192, 728), (212, 748), (235, 765)),
        ]), "flat", "pillow", w_scale=0.56)
    )
    reg_tone("maiTri-thai", 0x0E4A, c_tri)

    # ๋ maiChattawa U+0E4B
    reg_tone("maiChattawa-thai", 0x0E4B, stroke(_line((0, 684), (148, 684)), w_scale=0.62) + stroke(_line((74, 616), (74, 752)), w_scale=0.62))

    # ------------------------------------------------------------------
    # BELOW-BASE VOWELS (ุ ู ฺ) — Clean, Sleek, Delicate!
    # ------------------------------------------------------------------
    def reg_below(name: str, uni: int, c: List[Contour], make_low: bool = False):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        reg(fit_mark(name, uni, c, {"_bottom": (cx, -20.0)}))
        if make_low:
            c_lo = scale_contours(c, 0.90, 0.88, ox=cx, oy=-45.0)
            reg(fit_mark(f"{name}.low", None, c_lo, {"_bottom": (cx, -20.0)}))

    # ุ saraU U+0E38 (crisp legible vertical bar with subtle top-left bevel, slightly bolder for 11pt & OCR clarity!)
    c_u = stroke(fillet_polyline([(14, -68), (64, -68), (64, -212)], [0, 12, 0]), w_scale=0.72)
    reg_below("saraU-thai", 0x0E38, c_u, make_low=True)

    # ู saraUu U+0E39 (sleek narrow delicate mini-U, 152u wide!)
    c_uu = stroke(fillet_polyline([(28, -68), (28, -204), (180, -204), (180, -64)], [0, 30, 30, 0]), w_scale=0.68)
    reg_below("saraUu-thai", 0x0E39, c_uu, make_low=True)
    reg_below("phinthu-thai", 0x0E3A, soft_dot(0.0, -125.0, wv * 0.88), make_low=False)

    # ------------------------------------------------------------------
    # THAI PUNCTUATION & CURRENCY (ฯ ๆ ฿ ๏ ๚ ๛) — Sleek Modern Forms
    # ------------------------------------------------------------------
    # ฯ paiyannoi U+0E2F (authentic MiSans ฯ: graceful open top-left curve + straight descending leg!)
    c_pyn = stroke(fillet_polyline([(38, B - 28), (38, 330), (222, 330), (222, -175)], [0, 38, 22, 0]), "pillow", "pillow")
    reg(fit_glyph("paiyannoi-thai", 0x0E2F, c_pyn, SB))

    # ๆ maiyamok U+0E46 (AUTHENTIC MiSans ๆ: crisp rounded top hood curving into left waist hook + straight descending leg — NEVER reads as า!)
    c_mym = (
        stroke(cubic_chain([
            ((145, 340), (65, 340), (35, 385), (42, 465)),
            ((42, 465), (48, B - 0.36 * wh), (145, B - 0.36 * wh), (208, 495)),
            ((208, 495), (242, 452), (242, 378), (242, 265)),
            ((242, 265), (242, 120), (242, 20), (242, -95)),
        ]))
    )
    reg(fit_glyph("maiyamok-thai", 0x0E46, c_mym, SB))

    # ฿ baht U+0E3F
    BH = S.cap_h
    c_baht = (
        stroke(_line((0, cv), (0, BH - cv)), w_scale=0.98)
        + stroke(cubic_chain([
            ((0, BH - 0.5 * wh), (235, BH - 0.5 * wh), (348, BH - 30), (348, BH * 0.74)),
            ((348, BH * 0.74), (348, BH * 0.56), (245, BH * 0.52), (0, BH * 0.52)),
        ]), "flat", "flat", w_scale=0.98)
        + stroke(cubic_chain([
            ((0, BH * 0.52), (275, BH * 0.52), (388, BH * 0.44), (388, BH * 0.25)),
            ((388, BH * 0.25), (388, 35), (265, 0.5 * wh), (0, 0.5 * wh)),
        ]), "flat", "flat", w_scale=0.98)
        + stroke(_line((192, BH + 55), (192, -65)), w_scale=0.72)
    )
    reg(fit_glyph("baht-thai", 0x0E3F, c_baht, SB * 1.05))

    c_fm = superellipse_ring(185, 285, 160, 160, wv * 0.70, wh * 0.70, 2.1, 2.0) + soft_dot(185, 285, wv * 1.12)
    reg(fit_glyph("fongman-thai", 0x0E4F, c_fm, SB))

    c_ak = (
        stroke(cubic_chain([((25, B - 60), (92, B - 0.36 * wh), (158, B - 50), (158, 290)), ((158, 290), (158, 120), (158, 50), (158, cv))]), w_scale=0.88)
        + stroke(cubic_chain([((255, B - 60), (322, B - 0.36 * wh), (388, B - 50), (388, 290)), ((388, 290), (388, 120), (388, 50), (388, cv))]), w_scale=0.88)
    )
    reg(fit_glyph("angkhankhu-thai", 0x0E5A, c_ak, SB))

    c_km = stroke(cubic_chain([
        ((48, 285), (132, 375), (228, 375), (295, 285)),
        ((295, 285), (362, 195), (448, 215), (488, 315)),
    ]), w_scale=0.86)
    reg(fit_glyph("khomut-thai", 0x0E5B, c_km, SB))

    # ------------------------------------------------------------------
    # THAI DIGITS ๐-๙ (U+0E50-U+0E59) — Poised Modern Loopless Forms
    # ------------------------------------------------------------------
    reg(fit_glyph("zero-thai", 0x0E50, superellipse_ring(190, 200, 180, 198, wv * 0.90, wh * 0.90, 2.2, 2.1), SB))

    c_d1 = stroke(cubic_chain([
        ((152, 195), (92, 205), (62, 285), (102, 372)),
        ((102, 372), (154, 462), (315, 468), (382, 392)),
        ((382, 392), (435, 322), (430, 165), (378, 92)),
        ((378, 92), (328, 25), (235, 25), (182, 65)),
    ]), w_scale=0.88)
    reg(fit_glyph("one-thai", 0x0E51, c_d1, SB))

    c_d2 = (
        stroke(cubic_chain([
            ((48, 385), (82, 458), (138, 458), (168, 402)),
            ((168, 402), (198, 458), (258, 458), (272, 390)),
            ((272, 390), (285, 318), (92, 232), (92, 118)),
        ]), "pillow", "flat", w_scale=0.86)
        + stroke(fillet_polyline([(92, 128), (92, 0.48 * wh), (388, 0.48 * wh), (388, 420)], [0, 32, 32, 0]), "flat", "flat", w_scale=0.86)
        + stroke(cubic_chain([((388, 412), (388, 492), (418, 532), (458, 555))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("two-thai", 0x0E52, c_d2, SB))

    c_d3 = stroke(cubic_chain([
        ((62, cv), (62, 275), (94, 432), (180, 432)),
        ((180, 432), (245, 432), (262, 342), (262, 205)),
        ((262, 205), (262, 342), (310, 432), (376, 432)),
        ((376, 432), (438, 432), (454, 342), (454, cv)),
    ]), w_scale=0.88)
    reg(fit_glyph("three-thai", 0x0E53, c_d3, SB))

    c_d4 = stroke(cubic_chain([
        ((68, 315), (50, 185), (62, 65), (158, 0.48 * wh)),
        ((158, 0.48 * wh), (272, 0.48 * wh), (362, 48), (376, 165)),
        ((376, 165), (386, 265), (318, 345), (232, 365)),
        ((232, 365), (325, 395), (408, 465), (448, 542)),
    ]), w_scale=0.88)
    reg(fit_glyph("four-thai", 0x0E54, c_d4, SB))

    c_d5 = c_d4 + stroke(cubic_chain([((302, 422), (342, 492), (398, 482), (388, 412))]), w_scale=0.72)
    reg(fit_glyph("five-thai", 0x0E55, c_d5, SB))

    c_d6 = (
        stroke(cubic_chain([
            ((140, 138), (82, 165), (72, 275), (168, 315)),
            ((168, 315), (265, 335), (355, 285), (365, 175)),
            ((365, 175), (375, 72), (305, 0.48 * wh), (188, 0.48 * wh)),
        ]), w_scale=0.88)
        + stroke(cubic_chain([((335, 275), (382, 385), (398, 485), (342, 555))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("six-thai", 0x0E56, c_d6, SB))

    c_d7 = c_d3 + stroke(cubic_chain([((425, 392), (462, 472), (495, 522), (528, 555))]), "flat", "pillow", w_scale=0.82)
    reg(fit_glyph("seven-thai", 0x0E57, c_d7, SB))

    c_d8 = (
        stroke(cubic_chain([
            ((62, 295), (104, 402), (195, 402), (236, 315)),
            ((236, 315), (275, 225), (92, 165), (92, 82)),
        ]), "pillow", "flat", w_scale=0.86)
        + stroke(fillet_polyline([(92, 92), (92, 0.48 * wh), (376, 0.48 * wh), (376, 342)], [0, 30, 30, 0]), "flat", "flat", w_scale=0.86)
        + stroke(cubic_chain([((376, 332), (378, 442), (415, 512), (462, 555))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("eight-thai", 0x0E58, c_d8, SB))

    c_d9 = (
        stroke(cubic_chain([
            ((72, 95), (88, 295), (148, 392), (248, 392)),
            ((248, 392), (342, 392), (378, 305), (378, 185)),
            ((378, 185), (378, 72), (310, 0.48 * wh), (212, 0.48 * wh)),
        ]), w_scale=0.88)
        + stroke(cubic_chain([((345, 332), (388, 432), (408, 502), (355, 562))]), "flat", "pillow", w_scale=0.84)
    )
    reg(fit_glyph("nine-thai", 0x0E59, c_d9, SB))

    return glyphs
