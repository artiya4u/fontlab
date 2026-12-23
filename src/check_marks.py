"""
Clearance between every Thai letter and its own vowels and tone marks.

Rendering a whole cluster hides a mark that runs into its letter, so this draws the letter and
the mark separately, placed with the font's own GPOS anchors, and measures between them.
"""
import pathlib
import sys
from typing import Dict, List, Tuple

import numpy as np
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

MIN_CLEARANCE = 20                     # font units
UNIT = 2                               # units per pixel
W, H, OX, OY = 700, 1000, 250, 740

LETTERS = (
    "koKai khoKhai khoKhuat khoKhwai khoKhon khoRakhang ngoNgu choChan choChing choChang soSo choChoe yoYing "
    "doChada toPatak thoThan thoNangmontho thoPhuthao noNen doDek toTao thoThung thoThahan thoThong noNu boBaimai "
    "poPla phoPhung foFa phoPhan foFan phoSamphao moMa yoYak roRua loLing woWaen soSala soRusi soSua hoHip loChula "
    "oAng hoNokhuk ru lu"
).split()
ABOVE = "saraI saraIi saraUe saraUee maiHanAkat nikhahit maiTaikhu".split()
TONES = "maiEk maiTho maiTri maiChattawa thanthakhat".split()
BELOW = "saraU saraUu phinthu".split()
TALL = ("poPla", "foFa", "foFan")                                     # take .left vowels
TAILED = TALL + ("soSua", "soSala", "choChang", "soSo", "hoNokhuk", "loChula")
DESCENDING = ("doChada", "toPatak", "ru", "lu")                       # take .low vowels


class _Font:
    def __init__(self, path: pathlib.Path):
        self.font = TTFont(path)
        self.glyphs = self.font.getGlyphSet()
        self.names = set(self.font.getGlyphOrder())
        self.on_base: Dict[Tuple[str, str], Tuple[int, int]] = {}
        self.on_mark: Dict[Tuple[str, str], Tuple[int, int]] = {}
        self.cache: Dict[Tuple[str, int, int], np.ndarray] = {}
        for lookup in self.font["GPOS"].table.LookupList.Lookup:
            for st in lookup.SubTable:
                st = getattr(st, "ExtSubTable", st)
                if st.LookupType == 4:
                    self._read(st.MarkCoverage, st.MarkArray, st.BaseCoverage, st.BaseArray.BaseRecord, "BaseAnchor", self.on_base)
                elif st.LookupType == 6:
                    self._read(st.Mark1Coverage, st.Mark1Array, st.Mark2Coverage, st.Mark2Array.Mark2Record, "Mark2Anchor", self.on_mark)

    @staticmethod
    def _read(mark_cov, mark_array, host_cov, host_records, attr, out) -> None:
        for host, rec in zip(host_cov.glyphs, host_records):
            for mark, m in zip(mark_cov.glyphs, mark_array.MarkRecord):
                a = getattr(rec, attr)[m.Class]
                if a:
                    out[host, mark] = (a.XCoordinate - m.MarkAnchor.XCoordinate, a.YCoordinate - m.MarkAnchor.YCoordinate)

    def ink(self, name: str, dx: int = 0, dy: int = 0) -> np.ndarray:
        """The glyph as a pixel mask, filled with the nonzero rule."""
        key = (name, dx, dy)
        if key in self.cache:
            return self.cache[key]
        pen = DecomposingRecordingPen(self.glyphs)
        self.glyphs[name].draw(pen)
        winding = np.zeros((H, W), np.int8)
        pts: List[Tuple[float, float]] = []
        for op, args in pen.value:
            if op == "moveTo":
                pts = [args[0]]
            elif op == "lineTo":
                pts.append(args[0])
            elif op == "qCurveTo":
                for c, e in decomposeQuadraticSegment(args):
                    p0 = pts[-1]
                    for t in np.linspace(0.125, 1.0, 8):
                        pts.append(tuple((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * c[k] + t * t * e[k] for k in (0, 1)))
            elif op == "closePath" and len(pts) > 2:
                a = np.array(pts)
                area = np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])
                img = Image.new("1", (W, H), 0)
                ImageDraw.Draw(img).polygon([((x + dx) / UNIT + OX, OY - (y + dy) / UNIT) for x, y in pts], fill=1)
                winding += np.asarray(img).astype(np.int8) * (1 if area > 0 else -1)
        self.cache[key] = winding != 0
        return self.cache[key]


def _edge(m: np.ndarray) -> np.ndarray:
    inner = np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return np.argwhere(m & ~inner)


def _clearance(letter: np.ndarray, mark: np.ndarray) -> int:
    """Distance in units; 0 when they touch, 999 when far apart."""
    if (letter & mark).any():
        return 0
    p, q = _edge(letter), _edge(mark)
    p = p[(p[:, 0] > q[:, 0].min() - 60) & (p[:, 0] < q[:, 0].max() + 60)]
    if not len(p):
        return 999
    return round(UNIT * float(np.sqrt(((p[:, None].astype(np.int32) - q[None]) ** 2).sum(-1).min())))


def mark_clearances(path: pathlib.Path) -> List[Tuple[int, str, str]]:
    f = _Font(path)
    out = []
    for c in LETTERS:
        for v in ABOVE + TONES + BELOW:
            base, mark = f"{c}-thai", f"{v}-thai"
            if v in ABOVE and c in TALL:
                mark += ".left"
            if v in BELOW and v != "phinthu" and c in DESCENDING:
                mark += ".low"
            if v in BELOW and f"{base}.less" in f.names:
                base += ".less"
            dx, dy = f.on_base[base, mark]                             # a missing anchor is an error too
            out.append((_clearance(f.ink(base), f.ink(mark, dx, dy)), c, v))
            if v in ABOVE and c in TAILED:
                for t in TONES:
                    if (mark, f"{t}-thai.high") in f.on_mark:
                        ex, ey = f.on_mark[mark, f"{t}-thai.high"]
                        out.append((_clearance(f.ink(base), f.ink(f"{t}-thai.high", dx + ex, dy + ey)), c, f"{v}+{t}"))
    return sorted(out)


def check_marks_clear_of_letter(path: pathlib.Path, errs: List[str]) -> None:
    for gap, letter, mark in mark_clearances(path):
        if gap < MIN_CLEARANCE:
            errs.append(f"{letter} and its own {mark}: {'they touch' if gap == 0 else f'only {gap}u apart'} (need {MIN_CLEARANCE}u)")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        print(arg, mark_clearances(pathlib.Path(arg))[:12])
