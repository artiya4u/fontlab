"""
Aun Sans (อุ่น แซนส์) — Analytical Cubic Bezier Vector Stroke Engine (v2)

Generates minimal, G1/G2-smooth cubic Bezier outlines (UFO / CFF convention:
CCW outer, CW inner) directly from analytical typographic primitives — ZERO
dense polygon resampling and ZERO Catmull-Rom faceting:

  - Exact 4-cubic superellipses (rings, bowls, dots) with on-curve extrema
  - Exact 2-cubic pillowed / round / soft-flat stroke terminals
  - Exact straight-line parallel offsetting (zero stem taper or wobble)
  - Analytical anisotropic cubic Bezier offsetting with tangent-constrained
    Hermite-Schneider least-squares fitting & exact corner trimming/joins
  - Deterministic weight-invariant contour topology for Variable Font readiness
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, fields
from typing import Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
from fontTools.misc.bezierTools import calcCubicBounds

Point = Tuple[float, float]
CubicSeg = Tuple[Point, Point, Point, Point]
PathSeg = Tuple  # ('line', p0, p1) or ('cubic', p0, p1, p2, p3)
Contour = List[Tuple[str, Tuple[Point, ...]]]  # list of ('move'|'line'|'curve', pts)


@dataclass(frozen=True)
class StyleParams:
    name: str
    wght: int
    # Latin strokes
    l_stem: float
    l_bar: float
    # Thai strokes (~95% of Latin for equal typographic gray)
    t_stem: float
    t_bar: float
    t_loop_wall: float
    t_loop_outer_d: float
    # Vertical metrics (1000 UPM)
    cap_h: float = 720.0
    x_h: float = 530.0
    asc_h: float = 760.0
    desc_h: float = -240.0
    t_body_h: float = 565.0
    overshoot: float = 14.0
    # Softness & spacing
    terminal_radius: float = 30.0
    sb_latin: float = 48.0
    sb_thai: float = 44.0
    # Thai mark zones
    above_floor: float = 615.0
    above_top: float = 775.0
    tone1_floor: float = 625.0
    tone1_top: float = 785.0
    tone2_floor: float = 815.0
    tone2_top: float = 980.0
    below_top: float = -40.0
    below_bottom: float = -230.0

    def by(self, regular: float, semibold: float, bold: Optional[float] = None, *, light: Optional[float] = None) -> float:
        """Value for this weight from its Regular (400), SemiBold (600), Bold (700) and Light (300) settings.

        Without a Bold or Light setting, that weight continues the line from Regular through SemiBold.
        """
        if self.wght == 400:
            return regular
        if self.wght == 600:
            return semibold
        if bold is not None and self.wght > 600:
            return semibold + (bold - semibold) * (self.wght - 600) / 100.0
        if light is not None and self.wght < 400:
            return regular + (light - regular) * (400 - self.wght) / 100.0
        return regular + (semibold - regular) * (self.wght - 400) / 200.0


LIGHT = StyleParams(
    name="Light",
    wght=300,
    l_stem=67.0,
    l_bar=61.0,
    t_stem=66.0,
    t_bar=60.5,
    t_loop_wall=40.0,
    t_loop_outer_d=116.0,
    terminal_radius=7.0,
    sb_latin=70.0,
    sb_thai=70.0,
)

REGULAR = StyleParams(
    name="Regular",
    wght=400,
    l_stem=86.0,
    l_bar=77.0,
    t_stem=84.0,
    t_bar=75.5,
    t_loop_wall=48.0,
    t_loop_outer_d=122.0,
    terminal_radius=8.0,
    sb_latin=66.0,
    sb_thai=66.0,
)

SEMIBOLD = StyleParams(
    name="SemiBold",
    wght=600,
    l_stem=124.0,
    l_bar=109.0,
    t_stem=120.5,
    t_bar=105.5,
    t_loop_wall=64.0,
    t_loop_outer_d=134.0,
    terminal_radius=10.0,
    sb_latin=63.0,
    sb_thai=62.0,
)


BOLD = StyleParams(
    name="Bold",
    wght=700,
    l_stem=143.0,
    l_bar=125.0,
    t_stem=138.5,
    t_bar=120.5,
    t_loop_wall=72.0,
    t_loop_outer_d=140.0,
    terminal_radius=11.0,
    sb_latin=61.0,
    sb_thai=60.0,
)


@dataclass
class StrokePath:
    """Analytical piecewise path of exact straight lines and cubic Bezier curves."""
    segments: List[PathSeg]
    closed: bool = False


# ---------------------------------------------------------------------------
# Exact Bezier & Superellipse Mathematics
# ---------------------------------------------------------------------------

def superellipse_kappa(exp: float) -> float:
    """
    Exact cubic Bezier quadrant handle ratio matching |x|^exp + |y|^exp = 1 at 45 deg.
    For exp=2.0 (circle/ellipse): 0.55228475.
    For exp=2.25 (Aun Sans):      0.62631263.
    """
    if exp <= 1.0:
        return 0.0
    k = (2.0 ** (-1.0 / exp) - 0.5) / 0.375
    return float(max(0.0, min(1.0, k)))


def _pt(p) -> np.ndarray:
    return np.asarray(p, dtype=float)


def _rnd(p) -> Point:
    return (round(float(p[0]), 1), round(float(p[1]), 1))


def _is_collinear_cubic(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, tol: float = 0.25) -> bool:
    """Return True if a cubic segment lies within `tol` units of the straight chord p0->p3."""
    d = p3 - p0
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return True
    u = d / L
    # Check perpendicular distance AND monotonicity along chord
    for pc in (p1, p2):
        v = pc - p0
        perp = abs(v[0] * u[1] - v[1] * u[0])
        proj = float(np.dot(v, u))
        if perp > tol or proj < -tol or proj > L + tol:
            return False
    return True


def _split_cubic(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, t: float):
    """Exact de Casteljau subdivision of a cubic Bezier at parameter t."""
    q0 = (1.0 - t) * p0 + t * p1
    q1 = (1.0 - t) * p1 + t * p2
    q2 = (1.0 - t) * p2 + t * p3
    r0 = (1.0 - t) * q0 + t * q1
    r1 = (1.0 - t) * q1 + t * q2
    s0 = (1.0 - t) * r0 + t * r1
    return (p0, q0, r0, s0), (s0, r1, q2, p3)


def _sub_cubic(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, t0: float, t1: float):
    """Extract sub-cubic over parameter interval [t0, t1]."""
    if t0 > 1e-9:
        _, (p0, p1, p2, p3) = _split_cubic(p0, p1, p2, p3, t0)
        t1 = (t1 - t0) / (1.0 - t0)
    if t1 < 1.0 - 1e-9:
        (p0, p1, p2, p3), _ = _split_cubic(p0, p1, p2, p3, t1)
    return (p0, p1, p2, p3)


def _eval_cubic_pt(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, t: float) -> np.ndarray:
    u = 1.0 - t
    return (u**3) * p0 + 3.0 * (u**2) * t * p1 + 3.0 * u * (t**2) * p2 + (t**3) * p3


def _eval_cubic_deriv(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, t: float) -> np.ndarray:
    u = 1.0 - t
    d = 3.0 * (u**2) * (p1 - p0) + 6.0 * u * t * (p2 - p1) + 3.0 * (t**2) * (p3 - p2)
    if float(np.linalg.norm(d)) < 1e-5:
        # Degenerate zero-length handle at endpoint — fall back to 2nd derivative or chord
        if t < 0.5:
            d = 6.0 * (p2 - 2.0 * p1 + p0)
        else:
            d = 6.0 * (p3 - 2.0 * p2 + p1)
        if float(np.linalg.norm(d)) < 1e-5:
            d = p3 - p0
    return d


def _cubic_inflections(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> List[float]:
    """Return real inflection parameters t in (0.06, 0.94) of a planar cubic Bezier."""
    # B(t) = a t^3 + b t^2 + c t + d
    a = -p0 + 3.0 * p1 - 3.0 * p2 + p3
    b = 3.0 * p0 - 6.0 * p1 + 3.0 * p2
    c = -3.0 * p0 + 3.0 * p1
    # B'(t) x B''(t) = 0  =>  6 ( (a x b) t^2 + (a x c) t + (b x c)/3 ) = 0
    def cross(u, v):
        return float(u[0] * v[1] - u[1] * v[0])

    A = cross(a, b)
    B = cross(a, c)
    C = cross(b, c) / 3.0
    roots: List[float] = []
    if abs(A) < 1e-8:
        if abs(B) > 1e-8:
            t = -C / B
            if 0.06 < t < 0.94:
                roots.append(t)
    else:
        disc = B * B - 4.0 * A * C
        if disc >= 0.0:
            sd = math.sqrt(disc)
            for t in ((-B - sd) / (2.0 * A), (-B + sd) / (2.0 * A)):
                if 0.06 < t < 0.94:
                    roots.append(t)
    return sorted(roots)


def _cubic_turning_angle(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> float:
    """Total absolute tangent turning angle (radians) along a cubic segment."""
    ts = np.linspace(0.0, 1.0, 9)
    dirs = []
    for t in ts:
        d = _eval_cubic_deriv(p0, p1, p2, p3, float(t))
        L = float(np.linalg.norm(d))
        if L > 1e-7:
            dirs.append(d / L)
    total = 0.0
    for i in range(len(dirs) - 1):
        dot = float(np.clip(np.dot(dirs[i], dirs[i + 1]), -1.0, 1.0))
        total += math.acos(dot)
    return total


def _seg_length(seg: PathSeg) -> float:
    if seg[0] == "line":
        return float(np.linalg.norm(_pt(seg[2]) - _pt(seg[1])))
    p0, p1, p2, p3 = _pt(seg[1]), _pt(seg[2]), _pt(seg[3]), _pt(seg[4])
    pts = np.array([_eval_cubic_pt(p0, p1, p2, p3, t) for t in np.linspace(0.0, 1.0, 13)])
    return float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))


def _seg_endpoints_and_tangents(seg: PathSeg):
    if seg[0] == "line":
        p0, p1 = _pt(seg[1]), _pt(seg[2])
        d = p1 - p0
        L = float(np.linalg.norm(d))
        t = d / L if L > 1e-8 else np.array([1.0, 0.0])
        return p0, p1, t, t
    p0, p1, p2, p3 = _pt(seg[1]), _pt(seg[2]), _pt(seg[3]), _pt(seg[4])
    d0 = _eval_cubic_deriv(p0, p1, p2, p3, 0.0)
    d1 = _eval_cubic_deriv(p0, p1, p2, p3, 1.0)
    l0, l1 = float(np.linalg.norm(d0)), float(np.linalg.norm(d1))
    t0 = d0 / l0 if l0 > 1e-8 else np.array([1.0, 0.0])
    t1 = d1 / l1 if l1 > 1e-8 else t0
    return p0, p3, t0, t1


def _reverse_seg(seg: PathSeg) -> PathSeg:
    if seg[0] == "line":
        return ("line", seg[2], seg[1])
    return (seg[0], seg[4], seg[3], seg[2], seg[1])


def _contour_signed_area(contour: Contour) -> float:
    """Exact signed area of a closed line/cubic Contour via Green's theorem."""
    if not contour or contour[0][0] != "move":
        return 0.0
    curr = _pt(contour[0][1][0])
    start = curr
    area2 = 0.0

    def line_area2(a: np.ndarray, b: np.ndarray) -> float:
        return float(a[0] * b[1] - b[0] * a[1])

    def cubic_area2(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> float:
        # Exact Green's theorem formula for cubic Bezier segment
        x0, y0 = float(p0[0]), float(p0[1])
        x1, y1 = float(p1[0]), float(p1[1])
        x2, y2 = float(p2[0]), float(p2[1])
        x3, y3 = float(p3[0]), float(p3[1])
        return (
            (6.0 * (x0 * y1 - y0 * x1)
             + 3.0 * (x0 * y2 - y0 * x2)
             + 1.0 * (x0 * y3 - y0 * x3)
             + 3.0 * (x1 * y2 - y1 * x2)
             + 3.0 * (x1 * y3 - y1 * x3)
             + 6.0 * (x2 * y3 - y2 * x3)) / 10.0
        )

    for cmd, pts in contour[1:]:
        if cmd == "line":
            nxt = _pt(pts[0])
            area2 += line_area2(curr, nxt)
            curr = nxt
        elif cmd == "curve":
            p1, p2, p3 = _pt(pts[0]), _pt(pts[1]), _pt(pts[2])
            area2 += cubic_area2(curr, p1, p2, p3)
            curr = p3
    if float(np.linalg.norm(curr - start)) > 1e-6:
        area2 += line_area2(curr, start)
    return 0.5 * area2


def reverse_contour(contour: Contour) -> Contour:
    """Reverse winding of a closed Contour exactly."""
    if not contour or contour[0][0] != "move":
        return contour
    start = contour[0][1][0]
    segs: List[PathSeg] = []
    curr = start
    for cmd, pts in contour[1:]:
        if cmd == "line":
            segs.append(("line", curr, pts[0]))
            curr = pts[0]
        elif cmd == "curve":
            segs.append(("cubic", curr, pts[0], pts[1], pts[2]))
            curr = pts[2]
    if math.hypot(curr[0] - start[0], curr[1] - start[1]) > 1e-4:
        segs.append(("line", curr, start))
    rev = [_reverse_seg(s) for s in reversed(segs)]
    if not rev:
        return contour
    out: Contour = [("move", (rev[0][1],))]
    for s in rev:
        if s[0] == "line":
            out.append(("line", (s[2],)))
        else:
            out.append(("curve", (s[2], s[3], s[4])))
    return out


def ensure_contour_winding(contour: Contour, ccw: bool = True) -> Contour:
    area = _contour_signed_area(contour)
    if ccw and area < 0:
        return reverse_contour(contour)
    if (not ccw) and area > 0:
        return reverse_contour(contour)
    return contour


# ---------------------------------------------------------------------------
# Legacy Polyline Helpers (preserved for 100% API compatibility)
# ---------------------------------------------------------------------------

def signed_area(pts: np.ndarray) -> float:
    x = pts[:, 0]
    y = pts[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def ensure_winding(pts: np.ndarray, ccw: bool = True) -> np.ndarray:
    area = signed_area(pts)
    if ccw and area < 0:
        return pts[::-1].copy()
    if (not ccw) and area > 0:
        return pts[::-1].copy()
    return pts


def dedup_points(pts: np.ndarray, min_dist: float = 1.5, closed: bool = True) -> np.ndarray:
    if len(pts) < 2:
        return pts
    out = [pts[0]]
    for p in pts[1:]:
        if np.linalg.norm(p - out[-1]) >= min_dist:
            out.append(p)
    if closed and len(out) > 2 and np.linalg.norm(out[-1] - out[0]) < min_dist:
        out.pop()
    return np.asarray(out, dtype=float)


def eval_cubic(p0: Point, p1: Point, p2: Point, p3: Point, n: int = 24) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n)[:, None]
    u = 1.0 - t
    a0, a1, a2, a3 = np.array(p0, dtype=float), np.array(p1, dtype=float), np.array(p2, dtype=float), np.array(p3, dtype=float)
    return (u**3) * a0 + 3 * (u**2) * t * a1 + 3 * u * (t**2) * a2 + (t**3) * a3


def eval_quad(p0: Point, p1: Point, p2: Point, n: int = 18) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n)[:, None]
    u = 1.0 - t
    a0, a1, a2 = np.array(p0, dtype=float), np.array(p1, dtype=float), np.array(p2, dtype=float)
    return (u**2) * a0 + 2 * u * t * a1 + (t**2) * a2


