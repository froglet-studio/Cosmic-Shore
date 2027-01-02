#!/usr/bin/env python3
"""Four shore birds whose bills reach four different depths of mud."""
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


def each_its_own_depth(seed=0):
    """Four shore birds feeding side by side on one mud flat, the mud cut open below them: a small plover with a stub of
    a bill picking off the top, a sandpiper with a short one just under it, a godwit with a long straight bill half
    way down, and a curlew whose great down-curved bill goes to the bottom of a deep burrow; at the end of each
    bill what it finds there, a snail, a shrimp, a clam and a worm."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p + RIGHT * 7.0 + UP * 2.0, n, a, tuple(0.86 * v for v in s), part)
    holes = []
    base = ((-26, 6), (-14, 12), (0, 14), (11, 12), (17, 14), (24, 13), (29, 7), (28, 0), (23, -5), (17, -4), (12, -2), (6, -8), (-6, -10), (-18, -4))
    birds = ((-82.0, 26.0, 0.62, 12.0, 0.0), (-50.0, 34.0, 0.78, 26.0, 0.0), (-6.0, 48.0, 1.0, 62.0, 0.0), (46.0, 58.0, 1.14, 96.0, 1.0))
    for n, (x, y, k, bill, bend) in enumerate(birds):
        shape(f, base, x, y, k, "bird", 7.0, 3.3, holes=((23, 6, 3.4 / k if k < 0.9 else 3.4),))
        f.plate(at(x + 23 * k, y + 6 * k, 4.0), NEAR, UP, (2.4, 2.4, 2.4), "eye")
        for h, z in ((-3.0, 4.0), (4.0, -4.0)):
            chain(f, ((x + h * k, y - 8 * k, z), (x + (h - 3) * k, 0.5 * (y - 8 * k) + 5.0, z), (x + h * k, 10.0, z)), 3.0, 2.6, "leg", 3.0, step=5.0)
        a, b = (x + 25 * k, y - 3 * k), (x + 25 * k, y - 3 * k - bill)
        if bend:
            pts = tuple((a[0] + 20.0 * math.sin(0.5 * math.pi * q) * q ** 0.5 - 22.0 * q ** 3, a[1] - bill * q, 6.0) for q in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0))
        else:
            pts = ((*a, 6.0), (a[0] + 2.0, 0.5 * (a[1] + b[1]), 6.0), (*b, 6.0))
        holes += [(p[0], p[1]) for p in pts] + [(pts[-1][0] + d, pts[-1][1] - 5.0) for d in (-10.0, 0.0, 10.0, 18.0)][: 4 if n > 1 else 2]
        holes += [(0.5 * (p[0] + q[0]), 0.5 * (p[1] + q[1])) for p, q in zip(pts, pts[1:])]
        chain(f, pts, 4.4, 2.6, "bill", 4.0, step=4.6)
        X, Y = pts[-1][0], pts[-1][1]
        if n == 0:
            orb(f, X + 3.0, Y - 5.0, 6.0, 4.0, "snail", 2.4)
        elif n == 1:
            chain(f, ((X - 6, Y - 6, 6), (X + 1, Y - 3, 6), (X + 7, Y - 7, 6)), 4.4, 3.0, "shrimp", 3.4, step=3.8)
        elif n == 2:
            for h in (-1.0, 1.0):
                chain(f, ((X - 8, Y - 6, 6), (X, Y - 6 + 5 * h, 6), (X + 8, Y - 6, 6)), 4.0, 4.0, "clam", 6.0, step=4.4)
        else:
            chain(f, ((X - 14, Y + 2, 6), (X - 8, Y - 5, 6), (X, Y - 2, 6), (X + 7, Y - 7, 6), (X + 15, Y - 3, 6), (X + 22, Y - 8, 6)), 4.8, 4.0, "worm", 5.0, step=4.0)
    for i in range(26):                                                   # the mud, cut: open in front so the bills show
        x = -98.0 + 7.8 * i
        f.plate(at(x, 5.0, -13.0), UP, RIGHT, (26.0, 5.0, 7.2), "mud")
        for j in range(10):
            if min(math.hypot(x - u, -2.0 - 8.0 * j - v) for u, v in holes) < 13.0:
                continue
            f.plate(at(x, -2.0 - 8.0 * j, -12.0), NEAR, RIGHT, (7.2, 14.0, 7.2), "mud")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EachItsOwnDepth": (each_its_own_depth, "Four shore birds whose bills reach four different depths of mud.", "Same beach, same hour, and nobody has to argue. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
