"""
Aun Sans (อุ่น แซนส์) — Automated Font Binary & Typography QA Gate

Verifies every critical technical, OpenType, vertical-clipping, contour-hygiene,
and SemiBold optical consistency invariant across dist/AunSans-{Regular,SemiBold}.
Exits non-zero if any critical invariant fails.
"""

from __future__ import annotations

import pathlib
import sys
import tempfile
import unicodedata
from typing import List, Tuple

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def check_metadata(f: TTFont, is_regular: bool, errs: List[str]) -> None:
    n = f["name"]
    os2 = f["OS/2"]
    post = f["post"]
    head = f["head"]
    cmap = f.getBestCmap()

    if 0x200B not in cmap:
        errs.append("Missing U+200B ZERO WIDTH SPACE in cmap")
    if 0x2764 not in cmap:
        errs.append("Missing U+2764 heavy heart in cmap")
    if 0x2605 not in cmap:
        errs.append("Missing U+2605 star in cmap")
    if not n.getDebugName(0):
        errs.append("Missing nameID 0 (Copyright)")
    if not n.getDebugName(13):
        errs.append("Missing nameID 13 (License)")
    desc = n.getDebugName(10) or ""
    if "Looped" in desc:
        errs.append(f"Stale 'Looped' wording in nameID 10: {desc}")
    id1, id2 = n.getDebugName(1), n.getDebugName(2)
    if is_regular and (id1 != "Aun Sans" or id2 != "Regular"):
        errs.append(f"Regular RIBBI mismatch: ID1={id1!r}, ID2={id2!r}")
    if (not is_regular) and (id1 != "Aun Sans SemiBold" or id2 != "Regular"):
        errs.append(f"SemiBold RIBBI mismatch: ID1={id1!r}, ID2={id2!r}")
    if post.underlinePosition == 0 or post.underlineThickness == 0:
        errs.append(f"Zero post underline metrics: {post.underlinePosition}/{post.underlineThickness}")
    if os2.achVendID != "AUNS":
        errs.append(f"Unexpected achVendID: {os2.achVendID!r}")
    if abs(head.fontRevision - 0.5) > 0.01:
        errs.append(f"head.fontRevision mismatch: {head.fontRevision}")
    if "STAT" not in f:
        errs.append("Missing STAT table")


def check_tnum(f: TTFont, errs: List[str]) -> None:
    hmtx = f["hmtx"]
    lat_w = {hmtx[f"{d}.tnum"][0] for d in ["zero","one","two","three","four","five","six","seven","eight","nine"]}
    if len(lat_w) != 1:
        errs.append(f"Latin .tnum advance widths not uniform: {lat_w}")
    th_w = {hmtx[f"{d}-thai.tnum"][0] for d in ["zero","one","two","three","four","five","six","seven","eight","nine"]}
    if len(th_w) != 1:
        errs.append(f"Thai .tnum advance widths not uniform: {th_w}")


