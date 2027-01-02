#!/usr/bin/env python3
"""How an insect's eye is made: a dome of six-sided windows, cut to show the tube behind each, and one tube by itself."""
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

def thousand_little_windows():
    """How an insect's eye is made: at the left a great dome of six-sided windows, side by side like comb, with a wedge cut out of it so that the long thin tubes behind the windows show, all running in to one point;
    at the right one tube by itself, very large: a six-sided window with a rounded lens, a cone below it, a long stem, and a nerve at its foot."""
    f = Figure()
    ox, oy, R = -36.0, 0.0, 56.0
    c = at(ox, oy)
    def hexa(p, n, r, part, w=2.2):
        u = W.unit(np.cross(UP + 0.01 * RIGHT, n))
        v = W.unit(np.cross(n, u))
        for k in range(6):
            a = TAU * (k + 0.5) / 6
            o = u * math.cos(a) + v * math.sin(a)
            f.plate(p + o * r * 0.866, n, W.unit(np.cross(n, o)), (w, 4.0, r * 0.92), part)
    ga = math.pi * (3 - math.sqrt(5))
    N = 200
    for i in range(N):
        z = 1 - (i + 0.5) / N * 1.12
        q = ga * i
        r = math.sqrt(max(0, 1 - z * z))
        n = NEAR * z + RIGHT * r * math.cos(q) + UP * r * math.sin(q)
        ang = math.atan2(math.sin(q), math.cos(q))
        if -0.72 < ang < 0.72 and r > 0.12:
            continue
        f.plate(c + n * R, n, W.unit(np.cross(n, UP + 0.02 * RIGHT)), (8.2, 4.0, 8.2), "little window")
    # the tubes laid bare in the wedge
    for k in range(9):
        a = -0.66 + 1.32 * k / 8
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        m = 7
        for j in range(m):
            t = 0.24 + 0.68 * j / (m - 1)
            f.plate(c + d * R * t, NEAR, d, (2.0 + 5.2 * t, 4.0, 6.2), "tube behind a window")
        f.plate(c + d * (R + 1), d, W.unit(np.cross(d, NEAR)), (8.0, 5.0, 8.4), "window over a tube")
    # one tube alone
    x = 62.0
    e1, e2 = RIGHT, W.unit(NEAR * 0.86 + UP * 0.5)
    def ring(y, r, n, size, part, tip=0.0):
        for i in range(n):
            q = TAU * (i + 0.5) / n
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(x, y) + o * r, W.unit(o + UP * tip), W.unit(np.cross(o, UP)), size, part)
    for r, y in ((4.5, 76), (11.5, 73), (17.0, 67)):
        ring(y, r, 6 if r > 5 else 3, (6.6, 4.0, r * 0.96), "rounded lens", 1.6)
    for y in (59, 52):
        ring(y, 18.0, 6, (6.2, 4.0, 18.0), "six-sided window")
    for j in range(4):
        r = 14.0 - 3.2 * j
        ring(42 - 7.0 * j, r, 6, (6.4, 3.4, r * 0.98), "cone", -0.4)
    for j in range(10):
        ring(12 - 7.0 * j, 7.4 - 0.25 * j, 6, (6.0, 3.0, 6.6), "long stem")
    chain(f, ((x, -58, 0), (x - 3, -68, 0), (x + 2, -78, 0), (x - 2, -90, 0)), 4.4, 3.0, "nerve", 4.0, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThousandLittleWindows": (thousand_little_windows, "How an insect's eye is made: a dome of six-sided windows, cut to show the tube behind each, and one tube by itself.", "It sees you a thousand times and still not very well. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