# ---------------------------------------------------------------------------
# Analytical Path Constructors (Line, Cubic Chain, Fillet, Superellipse Arc)
# ---------------------------------------------------------------------------

def line_path(p0: Point, p1: Point) -> StrokePath:
    return StrokePath([("line", (float(p0[0]), float(p0[1])), (float(p1[0]), float(p1[1])))], closed=False)


def concat_paths(*paths: StrokePath, closed: bool = False) -> StrokePath:
    segs: List[PathSeg] = []
    for p in paths:
        segs.extend(p.segments)
    return StrokePath(segs, closed=closed)


def cubic_chain(segments: Sequence[CubicSeg], steps_per_seg: int = 20, closed: bool = False) -> StrokePath:
    """
    Build an analytical StrokePath directly from cubic Bezier segments.
    Automatically simplifies collinear cubics into exact straight line segments.
    """
    out: List[PathSeg] = []
    for (p0, p1, p2, p3) in segments:
        a0, a1, a2, a3 = _pt(p0), _pt(p1), _pt(p2), _pt(p3)
        if float(np.linalg.norm(a3 - a0)) < 1e-4 and float(np.linalg.norm(a1 - a0)) < 1e-4:
            continue
        if _is_collinear_cubic(a0, a1, a2, a3, tol=0.25):
            out.append(("line", (float(a0[0]), float(a0[1])), (float(a3[0]), float(a3[1]))))
        else:
            out.append((
                "cubic",
                (float(a0[0]), float(a0[1])),
                (float(a1[0]), float(a1[1])),
                (float(a2[0]), float(a2[1])),
                (float(a3[0]), float(a3[1])),
            ))
    return StrokePath(out, closed=closed)