def check_composed_vertical_bounds(font_path: pathlib.Path, f: TTFont, errs: List[str]) -> None:
    os2 = f["OS/2"]
    win_asc = os2.usWinAscent
    win_desc = os2.usWinDescent
    typo_asc = os2.sTypoAscender
    # Measure actual rendered bounding boxes using HarfBuzz/RAQM at 200ppem -> scale to 1000 UPM
    ppem = 200
    pf = ImageFont.truetype(str(font_path), ppem, layout_engine=ImageFont.Layout.RAQM)
    ascent_px, _ = pf.getmetrics()
    samples = [
        "ที่", "พี่", "กี้", "ชื่อ", "ซึ่ง", "ปิ๊ง", "น้ำ", "ค่ำ", "อี์", "สี์", "ฐี์",
        "ฎุ", "ฎู", "ฏุ", "ฏู", "ฤุ", "ฦุ", "ฐิ", "ฐี", "ฐ่", "ป็", "เป็ด",
        "สิ", "สี", "ศิ", "ศี", "ฬ่", "ฬี", "ฬี้", "โป้", "ไป้", "ไร้", "ไรี่", "ใรี่", "โรี่",
        "ใจ", "ใช่", "ใน",
    ]
    typo_desc = os2.sTypoDescender
    img = Image.new("L", (400, 400), 255)
    d = ImageDraw.Draw(img)
    base_y = 260
    for s in samples:
        d.rectangle([0, 0, 400, 400], fill=255)
        d.text((80, base_y), s, font=pf, fill=0, anchor="ls")
        arr = np.asarray(img)
        ys = np.where(arr < 200)[0]
        if len(ys) == 0:
            continue
        top_u = (base_y - int(ys.min())) * (1000.0 / ppem)
        bot_u = (base_y - int(ys.max())) * (1000.0 / ppem)
        if top_u > win_asc:
            errs.append(f"Top clip on '{s}': yMax={top_u:.0f}u > winAscent={win_asc}")
        if bot_u < -win_desc:
            errs.append(f"Bottom clip on '{s}': yMin={bot_u:.0f}u < -winDescent=-{win_desc}")
        if s in ("ที่", "พี่", "ชื่อ", "ซึ่ง", "สี์", "ฐี์") and top_u > typo_asc + 5:
            errs.append(f"Top stack '{s}' exceeds sTypoAscender: {top_u:.0f}u > {typo_asc}")
        if s in ("ฎุ", "ฎู", "ฏุ", "ฏู", "ฤุ", "ฦุ") and bot_u < typo_desc - 5:
            errs.append(f"Bottom stack '{s}' exceeds sTypoDescender: {bot_u:.0f}u < {typo_desc}")


def check_extended_latin(font_path: pathlib.Path, f: TTFont, errs: List[str]) -> None:
    """Full Latin coverage, stacked accents inside the line box, and typed-out accents equal to the single character."""
    cmap = f.getBestCmap()
    wanted = (
        [*range(0x00A0, 0x0180), *range(0x1EA0, 0x1EFA), *range(0x1E80, 0x1E86), *range(0x0218, 0x021C)]
        + [0x018F, 0x0259, 0x01A0, 0x01A1, 0x01AF, 0x01B0, 0x1E9E, 0x20AB]
    )
    missing = [cp for cp in wanted if cp not in cmap]
    if missing:
        errs.append(f"Missing Latin characters: {''.join(map(chr, missing))}")

    ppem = 200
    pf = ImageFont.truetype(str(font_path), ppem, layout_engine=ImageFont.Layout.RAQM)
    os2 = f["OS/2"]

    def draw(text: str) -> np.ndarray:
        img = Image.new("L", (460, 400), 0)
        ImageDraw.Draw(img).text((120, 280), text, font=pf, fill=255, anchor="ls")
        return np.asarray(img) > 90

    for cp in wanted:
        ch = chr(cp)
        parts = unicodedata.normalize("NFD", ch)
        if cp not in cmap or parts == ch:
            continue
        ink = draw(ch)
        rows = np.where(ink.any(axis=1))[0]
        top, bottom = (280 - rows[0]) * 1000 / ppem, (280 - rows[-1]) * 1000 / ppem
        if top > os2.sTypoAscender or bottom < os2.sTypoDescender:
            errs.append(f"'{ch}' leaves the line box: {top:.0f} / {bottom:.0f}")
        if np.sum(ink != draw(parts)) > 60:
            errs.append(f"'{ch}' differs from its typed-out form (letter + combining marks)")


def check_ring_width_growth(f_reg: TTFont, f_sb: TTFont, errs: List[str]) -> None:
    hm_r, hm_s = f_reg["hmtx"], f_sb["hmtx"]
    for g in ["O", "Q", "o", "zero", "eight", "percent", "heart_ui", "fongman-thai", "zero-thai"]:
        wr, ws = hm_r[g][0], hm_s[g][0]
        if ws < wr:
            errs.append(f"SemiBold width inversion on '{g}': Reg={wr} > SB={ws}")


