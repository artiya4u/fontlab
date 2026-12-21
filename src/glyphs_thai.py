"""
Aun Sans (อุ่น แซนส์) — Modern Looped Thai (มีหัว) Glyph Builders

Implements all 44 Thai consonants (U+0E01-U+0E2E), all 43 Thai vowels,
tone marks, punctuation, currency (฿), Thai digits (๐-๙), and 19 Thai
OpenType shaping alternates (.less, .left, .high, .low, .lig, .ss01)
with exact GPOS mark/mkmk anchors.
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
    contours_bbox,
    cubic_chain,
    expand_stroke,
    fillet_polyline,
    fit_glyph,
    fit_mark,
    petal_loop,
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

    wv = S.t_stem          # 80u Regular, 117u SemiBold (~95% of Latin)
    wh = S.t_bar           # 71u Regular, 100u SemiBold
    wl = S.t_loop_wall     # 56u Regular, 76u SemiBold
    LD = S.t_loop_outer_d  # 154u Regular, 164u SemiBold
    LR = 0.5 * LD          # ~77u outer radius
    cv = cap_ext(wv, "pillow")
    B = S.t_body_h         # 565u Thai body height
    ASC = S.asc_h          # 760u tall ascending tails (ป ฝ ฟ ฬ โ ใ ไ)
    DESC = S.desc_h        # -240u descending tails (ฎ ฏ ฤ ฦ)
    SB = S.sb_thai         # 44u Regular, 40u SemiBold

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

    def loop(cx: float, cy: float, pinch_deg: float = 0.0, scale: float = 1.0) -> List[Contour]:
        return petal_loop(cx, cy, LD * scale, wl * scale, pinch_angle_deg=pinch_deg, pinch_amount=0.14)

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
    # Reusable Thai Structural Sub-Assemblies
    # ------------------------------------------------------------------

    # 1) Softened ก-arch (beak + smooth dome + right leg)
    def ko_kai_body(start_x: float = 0.0, right_x: float = 420.0, bottom_right: float = None, left_bottom: float = None) -> List[Contour]:
        lb = cv if left_bottom is None else left_bottom
        rb = cv if bottom_right is None else bottom_right
        pts = cubic_chain([
            ((start_x, lb), (start_x, 165), (start_x, 265), (start_x, 335)),
            ((start_x, 335), (start_x, 372), (start_x + 42, 395), (start_x + 68, 412)),
            ((start_x + 68, 412), (start_x + 25, 438), (start_x + 8, 476), (start_x + 45, 515)),
            ((start_x + 45, 515), (start_x + 100, B - 0.35 * wh), (right_x - 110, B - 0.35 * wh), (right_x - 45, 515)),
            ((right_x - 45, 515), (right_x, 470), (right_x, 390), (right_x, 290)),
            ((right_x, 290), (right_x, 180), (right_x, 100), (right_x, rb)),
        ])
        return stroke(pts)

    # 2) U-box base for บ / ป / ษ
    def bo_box(right_top: float = None) -> List[Contour]:
        rt = (B - cv) if right_top is None else right_top
        cx, cy = 80.0, B - LR - 4.0
        stem_x = cx + LR - 0.42 * wl
        body = fillet_polyline(
            [(stem_x, cy - 12), (stem_x, 0.5 * wh), (stem_x + 365, 0.5 * wh), (stem_x + 365, rt)],
            [0, 66, 66, 0],
        )
        return loop(cx, cy, pinch_deg=-25.0) + stroke(body, "flat", "pillow")

    # 3) ข / ฃ / ช / ซ body (outer-left top loop + pinched waist + soft base + right stem)
    def kho_khai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        cx, cy = 80.0, B - LR - 4.0
        sx = cx + LR - 0.42 * wl
        if not notched:
            pts = cubic_chain([
                ((sx, cy + 16), (sx + 48, B - 0.4 * wh), (sx + 108, B - 0.45 * wh), (sx + 108, 465)),
                ((sx + 108, 465), (sx + 108, 405), (sx + 38, 368), (sx + 38, 295)),
                ((sx + 38, 295), (sx + 38, 175), (sx + 38, 72), (sx + 92, 0.52 * wh)),
                ((sx + 92, 0.52 * wh), (sx + 150, 0.5 * wh), (sx + 315, 0.5 * wh), (sx + 360, 0.52 * wh)),
                ((sx + 360, 0.52 * wh), (sx + 408, 72), (sx + 408, 170), (sx + 408, B - cv)),
            ])
        else:
            # Notched crest (หัวหยัก)
            pts = cubic_chain([
                ((sx, cy + 14), (sx + 35, B - 0.35 * wh), (sx + 68, B - 0.35 * wh), (sx + 88, B - 72)),
                ((sx + 88, B - 72), (sx + 112, B - 0.35 * wh), (sx + 152, B - 0.4 * wh), (sx + 152, 468)),
                ((sx + 152, 468), (sx + 152, 405), (sx + 58, 368), (sx + 58, 295)),
                ((sx + 58, 295), (sx + 58, 175), (sx + 58, 72), (sx + 108, 0.52 * wh)),
                ((sx + 108, 0.52 * wh), (sx + 165, 0.5 * wh), (sx + 335, 0.5 * wh), (sx + 378, 0.52 * wh)),
                ((sx + 378, 0.52 * wh), (sx + 422, 72), (sx + 422, 170), (sx + 422, B - cv)),
            ])
        c = loop(cx, cy, pinch_deg=15.0) + stroke(pts, "flat", "pillow")
        if tail:
            rx = sx + (422 if notched else 408)
            c += stroke(cubic_chain([
                ((rx, B - 78), (rx + 18, B - 12), (rx + 52, B + 55), (rx + 92, B + 82)),
            ]), "flat", "pillow", w_scale=0.88)
        return c

    # 4) ค / ฅ / ศ body (inner-left mid loop + left leg + rounded arch + right leg)
    def kho_khwai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        cx, cy = 195.0, 290.0
        lx = cx - LR + 0.45 * wl
        if not notched:
            arch = cubic_chain([
                ((lx, cy + 12), (lx - 82, 235), (lx - 96, 130), (lx - 96, cv)),
            ])
            dome = cubic_chain([
                ((lx - 96, cv), (lx - 96, 285), (lx - 92, 455), (lx - 35, 515)),
                ((lx - 35, 515), (lx + 35, B - 0.35 * wh), (lx + 245, B - 0.35 * wh), (lx + 315, 510)),
                ((lx + 315, 510), (lx + 365, 455), (lx + 365, 340), (lx + 365, cv)),
            ])
            rx = lx + 365
        else:
            arch = cubic_chain([
                ((lx, cy + 12), (lx - 82, 235), (lx - 96, 130), (lx - 96, cv)),
            ])
            dome = cubic_chain([
                ((lx - 96, cv), (lx - 96, 285), (lx - 92, 455), (lx - 42, 512)),
                ((lx - 42, 512), (lx + 8, B - 0.35 * wh), (lx + 80, B - 0.35 * wh), (lx + 135, B - 88)),
                ((lx + 135, B - 88), (lx + 190, B - 0.35 * wh), (lx + 265, B - 0.35 * wh), (lx + 315, 512)),
                ((lx + 315, 512), (lx + 368, 455), (lx + 368, 340), (lx + 368, cv)),
            ])
            rx = lx + 368
        c = loop(cx, cy, pinch_deg=175.0) + stroke(arch, "flat", "pillow") + stroke(dome, "pillow", "pillow")
        if tail:
            c += stroke(cubic_chain([
                ((rx - 30, B - 48), (rx + 18, B + 8), (rx + 56, B + 55), (rx + 96, B + 88)),
            ]), "flat", "pillow", w_scale=0.86)
        return c

    # 5) ด / ต body (inner-center loop facing right + curve down-left + arch over top + right leg)
    def do_dek_body(notched: bool = False) -> List[Contour]:
        cx, cy = 225.0, 265.0
        ex = cx + LR - 0.45 * wl
        if not notched:
            pts = cubic_chain([
                ((cx - 18, cy - LR + 0.45 * wl), (110, 145), (30, 82), (30, cv + 20)),
                ((30, cv + 20), (30, 265), (34, 450), (88, 512)),
                ((88, 512), (155, B - 0.35 * wh), (365, B - 0.35 * wh), (430, 508)),
                ((430, 508), (478, 452), (478, 340), (478, cv)),
            ])
        else:
            pts = cubic_chain([
                ((cx - 18, cy - LR + 0.45 * wl), (110, 145), (30, 82), (30, cv + 20)),
                ((30, cv + 20), (30, 265), (34, 450), (84, 512)),
                ((84, 512), (132, B - 0.35 * wh), (205, B - 0.35 * wh), (255, B - 88)),
                ((255, B - 88), (305, B - 0.35 * wh), (382, B - 0.35 * wh), (432, 510)),
                ((432, 510), (480, 452), (480, 340), (480, cv)),
            ])
        return loop(cx, cy, pinch_deg=-130.0) + stroke(pts, "flat", "pillow")

    # 6) ผ / ฝ / พ / ฟ W-body
    def pho_w_body(inner_loop: bool, peak_h: float, right_top: float) -> List[Contour]:
        if inner_loop:
            cx, cy = 148.0, B - LR - 4.0
            sx = cx - LR + 0.42 * wl
            pinch = 185.0
        else:
            cx, cy = 80.0, B - LR - 4.0
            sx = cx + LR - 0.42 * wl
            pinch = -15.0
        w_body = fillet_polyline(
            [
                (sx, cy - 10),
                (sx, 0.6 * wh),
                (sx + 205, peak_h),
                (sx + 410, 0.6 * wh),
                (sx + 410, right_top),
            ],
            [0, 34, 30, 34, 0],
        )
        return loop(cx, cy, pinch_deg=pinch) + stroke(w_body, "flat", "pillow")

    # 7) ล / ส body (authentic modern looped Thai: bottom-left loop -> rising diagonal bridge -> right wall -> full overarching dome to upper-left)
    def lo_ling_body(tail: bool = False, ss01: bool = False) -> List[Contour]:
        cx, cy = 112.0, LR + 8.0
        top_drop_y = 330.0 if ss01 else 360.0
        # Inner bridge rising from bottom-left loop up-right and curving down into bottom-right
        inner = cubic_chain([
            ((cx + 12, cy + LR - 0.42 * wl), (165, 295), (255, 345), (338, 305)),
            ((338, 305), (410, 268), (435, 185), (435, 95)),
        ])
        # Full outer arch sweeping from bottom-right up right wall, over full top dome, and down left shoulder
        outer = cubic_chain([
            ((435, cv), (435, 165), (435, 320), (425, 435)),
            ((425, 435), (412, 522), (338, B - 0.35 * wh), (225, B - 0.35 * wh)),
            ((225, B - 0.35 * wh), (112, B - 0.35 * wh), (42, 515), (36, 425)),
            ((36, 425), (32, 390), (32, 375), (32, top_drop_y)),
        ])
        c = loop(cx, cy, pinch_deg=65.0, scale=0.92) + stroke(inner, "flat", "flat") + stroke(outer, "pillow", "pillow")
        if tail:
            end_x = 552.0 if ss01 else 525.0
            end_y = B + 108.0 if ss01 else B + 86.0
            c += stroke(cubic_chain([
                ((395, B - 48), (445, B + 15), (488, B + 60), (end_x, end_y)),
            ]), "flat", "pillow", w_scale=0.86)
        return c

    # 8) อ / ฮ body (shares Latin 'o' superellipse curve DNA!)
    def o_ang_body(tail: bool = False) -> List[Contour]:
        cx, cy = 205.0, 285.0
        pts = cubic_chain([
            ((cx - LR + 0.42 * wl, cy - 12), (72, 205), (72, 108), (118, 48)),
            ((118, 48), (170, 0.44 * wh), (315, 0.44 * wh), (392, 46)),
            ((392, 46), (465, 96), (475, 225), (475, 345)),
            ((475, 345), (475, 468), (418, B - 0.35 * wh), (288, B - 0.35 * wh)),
            ((288, B - 0.35 * wh), (165, B - 0.35 * wh), (92, B - 38), (52, B - 96)),
        ])
        c = loop(cx, cy, pinch_deg=-155.0, scale=0.94) + stroke(pts, "flat", "pillow")
        if tail:
            c += stroke(cubic_chain([
                ((415, B - 45), (468, B + 22), (502, B + 75), (562, B + 68)),
            ]), "flat", "pillow", w_scale=0.86)
        return c

    # ------------------------------------------------------------------
    # ALL 44 THAI CONSONANTS (U+0E01 - U+0E2E)
    # ------------------------------------------------------------------

    # 1. ก koKai U+0E01
    reg_base("koKai-thai", 0x0E01, ko_kai_body())

    # 2. ข khoKhai U+0E02
    reg_base("khoKhai-thai", 0x0E02, kho_khai_body(notched=False, tail=False))

    # 3. ฃ khoKhuat U+0E03
    reg_base("khoKhuat-thai", 0x0E03, kho_khai_body(notched=True, tail=False))

    # 4. ค khoKhwai U+0E04
    reg_base("khoKhwai-thai", 0x0E04, kho_khwai_body(notched=False, tail=False))

    # 5. ฅ khoKhon U+0E05
    reg_base("khoKhon-thai", 0x0E05, kho_khwai_body(notched=True, tail=False))

    # 6. ฆ khoRakhang U+0E06 (wide: notched top + left loop + lower loop + right stem)
    cx1, cy1 = 80.0, B - LR - 4.0
    sx1 = cx1 + LR - 0.42 * wl
    cx2, cy2 = sx1 + 170.0, LR + 8.0
    c_khoR = (
        loop(cx1, cy1, pinch_deg=10.0, scale=0.92)
        + loop(cx2, cy2, pinch_deg=180.0, scale=0.88)
        + stroke(cubic_chain([
            ((sx1, cy1 + 12), (sx1 + 35, B - 0.35 * wh), (sx1 + 65, B - 0.35 * wh), (sx1 + 88, B - 72)),
            ((sx1 + 88, B - 72), (sx1 + 112, B - 0.35 * wh), (sx1 + 150, B - 0.4 * wh), (sx1 + 150, 460)),
            ((sx1 + 150, 460), (sx1 + 150, 395), (sx1 + 65, 360), (sx1 + 65, 285)),
            ((sx1 + 65, 285), (sx1 + 65, 180), (sx1 + 65, 95), (sx1 + 65, cv)),
        ]), "flat", "pillow")
        + stroke(fillet_polyline([(cx2 + 45, 0.5 * wh), (sx1 + 520, 0.5 * wh), (sx1 + 520, B - cv)], [0, 62, 0]), "flat", "pillow")
        + stroke(_line((sx1 + 65, 95), (cx2 - 48, 85)), "flat", "flat", w_scale=0.9)
    )
    reg_base("khoRakhang-thai", 0x0E06, c_khoR)

    # 7. ง ngoNgu U+0E07 (narrow: top-right loop + vertical stem + clear diagonal sweep left)
    cx_ng, cy_ng = 250.0, B - LR - 4.0
    c_ng = (
        loop(cx_ng, cy_ng, pinch_deg=-90.0)
        + stroke(fillet_polyline([(cx_ng + LR - 0.42 * wl, cy_ng - 12), (cx_ng + LR - 0.42 * wl, 0.52 * wh), (15, 215)], [0, 26, 0]), "flat", "pillow")
    )
    reg_base("ngoNgu-thai", 0x0E07, c_ng, SB * 0.95)

    # 8. จ choChan U+0E08 (sleeker curved open counter)
    cx_ch, cy_ch = 152.0, 268.0
    c_ch = (
        loop(cx_ch, cy_ch, pinch_deg=-40.0, scale=0.92)
        + stroke(cubic_chain([
            ((cx_ch + 28, cy_ch - LR * 0.9 + 24), (240, 145), (305, 65), (355, 28)),
            ((355, 28), (415, 95), (432, 245), (432, 385)),
            ((432, 385), (432, 495), (355, B - 0.35 * wh), (235, B - 0.35 * wh)),
            ((235, B - 0.35 * wh), (125, B - 0.35 * wh), (62, B - 48), (28, B - 115)),
        ]), "flat", "pillow")
    )
    reg_base("choChan-thai", 0x0E08, c_ch)

    # 9. ฉ choChing U+0E09 (open airy hood + distinct upper-left & lower-center loops)
    cx_c1, cy_c1 = 148.0, B - LR - 6.0
    cx_c2, cy_c2 = 248.0, LR + 12.0
    lx_c = cx_c1 - LR + 0.42 * wl
    c_ching = (
        loop(cx_c1, cy_c1, pinch_deg=180.0, scale=0.86)
        + loop(cx_c2, cy_c2, pinch_deg=-150.0, scale=0.84)
        + stroke(fillet_polyline([(lx_c, cy_c1 - 12), (lx_c, 0.5 * wh), (cx_c2 - 32, 0.5 * wh)], [0, 56, 0]), "flat", "flat")
        + stroke(cubic_chain([
            ((cx_c2 + 44, cy_c2 - 10), (435, 85), (475, 215), (475, 355)),
            ((475, 355), (475, 492), (402, B - 0.35 * wh), (302, B - 0.35 * wh)),
            ((302, B - 0.35 * wh), (242, B - 0.35 * wh), (205, B - 42), (185, B - 88)),
        ]), "flat", "pillow")
    )
    reg_base("choChing-thai", 0x0E09, c_ching)

    # 10. ช choChang U+0E0A
    reg_base("choChang-thai", 0x0E0A, kho_khai_body(notched=False, tail=True), top_ratio=0.44)

    # 11. ซ soSo U+0E0B
    reg_base("soSo-thai", 0x0E0B, kho_khai_body(notched=True, tail=True), top_ratio=0.44)

    # 12. ฌ choChoe U+0E0C (wide: ก-beak + arch + middle stem + lower-right loop + right stem)
    cx_zh, cy_zh = 435.0, LR + 8.0
    c_zh = (
        ko_kai_body(start_x=0.0, right_x=340.0, bottom_right=62.0)
        + loop(cx_zh, cy_zh, pinch_deg=165.0, scale=0.88)
        + stroke(fillet_polyline([(340, 72), (340, 0.5 * wh), (cx_zh - 30, 0.5 * wh)], [0, 30, 0]), "flat", "flat")
        + stroke(fillet_polyline([(cx_zh + 42, 0.5 * wh), (610, 0.5 * wh), (610, B - cv)], [0, 58, 0]), "flat", "pillow")
    )
    reg_base("choChoe-thai", 0x0E0C, c_zh)

    # 13. ญ yoYing U+0E0D + yoYing-thai.less
    c_yy_top = (
        ko_kai_body(start_x=0.0, right_x=335.0, bottom_right=68.0)
        + stroke(fillet_polyline([(335, 85), (335, 0.5 * wh), (605, 0.5 * wh), (605, B - cv)], [0, 62, 62, 0]), "flat", "pillow")
    )
    c_yy_foot = (
        loop(470.0, -140.0, pinch_deg=155.0, scale=0.72)
        + stroke(cubic_chain([
            ((425, -145), (350, -145), (275, -160), (215, -195)),
        ]), "flat", "pillow", w_scale=0.78)
    )
    reg_base("yoYing-thai", 0x0E0D, c_yy_top + c_yy_foot, bottom_y=-245.0)
    reg_base("yoYing-thai.less", None, c_yy_top, bottom_y=-20.0)

    # 14. ฎ doChada U+0E0E (ก-body + descending graceful single curl to -240)
    c_dc = (
        ko_kai_body(start_x=0.0, right_x=390.0, bottom_right=-115.0)
        + stroke(cubic_chain([
            ((390, -110), (390, -210), (310, DESC + 0.5 * wh), (225, DESC + 0.5 * wh)),
            ((225, DESC + 0.5 * wh), (155, DESC + 0.5 * wh), (118, -165), (152, -118)),
            ((152, -118), (185, -75), (255, -92), (285, -140)),
        ]), "flat", "pillow", w_scale=0.85)
    )
    reg_base("doChada-thai", 0x0E0E, c_dc, bottom_y=-255.0)

    # 15. ฏ toPatak U+0E0F (ก-body + distinct double-notch descending foot to -240)
    c_tp = (
        ko_kai_body(start_x=0.0, right_x=395.0, bottom_right=-85.0)
        + stroke(fillet_polyline([
            (395, -80), (395, -170), (320, -108), (245, -205), (165, -108), (105, -182), (175, DESC + 0.45 * wh), (310, DESC + 0.45 * wh)
        ], [0, 18, 14, 16, 14, 18, 22, 0]), "flat", "pillow", w_scale=0.76)
    )
    reg_base("toPatak-thai", 0x0E0F, c_tp, bottom_y=-255.0)

    # 16. ฐ thoThan U+0E10 + thoThan-thai.less
    cx_tt, cy_tt = 135.0, B - LR - 4.0
    c_tt_top = (
        loop(cx_tt, cy_tt, pinch_deg=15.0, scale=0.92)
        + stroke(cubic_chain([
            ((cx_tt + 35, B - 0.35 * wh), (245, B - 0.35 * wh), (395, B - 48), (415, 435)),
            ((415, 435), (435, 320), (435, 160), (415, 68)),
            ((415, 68), (390, 0.5 * wh), (255, 0.5 * wh), (85, 0.5 * wh)),
        ]), "flat", "pillow")
    )
    c_tt_base = (
        loop(145.0, -145.0, pinch_deg=0.0, scale=0.68)
        + stroke(fillet_polyline([
            (182, -145), (250, -110), (315, -185), (380, -110), (445, -180)
        ], [0, 18, 18, 18, 0]), "flat", "pillow", w_scale=0.74)
    )
    reg_base("thoThan-thai", 0x0E10, c_tt_top + c_tt_base, bottom_y=-245.0)
    reg_base("thoThan-thai.less", None, c_tt_top, bottom_y=-20.0)

    # 17. ฑ thoNangmontho U+0E11 (wide: notched top-left loop + left leg + ท-arch right leg)
    cx_tn, cy_tn = 80.0, B - LR - 4.0
    sx_tn = cx_tn + LR - 0.42 * wl
    c_tn = (
        loop(cx_tn, cy_tn, pinch_deg=12.0, scale=0.94)
        + stroke(cubic_chain([
            ((sx_tn, cy_tn + 12), (sx_tn + 35, B - 0.35 * wh), (sx_tn + 70, B - 0.35 * wh), (sx_tn + 95, B - 76)),
            ((sx_tn + 95, B - 76), (sx_tn + 122, B - 0.35 * wh), (sx_tn + 160, B - 0.4 * wh), (sx_tn + 160, 445)),
            ((sx_tn + 160, 445), (sx_tn + 160, 260), (sx_tn + 160, 120), (sx_tn + 160, cv)),
        ]), "flat", "pillow")
        + stroke(cubic_chain([
            ((sx_tn + 160, 195), (sx_tn + 230, 385), (sx_tn + 305, B - 0.35 * wh), (sx_tn + 395, B - 0.35 * wh)),
            ((sx_tn + 395, B - 0.35 * wh), (sx_tn + 478, B - 0.35 * wh), (sx_tn + 498, 465), (sx_tn + 498, 340)),
            ((sx_tn + 498, 340), (sx_tn + 498, 190), (sx_tn + 498, 95), (sx_tn + 498, cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoNangmontho-thai", 0x0E11, c_tn)

    # 18. ฒ thoPhuthao U+0E12 (wide: ต-notched left half + ม-loop & right stem)
    cx_tp1, cy_tp1 = 185.0, 265.0
    cx_tp2, cy_tp2 = 435.0, LR + 8.0
    c_tph = (
        loop(cx_tp1, cy_tp1, pinch_deg=-130.0, scale=0.88)
        + loop(cx_tp2, cy_tp2, pinch_deg=170.0, scale=0.86)
        + stroke(cubic_chain([
            ((cx_tp1 - 15, cy_tp1 - LR * 0.85 + 22), (95, 145), (25, 82), (25, cv + 20)),
            ((25, cv + 20), (25, 265), (28, 450), (76, 512)),
            ((76, 512), (120, B - 0.35 * wh), (175, B - 0.35 * wh), (218, B - 84)),
            ((218, B - 84), (262, B - 0.35 * wh), (325, B - 0.35 * wh), (362, 505)),
            ((362, 505), (392, 445), (392, 240), (392, 72)),
        ]), "flat", "flat")
        + stroke(fillet_polyline([(cx_tp2 + 42, 0.5 * wh), (618, 0.5 * wh), (618, B - cv)], [0, 56, 0]), "flat", "pillow")
    )
    reg_base("thoPhuthao-thai", 0x0E12, c_tph)

    # 19. ณ noNen U+0E13 (wide: ก-beak + middle stem + น-loop bottom-right + right stem)
    cx_nn, cy_nn = 535.0, LR + 8.0
    c_nn = (
        ko_kai_body(start_x=0.0, right_x=340.0, bottom_right=62.0)
        + loop(cx_nn, cy_nn, pinch_deg=15.0, scale=0.88)
        + stroke(fillet_polyline([(340, 80), (340, 0.5 * wh), (cx_nn - 32, 0.5 * wh)], [0, 52, 0]), "flat", "flat")
        + stroke(_line((cx_nn + 46, cy_nn + 12), (cx_nn + 46, B - cv)), "flat", "pillow")
    )
    reg_base("noNen-thai", 0x0E13, c_nn)

    # 20. ด doDek U+0E14
    reg_base("doDek-thai", 0x0E14, do_dek_body(notched=False))

    # 21. ต toTao U+0E15
    reg_base("toTao-thai", 0x0E15, do_dek_body(notched=True))

    # 22. ถ thoThung U+0E16 (inner-bottom-left loop + ก-beak + arch + right leg)
    cx_th, cy_th = 112.0, LR + 6.0
    lx_th = cx_th - LR + 0.42 * wl
    c_th = (
        loop(cx_th, cy_th, pinch_deg=155.0)
        + ko_kai_body(start_x=lx_th, right_x=lx_th + 425.0, left_bottom=cy_th + 10.0)
    )
    reg_base("thoThung-thai", 0x0E16, c_th)

    # 23. ท thoThahan U+0E17
    cx_t1, cy_t1 = 80.0, B - LR - 4.0
    sx_t1 = cx_t1 + LR - 0.42 * wl
    c_t1 = (
        loop(cx_t1, cy_t1, pinch_deg=-20.0)
        + stroke(_line((sx_t1, cy_t1 - 12), (sx_t1, cv)), "flat", "pillow")
        + stroke(cubic_chain([
            ((sx_t1, 185), (sx_t1 + 65, 385), (sx_t1 + 145, B - 0.35 * wh), (sx_t1 + 245, B - 0.35 * wh)),
            ((sx_t1 + 245, B - 0.35 * wh), (sx_t1 + 335, B - 0.35 * wh), (sx_t1 + 358, 465), (sx_t1 + 358, 335)),
            ((sx_t1 + 358, 335), (sx_t1 + 358, 185), (sx_t1 + 358, 95), (sx_t1 + 358, cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoThahan-thai", 0x0E17, c_t1)

    # 24. ธ thoThong U+0E18 (no loop! upper cap + left neck + rounded base + right belly turning in)
    c_thong = stroke(cubic_chain([
        ((350, B - 0.45 * wh), (200, B - 0.45 * wh), (110, B - 0.45 * wh), (65, B - 0.45 * wh)),
        ((65, B - 0.45 * wh), (28, B - 40), (28, 445), (95, 420)),
        ((95, 420), (38, 382), (38, 280), (38, 145)),
        ((38, 145), (38, 48), (95, 0.48 * wh), (210, 0.48 * wh)),
        ((210, 0.48 * wh), (335, 0.48 * wh), (385, 58), (385, 190)),
        ((385, 190), (385, 325), (345, 412), (245, 418)),
        ((245, 418), (185, 422), (130, 422), (95, 420)),
    ]), "pillow", "flat")
    reg_base("thoThong-thai", 0x0E18, c_thong)

    # 25. น noNu U+0E19 (outer-top-left loop + left leg + 100% unobstructed bottom-right coil ขมวดขวา + right stem)
    cx_n1, cy_n1 = 80.0, B - LR - 4.0
    sx_n = cx_n1 + LR - 0.42 * wl
    cx_n2, cy_n2 = sx_n + 275.0, 125.0
    rx_n = cx_n2 + LR * 0.88 - 0.35 * wl
    c_no = (
        loop(cx_n1, cy_n1, pinch_deg=-20.0)
        + loop(cx_n2, cy_n2, pinch_deg=-45.0, scale=0.88)
        + stroke(cubic_chain([
            ((sx_n, cy_n1 - 12), (sx_n, 240), (sx_n, 110), (sx_n, 68)),
            ((sx_n, 68), (sx_n, 0.5 * wh), (sx_n + 45, 0.5 * wh), (sx_n + 115, 0.5 * wh)),
            ((sx_n + 115, 0.5 * wh), (sx_n + 185, 0.5 * wh), (cx_n2 - 68, 0.5 * wh), (cx_n2 - 42, 62)),
        ]), "flat", "flat")
        + stroke(cubic_chain([
            ((cx_n2 + 22, cy_n2 - 52), (rx_n - 12, 48), (rx_n, 85), (rx_n, 160)),
            ((rx_n, 160), (rx_n, 290), (rx_n, 430), (rx_n, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("noNu-thai", 0x0E19, c_no)

    # 26. บ boBaimai U+0E1A
    reg_base("boBaimai-thai", 0x0E1A, bo_box())

    # 27. ป poPla U+0E1B (tall ascending right stem to +760, left-shifted top anchor)
    reg_base("poPla-thai", 0x0E1B, bo_box(right_top=ASC - cv), top_ratio=0.34)

    # 28. ผ phoPhung U+0E1C (inner-top-left loop + low middle V-peak 340u)
    reg_base("phoPhung-thai", 0x0E1C, pho_w_body(inner_loop=True, peak_h=345.0, right_top=B - cv))

    # 29. ฝ foFa U+0E1D (same as ผ + tall right tail to +760, left-shifted top anchor)
    reg_base("foFa-thai", 0x0E1D, pho_w_body(inner_loop=True, peak_h=345.0, right_top=ASC - cv), top_ratio=0.34)

    # 30. พ phoPhan U+0E1E (outer-top-left loop + full-height center V-peak 545u)
    reg_base("phoPhan-thai", 0x0E1E, pho_w_body(inner_loop=False, peak_h=B - 20.0, right_top=B - cv))

    # 31. ฟ foFan U+0E1F (same as พ + tall right tail to +760, left-shifted top anchor)
    reg_base("foFan-thai", 0x0E1F, pho_w_body(inner_loop=False, peak_h=B - 20.0, right_top=ASC - cv), top_ratio=0.34)

    # 32. ภ phoSamphao U+0E20 (outer-bottom-left loop + ก-beak + arch + right leg)
    cx_ps, cy_ps = 80.0, LR + 6.0
    sx_ps = cx_ps + LR - 0.42 * wl
    c_ps = (
        loop(cx_ps, cy_ps, pinch_deg=25.0)
        + ko_kai_body(start_x=sx_ps, right_x=sx_ps + 425.0, left_bottom=cy_ps + 10.0)
    )
    reg_base("phoSamphao-thai", 0x0E20, c_ps)

    # 33. ม moMa U+0E21 (outer-top-left loop + 100% unobstructed bottom-left coil ขมวดซ้าย curling outward-left & sweeping across baseline + right stem)
    cx_m1, cy_m1 = 105.0, B - LR - 4.0
    sx_m = cx_m1 + LR - 0.42 * wl
    cx_m2, cy_m2 = sx_m - 62.0, 118.0
    rx_m = sx_m + 365.0
    c_mo = (
        loop(cx_m1, cy_m1, pinch_deg=-20.0)
        + loop(cx_m2, cy_m2, pinch_deg=25.0, scale=0.88)
        + stroke(_line((sx_m, cy_m1 - 12), (sx_m, cy_m2 + 12)), "flat", "flat")
        + stroke(cubic_chain([
            ((cx_m2 + 18, cy_m2 - 58), (sx_m + 55, 0.5 * wh), (sx_m + 230, 0.5 * wh), (rx_m - 58, 0.5 * wh)),
            ((rx_m - 58, 0.5 * wh), (rx_m, 45), (rx_m, 125), (rx_m, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("moMa-thai", 0x0E21, c_mo)

    # 34. ย yoYak U+0E22 (outer-top-left loop + unmistakable waist pinch เอว ย + soft base + right stem)
    cx_y, cy_y = 80.0, B - LR - 4.0
    sx_y = cx_y + LR - 0.42 * wl
    c_yo = (
        loop(cx_y, cy_y, pinch_deg=-15.0)
        + stroke(cubic_chain([
            ((sx_y, cy_y - 10), (sx_y, 385), (sx_y + 32, 342), (sx_y + 132, 310)),
            ((sx_y + 132, 310), (sx_y + 28, 278), (sx_y - 18, 212), (sx_y - 18, 125)),
            ((sx_y - 18, 125), (sx_y - 18, 48), (sx_y + 35, 0.5 * wh), (sx_y + 108, 0.5 * wh)),
            ((sx_y + 108, 0.5 * wh), (sx_y + 245, 0.5 * wh), (sx_y + 325, 0.5 * wh), (sx_y + 365, 0.52 * wh)),
            ((sx_y + 365, 0.52 * wh), (sx_y + 408, 62), (sx_y + 408, 145), (sx_y + 408, B - cv)),
        ]), "flat", "pillow")
    )
    reg_base("yoYak-thai", 0x0E22, c_yo)

    # 35. ร roRua U+0E23 (+ roRua-thai.ss01 romantic display wave top)
    def build_ro_rua(ss01: bool = False) -> List[Contour]:
        cx_r, cy_r = 95.0, LR + 6.0
        sx_r = cx_r + LR - 0.42 * wl
        top_end_x = sx_r + (220.0 if ss01 else 195.0)
        top_end_y = B + (14.0 if ss01 else -2.0)
        pts = cubic_chain([
            ((sx_r, cy_r + 12), (sx_r, 255), (sx_r + 6, 385), (sx_r - 45, 448)),
            ((sx_r - 45, 448), (sx_r - 105, 515), (sx_r - 35, B - 0.35 * wh), (sx_r + 65, B - 0.35 * wh)),
            ((sx_r + 65, B - 0.35 * wh), (sx_r + 145, B - 0.35 * wh), (top_end_x - 25, top_end_y + 16), (top_end_x, top_end_y)),
        ])
        return loop(cx_r, cy_r, pinch_deg=35.0) + stroke(pts, "flat", "pillow")

    reg_base("roRua-thai", 0x0E23, build_ro_rua(False))
    reg_base("roRua-thai.ss01", None, build_ro_rua(True))

    # 36. ล loLing U+0E25 (+ loLing-thai.ss01)
    reg_base("loLing-thai", 0x0E25, lo_ling_body(tail=False, ss01=False))
    reg_base("loLing-thai.ss01", None, lo_ling_body(tail=False, ss01=True))

    # 37. ว woWaen U+0E27 (narrow: bottom-right inner loop + warm superellipse arch)
    cx_w, cy_w = 225.0, LR + 6.0
    rx_w = cx_w + LR - 0.42 * wl
    c_wo = (
        loop(cx_w, cy_w, pinch_deg=25.0)
        + stroke(cubic_chain([
            ((rx_w, cy_w + 12), (rx_w, 260), (rx_w - 2, 415), (rx_w - 45, 495)),
            ((rx_w - 45, 495), (rx_w - 98, B - 0.35 * wh), (155, B - 0.35 * wh), (35, B - 72)),
        ]), "flat", "pillow")
    )
    reg_base("woWaen-thai", 0x0E27, c_wo, SB * 0.95)

    # 38. ศ soSala U+0E28
    reg_base("soSala-thai", 0x0E28, kho_khwai_body(notched=False, tail=True), top_ratio=0.44)

    # 39. ษ soRusi U+0E29 (บ-box + cute inner-right mid-height loop)
    c_sr = (
        bo_box()
        + loop(395.0, 295.0, pinch_deg=15.0, scale=0.76)
        + stroke(_line((442, 295), (492, 295)), "flat", "flat", w_scale=0.8)
    )
    reg_base("soRusi-thai", 0x0E29, c_sr)

    # 40. ส soSua U+0E2A (+ soSua-thai.ss01)
    reg_base("soSua-thai", 0x0E2A, lo_ling_body(tail=True, ss01=False), top_ratio=0.44)
    reg_base("soSua-thai.ss01", None, lo_ling_body(tail=True, ss01=True), top_ratio=0.44)

    # 41. ห hoHip U+0E2B (outer-top-left loop + left stem + clean diagonal bridge into 100% unobstructed upper-right inner loop + right stem)
    cx_h1, cy_h1 = 80.0, B - LR - 4.0
    sx_h = cx_h1 + LR - 0.42 * wl
    cx_h2, cy_h2 = sx_h + 292.0, B - LR - 20.0
    rx_h = cx_h2 + LR * 0.90 - 0.35 * wl
    c_ho = (
        loop(cx_h1, cy_h1, pinch_deg=-20.0)
        + loop(cx_h2, cy_h2, pinch_deg=165.0, scale=0.90)
        + stroke(_line((sx_h, cy_h1 - 12), (sx_h, cv)), "flat", "pillow")
        + stroke(cubic_chain([
            ((sx_h, 210), (sx_h + 75, 365), (cx_h2 - 115, cy_h2 + 12), (cx_h2 - 58, cy_h2 + 8)),
        ]), "flat", "flat", w_scale=0.92)
        + stroke(_line((rx_h, cy_h2 - 12), (rx_h, cv)), "flat", "pillow")
    )
    reg_base("hoHip-thai", 0x0E2B, c_ho)

    # 42. ฬ loChula U+0E2C (พ-W-body + tall rising right stem with top curl, left-shifted top anchor)
    c_lc = (
        pho_w_body(inner_loop=False, peak_h=B - 20.0, right_top=ASC - 75.0)
        + stroke(cubic_chain([
            ((542, ASC - 85), (542, ASC - 15), (495, ASC + 12), (442, ASC - 18)),
            ((442, ASC - 18), (398, ASC - 45), (412, ASC - 98), (465, ASC - 92)),
        ]), "flat", "pillow", w_scale=0.82)
    )
    reg_base("loChula-thai", 0x0E2C, c_lc, top_ratio=0.34)

    # 43. อ oAng U+0E2D
    reg_base("oAng-thai", 0x0E2D, o_ang_body(tail=False))

    # 44. ฮ hoNokhuk U+0E2E
    reg_base("hoNokhuk-thai", 0x0E2E, o_ang_body(tail=True), top_ratio=0.44)

    # ------------------------------------------------------------------
    # LEADING VOWELS (เ แ โ ใ ไ)
    # ------------------------------------------------------------------
    def sara_e_shape(dx: float = 0.0) -> List[Contour]:
        cx, cy = 82.0 + dx, LR + 6.0
        sx = cx - LR + 0.42 * wl
        return loop(cx, cy, pinch_deg=165.0) + stroke(_line((sx, cy + 12), (sx, B - cv)), "flat", "pillow")

    # เ U+0E40
    reg(fit_glyph("saraE-thai", 0x0E40, sara_e_shape(0.0), SB, SB * 0.85))
    # แ U+0E41
    reg(fit_glyph("saraAe-thai", 0x0E41, sara_e_shape(0.0) + sara_e_shape(215.0), SB, SB * 0.85))

    # โ U+0E42 (open graceful swan-neck top flicking UP-LEFT, cleanly distinct from ใ!)
    cx_o, cy_o = 205.0, LR + 6.0
    sx_o = cx_o - LR + 0.42 * wl
    c_so = (
        loop(cx_o, cy_o, pinch_deg=165.0)
        + stroke(cubic_chain([
            ((sx_o, cy_o + 12), (sx_o, 360), (sx_o, 560), (sx_o, 650)),
            ((sx_o, 650), (sx_o, ASC - 15), (sx_o - 55, ASC + 12), (sx_o - 118, ASC - 22)),
            ((sx_o - 118, ASC - 22), (sx_o - 165, ASC - 48), (sx_o - 188, ASC - 8), (sx_o - 208, ASC + 18)),
        ]), "flat", "pillow")
    )
    reg(fit_glyph("saraO-thai", 0x0E42, c_so, SB * 0.75, SB * 0.85))

    # ใ U+0E43 (ไม้ม้วน: tall stem + curled spiral top)
    cx_mm, cy_mm = 195.0, LR + 6.0
    sx_mm = cx_mm - LR + 0.42 * wl
    c_mm = (
        loop(cx_mm, cy_mm, pinch_deg=165.0)
        + stroke(cubic_chain([
            ((sx_mm, cy_mm + 12), (sx_mm, 380), (sx_mm, 575), (sx_mm, 665)),
            ((sx_mm, 665), (sx_mm, ASC - 5), (sx_mm - 80, ASC + 10), (sx_mm - 130, ASC - 48)),
            ((sx_mm - 130, ASC - 48), (sx_mm - 165, ASC - 98), (sx_mm - 115, ASC - 165), (sx_mm - 55, ASC - 145)),
        ]), "flat", "pillow")
        + loop(sx_mm - 65.0, ASC - 98.0, pinch_deg=-20.0, scale=0.68)
    )
    reg(fit_glyph("saraAiMaimuan-thai", 0x0E43, c_mm, SB * 0.8, SB * 0.85))

    # ไ U+0E44 (ไม้มลาย: tall stem + softened romantic zig-zag top)
    cx_ml, cy_ml = 225.0, LR + 6.0
    sx_ml = cx_ml - LR + 0.42 * wl
    c_ml = (
        loop(cx_ml, cy_ml, pinch_deg=165.0)
        + stroke(fillet_polyline([
            (sx_ml, cy_ml + 12), (sx_ml, 650), (sx_ml - 75, ASC - 15), (sx_ml - 140, 665), (sx_ml - 205, ASC - 22)
        ], [0, 32, 24, 24, 0]), "flat", "pillow")
    )
    reg(fit_glyph("saraAiMaimalai-thai", 0x0E44, c_ml, SB * 0.75, SB * 0.85))

    # ------------------------------------------------------------------
    # FOLLOWING VOWELS (ะ า ำ ๅ ฤ ฦ)
    # ------------------------------------------------------------------
    # ะ U+0E30
    def half_sara_a(dy: float) -> List[Contour]:
        return (
            loop(75.0, 125.0 + dy, pinch_deg=-25.0, scale=0.76)
            + stroke(cubic_chain([
                ((112, 118 + dy), (150, 72 + dy), (225, 62 + dy), (288, 108 + dy)),
                ((288, 108 + dy), (328, 138 + dy), (345, 185 + dy), (335, 225 + dy)),
            ]), "flat", "pillow", w_scale=0.84)
        )
    reg(fit_glyph("saraA-thai", 0x0E30, half_sara_a(0.0) + half_sara_a(285.0), SB * 0.9))

    # า U+0E32
    def sara_aa_shape(bottom_y: float = None) -> List[Contour]:
        by = cv if bottom_y is None else bottom_y
        return stroke(cubic_chain([
            ((25, B - 92), (82, B - 0.35 * wh), (205, B - 0.35 * wh), (275, B - 55)),
            ((275, B - 55), (328, 465), (328, 355), (328, 220)),
            ((328, 220), (328, 130), (328, 70), (328, by)),
        ]))

    reg(fit_glyph("saraAa-thai", 0x0E32, sara_aa_shape(), SB * 0.75, SB * 1.0))

    # ๅ U+0E45 (lakkhangyao) + ligature alternate
    reg(fit_glyph("lakkhangyao-thai", 0x0E45, sara_aa_shape(bottom_y=-165.0), SB * 0.75, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai.lig", None, sara_aa_shape(bottom_y=-165.0), SB * 0.45, SB * 1.0))

    # ำ U+0E33 (fallback precomposed form: left-overhanging ring + า; ccmp decomposes it for shaping!)
    c_am = superellipse_ring(-55.0, 688.0, 58.0, 58.0, wl * 0.72, wl * 0.72, 2.1, 2.0) + sara_aa_shape()
    # Keep า aligned at normal SB so overhanging ํ sits over preceding consonant
    reg(GlyphData("saraAm-thai", 0x0E33, 415.0, translate_contours(c_am, 25.0, 0.0)))

    # ฤ U+0E24 (outer-left mid loop + arch + long descending right leg)
    cx_ru, cy_ru = 72.0, 295.0
    sx_ru = cx_ru + LR - 0.42 * wl
    c_ru = (
        loop(cx_ru, cy_ru, pinch_deg=15.0, scale=0.92)
        + ko_kai_body(start_x=sx_ru, right_x=sx_ru + 335.0, bottom_right=DESC + cv, left_bottom=cy_ru + 10.0)
    )
    reg_base("ru-thai", 0x0E24, c_ru, bottom_y=-255.0)

    # ฦ U+0E26 (inner-right mid loop facing inward + arch + long descending right leg)
    cx_lu, cy_lu = 195.0, 295.0
    sx_lu = cx_lu - LR + 0.42 * wl
    c_lu = (
        loop(cx_lu, cy_lu, pinch_deg=165.0, scale=0.92)
        + ko_kai_body(start_x=sx_lu, right_x=sx_lu + 335.0, bottom_right=DESC + cv, left_bottom=cy_lu + 10.0)
    )
    reg_base("lu-thai", 0x0E26, c_lu, bottom_y=-255.0)

    # ------------------------------------------------------------------
    # ABOVE-BASE COMBINING VOWELS & MARKS (zero width, _top=(0, 595), top=(0, 795))
    # ------------------------------------------------------------------
    def reg_above(name: str, uni: Optional[int], c: List[Contour], top_y: float = 795.0, make_left: bool = False):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        anc = {"_top": (cx, 595.0), "top": (cx, top_y)}
        reg(fit_mark(name, uni, c, anc, center_x_offset=0.0))
        if make_left:
            # Condensed slightly (~86%) & anchored slightly right so glyph shifts left away from ป/ฝ/ฟ/ฬ tail
            c_left = scale_contours(c, 0.86, 0.96, ox=cx, oy=625.0)
            anc_l = {"_top": (cx + 18.0, 595.0), "top": (cx - 12.0, top_y)}
            reg(fit_mark(f"{name}.left", None, c_left, anc_l, center_x_offset=-42.0))

    # ิ saraI U+0E34 (soft dome)
    def sara_i_base() -> List[Contour]:
        return (
            stroke(cubic_chain([
                ((0, 635), (15, 725), (85, 760), (165, 760)),
                ((165, 760), (245, 760), (305, 725), (318, 635)),
            ]), "flat", "flat", w_scale=0.68)
            + stroke(_line((0, 635), (318, 635)), "pillow", "pillow", w_scale=0.66)
        )

    c_i = sara_i_base()
    reg_above("saraI-thai", 0x0E34, c_i, make_left=True)

    # ี saraIi U+0E35 (dome + rising right tick)
    c_ii = c_i + stroke(_line((308, 638), (308, 792)), "flat", "pillow", w_scale=0.66)
    reg_above("saraIi-thai", 0x0E35, c_ii, top_y=810.0, make_left=True)

    # ึ saraUe U+0E36 (dome + crisp open circle at top-right)
    c_ue = c_i + superellipse_ring(282.0, 756.0, 44.0, 44.0, wl * 0.56, wl * 0.56, 2.1, 2.0)
    reg_above("saraUe-thai", 0x0E36, c_ue, top_y=812.0, make_left=True)

    # ื saraUee U+0E37 (dome + two parallel right ticks)
    c_uee = (
        c_i
        + stroke(_line((235, 645), (235, 792)), "flat", "pillow", w_scale=0.62)
        + stroke(_line((312, 638), (312, 792)), "flat", "pillow", w_scale=0.62)
    )
    reg_above("saraUee-thai", 0x0E37, c_uee, top_y=810.0, make_left=True)

    # ั maiHanAkat U+0E31 (small loop + graceful sweeping curl)
    c_mha = (
        loop(95.0, 678.0, pinch_deg=-25.0, scale=0.62)
        + stroke(cubic_chain([
            ((125, 668), (168, 626), (238, 624), (288, 665)),
            ((288, 665), (325, 698), (332, 748), (315, 785)),
        ]), "flat", "pillow", w_scale=0.68)
    )
    reg_above("maiHanAkat-thai", 0x0E31, c_mha, top_y=805.0, make_left=True)

    # ํ nikhahit U+0E4D (clean open ring)
    c_nik = superellipse_ring(0.0, 688.0, 58.0, 58.0, wl * 0.72, wl * 0.72, 2.1, 2.0)
    reg_above("nikhahit-thai", 0x0E4D, c_nik, top_y=795.0, make_left=True)

    # ็ maiTaikhu U+0E47 (small charming ๘ loop)
    c_mtk = (
        loop(65.0, 675.0, pinch_deg=35.0, scale=0.56)
        + stroke(cubic_chain([
            ((90, 705), (125, 762), (185, 762), (212, 715)),
            ((212, 715), (238, 665), (295, 658), (328, 705)),
            ((328, 705), (348, 735), (335, 775), (295, 785)),
        ]), "flat", "pillow", w_scale=0.62)
    )
    reg_above("maiTaikhu-thai", 0x0E47, c_mtk, top_y=805.0, make_left=False)

    # ์ thanthakhat U+0E4C (+ .high alternate)
    c_thk = (
        loop(68.0, 675.0, pinch_deg=-20.0, scale=0.58)
        + stroke(cubic_chain([
            ((96, 662), (140, 635), (188, 665), (195, 718)),
            ((195, 718), (202, 765), (242, 788), (288, 768)),
        ]), "flat", "pillow", w_scale=0.64)
    )
    reg_above("thanthakhat-thai", 0x0E4C, c_thk, top_y=805.0, make_left=False)
    # .high alternate for thanthakhat
    x0, _, x1, _ = contours_bbox(c_thk)
    cx_t = 0.5 * (x0 + x1)
    c_thk_hi = scale_contours(c_thk, 0.88, 0.85, ox=cx_t, oy=635.0)
    reg(fit_mark("thanthakhat-thai.high", None, c_thk_hi, {"_top": (cx_t, 605.0)}))

    # ๎ yamakkan U+0E4E
    c_yam = stroke(cubic_chain([
        ((0, 670), (55, 740), (120, 740), (165, 685)),
        ((165, 685), (210, 635), (270, 635), (315, 705)),
    ]), w_scale=0.62)
    reg_above("yamakkan-thai", 0x0E4E, c_yam, top_y=795.0, make_left=False)

    # ------------------------------------------------------------------
    # 4 THAI TONE MARKS (่ ้ ๊ ๋) + .high stacked alternates
    # ------------------------------------------------------------------
    def reg_tone(name: str, uni: int, c: List[Contour]):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        reg(fit_mark(name, uni, c, {"_top": (cx, 605.0)}))
        # Compact .high alternate for elegant Level-2 stacking
        c_hi = scale_contours(c, 0.90, 0.84, ox=cx, oy=630.0)
        reg(fit_mark(f"{name}.high", None, c_hi, {"_top": (cx, 610.0)}))

    # ่ maiEk U+0E48 (warm tapered teardrop vertical stroke)
    c_ek = stroke(_line((0, 642), (0, 775)), "pillow", "pillow", w_scale=0.68, prof=[0.85, 1.0, 1.08])
    reg_tone("maiEk-thai", 0x0E48, c_ek)

    # ้ maiTho U+0E49 (small loop + graceful curved arch + flick)
    c_tho = (
        loop(52.0, 668.0, pinch_deg=45.0, scale=0.52)
        + stroke(cubic_chain([
            ((72, 695), (72, 748), (118, 772), (168, 748)),
            ((168, 748), (195, 735), (222, 748), (242, 782)),
        ]), "flat", "pillow", w_scale=0.62)
    )
    reg_tone("maiTho-thai", 0x0E49, c_tho)

    # ๊ maiTri U+0E4A (small charming wave + upper tail)
    c_tri = (
        loop(50.0, 672.0, pinch_deg=25.0, scale=0.50)
        + stroke(cubic_chain([
            ((68, 698), (95, 745), (138, 745), (156, 705)),
            ((156, 705), (178, 748), (225, 755), (242, 712)),
            ((242, 712), (255, 675), (222, 645), (205, 642)),
        ]), "flat", "pillow", w_scale=0.58)
        + stroke(cubic_chain([((236, 725), (258, 752), (275, 775), (295, 790))]), "flat", "pillow", w_scale=0.55)
    )
    reg_tone("maiTri-thai", 0x0E4A, c_tri)

    # ๋ maiChattawa U+0E4B (warm rounded + cross)
    c_chat = (
        stroke(_line((0, 708), (165, 708)), w_scale=0.60)
        + stroke(_line((82.5, 632), (82.5, 784)), w_scale=0.60)
    )
    reg_tone("maiChattawa-thai", 0x0E4B, c_chat)

    # ------------------------------------------------------------------
    # BELOW-BASE VOWELS (ุ ู ฺ) + .low alternates
    # ------------------------------------------------------------------
    def reg_below(name: str, uni: int, c: List[Contour], make_low: bool = False):
        x0, _, x1, _ = contours_bbox(c)
        cx = 0.5 * (x0 + x1)
        reg(fit_mark(name, uni, c, {"_bottom": (cx, -20.0)}))
        if make_low:
            c_lo = scale_contours(c, 0.90, 0.88, ox=cx, oy=-45.0)
            reg(fit_mark(f"{name}.low", None, c_lo, {"_bottom": (cx, -20.0)}))

    # ุ saraU U+0E38
    c_u = (
        loop(48.0, -82.0, pinch_deg=-25.0, scale=0.56)
        + stroke(_line((72, -88), (72, -205)), "flat", "pillow", w_scale=0.66)
    )
    reg_below("saraU-thai", 0x0E38, c_u, make_low=True)

    # ู saraUu U+0E39
    c_uu = (
        loop(48.0, -82.0, pinch_deg=-25.0, scale=0.56)
        + stroke(fillet_polyline([(72, -88), (72, -198), (225, -198), (225, -62)], [0, 42, 42, 0]), "flat", "pillow", w_scale=0.66)
    )
    reg_below("saraUu-thai", 0x0E39, c_uu, make_low=True)

    # ฺ phinthu U+0E3A
    reg_below("phinthu-thai", 0x0E3A, soft_dot(0.0, -125.0, wv * 0.95), make_low=False)

    # ------------------------------------------------------------------
    # THAI PUNCTUATION & CURRENCY (ฯ ๆ ฿ ๏ ๚ ๛)
    # ------------------------------------------------------------------
    # ฯ paiyannoi U+0E2F
    c_pyn = (
        loop(80.0, B - LR - 4.0, pinch_deg=15.0)
        + stroke(cubic_chain([
            ((125, B - 28), (195, B - 0.35 * wh), (285, B - 35), (295, 455)),
            ((295, 455), (305, 345), (215, 295), (152, 315)),
            ((152, 315), (235, 275), (285, 190), (285, 40)),
            ((285, 40), (285, -80), (285, -145), (285, -195)),
        ]), "flat", "pillow")
    )
    reg(fit_glyph("paiyannoi-thai", 0x0E2F, c_pyn, SB))

    # ๆ maiyamok U+0E46
    c_mym = (
        loop(80.0, B - LR - 4.0, pinch_deg=15.0)
        + stroke(cubic_chain([
            ((125, B - 28), (215, B - 0.35 * wh), (315, B - 40), (315, 445)),
            ((315, 445), (315, 345), (225, 315), (165, 335)),
            ((165, 335), (245, 295), (310, 220), (310, 125)),
            ((310, 125), (310, 45), (245, -40), (165, -135)),
        ]), "flat", "pillow")
    )
    reg(fit_glyph("maiyamok-thai", 0x0E46, c_mym, SB))

    # ฿ baht U+0E3F (harmonized with Latin B at 720u cap height!)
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

    # ๏ fongman U+0E4F
    c_fm = superellipse_ring(190, 285, 165, 165, wl * 0.9, wl * 0.9, 2.1, 2.0) + soft_dot(190, 285, wv * 1.15)
    reg(fit_glyph("fongman-thai", 0x0E4F, c_fm, SB))

    # ๚ angkhankhu U+0E5A
    c_ak = (
        stroke(cubic_chain([((25, B - 60), (95, B - 0.35 * wh), (165, B - 50), (165, 290)), ((165, 290), (165, 120), (165, 50), (165, cv))]), w_scale=0.88)
        + stroke(cubic_chain([((265, B - 60), (335, B - 0.35 * wh), (405, B - 50), (405, 290)), ((405, 290), (405, 120), (405, 50), (405, cv))]), w_scale=0.88)
    )
    reg(fit_glyph("angkhankhu-thai", 0x0E5A, c_ak, SB))

    # ๛ khomut U+0E5B
    c_km = (
        loop(95.0, 285.0, pinch_deg=0.0, scale=0.85)
        + stroke(cubic_chain([
            ((140, 285), (215, 375), (305, 375), (365, 285)),
            ((365, 285), (425, 195), (505, 215), (545, 315)),
        ]), "flat", "pillow", w_scale=0.85)
    )
    reg(fit_glyph("khomut-thai", 0x0E5B, c_km, SB))

    # ------------------------------------------------------------------
    # THAI DIGITS ๐-๙ (U+0E50-U+0E59)
    # ------------------------------------------------------------------
    # ๐ zero-thai U+0E50
    reg(fit_glyph("zero-thai", 0x0E50, superellipse_ring(215, B * 0.5, 210, B * 0.46, wv * 0.92, wh * 0.92, 2.2, 2.1), SB))

    # ๑ one-thai U+0E51
    c_d1 = (
        loop(140.0, 225.0, pinch_deg=155.0, scale=0.82)
        + stroke(cubic_chain([
            ((90, 215), (45, 275), (45, 395), (108, 468)),
            ((108, 468), (175, B - 0.35 * wh), (335, B - 0.35 * wh), (405, 455)),
            ((405, 455), (455, 375), (445, 190), (390, 105)),
            ((390, 105), (335, 32), (245, 25), (185, 65)),
        ]), "flat", "pillow", w_scale=0.92)
    )
    reg(fit_glyph("one-thai", 0x0E51, c_d1, SB))

    # ๒ two-thai U+0E52
    c_d2 = (
        loop(95.0, 385.0, pinch_deg=15.0, scale=0.80)
        + stroke(cubic_chain([
            ((130, 405), (165, B - 0.35 * wh), (225, B - 0.35 * wh), (248, 485)),
            ((248, 485), (278, B - 0.35 * wh), (345, B - 0.35 * wh), (355, 425)),
            ((355, 425), (365, 325), (130, 240), (130, 115)),
            ((130, 115), (130, 0.5 * wh), (255, 0.5 * wh), (395, 0.5 * wh)),
            ((395, 0.5 * wh), (455, 35), (465, 195), (465, 465)),
            ((465, 465), (465, 565), (505, 615), (545, 635)),
        ]), "flat", "pillow", w_scale=0.88)
    )
    reg(fit_glyph("two-thai", 0x0E52, c_d2, SB))

    # ๓ three-thai U+0E53
    c_d3 = (
        loop(88.0, 105.0, pinch_deg=45.0, scale=0.80)
        + stroke(cubic_chain([
            ((118, 145), (125, 385), (155, B - 0.35 * wh), (218, B - 0.35 * wh)),
            ((218, B - 0.35 * wh), (275, B - 0.35 * wh), (288, 445), (288, 225)),
            ((288, 225), (288, 445), (335, B - 0.35 * wh), (395, B - 0.35 * wh)),
            ((395, B - 0.35 * wh), (455, B - 0.35 * wh), (468, 415), (468, cv)),
        ]), "flat", "pillow", w_scale=0.88)
    )
    reg(fit_glyph("three-thai", 0x0E53, c_d3, SB))

    # ๔ four-thai U+0E54
    c_d4 = (
        loop(95.0, 395.0, pinch_deg=-25.0, scale=0.80)
        + stroke(cubic_chain([
            ((125, 375), (90, 215), (95, 65), (175, 0.5 * wh)),
            ((175, 0.5 * wh), (275, 0.5 * wh), (385, 55), (405, 175)),
            ((405, 175), (425, 285), (355, 395), (275, 425)),
            ((275, 425), (365, 445), (455, 525), (495, 625)),
        ]), "flat", "pillow", w_scale=0.88)
    )
    reg(fit_glyph("four-thai", 0x0E54, c_d4, SB))

    # ๕ five-thai U+0E55
    c_d5 = (
        c_d4
        + loop(355.0, 505.0, pinch_deg=20.0, scale=0.66)
    )
    reg(fit_glyph("five-thai", 0x0E55, c_d5, SB))

    # ๖ six-thai U+0E56
    c_d6 = (
        loop(145.0, 145.0, pinch_deg=155.0, scale=0.80)
        + stroke(cubic_chain([
            ((95, 145), (55, 225), (75, 335), (165, 355)),
            ((165, 355), (265, 375), (365, 315), (375, 195)),
            ((375, 195), (385, 85), (325, 0.5 * wh), (215, 0.5 * wh)),
        ]), "flat", "pillow", w_scale=0.88)
        + stroke(cubic_chain([((345, 295), (395, 415), (415, 535), (355, 625))]), "flat", "pillow", w_scale=0.85)
    )
    reg(fit_glyph("six-thai", 0x0E56, c_d6, SB))

    # ๗ seven-thai U+0E57
    c_d7 = (
        loop(88.0, 115.0, pinch_deg=45.0, scale=0.80)
        + stroke(cubic_chain([
            ((118, 155), (125, 385), (155, B - 0.35 * wh), (215, B - 0.35 * wh)),
            ((215, B - 0.35 * wh), (268, B - 0.35 * wh), (285, 435), (285, 285)),
            ((285, 285), (285, 445), (345, B - 0.35 * wh), (405, B - 0.35 * wh)),
            ((405, B - 0.35 * wh), (465, B - 0.35 * wh), (455, 335), (425, 215)),
            ((425, 215), (405, 125), (425, 65), (475, 25)),
        ]), "flat", "pillow", w_scale=0.88)
        + stroke(cubic_chain([((435, 485), (475, 565), (515, 615), (555, 645))]), "flat", "pillow", w_scale=0.82)
    )
    reg(fit_glyph("seven-thai", 0x0E57, c_d7, SB))

    # ๘ eight-thai U+0E58
    c_d8 = (
        loop(95.0, 295.0, pinch_deg=15.0, scale=0.78)
        + stroke(cubic_chain([
            ((125, 335), (155, B - 0.35 * wh), (235, B - 0.35 * wh), (275, 435)),
            ((275, 435), (315, 315), (125, 225), (125, 105)),
            ((125, 105), (125, 0.5 * wh), (235, 0.5 * wh), (355, 0.5 * wh)),
            ((355, 0.5 * wh), (445, 35), (445, 195), (425, 385)),
            ((425, 385), (415, 495), (455, 585), (515, 635)),
        ]), "flat", "pillow", w_scale=0.88)
    )
    reg(fit_glyph("eight-thai", 0x0E58, c_d8, SB))

    # ๙ nine-thai U+0E59
    c_d9 = (
        loop(95.0, 125.0, pinch_deg=45.0, scale=0.80)
        + stroke(cubic_chain([
            ((125, 165), (135, 365), (185, 445), (275, 445)),
            ((275, 445), (365, 445), (405, 345), (405, 215)),
            ((405, 215), (405, 85), (335, 0.5 * wh), (235, 0.5 * wh)),
        ]), "flat", "pillow", w_scale=0.88)
        + stroke(cubic_chain([((365, 385), (415, 485), (435, 575), (375, 645))]), "flat", "pillow", w_scale=0.85)
    )
    reg(fit_glyph("nine-thai", 0x0E59, c_d9, SB))

    return glyphs
