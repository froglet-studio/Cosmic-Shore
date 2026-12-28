#!/usr/bin/env python3
"""A cow and her calf."""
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


def second_helping():
    """A cow with her calf at the udder: the cow side on, a long square body, straight legs, short horns, her head turned down to the grass; the small calf standing under her flank from the right, its neck stretched up and its muzzle at the udder, its tail up."""
    f = Figure()
    def beast(x, y, k, g, z, calf):
        """A cow (or a calf) side on, facing g."""
        def p(a, b, c=0.0):
            return at(x + g * k * a, y + k * b, z + k * c)
        for a, lo, hi in ((-32.0, 30.0, 50.0), (-26.0, 26.0, 53.0), (-20.0, 25.0, 54.0), (-14.0, 24.0, 54.0), (-8.0, 23.0, 54.0), (-2.0, 23.0, 54.0), (4.0, 23.0, 54.0), (10.0, 23.0, 54.5), (16.0, 24.0, 55.0), (22.0, 27.0, 54.0)):
            f.plate(p(a, (lo + hi) / 2), NEAR, UP, (5.8 * k, (15.0 if calf else 20.0) * k, (hi - lo) * k), "cow")
        for a, c in ((-28.0, 7.0), (-21.0, -7.0), (14.0, -7.0), (21.0, 7.0)):
            for lo, hi, w in ((14.0, 27.0, 7.0), (2.4, 13.4, 5.0)):
                f.plate(p(a, (lo + hi) / 2, c), NEAR, UP, (w * k, 6.4 * k, (hi - lo) * k), "leg")
            f.plate(p(a + 0.8, 1.0, c), NEAR, UP, (6.4 * k, 7.0 * k, 2.4 * k), "hoof")
        return p
    Y = -96.0
    p = beast(-14.0, Y, 1.42, -1.0, -6.0, False)                          # the mother, facing left
    for a, lo, hi in ((27.6, 27.0, 51.0), (32.4, 25.0, 46.0), (37.0, 23.0, 40.0)):
        f.plate(p(a, (lo + hi) / 2), NEAR, UP, (6.4, 22.0, (hi - lo) * 1.42), "neck")
    for m, w in enumerate((13.0, 13.4, 12.0, 9.6, 9.0)):
        q = p(43.4 + 1.7 * m, 27.0 - 4.4 * m)
        f.plate(q, NEAR, W.unit(at(-0.35, -1.0)), (w * 1.42, 14.0, 6.2), "head")
    f.plate(p(46.0, 23.6, 7.4), NEAR, UP, (3.6, 2.6, 3.6), "eye")
    for c in (6.0, -6.0):
        h = p(43.0, 33.0, c)
        chain(f, ((h[0], h[1]), (h[0] - 13.0, h[1] + 7.0), (h[0] - 16.0, h[1] + 21.0)), 7.0, 3.4, "horn", 6.0, step=5.0, z=-6.0 + 2.0 * c)
        f.plate(p(38.0, 31.0, c * 1.9), NEAR, W.unit(at(1.0, -0.2)), (6.0, 3.0, 11.0), "ear")
    chain(f, [tuple(p(a, b)[:2]) for a, b in ((-35.0, 51.0), (-42.0, 60.0), (-51.0, 63.0), (-57.0, 55.0), (-58.0, 48.0))], 3.4, 3.4, "tail", 3.4, step=7.0, z=-6.0)
    f.plate(p(-58.0, 41.0), NEAR, UP, (8.0, 6.0, 15.0), "tail")
    for m, w in enumerate((15.0, 12.0)):                                 # the udder
        f.plate(p(-11.0, 20.6 - 4.6 * m, 4.0), NEAR, UP, (w * 1.42, 15.0, 6.2), "udder")
    for a in (-15.0, -9.0):
        f.plate(p(a, 11.0, 5.0), NEAR, UP, (3.4, 3.4, 6.4), "udder")
    q = beast(48.0, Y, 0.80, -1.0, 27.0, True)                            # the calf, coming in from the right
    chain(f, [tuple(q(a, b)[:2]) for a, b in ((24.0, 46.0), (33.0, 40.0), (38.0, 33.0))], 13.0, 10.0, "calf", 11.0, step=5.0, z=27.0)
    for m, w in enumerate((9.6, 10.0, 8.6, 7.0)):
        f.plate(q(40.0 + 4.4 * m, 30.0 - 1.0 * m), NEAR, RIGHT, (w, 9.0, 3.4), "calf")
    f.plate(q(42.0, 32.0, 7.0), NEAR, UP, (2.8, 2.4, 2.8), "eye")
    f.plate(q(36.0, 40.0, 5.0), NEAR, W.unit(at(1.0, 0.5)), (4.6, 2.6, 8.6), "ear")
    chain(f, [tuple(q(a, b)[:2]) for a, b in ((-34.0, 47.0), (-39.0, 40.0), (-40.0, 20.0))], 3.0, 3.6, "tail", 3.0, step=5.0, z=27.0)
    for i in range(14):
        f.plate(at(-90.0 + 13.6 * i, Y - 4.0 + 1.4 * math.sin(1.7 * i), 6.0), UP, RIGHT, (62.0, 5.0, 13.0), "ground")
    for i in range(7):
        x = -92.0 + 6.0 * i
        f.plate(at(x, Y + 5.0 + 1.5 * (i % 2), 10.0), NEAR, W.unit(at(0.3 * math.sin(2.0 * i), 1.0)), (2.6, 2.4, 13.0), "grass")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SecondHelping": (second_helping, "A cow grazing with her calf at the udder.", "Grass goes in at one end of this. Ask the small one what comes out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