def fillet_polyline(
    pts: Sequence[Point],
    radii: Sequence[float] | float,
    closed: bool = False,
    arc_steps: int = 10,
    radius_scale: float = 0.44,
) -> StrokePath:
    """
    Build an analytical StrokePath of exact straight line legs joined by crisp
    single-cubic architectural corner fillets (zero polygon sampling!).
    """
    arr = [np.asarray(p, dtype=float) for p in pts]
    n = len(arr)
    if n < 2:
        return StrokePath([], closed=closed)
    if n == 2:
        return line_path(tuple(arr[0]), tuple(arr[1]))

    if isinstance(radii, (int, float)):
        r_list = [float(radii) * radius_scale] * n
    else:
        r_list = [float(v) * radius_scale for v in radii]
        while len(r_list) < n:
            r_list.append(r_list[-1] if r_list else 0.0)

    # Precompute fillet entry/exit points and corner cubics at every filleted vertex
    fillets: Dict[int, Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    indices = range(n) if closed else range(1, n - 1)
    for i in indices:
        prev_p = arr[(i - 1) % n]
        curr_p = arr[i]
        next_p = arr[(i + 1) % n]
        v1 = prev_p - curr_p
        v2 = next_p - curr_p
        d1 = float(np.linalg.norm(v1))
        d2 = float(np.linalg.norm(v2))
        r = r_list[i]
        if r <= 1.0 or d1 < 1e-4 or d2 < 1e-4:
            continue
        u1 = v1 / d1
        u2 = v2 / d2
        dot = float(np.clip(np.dot(u1, u2), -0.999, 0.999))
        angle = math.acos(dot)
        if angle < 0.05 or abs(math.pi - angle) < 0.05:
            continue
        tan_half = math.tan(angle / 2.0)
        setback = r / tan_half if tan_half > 1e-4 else r
        setback = min(setback, 0.48 * min(d1, d2))
        p_start = curr_p + u1 * setback
        p_end = curr_p + u2 * setback
        k = 0.60
        c1 = p_start + (curr_p - p_start) * k
        c2 = p_end + (curr_p - p_end) * k
        fillets[i] = (p_start, c1, c2, p_end)

    segs: List[PathSeg] = []

    def add_line(a: np.ndarray, b: np.ndarray):
        if float(np.linalg.norm(b - a)) > 0.25:
            segs.append(("line", (float(a[0]), float(a[1])), (float(b[0]), float(b[1]))))

    def add_cubic(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray):
        segs.append((
            "cubic1",
            (float(a[0]), float(a[1])),
            (float(b[0]), float(b[1])),
            (float(c[0]), float(c[1])),
            (float(d[0]), float(d[1])),
        ))

    if closed:
        for i in range(n):
            j = (i + 1) % n
            if i in fillets:
                add_cubic(*fillets[i])
                seg_start = fillets[i][3]
            else:
                seg_start = arr[i]
            seg_end = fillets[j][0] if j in fillets else arr[j]
            add_line(seg_start, seg_end)
    else:
        curr = arr[0]
        for i in range(1, n - 1):
            if i in fillets:
                p_start, c1, c2, p_end = fillets[i]
                add_line(curr, p_start)
                add_cubic(p_start, c1, c2, p_end)
                curr = p_end
            else:
                add_line(curr, arr[i])
                curr = arr[i]
        add_line(curr, arr[-1])

    return StrokePath(segs, closed=closed)


def _superellipse_quadrant_cubic(cx: float, cy: float, rx: float, ry: float, q: int, exp: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Exact single cubic Bezier for quadrant q in {0, 1, 2, 3} (CCW):
      q=0: 0..90 deg   (rx, 0) -> (0, ry)
      q=1: 90..180 deg (0, ry) -> (-rx, 0)
      q=2: 180..270    (-rx, 0) -> (0, -ry)
      q=3: 270..360    (0, -ry) -> (rx, 0)
    """
    k = superellipse_kappa(exp)
    c = np.array([cx, cy], dtype=float)
    if q % 4 == 0:
        return (
            c + np.array([rx, 0.0]),
            c + np.array([rx, k * ry]),
            c + np.array([k * rx, ry]),
            c + np.array([0.0, ry]),
        )
    if q % 4 == 1:
        return (
            c + np.array([0.0, ry]),
            c + np.array([-k * rx, ry]),
            c + np.array([-rx, k * ry]),
            c + np.array([-rx, 0.0]),
        )
    if q % 4 == 2:
        return (
            c + np.array([-rx, 0.0]),
            c + np.array([-rx, -k * ry]),
            c + np.array([-k * rx, -ry]),
            c + np.array([0.0, -ry]),
        )
    return (
        c + np.array([0.0, -ry]),
        c + np.array([k * rx, -ry]),
        c + np.array([rx, -k * ry]),
        c + np.array([rx, 0.0]),
    )


def _angle_to_quadrant_t(local_rad: float, exp: float) -> float:
    """
    Find parameter t in [0, 1] on the unit quadrant superellipse cubic whose point
    matches superellipse angle `local_rad` in [0, pi/2] (via fast binary search).
    """
    if local_rad <= 1e-7:
        return 0.0
    if local_rad >= 0.5 * math.pi - 1e-7:
        return 1.0
    p = 2.0 / exp
    tx = abs(math.cos(local_rad)) ** p
    ty = abs(math.sin(local_rad)) ** p
    target_ang = math.atan2(ty, tx)
    k = superellipse_kappa(exp)
    lo, hi = 0.0, 1.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        u = 1.0 - mid
        bx = u**3 + 3.0 * (u**2) * mid + 3.0 * u * (mid**2) * k
        by = 3.0 * (u**2) * mid * k + 3.0 * u * (mid**2) + mid**3
        if math.atan2(by, bx) < target_ang:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def superellipse_arc_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    deg0: float,
    deg1: float,
    exp: float = 2.38,
) -> StrokePath:
    """
    Build an exact analytical StrokePath of quadrant/sub-quadrant cubic Bezier
    curves for a superellipse arc from `deg0` to `deg1` (CCW if deg1 > deg0,
    CW if deg1 < deg0). Preserves exact on-curve extrema at 0/90/180/270 deg!
    """
    rev = deg1 < deg0
    a0, a1 = (deg1, deg0) if rev else (deg0, deg1)
    if abs(a1 - a0) < 1e-5:
        return StrokePath([], closed=False)

    # Break [a0, a1] at multiples of 90 degrees
    breaks = [a0]
    first_q = math.floor(a0 / 90.0) + 1
    q = first_q
    while q * 90.0 < a1 - 1e-6:
        breaks.append(q * 90.0)
        q += 1
    breaks.append(a1)

    segs: List[PathSeg] = []
    for s_deg, e_deg in zip(breaks[:-1], breaks[1:]):
        q_idx = int(math.floor((0.5 * (s_deg + e_deg)) / 90.0)) % 4
        q_base = math.floor((0.5 * (s_deg + e_deg)) / 90.0) * 90.0
        t0 = _angle_to_quadrant_t(math.radians(s_deg - q_base), exp)
        t1 = _angle_to_quadrant_t(math.radians(e_deg - q_base), exp)
        p0, p1, p2, p3 = _superellipse_quadrant_cubic(cx, cy, rx, ry, q_idx, exp)
        sp0, sp1, sp2, sp3 = _sub_cubic(p0, p1, p2, p3, t0, t1)
        segs.append((
            "cubic1",
            (float(sp0[0]), float(sp0[1])),
            (float(sp1[0]), float(sp1[1])),
            (float(sp2[0]), float(sp2[1])),
            (float(sp3[0]), float(sp3[1])),
        ))

    if rev:
        segs = [_reverse_seg(s) for s in reversed(segs)]
    closed = abs(abs(deg1 - deg0) - 360.0) < 1e-4
    return StrokePath(segs, closed=closed)


def superellipse_contour(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    exp: float = 2.38,
    ccw: bool = True,
) -> Contour:
    """Exact 4-cubic Bezier closed superellipse with on-curve horizontal/vertical extrema."""
    quads = [_superellipse_quadrant_cubic(cx, cy, rx, ry, q, exp) for q in range(4)]
    cmds: Contour = [("move", (_rnd(quads[0][0]),))]
    for _, p1, p2, p3 in quads:
        cmds.append(("curve", (_rnd(p1), _rnd(p2), _rnd(p3))))
    return cmds if ccw else reverse_contour(cmds)


def superellipse_points(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    exp: float = 2.25,
    n_pts: int = 64,
    angle_start: float = 0.0,
    angle_end: float = 2.0 * math.pi,
) -> np.ndarray:
    """Legacy point generator kept for compatibility."""
    closed = abs((angle_end - angle_start) - 2.0 * math.pi) < 1e-6
    angles = np.linspace(angle_start, angle_end, n_pts, endpoint=not closed)
    p = 2.0 / exp
    xs = cx + rx * np.sign(np.cos(angles)) * (np.abs(np.cos(angles)) ** p)
    ys = cy + ry * np.sign(np.sin(angles)) * (np.abs(np.sin(angles)) ** p)
    return np.column_stack([xs, ys])


# ---------------------------------------------------------------------------
# Analytical Pillowed / Round / Soft-Flat Cap Generator (2 Cubics!)
# ---------------------------------------------------------------------------

CUT_DEG = 30.0      # angle of every slanted stroke end, in both scripts and all weights


def make_cap_segments(
    end_pt: np.ndarray,
    out_dir: np.ndarray,
    left_n: np.ndarray,
    half_w: float,
    style: str = "flat",
) -> List[PathSeg]:
    """
    Generate exact Bezier segments sweeping from `end_pt + left_n * half_w`
    around `end_pt` (toward `out_dir`) to `end_pt - left_n * half_w`:
      - 'flat':      1 perpendicular straight cut
      - 'horiz':     1 horizontal cut flush at y = end_pt[1] (for diagonal legs A/V/W/X/Y/K/7/พ/ฟ)
      - 'vert':      1 vertical cut flush at x = end_pt[0] (for arch terminals)
      - 'cut:<deg>': 1 cut at an exact angle, made by `expand_stroke` on the real curves
      - 'round':     2 symmetric circular cubics
      - 'pillow':    2 symmetric superelliptical (p=2.85) cubics
      - 'soft_flat': 2 symmetric superelliptical (p=4.2) cubics
    """
    p_left = end_pt + left_n * half_w
    p_right = end_pt - left_n * half_w
    if style == "horiz" and abs(float(out_dir[1])) >= 0.35 and half_w >= 0.25:
        s_l = -(float(out_dir[0]) * half_w) / float(out_dir[1])
        p_lh = p_left + s_l * out_dir
        p_rh = p_right - s_l * out_dir
        return [("line", (float(p_lh[0]), float(p_lh[1])), (float(p_rh[0]), float(p_rh[1])))]
    if style == "vert" and abs(float(out_dir[0])) >= 0.35 and half_w >= 0.25:
        s_l = (float(out_dir[1]) * half_w) / float(out_dir[0])
        p_lv = p_left + s_l * out_dir
        p_rv = p_right - s_l * out_dir
        return [("line", (float(p_lv[0]), float(p_lv[1])), (float(p_rv[0]), float(p_rv[1])))]
    if style in ("flat", "horiz", "vert") or half_w < 0.25:
        return [("line", (float(p_left[0]), float(p_left[1])), (float(p_right[0]), float(p_right[1])))]

    if style == "round":
        p_exp, ext = 2.0, half_w
    elif style == "soft_flat":
        p_exp, ext = 4.2, 0.28 * half_w
    else:
        p_exp, ext = 2.85, 0.56 * half_w

    k = superellipse_kappa(p_exp)
    apex = end_pt + out_dir * ext
    c1a = p_left + out_dir * (k * ext)
    c2a = apex + left_n * (k * half_w)
    c1b = apex - left_n * (k * half_w)
    c2b = p_right + out_dir * (k * ext)
    return [
        ("cubic", tuple(p_left), tuple(c1a), tuple(c2a), tuple(apex)),
        ("cubic", tuple(apex), tuple(c1b), tuple(c2b), tuple(p_right)),
    ]


# ---------------------------------------------------------------------------
# Tangent-Constrained Least-Squares Cubic Fitting (Hermite-Schneider)
# ---------------------------------------------------------------------------

def _fit_cubic_hermite(
    samples: np.ndarray,
    ts: np.ndarray,
    t0_unit: np.ndarray,
    t1_unit_back: np.ndarray,
) -> Tuple[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray], float]:
    """
    Fit a single cubic Bezier (Q0, Q1, Q2, Q3) to `samples` at parameters `ts`
    with exact endpoints Q0=samples[0], Q3=samples[-1] and exact endpoint unit
    tangents `t0_unit` (forward from Q0) and `t1_unit_back` (backward from Q3).

    Returns ((Q0, Q1, Q2, Q3), max_error).
    """
    q0 = samples[0]
    q3 = samples[-1]
    chord = float(np.linalg.norm(q3 - q0))
    if chord < 1e-4:
        return (q0, q0, q3, q3), 0.0

    u = 1.0 - ts
    b0 = u**3
    b1 = 3.0 * (u**2) * ts
    b2 = 3.0 * u * (ts**2)
    b3 = ts**3

    # Residual after placing both handles at 0 (i.e. Q1=Q0, Q2=Q3)
    base = (b0 + b1)[:, None] * q0[None, :] + (b2 + b3)[:, None] * q3[None, :]
    R = samples - base

    # 2x2 normal equations for (alpha1, alpha2)
    a11 = float(np.sum(b1 * b1))
    a22 = float(np.sum(b2 * b2))
    a12 = float(np.dot(t0_unit, t1_unit_back)) * float(np.sum(b1 * b2))
    rhs1 = float(np.sum(b1 * (R @ t0_unit)))
    rhs2 = float(np.sum(b2 * (R @ t1_unit_back)))

    det = a11 * a22 - a12 * a12
    if abs(det) > 1e-9:
        alpha1 = (a22 * rhs1 - a12 * rhs2) / det
        alpha2 = (a11 * rhs2 - a12 * rhs1) / det
    else:
        alpha1 = chord / 3.0
        alpha2 = chord / 3.0

    # Clamp handles to prevent loops or negative inversion
    lo = 0.04 * chord
    hi = 0.85 * chord
    if alpha1 < lo or alpha2 < lo:
        # Fallback to chord-length 1/3 heuristic if degenerate
        alpha1 = float(np.clip(alpha1, lo, hi))
        alpha2 = float(np.clip(alpha2, lo, hi))
    else:
        alpha1 = float(np.clip(alpha1, lo, hi))
        alpha2 = float(np.clip(alpha2, lo, hi))

    q1 = q0 + alpha1 * t0_unit
    q2 = q3 + alpha2 * t1_unit_back

    # Evaluate max error
    fitted = (
        b0[:, None] * q0[None, :]
        + b1[:, None] * q1[None, :]
        + b2[:, None] * q2[None, :]
        + b3[:, None] * q3[None, :]
    )
    max_err = float(np.max(np.linalg.norm(fitted - samples, axis=1)))
    return (q0, q1, q2, q3), max_err


def _trim_local_self_intersections(pts: np.ndarray, max_window: int = 16) -> Tuple[np.ndarray, bool]:
    """Remove local bowtie/pinch loops in an open offset sample polyline."""
    arr = pts.copy()
    if len(arr) < 5:
        return arr, False

    def seg_inter(a, b, c, d):
        ab = b - a
        cd = d - c
        denom = ab[0] * cd[1] - ab[1] * cd[0]
        if abs(denom) < 1e-8:
            return None
        ac = c - a
        t = (ac[0] * cd[1] - ac[1] * cd[0]) / denom
        u = (ac[0] * ab[1] - ac[1] * ab[0]) / denom
        if 1e-4 < t < 1.0 - 1e-4 and 1e-4 < u < 1.0 - 1e-4:
            return a + t * ab
        return None

    trimmed = False
    for _ in range(6):
        changed = False
        n = len(arr)
        if n < 5:
            break
        out = []
        i = 0
        while i < n - 1:
            out.append(arr[i])
            found = False
            max_j = min(n - 1, i + max_window)
            for j in range(i + 2, max_j):
                inter = seg_inter(arr[i], arr[i + 1], arr[j], arr[j + 1])
                if inter is not None:
                    out.append(inter)
                    i = j + 1
                    found = True
                    changed = True
                    trimmed = True
                    break
            if not found:
                i += 1
        if i == n - 1:
            out.append(arr[-1])
        arr = np.asarray(out, dtype=float)
        if not changed:
            break
    return arr, trimmed


def _fit_polyline_to_cubics(pts: np.ndarray, corner_deg: float = 38.0, err_tol: float = 0.85) -> List[PathSeg]:
    """Fit a cleaned open polyline (e.g. after a tight-radius cusp trim) to minimal cubics/lines."""
    pts = dedup_points(pts, min_dist=0.5, closed=False)
    n = len(pts)
    if n < 2:
        return []
    if n == 2:
        return [("line", tuple(pts[0]), tuple(pts[1]))]

    # Split at sharp corners
    cos_c = math.cos(math.radians(corner_deg))
    splits = [0]
    for i in range(1, n - 1):
        v1 = pts[i] - pts[i - 1]
        v2 = pts[i + 1] - pts[i]
        l1, l2 = float(np.linalg.norm(v1)), float(np.linalg.norm(v2))
        if l1 > 1e-5 and l2 > 1e-5:
            if float(np.dot(v1, v2)) / (l1 * l2) < cos_c:
                splits.append(i)
    splits.append(n - 1)

    segs: List[PathSeg] = []

    def fit_chunk(chunk: np.ndarray, depth: int = 0) -> None:
        m = len(chunk)
        if m < 2:
            return
        if m == 2:
            segs.append(("line", tuple(chunk[0]), tuple(chunk[1])))
            return
        # Check if straight line
        d = chunk[-1] - chunk[0]
        L = float(np.linalg.norm(d))
        if L < 1e-4:
            return
        u = d / L
        perp = np.abs((chunk[:, 0] - chunk[0, 0]) * u[1] - (chunk[:, 1] - chunk[0, 1]) * u[0])
        if float(np.max(perp)) < 0.35:
            segs.append(("line", tuple(chunk[0]), tuple(chunk[-1])))
            return
        # Chord-length parameterization
        diffs = np.linalg.norm(np.diff(chunk, axis=0), axis=1)
        cum = np.concatenate([[0.0], np.cumsum(diffs)])
        if cum[-1] < 1e-5:
            return
        ts = cum / cum[-1]
        d0 = chunk[1] - chunk[0]
        d1 = chunk[-2] - chunk[-1]
        t0 = d0 / max(1e-8, float(np.linalg.norm(d0)))
        t1 = d1 / max(1e-8, float(np.linalg.norm(d1)))
        (q0, q1, q2, q3), err = _fit_cubic_hermite(chunk, ts, t0, t1)
        if err <= err_tol or depth >= 2 or m <= 4:
            segs.append(("cubic", tuple(q0), tuple(q1), tuple(q2), tuple(q3)))
        else:
            mid = m // 2
            fit_chunk(chunk[:mid + 1], depth + 1)
            fit_chunk(chunk[mid:], depth + 1)

    for a, b in zip(splits[:-1], splits[1:]):
        fit_chunk(pts[a:b + 1], 0)
    return segs


# ---------------------------------------------------------------------------
# Analytical Anisotropic Stroke Offsetting
# ---------------------------------------------------------------------------

def _aniso_hw(tx: float, ty: float, w_vert: float, w_horiz: float, prof_scale: float) -> float:
    return 0.5 * math.sqrt((w_vert * ty) ** 2 + (w_horiz * tx) ** 2) * prof_scale


def _line_as_cubic(a: np.ndarray, b: np.ndarray) -> PathSeg:
    """Represent a straight chord as a single cubic Bezier (preserves VF point-type compatibility)."""
    d = b - a
    return ("cubic", tuple(a), tuple(a + d / 3.0), tuple(a + 2.0 * d / 3.0), tuple(b))


def _offset_cubic_sub(
    p0: np.ndarray,
    p1: np.ndarray,
    p2: np.ndarray,
    p3: np.ndarray,
    s0: float,
    s1: float,
    w_vert: float,
    w_horiz: float,
    prof_fn,
    sign: float,
) -> PathSeg:
    """
    Analytically offset one smooth sub-cubic to side `sign` (+1 left, -1 right),
    ALWAYS returning exactly 1 G1-matched cubic Bezier segment.
    Because segment count depends ONLY on centerline geometry (never stroke width),
    Regular and SemiBold masters stay interpolation-compatible for Variable Fonts!
    """
    n_samp = 17
    ts = np.linspace(0.0, 1.0, n_samp)

    def eval_off(t: float) -> Tuple[np.ndarray, np.ndarray]:
        pt = _eval_cubic_pt(p0, p1, p2, p3, t)
        dv = _eval_cubic_deriv(p0, p1, p2, p3, t)
        L = float(np.linalg.norm(dv))
        T = dv / L if L > 1e-8 else np.array([1.0, 0.0])
        N = np.array([-T[1], T[0]])
        s = s0 + (s1 - s0) * t
        hw = _aniso_hw(float(T[0]), float(T[1]), w_vert, w_horiz, prof_fn(s))
        return pt + sign * hw * N, T

    samples = np.zeros((n_samp, 2), dtype=float)
    tangents = np.zeros((n_samp, 2), dtype=float)
    for k, t in enumerate(ts):
        samples[k], tangents[k] = eval_off(float(t))

    # Detect concave curvature reversal (cusp where local radius R(t) < hw)
    steps = np.diff(samples, axis=0)
    mid_T = 0.5 * (tangents[:-1] + tangents[1:])
    dots = np.sum(steps * mid_T, axis=1)
    has_cusp = bool(np.any(dots < -1e-4))

    if has_cusp:
        if np.all(dots <= 1e-3):
            # Entire concave arc folded backward — emit clean corner-preserving cubic chord
            return _line_as_cubic(samples[0], samples[-1])
        trimmed, _ = _trim_local_self_intersections(samples)
        if len(trimmed) <= 2:
            return _line_as_cubic(samples[0], samples[-1])
        # Fit 1 smooth cubic to the trimmed concave rail
        diffs = np.linalg.norm(np.diff(trimmed, axis=0), axis=1)
        tot = float(np.sum(diffs))
        if tot < 0.25:
            return _line_as_cubic(samples[0], samples[-1])
        ts_c = np.concatenate([[0.0], np.cumsum(diffs)]) / tot
        d0 = trimmed[1] - trimmed[0]
        d1 = trimmed[-2] - trimmed[-1]
        u0 = d0 / max(1e-8, float(np.linalg.norm(d0)))
        u1_back = d1 / max(1e-8, float(np.linalg.norm(d1)))
        (q0, q1, q2, q3), _ = _fit_cubic_hermite(trimmed, ts_c, u0, u1_back)
        return ("cubic", tuple(q0), tuple(q1), tuple(q2), tuple(q3))

    # Compute exact offset endpoint tangents (incorporating anisotropic dh/dt)
    eps = 1e-3
    o_eps0, _ = eval_off(eps)
    o_eps1, _ = eval_off(1.0 - eps)
    d0 = o_eps0 - samples[0]
    d1 = o_eps1 - samples[-1]
    l0 = float(np.linalg.norm(d0))
    l1 = float(np.linalg.norm(d1))
    u0 = d0 / l0 if l0 > 1e-7 else tangents[0]
    u1_back = d1 / l1 if l1 > 1e-7 else -tangents[-1]

    seglens = np.linalg.norm(steps, axis=1)
    total_len = float(np.sum(seglens))
    if total_len < 0.2:
        return _line_as_cubic(samples[0], samples[-1])
    ts_chord = np.concatenate([[0.0], np.cumsum(seglens)]) / total_len

    (q0, q1, q2, q3), _ = _fit_cubic_hermite(samples, ts_chord, u0, u1_back)
    return ("cubic", tuple(q0), tuple(q1), tuple(q2), tuple(q3))


def _offset_segment(
    seg: PathSeg,
    s0: float,
    s1: float,
    w_vert: float,
    w_horiz: float,
    prof_fn,
    has_profile: bool,
    sign: float,
) -> List[PathSeg]:
    """
    Offset a single PathSeg ('line' or 'cubic') to left (+1) or right (-1) rail.
    Splitting depends purely on centerline geometry (inflections & turning angle),
    so every weight generates identical contour structure!
    """
    if seg[0] == "line":
        p0, p1 = _pt(seg[1]), _pt(seg[2])
        d = p1 - p0
        L = float(np.linalg.norm(d))
        if L < 1e-6:
            return []
        T = d / L
        N = np.array([-T[1], T[0]])
        if not has_profile:
            hw = _aniso_hw(float(T[0]), float(T[1]), w_vert, w_horiz, 1.0)
            return [("line", tuple(p0 + sign * hw * N), tuple(p1 + sign * hw * N))]
        p_a, p_m, p_b = prof_fn(s0), prof_fn(0.5 * (s0 + s1)), prof_fn(s1)
        if abs(p_a - p_b) < 1e-4 and abs(p_m - p_a) < 1e-4:
            hw = _aniso_hw(float(T[0]), float(T[1]), w_vert, w_horiz, p_a)
            return [("line", tuple(p0 + sign * hw * N), tuple(p1 + sign * hw * N))]
        c1 = p0 + d / 3.0
        c2 = p0 + 2.0 * d / 3.0
        return [_offset_cubic_sub(p0, c1, c2, p1, s0, s1, w_vert, w_horiz, prof_fn, sign)]

    p0, p1, p2, p3 = _pt(seg[1]), _pt(seg[2]), _pt(seg[3]), _pt(seg[4])
    # Strictly deterministic, threshold-free subdivision:
    # - 'cubic1' (fillets & quadrant superellipse arcs <= 90 deg): always 1 cubic per rail
    # - 'cubic'  (general cubic_chain segments): always 2 sub-cubics per rail (t=0.5)
    # Guarantees 100% weight-invariant topology for Variable Font interpolation!
    if seg[0] == "cubic1":
        return [_offset_cubic_sub(p0, p1, p2, p3, s0, s1, w_vert, w_horiz, prof_fn, sign)]
    (a0, a1, a2, a3), (b0, b1, b2, b3) = _split_cubic(p0, p1, p2, p3, 0.5)
    sm = 0.5 * (s0 + s1)
    return [
        _offset_cubic_sub(a0, a1, a2, a3, s0, sm, w_vert, w_horiz, prof_fn, sign),
        _offset_cubic_sub(b0, b1, b2, b3, sm, s1, w_vert, w_horiz, prof_fn, sign),
    ]


def _intersect_two_segments(seg_a: PathSeg, seg_b: PathSeg) -> Optional[Tuple[float, float, np.ndarray]]:
    """
    Find intersection point (ta in (0,1), tb in (0,1), pt) between two adjacent
    offset segments on the concave side of a corner.
    """
    # Sample each segment as a short polyline for exact, fast intersection
    def to_poly(s: PathSeg, n: int = 16) -> Tuple[np.ndarray, np.ndarray]:
        if s[0] == "line":
            return np.array([_pt(s[1]), _pt(s[2])]), np.array([0.0, 1.0])
        p0, p1, p2, p3 = _pt(s[1]), _pt(s[2]), _pt(s[3]), _pt(s[4])
        ts = np.linspace(0.0, 1.0, n)
        return np.array([_eval_cubic_pt(p0, p1, p2, p3, float(t)) for t in ts]), ts

    pa, ta_arr = to_poly(seg_a)
    pb, tb_arr = to_poly(seg_b)
    # Search from end of seg_a backward and start of seg_b forward
    for i in range(len(pa) - 2, -1, -1):
        a, b = pa[i], pa[i + 1]
        ab = b - a
        for j in range(len(pb) - 1):
            c, d = pb[j], pb[j + 1]
            cd = d - c
            denom = ab[0] * cd[1] - ab[1] * cd[0]
            if abs(denom) < 1e-8:
                continue
            ac = c - a
            u = (ac[0] * cd[1] - ac[1] * cd[0]) / denom
            v = (ac[0] * ab[1] - ac[1] * ab[0]) / denom
            if -1e-4 <= u <= 1.0 + 1e-4 and -1e-4 <= v <= 1.0 + 1e-4:
                ta = float(ta_arr[i] + np.clip(u, 0.0, 1.0) * (ta_arr[i + 1] - ta_arr[i]))
                tb = float(tb_arr[j] + np.clip(v, 0.0, 1.0) * (tb_arr[j + 1] - tb_arr[j]))
                return ta, tb, a + np.clip(u, 0.0, 1.0) * ab
    return None


def _trim_seg_end(seg: PathSeg, t_end: float) -> PathSeg:
    t_end = float(np.clip(t_end, 0.0, 1.0))
    if seg[0] == "line":
        p0, p1 = _pt(seg[1]), _pt(seg[2])
        return ("line", tuple(p0), tuple(p0 + t_end * (p1 - p0)))
    p0, p1, p2, p3 = _pt(seg[1]), _pt(seg[2]), _pt(seg[3]), _pt(seg[4])
    (a0, a1, a2, a3), _ = _split_cubic(p0, p1, p2, p3, t_end)
    return ("cubic", tuple(a0), tuple(a1), tuple(a2), tuple(a3))


def _trim_seg_start(seg: PathSeg, t_start: float) -> PathSeg:
    t_start = float(np.clip(t_start, 0.0, 1.0))
    if seg[0] == "line":
        p0, p1 = _pt(seg[1]), _pt(seg[2])
        return ("line", tuple(p0 + t_start * (p1 - p0)), tuple(p1))
    p0, p1, p2, p3 = _pt(seg[1]), _pt(seg[2]), _pt(seg[3]), _pt(seg[4])
    _, (b0, b1, b2, b3) = _split_cubic(p0, p1, p2, p3, t_start)
    return ("cubic", tuple(b0), tuple(b1), tuple(b2), tuple(b3))


def _snap_seg_end(seg: PathSeg, new_end: np.ndarray) -> PathSeg:
    if seg[0] == "line":
        return ("line", seg[1], tuple(new_end))
    delta = new_end - _pt(seg[4])
    return ("cubic", seg[1], seg[2], tuple(_pt(seg[3]) + 0.5 * delta), tuple(new_end))


def _snap_seg_start(seg: PathSeg, new_start: np.ndarray) -> PathSeg:
    if seg[0] == "line":
        return ("line", tuple(new_start), seg[2])
    delta = new_start - _pt(seg[1])
    return ("cubic", tuple(new_start), tuple(_pt(seg[2]) + 0.5 * delta), seg[3], seg[4])


def _cut_seg(seg: PathSeg, at_end: bool, q: np.ndarray, d: np.ndarray) -> PathSeg:
    """Trim or continue the first / last piece of a rail to the line through q along d."""
    def cross(v: np.ndarray) -> float:
        return float(v[0] * d[1] - v[1] * d[0])

    if seg[0] == "line":
        a, b = _pt(seg[1]), _pt(seg[2])
        u = b - a
        t = float(cross(q - a) / cross(u))
        p = tuple(a + t * u)
        return ("line", seg[1], p) if at_end else ("line", p, seg[2])
    p0, p1, p2, p3 = (_pt(p) for p in seg[1:5])
    f = [cross(c) for c in (p3 - 3 * p2 + 3 * p1 - p0, 3 * (p2 - 2 * p1 + p0), 3 * (p1 - p0), p0 - q)]
    goal = 1.0 if at_end else 0.0
    roots = [float(r.real) for r in np.roots(f) if abs(r.imag) < 1e-7]
    t = min(roots, key=lambda r: abs(r - goal), default=None)
    if t is None or abs(t - goal) > 0.75:
        raise ValueError("stroke end is too short for this cut")
    first, second = _split_cubic(p0, p1, p2, p3, t)
    return ("cubic", *(tuple(p) for p in (first if at_end else second)))


def _join_rail_pieces(
    pieces: List[List[PathSeg]],
    center_segs: Sequence[PathSeg],
    sign: float,
    closed: bool,
    join: str = "round",
) -> List[PathSeg]:
    """
    Stitch per-centerline-segment offset rails into one continuous rail using
    centerline-driven junction classification (deterministic across weights!):
      - Smooth centerline junctions (angle < 12 deg): snap shared endpoint
      - Sharp outer corner (cross * sign < 0): always insert 1 smooth round-join cubic,
        or with join="miter" extend two straight legs to their exact corner point
      - Sharp inner corner (cross * sign > 0): trim at exact intersection (or snap)
    """
    paired = [(p, cs) for p, cs in zip(pieces, center_segs) if p]
    if not paired:
        return []
    m = len(paired)
    groups = [list(p) for p, _ in paired]
    csegs = [cs for _, cs in paired]
    join_count = m if closed else m - 1

    cos_smooth = math.cos(math.radians(52.0))
    bridges: Dict[int, List[PathSeg]] = {}
    for i in range(join_count):
        j = (i + 1) % m
        sa = groups[i][-1]
        sb = groups[j][0]
        _, _, cta, _ = _seg_endpoints_and_tangents(csegs[i])
        _, _, _, cta_end = _seg_endpoints_and_tangents(csegs[i])
        _, _, ctb_start, _ = _seg_endpoints_and_tangents(csegs[j])
        dot_c = float(np.clip(np.dot(cta_end, ctb_start), -1.0, 1.0))
        cross_c = float(cta_end[0] * ctb_start[1] - cta_end[1] * ctb_start[0])

        _, ae, _, ta = _seg_endpoints_and_tangents(sa)
        bs, _, tb, _ = _seg_endpoints_and_tangents(sb)
        gap = float(np.linalg.norm(bs - ae))

        if dot_c >= cos_smooth:
            # Smooth centerline junction -> always snap cleanly
            mid = 0.5 * (ae + bs)
            groups[i][-1] = _snap_seg_end(sa, mid)
            groups[j][0] = _snap_seg_start(sb, mid)
            continue

        # Sharp corner: cross_c * sign < 0 means this rail is on the OUTER (convex) side
        is_outer = (cross_c * sign) < 0.0
        if not is_outer:
            inter = _intersect_two_segments(sa, sb)
            if inter is not None:
                ta_cut, tb_cut, ipt = inter
                groups[i][-1] = _snap_seg_end(_trim_seg_end(sa, ta_cut), ipt)
                groups[j][0] = _snap_seg_start(_trim_seg_start(sb, tb_cut), ipt)
            else:
                mid = 0.5 * (ae + bs)
                groups[i][-1] = _snap_seg_end(sa, mid)
                groups[j][0] = _snap_seg_start(sb, mid)
            continue

        # Outer corner: ALWAYS emit 1 smooth round-join cubic
        ang = math.acos(dot_c)
        denom = float(ta[0] * tb[1] - ta[1] * tb[0])
        if join == "miter" and csegs[i][0] == "line" and csegs[j][0] == "line" and abs(denom) > 0.2:
            d = bs - ae
            corner = ae + ta * (float(d[0] * tb[1] - d[1] * tb[0]) / denom)
            bridges[i] = [("line", tuple(ae), tuple(corner)), ("line", tuple(corner), tuple(bs))]
        elif gap < 0.25:
            bridges[i] = [_line_as_cubic(ae, bs)]
        else:
            sin_h = max(0.05, math.sin(0.5 * ang))
            radius = gap / (2.0 * sin_h)
            handle = (4.0 / 3.0) * math.tan(0.25 * ang) * radius
            handle = min(handle, 0.65 * gap)
            c1 = ae + ta * handle
            c2 = bs - tb * handle
            bridges[i] = [("cubic", tuple(ae), tuple(c1), tuple(c2), tuple(bs))]

    flat: List[PathSeg] = []
    for i in range(m):
        flat.extend(groups[i])
        if i in bridges:
            flat.extend(bridges[i])
    return flat


def _path_from_ndarray(pts: np.ndarray, closed: bool = False) -> StrokePath:
    """Convert a raw legacy np.ndarray centerline into a minimal analytical StrokePath."""
    pts = dedup_points(np.asarray(pts, dtype=float), min_dist=0.5, closed=closed)
    if len(pts) < 2:
        return StrokePath([], closed=closed)
    if closed:
        pts_loop = np.vstack([pts, pts[0]])
    else:
        pts_loop = pts
    segs = _fit_polyline_to_cubics(pts_loop, corner_deg=36.0, err_tol=0.6)
    return StrokePath(segs, closed=closed)


def _segments_to_contour(segs: Sequence[PathSeg], ccw: bool = True) -> Contour:
    """Emit a clean Contour from a closed sequence of PathSegs."""
    cleaned: List[PathSeg] = []
    for s in segs:
        p0 = _pt(s[1])
        p_end = _pt(s[2] if s[0] == "line" else s[4])
        if s[0] == "line" and float(np.linalg.norm(p_end - p0)) < 0.2:
            continue
        cleaned.append(s)
    if not cleaned:
        return []

    # Merge consecutive collinear lines
    merged: List[PathSeg] = []
    for s in cleaned:
        if merged and merged[-1][0] == "line" and s[0] == "line":
            a = _pt(merged[-1][1])
            b = _pt(merged[-1][2])
            c = _pt(s[2])
            v1 = b - a
            v2 = c - b
            l1, l2 = float(np.linalg.norm(v1)), float(np.linalg.norm(v2))
            if l1 > 1e-6 and l2 > 1e-6 and float(np.dot(v1, v2)) / (l1 * l2) > 0.9999:
                merged[-1] = ("line", merged[-1][1], s[2])
                continue
        merged.append(s)

    cmds: Contour = [("move", (_rnd(merged[0][1]),))]
    for s in merged:
        if s[0] == "line":
            cmds.append(("line", (_rnd(s[2]),)))
        else:
            cmds.append(("curve", (_rnd(s[2]), _rnd(s[3]), _rnd(s[4]))))
    return ensure_contour_winding(cmds, ccw=ccw)


def expand_stroke(
    centerline: Union[StrokePath, np.ndarray],
    w_vert: float,
    w_horiz: float,
    cap_start: str = "flat",
    cap_end: str = "flat",
    closed: bool = False,
    width_profile: Optional[Sequence[float]] = None,
    sample_step: float = 14.0,
    join: str = "round",
) -> List[Contour]:
    """
    Analytically expand a StrokePath (or legacy np.ndarray) into minimal,
    G1-smooth modulated cubic Bezier stroke outline(s).
    """
    if isinstance(centerline, StrokePath):
        path = centerline
        is_closed = closed or path.closed
    else:
        path = _path_from_ndarray(np.asarray(centerline, dtype=float), closed=closed)
        is_closed = closed

    segs = path.segments
    if not segs:
        return []

    # Cumulative normalized arc positions for optional width_profile
    lengths = [_seg_length(s) for s in segs]
    total_len = sum(lengths)
    if total_len < 1e-5:
        return []
    cum = [0.0]
    for L in lengths:
        cum.append(cum[-1] + L / total_len)

    has_prof = width_profile is not None and len(width_profile) >= 2
    if has_prof:
        prof_arr = np.asarray(width_profile, dtype=float)
        prof_xs = np.linspace(0.0, 1.0, len(prof_arr))

        def prof_fn(s: float) -> float:
            return float(np.interp(s, prof_xs, prof_arr))
    else:
        def prof_fn(s: float) -> float:
            return 1.0

    # Offset every centerline segment analytically to left (+1) and right (-1) rails
    left_groups: List[List[PathSeg]] = []
    right_groups: List[List[PathSeg]] = []
    for idx, seg in enumerate(segs):
        s0, s1 = cum[idx], cum[idx + 1]
        left_groups.append(_offset_segment(seg, s0, s1, w_vert, w_horiz, prof_fn, has_prof, +1.0))
        right_groups.append(_offset_segment(seg, s0, s1, w_vert, w_horiz, prof_fn, has_prof, -1.0))

    left_rail = _join_rail_pieces(left_groups, segs, +1.0, closed=is_closed, join=join)
    right_rail = _join_rail_pieces(right_groups, segs, -1.0, closed=is_closed, join=join)
    if not left_rail or not right_rail:
        return []

    if is_closed:
        c_left = _segments_to_contour(left_rail, ccw=True)
        c_right = _segments_to_contour(right_rail, ccw=True)
        a_left = abs(_contour_signed_area(c_left))
        a_right = abs(_contour_signed_area(c_right))
        outer_c, inner_c = (c_left, c_right) if a_left >= a_right else (c_right, c_left)
        inner_area = min(a_left, a_right)
        res = [ensure_contour_winding(outer_c, ccw=True)]
        if inner_area > 200.0:
            res.append(ensure_contour_winding(inner_c, ccw=False))
        return res

    # Open stroke: exact analytical start & end caps!
    p_start, _, t_start_fwd, _ = _seg_endpoints_and_tangents(segs[0])
    _, p_end, _, t_end_fwd = _seg_endpoints_and_tangents(segs[-1])

    hw_start = _aniso_hw(float(t_start_fwd[0]), float(t_start_fwd[1]), w_vert, w_horiz, prof_fn(0.0))
    hw_end = _aniso_hw(float(t_end_fwd[0]), float(t_end_fwd[1]), w_vert, w_horiz, prof_fn(1.0))

    # "cut:<degrees>" ends the stroke on a straight cut at that exact angle, in every weight
    def rail_cut(style: str, at_end: bool, p: np.ndarray) -> Optional[List[PathSeg]]:
        if not style.startswith("cut:"):
            return None
        a = math.radians(float(style[4:]))
        d = np.array([math.cos(a), math.sin(a)])
        i = -1 if at_end else 0
        left_rail[i] = _cut_seg(left_rail[i], at_end, p, d)
        right_rail[i] = _cut_seg(right_rail[i], at_end, p, d)
        l, r = (left_rail[-1][-1], right_rail[-1][-1]) if at_end else (left_rail[0][1], right_rail[0][1])
        return [("line", l, r) if at_end else ("line", r, l)]

    n_end_left = np.array([-t_end_fwd[1], t_end_fwd[0]])
    end_cap = rail_cut(cap_end, True, p_end) or make_cap_segments(p_end, t_end_fwd, n_end_left, hw_end, style=cap_end)

    t_start_out = -t_start_fwd
    n_start_right = np.array([-t_start_out[1], t_start_out[0]])  # equals -left_normal(0)
    start_cap = rail_cut(cap_start, False, p_start) or make_cap_segments(p_start, t_start_out, n_start_right, hw_start, style=cap_start)

    right_rev = [_reverse_seg(s) for s in reversed(right_rail)]

    # Snap exact junctions between rails and caps
    left_rail[-1] = _snap_seg_end(left_rail[-1], _pt(end_cap[0][1]))
    end_pt_cap = _pt(end_cap[-1][2] if end_cap[-1][0] == "line" else end_cap[-1][4])
    right_rev[0] = _snap_seg_start(right_rev[0], end_pt_cap)
    right_rev[-1] = _snap_seg_end(right_rev[-1], _pt(start_cap[0][1]))
    start_pt_cap = _pt(start_cap[-1][2] if start_cap[-1][0] == "line" else start_cap[-1][4])
    left_rail[0] = _snap_seg_start(left_rail[0], start_pt_cap)

    all_segs = left_rail + end_cap + right_rev + start_cap
    c = _segments_to_contour(all_segs, ccw=True)
    return [c] if c else []


# ---------------------------------------------------------------------------
# High-Level Analytical Typographic Primitives (Rings, Dots, Polygons)
# ---------------------------------------------------------------------------

def superellipse_ring(
    cx: float,
    cy: float,
    rx_outer: float,
    ry_outer: float,
    w_vert: float,
    w_horiz: float,
    exp_outer: float = 2.38,
    exp_inner: float = 2.28,
) -> List[Contour]:
    """
    Exact analytical 8-cubic superellipse ring (4 outer CCW + 4 inner CW)
    with on-curve extrema and anisotropic wall thickness.
    """
    rx_in = max(8.0, rx_outer - w_vert)
    ry_in = max(8.0, ry_outer - w_horiz)
    return [
        superellipse_contour(cx, cy, rx_outer, ry_outer, exp=exp_outer, ccw=True),
        superellipse_contour(cx, cy, rx_in, ry_in, exp=exp_inner, ccw=False),
    ]


def soft_dot(
    cx: float,
    cy: float,
    diameter: float,
    aspect: float = 1.0,
    exp: float = 2.0,
) -> List[Contour]:
    """Exact 4-cubic crisp geometric circular dot (for i, j, ., !, ?, :, ;, bullet, ellipsis)."""
    rx = 0.5 * diameter * aspect
    ry = 0.5 * diameter
    return [superellipse_contour(cx, cy, rx, ry, exp=exp, ccw=True)]


def polyline_to_smooth_contour(
    pts: np.ndarray,
    ccw: bool = True,
    corner_angle_deg: float = 42.0,
) -> Contour:
    """Convert a closed polyline to a clean minimal cubic/line Contour."""
    pts = dedup_points(np.asarray(pts, dtype=float), min_dist=1.0, closed=True)
    pts = ensure_winding(pts, ccw=ccw)
    if len(pts) < 3:
        return []
    loop = np.vstack([pts, pts[0]])
    segs = _fit_polyline_to_cubics(loop, corner_deg=corner_angle_deg, err_tol=0.6)
    return _segments_to_contour(segs, ccw=ccw)


def closed_cubic_contour(segments: Sequence[CubicSeg], ccw: bool = True) -> Contour:
    """Emit a closed Contour directly from exact cubic Bezier segments (e.g. heart)."""
    if not segments:
        return []
    cmds: Contour = [("move", (_rnd(segments[0][0]),))]
    for _, p1, p2, p3 in segments:
        cmds.append(("curve", (_rnd(p1), _rnd(p2), _rnd(p3))))
    return ensure_contour_winding(cmds, ccw=ccw)


def polygon_contour(pts: Sequence[Point], ccw: bool = True) -> Contour:
    """Emit an exact straight-line closed polygon Contour (e.g. star)."""
    if len(pts) < 3:
        return []
    cmds: Contour = [("move", (_rnd(pts[0]),))]
    for p in pts[1:]:
        cmds.append(("line", (_rnd(p),)))
    cmds.append(("line", (_rnd(pts[0]),)))
    return ensure_contour_winding(cmds, ccw=ccw)


# ---------------------------------------------------------------------------
# Pen Playback, Exact Bounds, Transforms, and Glyph Fitting
# ---------------------------------------------------------------------------

def draw_contours_to_pen(contours: Sequence[Contour], pen) -> None:
    """Replay our Contour list into any fontTools / ufoLib2 pen."""
    for contour in contours:
        if not contour:
            continue
        start = None
        last = None
        for cmd, pts in contour:
            if cmd == "move":
                start = pts[0]
                last = pts[0]
                pen.moveTo(pts[0])
            elif cmd == "line":
                # Avoid redundant zero-length closing line if identical to start at end
                last = pts[0]
                pen.lineTo(pts[0])
            elif cmd == "curve":
                last = pts[2]
                pen.curveTo(pts[0], pts[1], pts[2])
        pen.closePath()


def contours_bbox(contours: Sequence[Contour]) -> Tuple[float, float, float, float]:
    """Compute exact tight bounding box of cubic/line contours using analytical extrema."""
    xmin, ymin = float("inf"), float("inf")
    xmax, ymax = float("-inf"), float("-inf")
    for contour in contours:
        if not contour:
            continue
        curr = None
        for cmd, pts in contour:
            if cmd == "move":
                curr = pts[0]
                x, y = curr
                if x < xmin: xmin = x
                if x > xmax: xmax = x
                if y < ymin: ymin = y
                if y > ymax: ymax = y
            elif cmd == "line":
                curr = pts[0]
                x, y = curr
                if x < xmin: xmin = x
                if x > xmax: xmax = x
                if y < ymin: ymin = y
                if y > ymax: ymax = y
            elif cmd == "curve" and curr is not None:
                bx0, by0, bx1, by1 = calcCubicBounds(curr, pts[0], pts[1], pts[2])
                if bx0 < xmin: xmin = bx0
                if bx1 > xmax: xmax = bx1
                if by0 < ymin: ymin = by0
                if by1 > ymax: ymax = by1
                curr = pts[2]
    if xmin == float("inf"):
        return (0.0, 0.0, 0.0, 0.0)
    return (xmin, ymin, xmax, ymax)


def translate_contours(contours: Sequence[Contour], dx: float, dy: float) -> List[Contour]:
    out: List[Contour] = []
    for contour in contours:
        nc: Contour = []
        for cmd, pts in contour:
            nc.append((cmd, tuple((round(x + dx, 1), round(y + dy, 1)) for x, y in pts)))
        out.append(nc)
    return out


def scale_contours(
    contours: Sequence[Contour],
    sx: float,
    sy: float,
    ox: float = 0.0,
    oy: float = 0.0,
) -> List[Contour]:
    out: List[Contour] = []
    for contour in contours:
        nc: Contour = []
        for cmd, pts in contour:
            nc.append((
                cmd,
                tuple((round(ox + (x - ox) * sx, 1), round(oy + (y - oy) * sy, 1)) for x, y in pts),
            ))
        out.append(nc)
    return out


@dataclass
class GlyphData:
    name: str
    unicode: Optional[int]
    width: float
    contours: List[Contour]
    anchors: Dict[str, Tuple[float, float]] = field(default_factory=dict)


def cap_ext(stroke_w: float, style: str = "flat") -> float:
    """Outward extension of a stroke end-cap beyond the centerline endpoint."""
    hw = 0.5 * stroke_w
    if style in ("flat", "horiz", "vert"):
        return 0.0
    if style == "round":
        return hw
    if style == "soft_flat":
        return 0.28 * hw
    return 0.56 * hw


def fit_glyph(
    name: str,
    unicode_val: Optional[int],
    contours: Sequence[Contour],
    lsb: float,
    rsb: Optional[float] = None,
    anchors: Optional[Dict[str, Tuple[float, float]]] = None,
    fixed_width: Optional[float] = None,
) -> GlyphData:
    if rsb is None:
        rsb = lsb
    x0, _, x1, _ = contours_bbox(contours)
    bw = x1 - x0
    if fixed_width is not None:
        dx = 0.5 * (fixed_width - bw) - x0
        width = fixed_width
    else:
        dx = lsb - x0
        width = round(bw + lsb + rsb)
    shifted = translate_contours(contours, dx, 0.0)
    shifted_anchors: Dict[str, Tuple[float, float]] = {}
    if anchors:
        for k, (ax, ay) in anchors.items():
            shifted_anchors[k] = (round(ax + dx, 1), round(ay, 1))
    return GlyphData(
        name=name,
        unicode=unicode_val,
        width=width,
        contours=shifted,
        anchors=shifted_anchors,
    )


def fit_mark(
    name: str,
    unicode_val: Optional[int],
    contours: Sequence[Contour],
    anchors: Dict[str, Tuple[float, float]],
    center_x_offset: float = -220.0,
    anchor_x_target: Optional[Tuple[str, float]] = None,
) -> GlyphData:
    x0, _, x1, _ = contours_bbox(contours)
    cx = 0.5 * (x0 + x1)
    if anchor_x_target is not None and anchor_x_target[0] in anchors:
        dx = anchor_x_target[1] - anchors[anchor_x_target[0]][0]
    else:
        dx = center_x_offset - cx
    shifted = translate_contours(contours, dx, 0.0)
    shifted_anchors = {k: (round(ax + dx, 1), round(ay, 1)) for k, (ax, ay) in anchors.items()}
    return GlyphData(
        name=name,
        unicode=unicode_val,
        width=0.0,
        contours=shifted,
        anchors=shifted_anchors,
    )


def interpolate_style(name: str, wght: int, a: StyleParams, b: StyleParams) -> StyleParams:
    """Style between two others, for weights that are blended instead of drawn."""
    t = (wght - a.wght) / (b.wght - a.wght)
    mixed = {
        f.name: getattr(a, f.name) + (getattr(b, f.name) - getattr(a, f.name)) * t
        for f in fields(a) if f.name not in ("name", "wght")
    }
    return StyleParams(name=name, wght=wght, **mixed)


def interpolate_glyphs(a: Dict[str, GlyphData], b: Dict[str, GlyphData], t: float) -> Dict[str, GlyphData]:
    """Blend two compatible masters point by point (outlines, widths and anchors)."""
    def mix(p: float, q: float) -> float:
        return p + (q - p) * t

    def mix_pt(p: Point, q: Point) -> Point:
        return round(mix(p[0], q[0]), 2), round(mix(p[1], q[1]), 2)

    out: Dict[str, GlyphData] = {}
    for name, ga in a.items():
        gb = b[name]
        contours = []
        for ca, cb in zip(ga.contours, gb.contours, strict=True):
            contours.append([
                (cmd, tuple(mix_pt(p, q) for p, q in zip(pa, pb, strict=True)))
                for (cmd, pa), (_, pb) in zip(ca, cb, strict=True)
            ])
        anchors = {k: mix_pt(v, gb.anchors[k]) for k, v in ga.anchors.items()}
        # Half units go toward the first master, as they do in the variable font, so both set text to the same length
        width = mix(ga.width, gb.width)
        width = math.ceil(width - 0.5) if gb.width >= ga.width else math.floor(width + 0.5)
        out[name] = GlyphData(name, ga.unicode, width, contours, anchors)
    return out
