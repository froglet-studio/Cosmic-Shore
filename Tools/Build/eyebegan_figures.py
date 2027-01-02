#!/usr/bin/env python3
"""How the eye came about: a flat patch that sees light, a cup, a pinhole, and an eye with a lens."""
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

def half_an_eye_will_do():
    """How the eye came about, four of them cut through from the side, two over two, each with a nerve at its back and a ray of light coming from the left: a flat patch of tall cells in the skin; the patch sunk into an open cup;
    the cup nearly shut, with a pinhole for the light; and a closed round eye with a lens in front, the light drawn together to one point at the back."""
    f = Figure()
    def skin(ox, oy, y0, y1):
        n = max(1, round(abs(y1 - y0) / 6.0))
        for i in range(n + 1):
            f.plate(at(ox, oy + y0 + (y1 - y0) * i / n), NEAR, UP, (5.4, 9.0, 5.4), "skin")
    def cell(x, y, a, part="tall cell that sees"):
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(x, y), NEAR, d, (4.0, 6.0, 9.0), part)
        f.plate(at(x + 7.6 * math.cos(a), y + 7.6 * math.sin(a)), NEAR, d, (2.0, 3.4, 4.6), "foot of the cell")
    def nerve(x, y):
        chain(f, ((x, y, 0), (x + 10, y - 3, 0), (x + 20, y - 9, 0)), 6.0, 5.0, "nerve", 5.0, step=5.0)
    def ray(x0, x1, y0, y1):
        chain(f, ((x0, y0, 0), (x1, y1, 0)), 2.0, 2.0, "ray of light", 2.6, step=6.6)
    # flat patch
    ox, oy = -52.0, 46.0
    skin(ox, oy, 24, 40); skin(ox, oy, -40, -24)
    for k in range(7):
        cell(ox + 2, oy - 18 + 6.0 * k, 0.0)
    nerve(ox + 17, oy - 2)
    for y in (-12, 0, 12):
        ray(ox - 40, ox - 6, oy + y, oy + y)
    # cup
    ox, oy = 48.0, 46.0
    skin(ox, oy, 24, 40); skin(ox, oy, -40, -24)
    for k in range(10):
        a = math.radians(-96 + 192 * k / 9)
        cell(ox + 2 + 19 * math.cos(a), oy + 21 * math.sin(a), a)
    nerve(ox + 34, oy - 2)
    for y in (-10, 0, 10):
        ray(ox - 40, ox + 13, oy + y, oy + y)
    # pinhole
    ox, oy = -52.0, -48.0
    skin(ox - 6, oy, 5, 36); skin(ox - 6, oy, -36, -5)
    for k in range(14):
        a = math.radians(-142 + 284 * k / 13)
        cell(ox + 16 + 20 * math.cos(a), oy + 20 * math.sin(a), a)
    nerve(ox + 50, oy - 2)
    ray(ox - 40, ox + 32, oy + 9, oy - 7)
    ray(ox - 40, ox + 32, oy - 9, oy + 7)
    # lens
    ox, oy = 48.0, -48.0
    skin(ox - 8, oy, 27, 38); skin(ox - 8, oy, -38, -27)
    for k in range(9):
        a = math.radians(118 + 124 * k / 8)
        f.plate(at(ox + 14 + 31 * math.cos(a), oy + 27 * math.sin(a)), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (3.0, 6.0, 7.0), "clear window")
    L = [(6.5 * math.sin(TAU * i / 14), 12.5 * math.cos(TAU * i / 14)) for i in range(14)]
    shape(f, L, ox + 1, oy, 1.0, "lens", 5.0, 3.0)
    rim(f, [(x + ox + 1, y + oy) for x, y in L], "edge of the lens", 2.4, 8.0, step=4.0)
    for k in range(12):
        a = math.radians(-108 + 216 * k / 11)
        cell(ox + 16 + 23 * math.cos(a), oy + 23 * math.sin(a), a)
    nerve(ox + 53, oy - 2)
    for s in (-1, 1):
        ray(ox - 44, ox - 5, oy + 9 * s, oy + 9 * s)
        ray(ox + 10, ox + 34, oy + 8 * s, oy)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HalfAnEyeWillDo": (half_an_eye_will_do, "How the eye came about: a flat patch that sees light, a cup, a pinhole, and an eye with a lens.", "Every one of the four was the best in the world once. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
