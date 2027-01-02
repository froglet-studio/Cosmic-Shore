#!/usr/bin/env python3
"""Four yawns: a hippopotamus, a lion, a horse and a cat, each with its own teeth."""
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




def not_even_tired(seed=0):
    """Four yawns, two above two, heads side on with the mouth wide open: a hippopotamus with great blunt tusks; a lion
    with its mane and four long teeth; a horse, lips curled off a row of flat teeth; and a cat, small and all fangs."""
    f = Figure()

    def teeth(p, q, n, L, d, w=3.0, part="tooth"):
        for i in range(n):
            t = i / max(1, n - 1)
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            bar(f, at(x, y, 4), at(x + L * math.cos(d), y + L * math.sin(d), 4), w, 4.0, part, 4.8)
    # hippo
    ox, oy = -58.0, 44.0
    shape(f, ((-40, -16), (-42, 10), (-30, 24), (-14, 28), (4, 44), (26, 50), (38, 42), (34, 32), (14, 22), (-4, 4), (-6, -4), (4, -14), (26, -20), (38, -22), (36, -34), (14, -36), (-14, -30)), ox, oy, 1.0, "hippopotamus", 10.0, 3.9, holes=((-8, 22, 3.0),))
    orb(f, ox - 24, oy + 31, 3.0, 5.0, "ear")
    orb(f, ox + 32, oy + 54, 3.0, 3.6, "nostril")
    teeth((ox + 22, oy - 17), (ox + 33, oy - 19), 2, 19, 1.45, 5.4, "great tusk")
    teeth((ox + 18, oy + 21), (ox + 29, oy + 27), 2, 11, -1.35, 4.4, "tusk")
    # lion
    ox, oy = 58.0, 44.0
    shape(f, ((-10, -8), (-12, 10), (0, 26), (14, 34), (28, 34), (34, 26), (28, 20), (14, 14), (4, 2), (6, -8), (18, -14), (26, -17), (24, -26), (8, -26), (-6, -20)), ox, oy, 1.0, "lion", 9.0, 3.5, holes=((8, 23, 2.6),))
    for i in range(13):
        a = 1.05 + (4.95 - 1.05) * i / 12
        c = at(ox - 2, oy + 3)
        u = at(math.cos(a), math.sin(a))
        v = at(math.cos(a + 0.12), math.sin(a + 0.12))
        bar(f, c + u * 23, c + v * (47 if i % 2 else 41), 7.0, 6.0, "mane", 5.4)
    teeth((ox + 21, oy + 16), (ox + 27, oy + 19), 2, 13, -1.35, 3.6, "fang")
    teeth((ox + 18, oy - 12), (ox + 24, oy - 14), 2, 11, 1.4, 3.6, "fang")
    # horse
    ox, oy = -54.0, -58.0
    shape(f, ((-40, -40), (-34, -10), (-20, 16), (-8, 26), (6, 28), (28, 26), (40, 22), (40, 14), (24, 12), (6, 6), (0, -2), (4, -10), (20, -20), (28, -26), (22, -34), (8, -30), (-6, -20), (-14, -40)), ox, oy, 1.0, "horse", 8.0, 3.6, holes=((4, 20, 2.6),))
    for x in (-14, -8):
        bar(f, at(ox + x, oy + 27), at(ox + x - 7, oy + 41), 5.0, 4.0, "ear", 5.0)
    for i in range(6):
        t = i / 5
        bar(f, at(ox - 40 + 24 * t, oy - 26 + 44 * t), at(ox - 52 + 24 * t, oy - 20 + 46 * t), 5.0, 3.4, "mane", 5.0)
    teeth((ox + 22, oy + 9), (ox + 38, oy + 12), 4, 8, -1.45, 4.0, "flat tooth")
    teeth((ox + 12, oy - 13), (ox + 24, oy - 20), 4, 8, 1.05, 4.0, "flat tooth")
    # cat
    ox, oy = 48.0, -62.0
    shape(f, ((-28, -34), (-30, -12), (-20, 6), (-12, 16), (-8, 34), (4, 24), (16, 26), (28, 20), (26, 12), (12, 8), (4, 0), (4, -8), (12, -16), (20, -20), (16, -28), (2, -26), (-8, -34)), ox, oy, 1.0, "cat", 8.0, 3.4, holes=((9, 18, 2.3),))
    bar(f, at(ox - 17, oy + 13), at(ox - 26, oy + 30), 8.0, 4.0, "ear", 5.0)
    teeth((ox + 18, oy + 9), (ox + 23, oy + 10), 2, 9, -1.4, 2.6, "fang")
    teeth((ox + 12, oy - 14), (ox + 17, oy - 17), 2, 7, 1.3, 2.6, "fang")
    chain(f, ((ox + 5, oy - 6, 3), (ox + 13, oy - 11, 3), (ox + 24, oy - 17, 3), (ox + 30, oy - 24, 3)), 4.0, 3.0, "tongue", 6.0, step=4.4)
    for d in (0.25, 0.0, -0.25):
        bar(f, at(ox + 28, oy + 17), at(ox + 28, oy + 17) + at(math.cos(d), math.sin(d)) * 20, 1.5, 1.8, "whisker", 5.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotEvenTired": (not_even_tired, "Four yawns: a hippopotamus, a lion, a horse and a cat, each with its own teeth.", "You will be next. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