def check_q_winding_and_self_intersections(f: TTFont, label: str, errs: List[str]) -> None:
    glyf = f["glyf"]
    # Check Q tail does not cross inner CW counter
    q = glyf["Q"]
    coords, end_pts, _ = q.getCoordinates(glyf)
    pts = np.asarray(coords, dtype=float)
    starts = [0] + [e + 1 for e in end_pts[:-1]]
    contours = [pts[s:e + 1] for s, e in zip(starts, end_pts)]
    if len(contours) >= 3:
        # In TTF, outer is CW, inner hole is CCW; tail is CW (contour 2)
        inner = contours[1]
        tail = contours[2]
        # Check segment intersection between inner hole and tail
        def seg_x(a, b, c, d):
            ab, cd = b - a, d - c
            den = ab[0] * cd[1] - ab[1] * cd[0]
            if abs(den) < 1e-8: return False
            ac = c - a
            t = (ac[0] * cd[1] - ac[1] * cd[0]) / den
            u = (ac[0] * ab[1] - ac[1] * ab[0]) / den
            return 1e-4 < t < 1.0 - 1e-4 and 1e-4 < u < 1.0 - 1e-4

        for i in range(len(inner)):
            a, b = inner[i], inner[(i + 1) % len(inner)]
            for j in range(len(tail)):
                c, d = tail[j], tail[(j + 1) % len(tail)]
                if seg_x(a, b, c, d):
                    errs.append(f"[{label}] Q tail crosses inner counter contour!")
                    return


def check_kerning_active(font_path: pathlib.Path, errs: List[str]) -> None:
    """Verify via HarfBuzz/RAQM that critical kerning pairs actually take effect (not shadowed by class rules!)."""
    pf = ImageFont.truetype(str(font_path), 1000, layout_engine=ImageFont.Layout.RAQM)
    expected = [
        ("ไร", +1), ("โร", +1), ("ใร", +1), ("ไง", +1), ("ไป", +1), ("โป", +1),
        ("AV", -1), ("To", -1), ("กา", -1), ("ถา", -1), ("ภา", -1),
    ]
    for pair, sign in expected:
        w_on = pf.getlength(pair)
        w_off = pf.getlength(pair, features=["-kern"])
        delta = w_on - w_off
        if sign > 0 and delta <= 10:
            errs.append(f"Positive kern rule inactive on '{pair}': delta={delta:.1f}u")
        elif sign < 0 and delta >= -5:
            errs.append(f"Negative kern rule inactive on '{pair}': delta={delta:.1f}u")


def check_adjacent_collisions(font_path: pathlib.Path, errs: List[str]) -> None:
    """Render adjacent glyph groups into separate 200ppem masks using exact shaped advances and assert 0 ink overlap."""
    ppem = 200
    pf = ImageFont.truetype(str(font_path), ppem, layout_engine=ImageFont.Layout.RAQM)
    # (left_cluster, right_cluster, full_word_context_for_advance)
    pairs = [
        ("ศ", "รี"), ("ศิ", "ริ"), ("ฟ", "รี"), ("ป", "ริ"),
        ("ช", "รี"), ("ส", "ริ"), ("ศ", "วิ"), ("ฮ", "วิ"), ("รี", "วิว"), ("เ", "ป็"),
        ("ไ", "ร้"), ("ไ", "รี่"), ("ใ", "รี่"), ("โ", "รี่"), ("ไ", "งี่"), ("โ", "ป้"), ("ไ", "ป้"),
    ]
    base_y = 260
    x0 = 80
    for left, right in pairs:
        # Compute exact advance of `left` inside `left + right` via shaped length delta
        adv_left = pf.getlength(left + right) - pf.getlength(right)
        img1 = Image.new("L", (460, 400), 255)
        img2 = Image.new("L", (460, 400), 255)
        ImageDraw.Draw(img1).text((x0, base_y), left, font=pf, fill=0, anchor="ls")
        ImageDraw.Draw(img2).text((x0 + adv_left, base_y), right, font=pf, fill=0, anchor="ls")
        m1 = np.asarray(img1) < 180
        m2 = np.asarray(img2) < 180
        overlap = int(np.sum(m1 & m2))
        if overlap > 0:
            errs.append(f"Ink collision in '{left + right}': {overlap} overlapping px @ {ppem}ppem")


def check_point_efficiency(f: TTFont, label: str, errs: List[str]) -> None:
    glyf = f["glyf"]
    counts = [
        len(glyf[n].coordinates)
        for n in f.getGlyphOrder()
        if hasattr(glyf[n], "coordinates") and len(glyf[n].coordinates) > 0
    ]
    avg = sum(counts) / max(1, len(counts))
    if avg > 70.0:
        errs.append(f"[{label}] Average TrueType points/glyph too high: {avg:.1f} > 70.0")
    if len(glyf["I"].coordinates) > 20:
        errs.append(f"[{label}] Glyph 'I' has too many points: {len(glyf['I'].coordinates)}")


