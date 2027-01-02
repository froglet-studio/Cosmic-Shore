#!/usr/bin/env python3
"""A vulture and an ostrich egg."""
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


def egg_opener():
    """An Egyptian vulture breaking an ostrich egg with a stone: the bird stands side on at the left on two stout legs, body leaning forward, shaggy ruff, bare face with a thin hooked bill thrown up, a rounded stone held in the bill tip; before its feet a big egg lies on the sand with a crack running over it and one piece of shell gone; two more stones lie beside it, already thrown."""
    f = Figure()
    G = -84.0
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p, n, a, tuple(0.9 * v for v in s), part)
    for m in range(17):
        f.plate(at(-93.0 + 11.0 * m, G - 6.0 + 1.6 * math.sin(1.1 * m)), NEAR, RIGHT, (9.0, 40.0, 10.4), "sand")
    d = W.unit(at(1.0, 0.62))                                            # the bird, tail low, breast high
    o = at(-84.0, -40.0)
    for m, w in enumerate((8.0, 10.0, 12.0, 13.0, 20.0, 29.0, 36.0, 40.0, 41.0, 38.0, 31.0)):
        f.plate(o + d * (6.6 * m), NEAR, d, (w, 0.7 * w, 6.3), "vulture")
    e = W.unit(np.cross(d, NEAR))
    if float(e @ UP) > 0.0:
        e = -e
    for m in range(9):                                                   # the folded wing, long points past the tail
        f.plate(o + d * (6.6 * m - 2.0) + e * (2.0 - 0.6 * m) + NEAR * (15.0 + 0.6 * m), NEAR, W.unit(d + e * 0.12), (6.0 + 2.2 * m, 4.0, 6.2), "wing")
    N = o + d * 70.0
    for m, w in enumerate((27.0, 25.0, 21.0, 17.0)):                     # ruff and neck, going up
        f.plate(N + at(3.0 + 1.2 * m, 5.0 + 6.4 * m), NEAR, W.unit(at(0.25, 1.0)), (w, 0.7 * w, 6.0), "ruff")
    for g in (-1.0, 1.0):
        for m in range(3):
            f.plate(N + at(g * (15.0 - 2.0 * m) + 2.0, 8.0 + 9.0 * m), NEAR, W.unit(at(g * 1.0, 0.7)), (3.6, 4.0, 7.0), "ruff")
    H = N + at(12.0, 35.0)
    for m, w in enumerate((13.0, 16.0, 15.0, 11.0)):
        f.plate(H + at(-4.0 + 5.4 * m, 0.4 * m), NEAR, W.unit(at(1.0, 0.1)), (w, 11.0, 5.2), "face")
    f.plate(H + at(4.0, 3.0, 8.0), NEAR, UP, (5.0, 4.0, 5.0), "eye")
    for m, (x, y, t, w) in enumerate(((17.0, 2.6, 0.1, 7.0), (23.0, 2.6, -0.1, 6.0), (28.4, 0.6, -0.7, 5.0))):
        f.plate(H + at(x, y), NEAR, W.unit(at(1.0, t)), (w, 5.0, 5.8), "bill")
    f.plate(H + at(20.0, -4.0), NEAR, W.unit(at(1.0, -0.2)), (3.6, 4.6, 9.0), "bill")
    S = H + at(32.0, -9.0)
    for m, w in enumerate((10.0, 15.0, 15.0, 10.0)):                     # the stone
        f.plate(S + UP * (4.2 * (1.5 - m)), NEAR, UP, (w, w, 4.0), "stone")
    for x, y in ((-52.0, -30.0), (-38.0, -24.0)):
        chain(f, ((x, y - 6.0), (x + 7.0, y - 22.0), (x + 4.0, G + 2.0)), 9.0, 5.6, "leg", 7.0, step=6.4)
        for a in (-1.0, 0.2, 1.4):
            f.plate(at(x + 4.0 + 6.0 * a, G + 2.0, 6.0), NEAR, RIGHT, (4.0, 4.0, 5.8), "toe")
    E = at(36.0, G + 33.0)                                               # the egg
    for m in range(17):
        q = (m - 8.0) / 8.6
        w = (48.0 - 5.0 * q) * math.sqrt(1.0 - q * q)
        if 9 <= m <= 12:                                                 # a hole broken in the near side, high up
            for s, k in ((-1.0, 0.26 + 0.05 * (m % 2)), (1.0, 0.3 - 0.06 * (m % 2))):
                f.plate(E + at(s * 0.5 * w * (1.0 - k), 4.0 * (m - 8)), NEAR, UP, (k * w, 0.8 * w, 3.8), "egg")
        else:
            f.plate(E + UP * (4.0 * (m - 8)), NEAR, UP, (w, 0.86 * w, 3.8), "egg")
    chain(f, ((32.0, G + 36.0), (40.0, G + 29.0), (33.0, G + 22.0), (42.0, G + 14.0)), 3.4, 3.0, "crack", 3.0, step=5.0, z=25.0)
    for x, y in ((74.0, G + 6.0), (89.0, G + 5.0)):
        for m, w in enumerate((9.0, 13.0, 11.0)):
            f.plate(at(x, y + 3.8 * (1 - m), 6.0), NEAR, UP, (w, w, 3.6), "stone")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EggOpener": (egg_opener, "An Egyptian vulture throwing a stone at an ostrich egg.", "The shell is thick and the bill is thin. There are plenty of stones. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
