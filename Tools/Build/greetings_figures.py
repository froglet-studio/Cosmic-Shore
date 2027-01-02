#!/usr/bin/env python3
"""Four greetings: elephants winding trunks, dogs sniffing, swans bending their necks and prairie dogs kissing."""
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




def four_hellos(seed=0):
    """Four ways to say hello, two above two, each a pair nose to nose: two elephants with their trunks wound together; two
    dogs, one with its nose under the other's tail; two swans with their necks bent into a heart; and two prairie dogs
    upright, kissing."""
    f = Figure()

    def m(o, s, pts):
        return [(s * x, y) for x, y in pts]
    # elephants
    ox, oy = -60.0, 48.0
    for s in (-1.0, 1.0):
        cx = ox + s * 34
        shape(f, m(0, s, ((-13, -12), (-15, 8), (-6, 22), (12, 24), (22, 14), (23, -12))), cx, oy, 1.0, "elephant", 7.0, 3.7)
        shape(f, m(0, s, ((-10, -8), (-12, 6), (-4, 14), (6, 13), (9, 0), (3, -9))), cx - s * 15, oy + 13, 1.0, "head", 12.0, 3.0, holes=((s * -6, 2, 2.1),))
        shape(f, m(0, s, ((-4, -12), (-6, 6), (2, 12), (11, 6), (8, -10))), cx - s * 3, oy + 11, 1.0, "ear", 18.0, 3.4)
        for x in (-8, 1, 12, 20):
            bar(f, at(cx + s * x, oy - 14), at(cx + s * x, oy - 32), 6.6, 7.0, "leg", 5.4)
        chain(f, ((cx - s * 26, oy + 12, 6 * s), (cx - s * 33, oy + 22, 6 * s), (cx - s * 36, oy + 32, 5 * s), (cx - s * 30, oy + 42, -5 * s), (cx - s * 36, oy + 52, -5 * s)), 5.4, 3.4, "trunk", 5.0, step=4.8)
        bar(f, at(cx - s * 23, oy + 4, 8), at(cx - s * 32, oy + 4, 8), 2.8, 3.0, "tusk", 4.6)
    # dogs
    ox, oy = 71.0, 64.0
    for (cx, s, nose) in ((ox + 28, 1.0, False), (ox - 34, 1.0, True)):
        shape(f, ((-22, -8), (-24, 6), (-12, 10), (8, 10), (18, 12), (22, 2), (16, -8), (-4, -6)), cx, oy, 1.0, "dog", 6.0, 3.5)
        for x, d in ((-20, -2), (-14, 1), (11, 0), (17, 2)):
            chain(f, ((cx + x, oy - 9, 0), (cx + x + d, oy - 28, 0)), 4.4, 3.6, "leg", 4.4, step=4.8)
        if nose:
            hx, hy = cx + 26, oy + 13
            chain(f, ((cx - 23, oy + 8, 0), (cx - 32, oy + 20, 0), (cx - 30, oy + 32, 0)), 4.4, 3.4, "tail", 4.0, step=4.8)
        else:
            hx, hy = cx + 24, oy + 21
            chain(f, ((cx - 22, oy + 10, 0), (cx - 26, oy + 24, 0), (cx - 18, oy + 34, 0)), 4.4, 3.4, "tail", 4.0, step=4.8)
        shape(f, ((-9, -6), (-9, 5), (-2, 9), (5, 5), (14, 2), (14, -5), (4, -8)), hx, hy, 1.1, "dog's head", 9.0, 3.0, holes=((2, 2, 2.4),))
        chain(f, ((hx - 5, hy + 7, 5), (hx - 12, hy + 3, 6), (hx - 13, hy - 6, 6)), 5.0, 4.4, "ear", 3.4, step=4.4)
    # swans
    ox, oy = -64.0, -72.0
    for s in (-1.0, 1.0):
        cx = ox + s * 34
        shape(f, m(0, s, ((-20, 0), (-18, -12), (0, -16), (16, -10), (30, 8), (22, 12), (10, 10), (0, 15), (-14, 10))), cx, oy, 1.0, "swan", 7.0, 3.7)
        chain(f, ((cx - s * 17, oy + 4, 0), (cx - s * 20, oy + 16, 0), (cx - s * 12, oy + 32, 0), (cx - s * 14, oy + 46, 0), (cx - s * 24, oy + 51, 0), (cx - s * 31, oy + 43, 0)), 6.0, 5.0, "neck", 5.0, step=5.0)
        bar(f, at(cx - s * 30, oy + 40), at(cx - s * 32.5, oy + 28), 4.4, 4.0, "bill", 4.6)
    for k in range(13):
        f.plate(at(ox - 62 + 10.4 * k, oy - 20 + 1.5 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.6), "water")
    # prairie dogs
    ox, oy = 66.0, -72.0
    for s in (-1.0, 1.0):
        cx = ox + s * 18
        shape(f, m(0, s, ((-7, -18), (-10, -2), (-7, 14), (0, 22), (8, 16), (14, -4), (12, -18))), cx, oy, 1.0, "prairie dog", 6.0, 3.5)
        shape(f, m(0, s, ((-13, -3), (-7, 5), (0, 9), (8, 6), (9, -4), (2, -8), (-8, -7))), cx - s * 3, oy + 30, 1.0, "head", 6.0, 2.9, holes=((s * -3, 2, 2.1),))
        bar(f, at(cx + s * 3, oy + 37, 6), at(cx + s * 7, oy + 34, 6), 3.0, 3.0, "small ear", 4.0)
        for y in (8, 1):
            bar(f, at(cx - s * 8, oy + y, 4), at(cx - s * 15, oy + y + 3, 4), 3.4, 3.0, "arm", 4.4)
        bar(f, at(cx - s * 12, oy - 21), at(cx + s * 12, oy - 21), 4.4, 6.0, "foot", 5.0)
        chain(f, ((cx + s * 14, oy - 18, 0), (cx + s * 28, oy - 17, 0), (cx + s * 38, oy - 10, 0)), 5.0, 4.0, "tail", 4.4, step=5.0)
    for r, w in ((0, 32), (1, 44), (2, 54)):                              # their mound, with the way in
        for k in range(9 + r):
            x = -w + 2 * w * (k + 0.5) / (9 + r)
            if r == 0 or abs(x) > 8:
                f.plate(at(ox + x, oy - 28 - 7.4 * r), NEAR, RIGHT, (6.2, 11.0, 2 * w / (9 + r) - 1.0), "mound")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HelloInFourWays": (four_hellos, "Four greetings: elephants winding trunks, dogs sniffing, swans bending their necks and prairie dogs kissing.", "Only one of these would do at work. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