def check_all_dist_binaries_render(errs: List[str]) -> None:
    """Open and render EVERY compiled binary in dist/ (.ttf, .otf, .woff2) via FreeType/RAQM."""
    test_str = "Aun Sans อุ่น แซนส์ ที่ ฎุ ไร้ Café Ångström"
    for p in sorted(DIST.iterdir()):
        if p.suffix not in (".ttf", ".otf", ".woff2"):
            continue
        try:
            tf_font = TTFont(p)
            if p.suffix == ".woff2":
                # Decompress woff2 to a temp sfnt so FreeType/PIL can render and verify it
                with tempfile.NamedTemporaryFile(suffix=".ttf", delete=True) as tmp:
                    tf_font.flavor = None
                    tf_font.save(tmp.name)
                    pf = ImageFont.truetype(tmp.name, 48, layout_engine=ImageFont.Layout.RAQM)
                    bb = pf.getbbox(test_str)
            else:
                pf = ImageFont.truetype(str(p), 48, layout_engine=ImageFont.Layout.RAQM)
                bb = pf.getbbox(test_str)
            if not bb or (bb[2] - bb[0]) < 100 or (bb[3] - bb[1]) < 20:
                errs.append(f"Binary '{p.name}' rendered empty/invalid bbox: {bb}")
        except Exception as exc:
            errs.append(f"Binary '{p.name}' failed to open/render in FreeType: {exc}")


def check_vf_master_compatibility(errs: List[str]) -> None:
    import ufoLib2
    r = ufoLib2.Font.open(ROOT / "sources" / "AunSans-Regular.ufo")
    s = ufoLib2.Font.open(ROOT / "sources" / "AunSans-SemiBold.ufo")
    incompat: List[str] = []
    for n in r.keys():
        if n not in s:
            incompat.append(n)
            continue
        rg, sg = r[n], s[n]
        if len(rg.contours) != len(sg.contours):
            incompat.append(n)
            continue
        for rc, sc in zip(rg.contours, sg.contours):
            if len(rc.points) != len(sc.points) or [p.type for p in rc.points] != [p.type for p in sc.points]:
                incompat.append(n)
                break
    if incompat:
        errs.append(f"UFO Variable Font master mismatch on {len(incompat)} glyph(s): {incompat[:10]}")


def main() -> int:
    all_errs: List[str] = []
    f_reg = TTFont(DIST / "AunSans-Regular.ttf")
    f_sb = TTFont(DIST / "AunSans-SemiBold.ttf")

    for lbl, path, f, is_reg in [
        ("Regular", DIST / "AunSans-Regular.ttf", f_reg, True),
        ("SemiBold", DIST / "AunSans-SemiBold.ttf", f_sb, False),
    ]:
        errs: List[str] = []
        check_metadata(f, is_reg, errs)
        check_tnum(f, errs)
        check_composed_vertical_bounds(path, f, errs)
        check_extended_latin(path, f, errs)
        check_kerning_active(path, errs)
        check_adjacent_collisions(path, errs)
        check_q_winding_and_self_intersections(f, lbl, errs)
        check_point_efficiency(f, lbl, errs)
        print(f"=== QA {lbl}: {'PASS' if not errs else f'{len(errs)} ISSUE(S)'} ===")
        for e in errs:
            print("  -", e)
        all_errs.extend(f"[{lbl}] {e}" for e in errs)

    ring_errs: List[str] = []
    check_ring_width_growth(f_reg, f_sb, ring_errs)
    check_vf_master_compatibility(ring_errs)
    check_all_dist_binaries_render(ring_errs)
    print(f"=== QA Cross-Weight, VF & All dist/ Binaries: {'PASS' if not ring_errs else f'{len(ring_errs)} ISSUE(S)'} ===")
    for e in ring_errs:
        print("  -", e)
    all_errs.extend(ring_errs)

    if all_errs:
        print(f"\nFAILED: {len(all_errs)} QA check(s) failed.")
        return 1
    print("\nALL QA CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
