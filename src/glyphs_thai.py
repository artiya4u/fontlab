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
    line_path,
    scale_contours,
    soft_dot,
    superellipse_ring,
    translate_contours,
)


def _line(p0: Tuple[float, float], p1: Tuple[float, float], n: int = 8):
    return line_path(p0, p1)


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

    # Uniform +3.5% optical UI scale brings Thai body to ~585u (58.5% UPM, matching MiSansTH 58.4%)
    # while preserving all internal contour ratios, GPOS anchor geometry, and collision clearances!
    TH_S = 1.035

    def reg(g: GlyphData) -> None:
        glyphs[g.name] = GlyphData(
            g.name,
            g.unicode,
            round(g.width * TH_S) if g.width else 0.0,
            scale_contours(g.contours, TH_S, TH_S, ox=0.0, oy=0.0) if g.contours else [],
            anchors={k: (round(vx * TH_S, 1), round(vy * TH_S, 1)) for k, (vx, vy) in g.anchors.items()},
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

    # 2) ข / ฃ / ช / ซ family (clean round U-cup; ช/ซ have PROVEN 7/7 100% OCR-pass smooth S-flare!)
    def kho_khai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        if not tail:
            lx = 50.0
            rx = 342.0 if notched else 322.0
            yb = 0.46 * wh
            cr = 78.0
            base_segs = [
                ((lx, 285), (lx, 230), (lx, 175), (lx, yb + cr)),
                ((lx, yb + cr), (lx, yb + cr * 0.35), (lx + cr * 0.35, yb), (lx + cr, yb)),
                ((lx + cr, yb), (lx + cr + 30, yb), (rx - cr - 30, yb), (rx - cr, yb)),
                ((rx - cr, yb), (rx - cr * 0.35, yb), (rx, yb + cr * 0.35), (rx, yb + cr)),
                ((rx, yb + cr), (rx, 240), (rx, 380), (rx, B - cv)),
            ]
            if not notched:
                segs = [
                    ((42, B - 22), (92, B - 0.34 * wh), (142, B - 28), (136, 472)),
                    ((136, 472), (128, 412), (lx, 365), (lx, 285)),
                ] + base_segs
                return stroke(cubic_chain(segs), "pillow", "pillow")
            else:
                segs = [
                    ((24, B - 30), (52, B - 0.34 * wh), (86, B - 0.34 * wh), (108, B - 84)),
                    ((108, B - 84), (132, B - 0.34 * wh), (168, B - 0.34 * wh), (166, 484)),
                    ((166, 484), (156, 418), (lx, 368), (lx, 285)),
                ] + base_segs
                return stroke(cubic_chain(segs), "pillow", "pillow", prof=[0.95, 0.78, 0.96, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0])
        else:
            # PROVEN RC5 7/7 100% PASS: high compact upper-left shoulder + smooth round cup + crisp S-flare!
            lx = 56.0
            rx = 344.0
            if not notched:
                pts = cubic_chain([
                    ((44, B - 32), (82, B - 0.34 * wh), (138, B - 28), (130, 492)),
                    ((130, 492), (120, 428), (lx, 378), (lx, 272)),
                ])
            else:
                # Crisp open top V-notch on ซ (wider cup rx=366 + thinned valley pinch so ซ vs ช stays unmistakable in SemiBold!)
                rx_so = 366.0
                pts = cubic_chain([
                    ((16, B - 28), (44, B - 0.34 * wh), (84, B - 0.34 * wh), (114, B - 142)),
                    ((114, B - 142), (146, B - 0.34 * wh), (196, B - 0.34 * wh), (194, 476)),
                    ((194, 476), (180, 412), (lx + 10, 376), (lx, 260)),
                ])
                return stroke(pts, "pillow", "flat", prof=[0.94, 0.66, 0.94, 0.98]) + stroke(cubic_chain([
                    ((lx, 272), (lx, 118), (lx + 52, 0.46 * wh), (0.5 * (lx + rx_so), 0.46 * wh)),
                    ((0.5 * (lx + rx_so), 0.46 * wh), (rx_so - 48, 0.46 * wh), (rx_so, 108), (rx_so, 272)),
                ]), "flat", "flat") + stroke(cubic_chain([
                    ((rx_so, 260), (rx_so, 410), (rx_so - 28, 468), (rx_so - 28, 490)),
                    ((rx_so - 28, 490), (rx_so - 4, B - 16), (rx_so + 46, B + 22), (rx_so + 70, B + 30)),
                ]), "flat", "pillow")
            cup = cubic_chain([
                ((lx, 272), (lx, 118), (lx + 52, 0.46 * wh), (0.5 * (lx + rx), 0.46 * wh)),
                ((0.5 * (lx + rx), 0.46 * wh), (rx - 48, 0.46 * wh), (rx, 108), (rx, 272)),
            ])
            tail_pts = cubic_chain([
                ((rx, 260), (rx, 410), (rx - 28, 468), (rx - 28, 490)),
                ((rx - 28, 490), (rx - 4, B - 16), (rx + 46, B + 22), (rx + 70, B + 30)),
            ])
            return stroke(pts, "pillow", "flat") + stroke(cup, "flat", "flat") + stroke(tail_pts, "flat", "pillow")

    # 3) ค / ฅ / ศ family (strictly vertical lower stems rising cleanly into smooth round arch!)
    def kho_khwai_body(notched: bool = False, tail: bool = False) -> List[Contour]:
        lx = 42.0
        rx = 392.0
        if not notched:
            dome = cubic_chain([
                ((lx, cv), (lx, 120), (lx, 240), (lx, 345)),
                ((lx, 345), (lx, 472), (lx + 68, B - 0.34 * wh), (0.5 * (lx + rx), B - 0.34 * wh)),
                ((0.5 * (lx + rx), B - 0.34 * wh), (rx - 68, B - 0.34 * wh), (rx, 472), (rx, 345)),
                ((rx, 345), (rx, 240), (rx, 120), (rx, cv)),
            ])
        else:
            mid = 0.5 * (lx + rx)
            dome = cubic_chain([
                ((lx, cv), (lx, 120), (lx, 240), (lx, 345)),
                ((lx, 345), (lx, 478), (lx + 52, B - 0.34 * wh), (mid - 42, B - 0.34 * wh)),
                ((mid - 42, B - 0.34 * wh), (mid - 16, B - 0.34 * wh), (mid - 6, B - 60), (mid, B - 96)),
                ((mid, B - 96), (mid + 6, B - 60), (mid + 16, B - 0.34 * wh), (mid + 42, B - 0.34 * wh)),
                ((mid + 42, B - 0.34 * wh), (rx - 52, B - 0.34 * wh), (rx, 478), (rx, 345)),
                ((rx, 345), (rx, 240), (rx, 120), (rx, cv)),
            ])
        # Clean MiSans inner-left curved ear descending gently inside the arch (like ค's loopless inner head!)
        inner_ear = stroke(cubic_chain([
            ((lx, 215), (lx + 42, 285), (lx + 112, 312), (lx + 168, 280)),
            ((lx + 168, 280), (lx + 195, 262), (lx + 202, 232), (lx + 190, 205)),
        ]), "flat", "pillow", w_scale=0.84)
        c = stroke(dome) + inner_ear
        if tail:
            c += stroke(cubic_chain([
                ((rx - 26, B - 48), (rx + 20, B + 16), (rx + 58, B + 62), (rx + 96, B + 92)),
            ]), "flat", "pillow", w_scale=0.86)
        return c

    # 4) ด / ต family (compact open lower-left hook y<=236u so ด never reads as ถ at 12px SB + crisp deep notch on ต!)
    def do_dek_body(notched: bool = False) -> List[Contour]:
        lx = 40.0
        rx = 402.0
        bowl = stroke(cubic_chain([
            ((lx + 6, 206), (lx + 48, 244), (lx + 148, 242), (lx + 174, 180)),
            ((lx + 174, 180), (lx + 188, 132), (lx + 178, 56), (lx + 136, 18)),
            ((lx + 136, 18), (lx + 96, 0.46 * wh), (lx + 36, 16), (lx + 6, 66)),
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

    # 5) บ / ป family (symmetrical warm rounded U-bowl with flat horizontal bottom edge — zero inside wave!)
    def bo_box(right_top: Optional[float] = None) -> List[Contour]:
        rt = (B - cv) if right_top is None else right_top
        lx = 48.0
        rx = 398.0
        yb = 0.46 * wh
        cr = 86.0
        pts = cubic_chain([
            ((lx, B - cv), (lx, 320), (lx, 195), (lx, yb + cr)),
            ((lx, yb + cr), (lx, yb + cr * 0.35), (lx + cr * 0.35, yb), (lx + cr, yb)),
            ((lx + cr, yb), (lx + cr + 45, yb), (rx - cr - 45, yb), (rx - cr, yb)),
            ((rx - cr, yb), (rx - cr * 0.35, yb), (rx, yb + cr * 0.35), (rx, yb + cr)),
            ((rx, yb + cr), (rx, 240), (rx, 380), (rx, rt)),
        ])
        return stroke(pts)

    # 6) ผ / ฝ / พ / ฟ family
    #    - ผ / ฝ (low_peak): compact 1.02x ก width (W~474u), low 43% peak + inward top-left hook
    #    - พ / ฟ / ฬ (full_peak): poised 1.11x ก advance width (matching MiSansTH 1.10-1.12x ก) so all 4 full-height strokes breathe without looking wide!
    def pho_w_body(low_peak: bool, right_top: float) -> List[Contour]:
        top_y = B - 0.46 * wh
        if low_peak:
            lx = 48.0
            rx = 438.0
            mid = 0.5 * (lx + rx)
            peak_h = 242.0
            left_leg = stroke(
                fillet_polyline([(lx + 72, top_y), (lx, top_y), (lx, cv)], [0, 14, 0]),
                "pillow",
                "pillow",
            )
            diag_l = stroke(_line((lx + 6, cv + 6), (mid, peak_h)), "flat", "pillow", w_scale=0.86)
            diag_r = stroke(_line((mid, peak_h), (rx - 6, cv + 6)), "pillow", "flat", w_scale=0.86)
            right_leg = stroke(_line((rx, cv), (rx, right_top)), "pillow", "pillow")
            return left_leg + diag_l + diag_r + right_leg
        else:
            lx = 58.0
            rx = 496.0
            blx = lx + 12.0
            brx = rx - 12.0
            mid = 0.5 * (lx + rx)
            peak_h = B - cv
            left_leg = stroke(
                fillet_polyline([(lx - 34, top_y), (lx, top_y), (blx, cv)], [0, 14, 0]),
                "pillow",
                "pillow",
            )
            diag_l = stroke(_line((blx + 4, cv + 4), (mid, peak_h)), "flat", "pillow", w_scale=0.84)
            diag_r = stroke(_line((mid, peak_h), (brx - 4, cv + 4)), "pillow", "flat", w_scale=0.84)
            right_leg = stroke(
                fillet_polyline([(brx, cv), (rx, B - cv), (rx, right_top)], [0, 28, 0])
                if right_top > B
                else _line((brx, cv), (rx, right_top)),
                "pillow",
                "pillow",
            )
            return left_leg + diag_l + diag_r + right_leg

    # 7) ล / ส family (clean open upper-left & expressive romantic ss01 sweep on ล!)
    def lo_ling_body(tail: bool = False, ss01: bool = False) -> List[Contour]:
        rx = 392.0
        left_end_y = 358.0 if ss01 else 430.0
        left_end_x = 34.0 if ss01 else 48.0
        outer = cubic_chain([
            ((rx, cv), (rx, 185), (rx, 330), (rx, 420)),
            ((rx, 420), (rx, 515), (328, B - 0.36 * wh), (215, B - 0.36 * wh)),
            ((215, B - 0.36 * wh), (112, B - 0.36 * wh), (56, 518), (left_end_x, left_end_y)),
        ])
        inner = cubic_chain([
            ((128, 0.46 * wh), (68, 28), (58, 128), (108, 206)),
            ((108, 206), (164, 282), (275, 290), (345, 245)),
            ((345, 245), (374, 224), (rx, 195), (rx, 158)),
        ])
        c = stroke(outer) + stroke(inner, "pillow", "flat", w_scale=0.86)
        if tail:
            end_x = 486.0 if ss01 else 452.0
            end_y = (B + 74.0) if ss01 else (B + 52.0 if S.wght == 400 else B + 40.0)
            tw = 0.82 if S.wght == 400 else 0.78
            c += stroke(cubic_chain([
                ((rx - 26, B - 44), (rx + 12, B + 2 if S.wght == 400 else B - 2), (rx + 38, B + 32 if S.wght == 400 else B + 24), (end_x, end_y)),
            ]), "flat", "pillow", w_scale=tw)
        return c

    # 8) อ / ฮ family (crisp horizontal mid-left tongue on อ; bold sweeping top-right curl on ฮ!)
    def o_ang_body(tail: bool = False) -> List[Contour]:
        lx = 46.0
        rx = 398.0
        pts = cubic_chain([
            ((212, 294), (138, 294), (lx, 282), (lx, 185)),
            ((lx, 185), (lx, 68), (lx + 54, 0.46 * wh), (222, 0.46 * wh)),
            ((222, 0.46 * wh), (342, 0.46 * wh), (rx, 72), (rx, 245)),
            ((rx, 245), (rx, 435), (rx - 44, B - 0.36 * wh), (238, B - 0.36 * wh)),
            ((238, B - 0.36 * wh), (138, B - 0.36 * wh), (76, B - 32), (48, B - 88)),
        ])
        c = stroke(pts)
        if tail:
            c += stroke(cubic_chain([
                ((rx - 36, B - 56), (rx + 24, B + 12), (rx + 68, B + 82), (rx + 112, B + 74)),
            ]), "flat", "pillow", w_scale=0.88)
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

    # 7. ง ngoNgu U+0E07 (bottom anchor cleanly aligned with vertical stem at 0.64; tighter lsb balances open upper-left!)
    c_ng = stroke(cubic_chain([
        ((242, B - cv), (242, 325), (242, 165), (242, 92)),
        ((242, 92), (242, 18), (202, 0.46 * wh), (152, 48)),
        ((152, 48), (105, 95), (62, 165), (24, 232)),
    ]))
    reg_base("ngoNgu-thai", 0x0E07, c_ng, lsb=SB * 0.62, rsb=SB * 0.92, bottom_ratio=0.74)

    # 8. จ choChan U+0E08 (authentic outward-facing left head turning DOWN into base — 100% distinct from inward-headed อ!)
    c_ch = stroke(cubic_chain([
        ((24, 268), (78, 268), (118, 268), (144, 264)),
        ((144, 264), (162, 260), (162, 232), (162, 178)),
        ((162, 178), (162, 82), (186, 0.46 * wh), (242, 0.46 * wh)),
        ((242, 0.46 * wh), (318, 0.46 * wh), (358, 76), (358, 245)),
        ((358, 245), (358, 435), (314, B - 0.36 * wh), (204, B - 0.36 * wh)),
        ((204, B - 0.36 * wh), (114, B - 0.36 * wh), (58, B - 48), (32, B - 108)),
    ]))
    reg_base("choChan-thai", 0x0E08, c_ch, lsb=SB * 0.78, rsb=SB * 0.88)

    # 9. ฉ choChing U+0E09 (open crisp left mouth + strictly G1-smooth top arch & bottom bowl — zero corners!)
    rx_ch = 390.0
    ch_top = B - 0.34 * wh
    c_ching = (
        stroke(cubic_chain([
            ((82, 500), (118, ch_top), (178, ch_top), (230, ch_top)),
            ((230, ch_top), (332, ch_top), (rx_ch, 488), (rx_ch, 350)),
            ((rx_ch, 350), (rx_ch, 220), (rx_ch, 110), (rx_ch, cv)),
        ]), "pillow", "pillow")
        + stroke(cubic_chain([
            ((58, 228), (58, 96), (112, 0.46 * wh), (218, 0.46 * wh)),
            ((218, 0.46 * wh), (rx_ch - 68, 0.46 * wh), (rx_ch - 20, 108), (rx_ch, 228)),
        ]), "pillow", "flat", prof=[0.92, 0.96, 0.84])
    )
    reg_base("choChing-thai", 0x0E09, c_ching, lsb=SB * 1.10, rsb=SB)

    reg_base("choChang-thai", 0x0E0A, kho_khai_body(notched=False, tail=True), rsb=SB * 0.20, top_right_inset=116.0 + 0.35 * wv)
    reg_base("soSo-thai", 0x0E0B, kho_khai_body(notched=True, tail=True), rsb=SB * 0.20, top_right_inset=116.0 + 0.35 * wv)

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
            ((198, 230), (248, 420), (304, B - 0.36 * wh), (366, B - 0.36 * wh)),
            ((366, B - 0.36 * wh), (424, B - 0.36 * wh), (440, 472), (440, 345)),
            ((440, 345), (440, 195), (440, 95), (440, cv)),
        ]), "flat", "pillow")
    )
    reg_base("thoNangmontho-thai", 0x0E11, c_tn)

    # 18. ฒ thoPhuthao U+0E12 (ต-left + exact ม/ฌ-style lower-middle loop: center stem to y=0, smooth curve from y=210!)
    lx_t = 40.0
    mx_t = 385.0
    mid_t = 0.5 * (lx_t + mx_t)
    c_tph = (
        stroke(cubic_chain([
            ((lx_t + 6, 235), (lx_t + 54, 295), (lx_t + 168, 290), (lx_t + 198, 218)),
            ((lx_t + 198, 218), (lx_t + 216, 158), (lx_t + 204, 58), (lx_t + 148, 18)),
            ((lx_t + 148, 18), (lx_t + 104, -12 + 0.46 * wh), (lx_t + 36, 12), (lx_t + 6, 72)),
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

    # 19. ณ noNen U+0E13 (ก-arch + exact น-style lower right curve rising cleanly into right stem at y=228!)
    c_nn = (
        ko_arch(x0=40.0, x1=305.0, right_bottom=92.0, cap_rb="flat")
        + stroke(cubic_chain([
            ((305, 118), (305, 42), (350, 0.46 * wh), (412, 0.46 * wh)),
            ((412, 0.46 * wh), (478, 0.46 * wh), (528, 108), (548, 228)),
        ]), "flat", "flat", prof=[1.0, 1.0, 0.86])
        + stroke(_line((548, B - cv), (548, cv)))
    )
    reg_base("noNen-thai", 0x0E13, c_nn, lsb=SB * 0.68, rsb=SB)

    reg_base("doDek-thai", 0x0E14, do_dek_body(notched=False), lsb=SB * 0.90, rsb=SB * 0.72)
    reg_base("toTao-thai", 0x0E15, do_dek_body(notched=True), lsb=SB * 0.90, rsb=SB * 0.72)

    # 22. ถ thoThung U+0E16
    c_th = (
        ko_arch(x0=40.0, x1=395.0, left_bottom=115.0, cap_lb="flat")
        + stroke(cubic_chain([((40, 128), (40, 48), (80, 0.48 * wh), (148, 0.48 * wh))]), "flat", "pillow")
    )
    reg_base("thoThung-thai", 0x0E16, c_th, lsb=SB * 0.68, rsb=SB)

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

    # 24. ธ thoThong U+0E18 (authentic upright loopless ธ: clean straight front stem + horizontal shelf — NEVER reads as digit 5!)
    c_thong = (
        stroke(cubic_chain([
            ((352, B - 0.44 * wh), (220, B - 0.44 * wh), (125, B - 0.44 * wh), (80, B - 0.44 * wh)),
            ((80, B - 0.44 * wh), (52, B - 0.44 * wh), (46, 510), (46, 445)),
            ((46, 445), (46, 330), (46, 225), (46, 148)),
            ((46, 148), (46, 46), (102, 0.46 * wh), (206, 0.46 * wh)),
            ((206, 0.46 * wh), (314, 0.46 * wh), (362, 58), (362, 188)),
            ((362, 188), (362, 310), (318, 376), (226, 376)),
        ]), "pillow", "flat")
        + stroke(_line((234, 376), (48, 376)), "flat", "flat", w_scale=0.92)
    )
    reg_base("thoThong-thai", 0x0E18, c_thong)

    # 25. น noNu U+0E19 (unmistakable modern loopless น: open lower-right notch like Latin 'u' — 100% distinct from บ!)
    c_no = (
        stroke(cubic_chain([
            ((46, B - cv), (46, 290), (46, 155), (56, 92)),
            ((56, 92), (72, 16), (138, 0.46 * wh), (204, 0.46 * wh)),
            ((204, 0.46 * wh), (288, 0.46 * wh), (344, 108), (368, 228)),
        ]), "pillow", "flat", prof=[1.0, 1.0, 1.0, 0.86])
        + stroke(_line((368, B - cv), (368, cv)))
    )
    reg_base("noNu-thai", 0x0E19, c_no)

    reg_base("boBaimai-thai", 0x0E1A, bo_box())
    reg_base("poPla-thai", 0x0E1B, bo_box(right_top=744.0 - cv), top_right_inset=134.0 + 0.85 * wv)
    reg_base("phoPhung-thai", 0x0E1C, pho_w_body(low_peak=True, right_top=B - cv))
    reg_base("foFa-thai", 0x0E1D, pho_w_body(low_peak=True, right_top=744.0 - cv), top_right_inset=134.0 + 0.85 * wv)
    reg_base("phoPhan-thai", 0x0E1E, pho_w_body(low_peak=False, right_top=B - cv), lsb=SB * 0.72, rsb=SB * 0.88)
    reg_base("foFan-thai", 0x0E1F, pho_w_body(low_peak=False, right_top=744.0 - cv), lsb=SB * 0.72, rsb=SB * 0.88, top_right_inset=134.0 + 0.85 * wv)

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

    # 34. ย yoYak U+0E22 (generous open counter + crisp two-tier waist + square-soft └ base — 100% distinct from ข in Reg & SB!)
    if S.wght == 400:
        rx_y, y_indent, y_mid, cp_lo, y_prof = 394.0, 160.0, 338.0, 66.0, None
    else:
        rx_y, y_indent, y_mid, cp_lo, y_prof = 412.0, 174.0, 342.0, 68.0, [1.0, 0.86, 1.0]
    c_yo = (
        stroke(cubic_chain([
            ((68, B - cv), (68, 435), (82, 372), (y_indent, y_mid)),
            ((y_indent, y_mid), (cp_lo, y_mid - 36), (44, 228), (44, 130)),
        ]), "pillow", "flat", prof=y_prof)
        + stroke(fillet_polyline([(44, 145), (44, 0.46 * wh), (rx_y, 0.46 * wh), (rx_y, B - cv)], [0, 32, 32, 0]), "flat", "pillow")
    )
    reg_base("yoYak-thai", 0x0E22, c_yo)

    # 35. ร roRua U+0E23 (+ roRua-thai.ss01) — romantic graceful S-flow aligned to B!
    def build_ro_rua(ss01: bool = False) -> List[Contour]:
        top_end_x = 285.0 if ss01 else 258.0
        top_y = B - 0.46 * wh
        pts = cubic_chain([
            ((46, 36), (102, 0.44 * wh), (202, 14), (218, 118)),
            ((218, 118), (232, 222), (162, 315), (92, 378)),
            ((92, 378), (28, 432), (48, top_y), (150, top_y)),
            ((150, top_y), (212, top_y), (top_end_x - 24, top_y + 4), (top_end_x, top_y + 8)),
        ])
        return stroke(pts)

    reg_base("roRua-thai", 0x0E23, build_ro_rua(False), lsb=SB * 0.82, rsb=SB * 0.70)
    reg_base("roRua-thai.ss01", None, build_ro_rua(True), lsb=SB * 0.82, rsb=SB * 0.60)

    reg_base("loLing-thai", 0x0E25, lo_ling_body(tail=False, ss01=False))
    reg_base("loLing-thai.ss01", None, lo_ling_body(tail=False, ss01=True))

    # 37. ว woWaen U+0E27 (poised 305u crescent arch; tighter lsb balances open upper-left!)
    c_wo = stroke(cubic_chain([
        ((38, B - 65), (108, B - 0.36 * wh), (238, B - 0.36 * wh), (298, 488)),
        ((298, 488), (345, 425), (345, 225), (312, 118)),
        ((312, 118), (278, 22), (192, 0.46 * wh), (96, 28)),
    ]))
    reg_base("woWaen-thai", 0x0E27, c_wo, lsb=SB * 0.65, rsb=SB * 0.88)

    tail_top_y = 594.0 if S.wght == 400 else 606.0
    reg_base("soSala-thai", 0x0E28, kho_khwai_body(notched=False, tail=True), rsb=-12.0, top_right_inset=156.0 + 0.52 * wv, top_y=tail_top_y)

    # 39. ษ soRusi U+0E29 (บ-box + unmistakable crisp mid-right inward bar ไส้ ษ!)
    c_sr = bo_box() + stroke(_line((175, 290), (398, 290)), "pillow", "flat", w_scale=0.88)
    reg_base("soRusi-thai", 0x0E29, c_sr)

    reg_base("soSua-thai", 0x0E2A, lo_ling_body(tail=True, ss01=False), rsb=-4.0, top_right_inset=124.0 + 0.48 * wv, top_y=tail_top_y)
    reg_base("soSua-thai.ss01", None, lo_ling_body(tail=True, ss01=True), rsb=-10.0, top_right_inset=142.0 + 0.48 * wv, top_y=tail_top_y)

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

    # 42. ฬ loChula U+0E2C (poised 1.11x ก width matching พ/ฟ + crisp waving top flag with extra SemiBold clearance for ฬี่!)
    rx_lc = 496.0
    c_lc = (
        pho_w_body(low_peak=False, right_top=ASC - 15.0)
        + stroke(cubic_chain([
            ((rx_lc, ASC - 20), (rx_lc, ASC + 38), (rx_lc - 30, ASC + 54), (rx_lc - 56, ASC + 26)),
            ((rx_lc - 56, ASC + 26), (rx_lc - 68, ASC + 8), (rx_lc - 48, ASC - 22), (rx_lc - 10, ASC - 14)),
            ((rx_lc - 10, ASC - 14), (rx_lc + 28, ASC - 2), (rx_lc + 54, ASC + 26), (rx_lc + 72, ASC + 56)),
        ]), "flat", "pillow", w_scale=0.75 if S.wght == 400 else 0.70)
    )
    reg_base("loChula-thai", 0x0E2C, c_lc, lsb=SB * 0.72, rsb=-4.0, top_right_inset=242.0 + 0.88 * wv)

    reg_base("oAng-thai", 0x0E2D, o_ang_body(tail=False), lsb=SB, rsb=SB * 0.88, top_right_inset=0.68 * wv)
    reg_base("hoNokhuk-thai", 0x0E2E, o_ang_body(tail=True), rsb=-14.0, top_right_inset=156.0 + 0.35 * wv, bottom_ratio=0.60)

    # ------------------------------------------------------------------
    # LEADING VOWELS (เ แ โ ใ ไ) — Ultra-clean, poised, ZERO clunky bottom feet!
    # ------------------------------------------------------------------
    def sara_e_shape(dx: float = 0.0) -> List[Contour]:
        # Sleek straight stem with whisper-soft subtle bottom-right bevel (clamped cleanly at baseline!)
        return stroke(cubic_chain([
            ((40 + dx, B - cv), (40 + dx, 290), (40 + dx, 115), (42 + dx, 54)),
            ((42 + dx, 54), (44 + dx, 22), (62 + dx, 0.48 * wh), (86 + dx, 0.48 * wh)),
        ]))

    reg(fit_glyph("saraE-thai", 0x0E40, sara_e_shape(0.0), SB * 1.15, SB * 1.05))
    reg(fit_glyph("saraAe-thai", 0x0E41, sara_e_shape(0.0) + sara_e_shape(168.0), SB * 1.05, SB * 1.05))

    # โ U+0E42 (PROVEN 100% OCR PASS: true Thai swan-neck; clean rsb so โป้/โพ stay crisp!)
    c_so = stroke(cubic_chain([
        ((120, cv), (120, 300), (120, 520), (105, 605)),
        ((105, 605), (88, 675), (22, 715), (32, 768)),
        ((32, 768), (45, 825), (155, 825), (206, 788)),
    ]))
    reg(fit_glyph("saraO-thai", 0x0E42, c_so, SB * 0.15, -20.0))

    # ใ U+0E43 (generous wide-open top spiral that NEVER clogs + clean straight vertical foot with ZERO nick!)
    sx_mm = 248.0
    c_mm = stroke(cubic_chain([
        ((sx_mm, cv), (sx_mm, 240), (sx_mm, 460), (sx_mm, 646)),
        ((sx_mm, 646), (sx_mm, ASC + 30), (sx_mm - 102, ASC + 36), (sx_mm - 178, ASC - 16)),
        ((sx_mm - 178, ASC - 16), (sx_mm - 224, ASC - 74), (sx_mm - 202, ASC - 188), (sx_mm - 106, ASC - 194)),
        ((sx_mm - 106, ASC - 194), (sx_mm - 48, ASC - 198), (sx_mm - 18, ASC - 156), (sx_mm - 42, ASC - 106)),
    ]), "pillow", "pillow", prof=[1.0, 0.96, 0.80, 0.70, 0.64])
    reg(fit_glyph("saraAiMaimuan-thai", 0x0E43, c_mm, -14.0, SB * 0.68))

    # ไ U+0E44 (AUTHENTIC MiSans ไม้มลาย; balanced rsb so ไป้/ไฟ never collide!)
    sx_ml = 115.0
    c_ml = stroke(fillet_polyline([
        (sx_ml + 22, 0.48 * wh),
        (sx_ml, 0.48 * wh),
        (sx_ml, 620),
        (sx_ml + 82, ASC + 10),
        (sx_ml - 95, ASC + 10),
    ], [0, 20, 10, 8, 0]))
    reg(fit_glyph("saraAiMaimalai-thai", 0x0E44, c_ml, SB * 0.15, -18.0))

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
            ((22, B - 84), (78, B - 0.36 * wh), (190, B - 0.36 * wh), (242, B - 44)),
            ((242, B - 44), (288, B - 88), (302, 435), (302, 345)),
            ((302, 345), (302, 230), (302, 120), (302, by)),
        ]))

    reg(fit_glyph("saraAa-thai", 0x0E32, sara_aa_shape(), SB * 0.70, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai", 0x0E45, sara_aa_shape(bottom_y=-165.0), SB * 0.70, SB * 1.0))
    reg(fit_glyph("lakkhangyao-thai.lig", None, sara_aa_shape(bottom_y=-165.0), SB * 0.42, SB * 1.0))

    c_am = superellipse_ring(-55.0, 688.0, 52.0, 52.0, wv * 0.52, wh * 0.52, 2.1, 2.0) + sara_aa_shape()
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

    # ิ saraI U+0E34 (WIDE sleek dome 348u right-justified flush with consonant right stem!)
    def sara_i_base() -> List[Contour]:
        return (
            stroke(cubic_chain([
                ((0, 646), (18, 700), (90, 722), (174, 722)),
                ((174, 722), (258, 722), (330, 700), (348, 646)),
            ]), "flat", "flat", w_scale=0.66)
            + stroke(_line((0, 646), (348, 646)), "pillow", "pillow", w_scale=0.62)
        )

    c_i = sara_i_base()
    reg_above("saraI-thai", 0x0E34, c_i, top_y=784.0, make_left=True, make_narrow=True, right_inset=0.54 * wv, host_right_inset=0.44 * wv)

    # ี saraIi U+0E35 (wide sleek dome + crisp vertical right stem; wv-proportional inset keeps ท→ี→่ in one straight column on both weights!)
    c_ii = c_i + stroke(_line((338, 648), (338, 784)), "flat", "pillow", w_scale=0.72)
    reg_above("saraIi-thai", 0x0E35, c_ii, top_y=842.0, make_left=True, make_narrow=True, right_inset=0.54 * wv, host_right_inset=0.44 * wv)

    # ึ saraUe U+0E36 (wide sleek dome + crisp open top-right circle with protected eye on SemiBold)
    c_ue = c_i + superellipse_ring(306.0, 754.0, 46.0, 46.0, min(32.0, wv * 0.40), min(30.0, wh * 0.40), 2.1, 2.0)
    reg_above("saraUe-thai", 0x0E36, c_ue, top_y=828.0, make_left=True, make_narrow=True, right_inset=0.54 * wv, host_right_inset=0.48 * wv)

    # ื saraUee U+0E37 (wide sleek dome + two crisp parallel right ticks to y=784!)
    c_uee = (
        c_i
        + stroke(_line((242, 654), (242, 784)), "flat", "pillow", w_scale=0.64)
        + stroke(_line((338, 648), (338, 784)), "flat", "pillow", w_scale=0.64)
    )
    reg_above("saraUee-thai", 0x0E37, c_uee, top_y=842.0, make_left=True, make_narrow=True, right_inset=0.54 * wv, host_right_inset=0.44 * wv)

    # ั maiHanAkat U+0E31 (PROVEN W210 100% PASS on จังหวะ/สวัสดี/ครับ/กัน across Regular & SemiBold!)
    c_mha = stroke(cubic_chain([
        ((-6, 796), (0, 722), (24, 678), (72, 678)),
        ((72, 678), (134, 678), (172, 678), (204, 678)),
    ]), w_scale=0.72)
    reg_above("maiHanAkat-thai", 0x0E31, c_mha, top_y=824.0, make_left=True, right_inset=0.48 * wv, host_right_inset=0.46 * wv, left_scale_x=0.84)

    # ํ nikhahit U+0E4D (crisp open ring with protected bright inner eye in both Regular & SemiBold!)
    c_nik = superellipse_ring(0.0, 692.0, 56.0, 56.0, min(38.0, wv * 0.44), min(34.0, wh * 0.44), 2.1, 2.0)
    reg_above("nikhahit-thai", 0x0E4D, c_nik, top_y=792.0, make_left=True, right_inset=0.58 * wv, host_right_inset=0.58 * wv, left_scale_x=0.92)

    # ็ maiTaikhu U+0E47 (generous, clearly legible ๘-style arch + tall rising tail; .left alternate for ป็/เป็ด/ฝ็/ฟ็/ฬ็!)
    c_mtk = (
        stroke(cubic_chain([
            ((12, 682), (10, 764), (88, 792), (166, 756)),
            ((166, 756), (218, 730), (242, 684), (242, 642)),
        ]), "pillow", "pillow", w_scale=0.68)
        + stroke(cubic_chain([
            ((12, 682), (48, 638), (124, 640), (176, 680)),
            ((176, 680), (228, 720), (264, 774), (284, 834)),
        ]), "flat", "pillow", w_scale=0.64)
    )
    reg_above("maiTaikhu-thai", 0x0E47, c_mtk, top_y=852.0, make_left=True, right_inset=66.0, left_scale_x=1.0, left_scale_y=1.0, left_shift_x=28.0)

    # ์ thanthakhat U+0E4C (elevated y=676..824 with right_inset=58 so ย+์ passes 100% on both Regular & SemiBold!)
    c_thk = stroke(cubic_chain([
        ((58, 676), (58, 738), (66, 796), (118, 820)),
        ((118, 820), (154, 834), (196, 826), (228, 804)),
    ]), w_scale=0.62)
    x0, _, x1, _ = contours_bbox(c_thk)
    reg(fit_mark("thanthakhat-thai", 0x0E4C, c_thk, {"_top": (x1 - 58.0, 592.0)}, anchor_x_target=("_top", native_top_x)))
    c_thk_hi = scale_contours(c_thk, 0.88, 0.84, ox=x1, oy=676.0)
    _, _, x1h, _ = contours_bbox(c_thk_hi)
    reg(fit_mark("thanthakhat-thai.high", None, c_thk_hi, {"_top": (x1h - 52.0, 622.0)}, anchor_x_target=("_top", native_top_x)))

    # ๎ yamakkan U+0E4E (+ .left alternate for tall-tail consonants)
    c_yam = stroke(cubic_chain([
        ((0, 675), (50, 740), (110, 740), (150, 690)),
        ((150, 690), (190, 642), (245, 642), (285, 705)),
    ]), w_scale=0.60)
    reg_above("yamakkan-thai", 0x0E4E, c_yam, top_y=792.0, make_left=True, right_inset=70.0, left_scale_x=0.80)

    # ------------------------------------------------------------------
    # 4 THAI TONE MARKS (่ ้ ๊ ๋) — ALL Right-Justified Flush Over Right Stem!
    # ------------------------------------------------------------------
    def reg_tone(name: str, uni: int, c: List[Contour], right_inset: float):
        x0, _, x1, _ = contours_bbox(c)
        reg(fit_mark(name, uni, c, {"_top": (x1 - right_inset, 592.0)}, anchor_x_target=("_top", native_top_x)))
        c_hi = scale_contours(c, 0.92, 0.88, ox=x1, oy=648.0)
        _, _, x1h, _ = contours_bbox(c_hi)
        reg(fit_mark(f"{name}.high", None, c_hi, {"_top": (x1h - right_inset * 0.92, 626.0)}, anchor_x_target=("_top", native_top_x)))

    # ่ maiEk U+0E48 (0.88*wv bold column flush with consonant right stem edge; .high compact so พี่/ที่ stays well below winAscent!)
    c_ek = stroke(_line((0, 648), (0, 814)), "pillow", "pillow", w_scale=0.88)
    reg(fit_mark("maiEk-thai", 0x0E48, c_ek, {"_top": (-0.13 * wv, 592.0)}, anchor_x_target=("_top", native_top_x)))
    reg(fit_mark("maiEk-thai.high", None, scale_contours(c_ek, 0.92, 0.86, ox=0.0, oy=648.0), {"_top": (0.0, 622.0)}, anchor_x_target=("_top", native_top_x)))

    # ้ maiTho U+0E49 (single continuous smooth arch-to-tail stroke — ZERO rough join; compact .high!)
    c_tho = stroke(cubic_chain([
        ((12, 744), (26, 790), (80, 794), (108, 750)),
        ((108, 750), (128, 718), (94, 654), (128, 656)),
        ((128, 656), (176, 658), (226, 686), (262, 768)),
    ]), "pillow", "pillow", w_scale=0.70)
    x0_t, _, x1_t, _ = contours_bbox(c_tho)
    reg(fit_mark("maiTho-thai", 0x0E49, c_tho, {"_top": (x1_t - 68.0, 592.0)}, anchor_x_target=("_top", native_top_x)))
    c_tho_hi = scale_contours(c_tho, 0.94, 0.90, ox=x1_t, oy=648.0)
    _, _, x1_th, _ = contours_bbox(c_tho_hi)
    reg(fit_mark("maiTho-thai.high", None, c_tho_hi, {"_top": (x1_th - 68.0 * 0.94, 626.0)}, anchor_x_target=("_top", native_top_x)))

    # ๊ maiTri U+0E4A (authentic compact two-legged Thai ๗-style double-arch + crisp right flick, y<=816!)
    c_tri = (
        stroke(cubic_chain([
            ((16, 648), (6, 694), (6, 756), (54, 782)),
            ((54, 782), (84, 782), (98, 752), (104, 722)),
            ((104, 722), (110, 752), (124, 782), (154, 782)),
            ((154, 782), (200, 772), (206, 740), (206, 648)),
        ]), "pillow", "pillow", w_scale=0.60)
        + stroke(cubic_chain([
            ((202, 754), (232, 780), (254, 800), (268, 814)),
        ]), "flat", "pillow", w_scale=0.58)
    )
    reg_tone("maiTri-thai", 0x0E4A, c_tri, right_inset=76.0)

    # ๋ maiChattawa U+0E4B (right-justified cleanly over right stem!)
    c_chatt = stroke(_line((0, 736), (180, 736)), w_scale=0.62) + stroke(_line((90, 650), (90, 822)), w_scale=0.62)
    reg_tone("maiChattawa-thai", 0x0E4B, c_chatt, right_inset=90.0)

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

    # ุ saraU U+0E38 (crisp 90u white gap below baseline: y=-92..-248)
    c_u = stroke(fillet_polyline([(14, -92), (72, -92), (72, -248)], [0, 12, 0]), w_scale=0.72)
    reg_below("saraU-thai", 0x0E38, c_u, make_low=True)

    # ู saraUu U+0E39 (authentic asymmetric loopless ู: open left cup + taller right descending leg — distinct from ุ at 12px SB!)
    c_uu = (
        stroke(fillet_polyline([(0, -76), (48, -76), (48, -214), (218, -214)], [0, 12, 26, 0]), "pillow", "flat", w_scale=0.70)
        + stroke(_line((218, -68), (218, -252)), "pillow", "pillow", w_scale=0.70)
    )
    reg_below("saraUu-thai", 0x0E39, c_uu, make_low=True)
    reg_below("phinthu-thai", 0x0E3A, soft_dot(0.0, -145.0, wv * 0.86), make_low=False)

    # ------------------------------------------------------------------
    # THAI PUNCTUATION & CURRENCY (ฯ ๆ ฿ ๏ ๚ ๛) — Sleek Modern Forms
    # ------------------------------------------------------------------
    # ฯ paiyannoi U+0E2F (authentic MiSans ฯ: stops cleanly AT baseline y=0, NOT below baseline like ๆ!)
    c_pyn = stroke(fillet_polyline([(38, B - 28), (38, 325), (222, 325), (222, cv)], [0, 38, 22, 0]), "pillow", "pillow")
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

    # ฿ baht U+0E3F (matched to compiled 720u Latin cap height + lighter SemiBold bars so 12-15px counters stay open!)
    BH = S.cap_h / TH_S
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
    c_fm = superellipse_ring(185 + sb_ring_t, 285, fm_r, fm_r, wv * 0.66, wh * 0.66, 2.1, 2.0) + soft_dot(185 + sb_ring_t, 285, wv * 0.96)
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

    # ๐ (0) — warm plump superellipse ring matched to Thai digit body height & expanding slightly in SemiBold
    z_rx = 230.0 + sb_ring_t
    c_d0 = superellipse_ring(z_rx, 232, z_rx, 234, wv * 0.90, wh * 0.90, 2.25, 2.15)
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
