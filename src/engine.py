"""
Aun Sans (อุ่น แซนส์) — Parametric Soft-Humanist Geometry Engine

Generates smooth cubic Bezier outlines (UFO / CFF convention: CCW outer, CW inner)
from high-level typographic primitives:
  - Anisotropic humanist strokes (smooth vertical/horizontal stroke contrast)
  - 42% pillowed soft terminals (warm convex crown without toy-like roundness)
  - Superellipse (n = 2.25) bowls & counters shared across Latin and Thai
  - Organic Petal-Teardrop Thai loops (หัวหยดน้ำ) with protected open eyes
  - Soft oval punctuation dots
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

Point = Tuple[float, float]
CubicSeg = Tuple[Point, Point, Point, Point]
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


REGULAR = StyleParams(
    name="Regular",
    wght=400,
    l_stem=84.0,
    l_bar=72.0,
    t_stem=80.0,
    t_bar=69.0,
    t_loop_wall=48.0,
    t_loop_outer_d=122.0,
    terminal_radius=26.0,
    sb_latin=54.0,
    sb_thai=52.0,
)

SEMIBOLD = StyleParams(
    name="SemiBold",
    wght=600,
    l_stem=120.0,
    l_bar=98.0,
    t_stem=113.0,
    t_bar=93.0,
    t_loop_wall=64.0,
    t_loop_outer_d=134.0,
    terminal_radius=34.0,
    sb_latin=50.0,
    sb_thai=46.0,
)


# ---------------------------------------------------------------------------
# Low-level geometry helpers
# ---------------------------------------------------------------------------

def signed_area(pts: np.ndarray) -> float:
    """Positive area => CCW (outer contour in UFO/CFF). Negative => CW (hole)."""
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


def remove_rail_self_intersections(pts: np.ndarray, closed: bool = False) -> np.ndarray:
    """
    Remove pinch/bowtie self-intersections created when offsetting a curve whose
    local radius of curvature is smaller than the stroke half-width.
    Supports both open offset rails and full closed stroke loops.
    """
    arr = pts.copy()
    n = len(arr)
    if n < 5:
        return arr

    def seg_intersect(a, b, c, d):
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

    changed = True
    passes = 0
    while changed and passes < 10:
        changed = False
        passes += 1
        n = len(arr)
        if n < 5:
            break
        if closed:
            # For closed loops, remove the smaller pinched sub-loop on any self-crossing
            found_any = False
            for i in range(n):
                a = arr[i]
                b = arr[(i + 1) % n]
                for j in range(i + 2, n):
                    if i == 0 and j == n - 1:
                        continue
                    c = arr[j]
                    d = arr[(j + 1) % n]
                    inter = seg_intersect(a, b, c, d)
                    if inter is not None:
                        # Build both candidate closed loops and keep the larger-area main body
                        loop1 = np.vstack([arr[:i + 1], [inter], arr[j + 1:]])
                        loop2 = np.vstack([[inter], arr[i + 1:j + 1]])
                        if abs(signed_area(loop1)) >= abs(signed_area(loop2)):
                            arr = loop1
                        else:
                            arr = loop2
                        changed = True
                        found_any = True
                        break
                if found_any:
                    break
        else:
            out = []
            i = 0
            while i < n - 1:
                out.append(arr[i])
                found = False
                max_j = min(n - 1, i + 14)
                for j in range(i + 2, max_j):
                    inter = seg_intersect(arr[i], arr[i + 1], arr[j], arr[j + 1])
                    if inter is not None:
                        out.append(inter)
                        i = j + 1
                        found = True
                        changed = True
                        break
                if not found:
                    i += 1
            if i == n - 1:
                out.append(arr[-1])
            arr = np.asarray(out, dtype=float)
    return arr


def resample_polyline(pts: np.ndarray, step: float = 12.0, closed: bool = False) -> np.ndarray:
    if len(pts) < 2:
        return pts
    work = np.vstack([pts, pts[0]]) if closed else pts
    diffs = np.diff(work, axis=0)
    lens = np.linalg.norm(diffs, axis=1)
    cum = np.concatenate([[0.0], np.cumsum(lens)])
    total = cum[-1]
    if total < 1e-6:
        return pts[:1]
    n_samples = max(4, int(math.ceil(total / step)))
    ts = np.linspace(0.0, total, n_samples + 1)
    if closed:
        ts = ts[:-1]
    xs = np.interp(ts, cum, work[:, 0])
    ys = np.interp(ts, cum, work[:, 1])
    return np.column_stack([xs, ys])


def eval_cubic(p0: Point, p1: Point, p2: Point, p3: Point, n: int = 24) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n)[:, None]
    u = 1.0 - t
    a0, a1, a2, a3 = np.array(p0), np.array(p1), np.array(p2), np.array(p3)
    return (u**3) * a0 + 3 * (u**2) * t * a1 + 3 * u * (t**2) * a2 + (t**3) * a3


def eval_quad(p0: Point, p1: Point, p2: Point, n: int = 18) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n)[:, None]
    u = 1.0 - t
    a0, a1, a2 = np.array(p0), np.array(p1), np.array(p2)
    return (u**2) * a0 + 2 * u * t * a1 + (t**2) * a2


def fillet_polyline(
    pts: Sequence[Point],
    radii: Sequence[float] | float,
    closed: bool = False,
    arc_steps: int = 10,
) -> np.ndarray:
    """
    Convert a polyline with sharp corners into a smooth centerline by inserting
    quadratic/circular corner fillets at interior vertices.
    """
    arr = [np.asarray(p, dtype=float) for p in pts]
    n = len(arr)
    if n < 3:
        return np.asarray(arr, dtype=float)

    if isinstance(radii, (int, float)):
        r_list = [float(radii)] * n
    else:
        r_list = list(radii)
        while len(r_list) < n:
            r_list.append(r_list[-1] if r_list else 0.0)

    out: List[np.ndarray] = []
    indices = range(n) if closed else range(1, n - 1)
    if not closed:
        out.append(arr[0])

    for i in indices:
        prev_p = arr[(i - 1) % n]
        curr_p = arr[i]
        next_p = arr[(i + 1) % n]
        v1 = prev_p - curr_p
        v2 = next_p - curr_p
        d1 = np.linalg.norm(v1)
        d2 = np.linalg.norm(v2)
        r = r_list[i]
        if r <= 1.0 or d1 < 1e-4 or d2 < 1e-4:
            out.append(curr_p)
            continue
        u1 = v1 / d1
        u2 = v2 / d2
        dot = float(np.clip(np.dot(u1, u2), -0.999, 0.999))
        angle = math.acos(dot)
        if angle < 0.05 or abs(math.pi - angle) < 0.05:
            out.append(curr_p)
            continue
        # Tangent setback along each leg
        tan_half = math.tan(angle / 2.0)
        setback = r / tan_half if tan_half > 1e-4 else r
        max_setback = 0.48 * min(d1, d2)
        setback = min(setback, max_setback)
        p_start = curr_p + u1 * setback
        p_end = curr_p + u2 * setback
        # Use smooth superelliptical-like cubic fillet (kappa = 0.57)
        k = 0.57
        c1 = p_start + (curr_p - p_start) * k
        c2 = p_end + (curr_p - p_end) * k
        arc = eval_cubic(tuple(p_start), tuple(c1), tuple(c2), tuple(p_end), n=arc_steps)
        out.extend(arc)

    if not closed:
        out.append(arr[-1])
    return dedup_points(np.asarray(out, dtype=float), min_dist=1.0, closed=closed)


def polyline_to_smooth_contour(
    pts: np.ndarray,
    ccw: bool = True,
    corner_angle_deg: float = 42.0,
) -> Contour:
    """
    Convert a closed dense polygon into clean C1 cubic Bezier segments
    (Catmull-Rom spline), preserving intentional corners sharper than
    `corner_angle_deg`.
    """
    pts = dedup_points(pts, min_dist=2.0, closed=True)
    pts = ensure_winding(pts, ccw=ccw)
    n = len(pts)
    if n < 3:
        return []

    # Simplify nearly-collinear points while preserving curve fidelity
    simplified = []
    cos_collinear = math.cos(math.radians(2.0))
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]
        v1 = p_curr - p_prev
        v2 = p_next - p_curr
        l1 = np.linalg.norm(v1)
        l2 = np.linalg.norm(v2)
        if l1 < 1e-5 or l2 < 1e-5:
            continue
        c = float(np.clip(np.dot(v1, v2) / (l1 * l2), -1.0, 1.0))
        # Keep point if it bends noticeably or segment is long
        if c < cos_collinear or l1 > 45.0 or l2 > 45.0:
            simplified.append(p_curr)
    if len(simplified) >= 3:
        pts = np.asarray(simplified, dtype=float)
    n = len(pts)

    # Identify sharp corners
    cos_corner = math.cos(math.radians(corner_angle_deg))
    is_corner = [False] * n
    for i in range(n):
        v1 = pts[i] - pts[(i - 1) % n]
        v2 = pts[(i + 1) % n] - pts[i]
        l1, l2 = np.linalg.norm(v1), np.linalg.norm(v2)
        if l1 > 1e-5 and l2 > 1e-5:
            c = float(np.clip(np.dot(v1, v2) / (l1 * l2), -1.0, 1.0))
            if c < cos_corner:
                is_corner[i] = True

    # Tangents for smooth points
    tangents = np.zeros_like(pts)
    for i in range(n):
        if is_corner[i]:
            continue
        p_prev = pts[(i - 1) % n]
        p_next = pts[(i + 1) % n]
        t = p_next - p_prev
        lt = np.linalg.norm(t)
        if lt > 1e-5:
            tangents[i] = t / lt

    def rnd(p: np.ndarray) -> Point:
        return (round(float(p[0]), 1), round(float(p[1]), 1))

    cmds: Contour = [("move", (rnd(pts[0]),))]
    for i in range(n):
        j = (i + 1) % n
        a, b = pts[i], pts[j]
        seg_len = float(np.linalg.norm(b - a))
        if is_corner[i] and is_corner[j]:
            cmds.append(("line", (rnd(b),)))
        else:
            d1 = seg_len / 3.0
            d2 = seg_len / 3.0
            if is_corner[i]:
                c1 = a + (b - a) / 3.0
            else:
                # Cap handle projection to avoid overshoot
                c1 = a + tangents[i] * d1
            if is_corner[j]:
                c2 = b - (b - a) / 3.0
            else:
                c2 = b - tangents[j] * d2
            cmds.append(("curve", (rnd(c1), rnd(c2), rnd(b))))
    return cmds


# ---------------------------------------------------------------------------
# Pillowed Soft Terminal Cap Generator
# ---------------------------------------------------------------------------

def make_cap(
    end_pt: np.ndarray,
    out_dir: np.ndarray,
    left_n: np.ndarray,
    half_w: float,
    style: str = "pillow",
    steps: int = 12,
) -> np.ndarray:
    """
    Generate points sweeping from +left_n around end_pt (toward out_dir) to -left_n.
    - 'pillow': signature 42% pillowed superellipse crown (warm, romantic, non-cartoon)
    - 'round': full smooth semicircular cap (for tiny marks/dots)
    - 'flat': crisp flush end (for clean invisible joins into another stem)
    - 'soft_flat': barely rounded 18% terminal (subtle humanist cut for e/c/s apertures)
    """
    if style == "flat":
        return np.array([end_pt + left_n * half_w, end_pt - left_n * half_w])

    if style == "round":
        angles = np.linspace(0.0, math.pi, steps)
        pts = [
            end_pt + left_n * (math.cos(a) * half_w) + out_dir * (math.sin(a) * half_w)
            for a in angles
        ]
        return np.asarray(pts, dtype=float)

    if style == "soft_flat":
        # Gentle 18% corner round with flat-ish face
        p = 4.2
        ext = 0.28 * half_w
    else:
        # Refined pillowed superelliptical crown (poised, warm, editorial softness)
        p = 2.85
        ext = 0.56 * half_w

    angles = np.linspace(0.0, math.pi, steps)
    pts = []
    for a in angles:
        ca = math.cos(a)
        sa = math.sin(a)
        sx = math.copysign(abs(ca) ** (2.0 / p), ca)
        sy = (abs(sa) ** (2.0 / p))
        pts.append(end_pt + left_n * (sx * half_w) + out_dir * (sy * ext))
    return np.asarray(pts, dtype=float)


# ---------------------------------------------------------------------------
# High-Level Typographic Primitives
# ---------------------------------------------------------------------------

def expand_stroke(
    centerline: np.ndarray,
    w_vert: float,
    w_horiz: float,
    cap_start: str = "pillow",
    cap_end: str = "pillow",
    closed: bool = False,
    width_profile: Optional[Sequence[float]] = None,
    sample_step: float = 14.0,
) -> List[Contour]:
    """
    Expand a centerline into smooth modulated stroke outline(s).
    Anisotropic width formula: w(theta) = sqrt((w_vert * ty)^2 + (w_horiz * tx)^2).
    """
    pts = resample_polyline(np.asarray(centerline, dtype=float), step=sample_step, closed=closed)
    n = len(pts)
    if n < 2:
        return []

    # Compute smooth tangents
    tangents = np.zeros_like(pts)
    for i in range(n):
        if closed:
            t = pts[(i + 1) % n] - pts[(i - 1) % n]
        elif i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        lt = np.linalg.norm(t)
        tangents[i] = t / lt if lt > 1e-6 else np.array([1.0, 0.0])

    # Optional width profile along normalized arc position [0..1]
    if width_profile is not None and len(width_profile) >= 2:
        prof = np.interp(
            np.linspace(0.0, 1.0, n),
            np.linspace(0.0, 1.0, len(width_profile)),
            np.asarray(width_profile, dtype=float),
        )
    else:
        prof = np.ones(n, dtype=float)

    left_pts = np.zeros_like(pts)
    right_pts = np.zeros_like(pts)
    half_ws = np.zeros(n, dtype=float)

    for i in range(n):
        tx, ty = tangents[i]
        # Vertical stroke => ty=1 => w_vert; horizontal => tx=1 => w_horiz
        w = math.sqrt((w_vert * ty) ** 2 + (w_horiz * tx) ** 2) * prof[i]
        hw = 0.5 * w
        half_ws[i] = hw
        nx, ny = -ty, tx
        left_pts[i] = pts[i] + np.array([nx * hw, ny * hw])
        right_pts[i] = pts[i] - np.array([nx * hw, ny * hw])

    if closed:
        outer = remove_rail_self_intersections(left_pts, closed=True)
        inner = remove_rail_self_intersections(right_pts, closed=True)
        # Ensure larger area is outer (CCW), smaller is inner (CW)
        if abs(signed_area(inner)) > abs(signed_area(outer)):
            outer, inner = inner, outer
        c_outer = polyline_to_smooth_contour(outer, ccw=True)
        c_inner = polyline_to_smooth_contour(inner, ccw=False)
        res = []
        if c_outer:
            res.append(c_outer)
        if c_inner and abs(signed_area(inner)) > 200.0:
            res.append(c_inner)
        return res

    # Open stroke: clean both offset rails and join with pillowed caps
    left_clean = remove_rail_self_intersections(left_pts, closed=False)
    right_clean = remove_rail_self_intersections(right_pts, closed=False)

    # Cap at end (from left_end -> around end -> right_end)
    t_end = tangents[-1]
    n_end = np.array([-t_end[1], t_end[0]])
    end_cap = make_cap(pts[-1], t_end, n_end, half_ws[-1], style=cap_end, steps=10)

    # Cap at start (from right_start -> around start -> left_start)
    t_start = -tangents[0]
    n_start = np.array([-t_start[1], t_start[0]])  # equals -left_normal(0)
    start_cap = make_cap(pts[0], t_start, n_start, half_ws[0], style=cap_start, steps=10)

    # Combine: left_clean (excluding endpoints covered by caps) + end_cap + right_clean[::-1] + start_cap
    loop = np.vstack([
        left_clean[1:-1] if len(left_clean) > 2 else left_clean[:0],
        end_cap,
        right_clean[-2:0:-1] if len(right_clean) > 2 else right_clean[:0],
        start_cap,
    ])
    c = polyline_to_smooth_contour(loop, ccw=True, corner_angle_deg=55.0)
    return [c] if c else []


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
    """Generate points on a superellipse (|x/rx|^exp + |y/ry|^exp = 1)."""
    closed = abs((angle_end - angle_start) - 2.0 * math.pi) < 1e-6
    angles = np.linspace(angle_start, angle_end, n_pts, endpoint=not closed)
    p = 2.0 / exp
    xs = cx + rx * np.sign(np.cos(angles)) * (np.abs(np.cos(angles)) ** p)
    ys = cy + ry * np.sign(np.sin(angles)) * (np.abs(np.sin(angles)) ** p)
    return np.column_stack([xs, ys])


def superellipse_ring(
    cx: float,
    cy: float,
    rx_outer: float,
    ry_outer: float,
    w_vert: float,
    w_horiz: float,
    exp_outer: float = 2.25,
    exp_inner: float = 2.15,
) -> List[Contour]:
    """
    Build a superellipse ring (e.g. O, o, 0, nikhahit) with exact outer bounds
    and anisotropic wall thickness.
    """
    outer = superellipse_points(cx, cy, rx_outer, ry_outer, exp=exp_outer, n_pts=48)
    rx_in = max(8.0, rx_outer - w_vert)
    ry_in = max(8.0, ry_outer - w_horiz)
    inner = superellipse_points(cx, cy, rx_in, ry_in, exp=exp_inner, n_pts=40)
    return [
        polyline_to_smooth_contour(outer, ccw=True),
        polyline_to_smooth_contour(inner, ccw=False),
    ]


def soft_dot(
    cx: float,
    cy: float,
    diameter: float,
    aspect: float = 1.06,
    exp: float = 2.15,
) -> List[Contour]:
    """Warm slightly oval soft dot (for i, j, ., !, ?, :, ;)."""
    rx = 0.5 * diameter * aspect
    ry = 0.5 * diameter
    pts = superellipse_points(cx, cy, rx, ry, exp=exp, n_pts=32)
    return [polyline_to_smooth_contour(pts, ccw=True)]


def petal_loop(
    cx: float,
    cy: float,
    outer_d: float,
    wall: float,
    pinch_angle_deg: float = 0.0,
    pinch_amount: float = 0.14,
) -> List[Contour]:
    """
    Signature Modern Looped Thai 'Petal-Teardrop' head (หัวหยดน้ำ).
    Produces an organic teardrop-hinted loop pointing subtly toward `pinch_angle_deg`
    where it flows into its host stem, with a clean guaranteed open eye.
    """
    r_out = 0.5 * outer_d
    r_in = max(18.0, r_out - wall)
    ang0 = math.radians(pinch_angle_deg)

    def make_ring(r_base: float, pinch: float, n_pts: int) -> np.ndarray:
        thetas = np.linspace(0.0, 2.0 * math.pi, n_pts, endpoint=False)
        pts = []
        for th in thetas:
            dth = th - ang0
            # Gentle petal elongation toward stem join angle
            petal = 1.0 + pinch * (0.5 * (1.0 + math.cos(dth))) ** 2.5
            # Subtle superellipse warmth
            r = r_base * petal
            pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        return np.asarray(pts, dtype=float)

    outer = make_ring(r_out, pinch_amount, 40)
    inner = make_ring(r_in, pinch_amount * 0.45, 32)
    return [
        polyline_to_smooth_contour(outer, ccw=True),
        polyline_to_smooth_contour(inner, ccw=False),
    ]


def cubic_chain(segments: Sequence[CubicSeg], steps_per_seg: int = 20) -> np.ndarray:
    """Evaluate a sequence of cubic Bezier segments into a single centerline polyline."""
    chunks = []
    for idx, (p0, p1, p2, p3) in enumerate(segments):
        arr = eval_cubic(p0, p1, p2, p3, n=steps_per_seg)
        if idx > 0:
            arr = arr[1:]
        chunks.append(arr)
    return np.vstack(chunks)


def draw_contours_to_pen(contours: Sequence[Contour], pen) -> None:
    """Replay our Contour list into any fontTools / ufoLib2 pen."""
    for contour in contours:
        if not contour:
            continue
        for cmd, pts in contour:
            if cmd == "move":
                pen.moveTo(pts[0])
            elif cmd == "line":
                pen.lineTo(pts[0])
            elif cmd == "curve":
                pen.curveTo(pts[0], pts[1], pts[2])
        pen.closePath()


def contours_bbox(contours: Sequence[Contour]) -> Tuple[float, float, float, float]:
    xs: List[float] = []
    ys: List[float] = []
    for contour in contours:
        for _, pts in contour:
            for x, y in pts:
                xs.append(x)
                ys.append(y)
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))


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


def cap_ext(stroke_w: float, style: str = "pillow") -> float:
    """Outward extension of a stroke end-cap beyond the centerline endpoint."""
    hw = 0.5 * stroke_w
    if style == "flat":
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
    """
    Shift glyph horizontally so its left edge lands on `lsb` (or centers inside
    `fixed_width`), shifting all anchor coordinates in lockstep.
    """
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
    """
    Normalize a zero-width combining mark placed in negative X space (standard
    Thai OpenType convention so xMax <= 0 prevents phantom spacing across all
    shapers), updating anchors identically.

    When `anchor_x_target=(anchor_name, target_x)` is set, aligns that mark
    anchor natively to `target_x` (e.g., right over a standard consonant's
    right stem at `-(SB + 0.58*wv)`), making GPOS horizontal offset ~0u and
    eliminating FreeType ±1px double-rounding jumps at small UI sizes!
    """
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

