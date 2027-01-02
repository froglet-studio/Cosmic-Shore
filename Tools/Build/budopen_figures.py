#!/usr/bin/env python3
"""How a horse chestnut wakes: a bud in its scales, the bud burst, and a leaf like a hand under a candle of flowers."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def five_fingers_out_of_one_bud():
    """How a horse chestnut wakes in spring, one twig in three ages side by side: a fat pointed bud wrapped in overlapping scales, with a horseshoe scar and its nails under it; the bud burst, the scales bent back and folded leaves standing up out of it like
    fingers pressed together; and the leaf open, five long leaflets spread like a hand from one point, with a candle of small flowers above it."""
    f = Figure()
    def twig(x, y0, y1):
        chain(f, ((x, y0, 0), (x + 1, y1, 0)), 10.0, 9.0, "twig", 9.0, step=6.0)
    def scar(x, y):
        for i in range(9):
            a = math.radians(-215 + 250 * i / 8)
            f.plate(at(x + 7.6 * math.cos(a), y + 7.6 * math.sin(a), 6), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (2.0, 3.0, 3.6), "horseshoe scar")
        for i in range(5):
            a = math.radians(-190 + 200 * i / 4)
            f.plate(at(x + 3.6 * math.cos(a), y + 3.6 * math.sin(a), 6), NEAR, UP, (1.5, 3.0, 1.5), "nail of the horseshoe")
    def scale(x, y, a, w, l, part="scale"):
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        n = np.cross(d, NEAR)
        for j in range(4):
            q = (j + 0.5) / 4
            ww = w * math.sin(math.pi * min(0.93, 0.3 + 0.66 * q))
            f.plate(at(x, y, 3) + d * l * q, W.unit(NEAR + d * 0.35 * (q - 0.5)), d, (ww, 3.6, l / 4 * 0.92), part)
    # bud
    x = -76.0
    twig(x, -92, -32); scar(x, -60)
    for row, (y, w, k) in enumerate(((-30, 26, 3), (-14, 28, 2), (2, 24, 3), (18, 16, 2), (31, 9, 1))):
        for j in range(k):
            dx = (j - (k - 1) / 2) * w / max(1, k) * 1.05
            scale(x + dx, y, math.radians(90 - 2.2 * dx), w / k * 1.25, 19.0)
    # burst
    x = -16.0
    twig(x, -92, -32); scar(x, -60)
    for s in (-1, 1):
        for a, l in ((24, 21), (-12, 23), (-46, 18)):
            scale(x + 5 * s, -28, math.radians(a) if s > 0 else math.radians(180 - a), 9.0, l, "scale bent back")
    for k in range(5):
        a = math.radians(90 - 11 * (k - 2))
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        l = 70 - 9 * abs(k - 2)
        for j in range(10):
            q = (j + 0.5) / 10
            f.plate(at(x + 3.0 * (k - 2), -27) + d * l * q, NEAR, d, (1.6 + 7.4 * q ** 0.8 * (1 - max(0, q - 0.7) / 0.3 * 0.75), 3.6, l / 10 * 0.92), "leaf still folded")
    # leaf open
    x = 58.0
    twig(x, -92, -44)
    chain(f, ((x, -44, 0), (x + 1, -20, 0)), 4.0, 3.4, "leaf stalk", 4.0, step=5.0)
    for k, a in enumerate((198, 146, 90, 34, -18)):
        a = math.radians(a); d = RIGHT * math.cos(a) + UP * math.sin(a); n = np.cross(d, NEAR)
        l = (38, 46, 46, 46, 38)[k]
        O = [(-1.6, 0), (-3.6, 0.3), (-7.4, 0.58), (-9.4, 0.76), (-6.6, 0.9), (0, 1.04), (6.6, 0.9), (9.4, 0.76), (7.4, 0.58), (3.6, 0.3), (1.6, 0)]
        c, s = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)
        shape(f, [(u * c - (5 + l * v) * s, u * s + (5 + l * v) * c) for u, v in O], x, -18, 1.0, "leaflet", 1.0, 3.4)
    chain(f, ((x, 29, 4), (x, 42, 2)), 3.0, 3.0, "stem of the candle", 4.0, step=5.0)
    for i in range(9):
        y = 42 + 6.2 * i
        w = 15.0 * (1 - i / 9.5) + 2
        f.plate(at(x, y), NEAR, UP, (2.6, 4.0, 5.8), "stem of the candle")
        for s in (-1, 1):
            for u in ((0.45, 1.0) if w > 8 else (1.0,)):
                orb(f, x + s * w * u, y + (1.5 if u < 1 else -1), 3 if u < 1 else 0, 2.7, "flower of the candle", 2.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FiveFingersOutOfOneBud": (five_fingers_out_of_one_bud, "How a horse chestnut wakes: a bud in its scales, the bud burst, and a leaf like a hand under a candle of flowers.", "It has been holding that in since last summer. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
