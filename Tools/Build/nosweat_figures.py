#!/usr/bin/env python3
"""A pig in the mud."""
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


def no_sweat():
    """Why a pig rolls in mud: a small sun with short rays high at the left; under it a stout pig side on lying in a round puddle, its legs gone under, with a flat snout, a big flopped ear, a grin and a curled tail; lumps of mud sit on its back and splashes of mud stand up round the puddle's rim."""
    f = Figure()
    S = at(-26.0, 41.0)
    for m, w in enumerate((18.0, 30.0, 34.0, 30.0, 18.0)):
        f.plate(S + UP * (7.0 * m - 14.0), NEAR, UP, (w, 8.0, 6.7), "sun")
    for q in range(12):
        a = TAU * q / 12
        u = at(math.cos(a), math.sin(a))
        f.plate(S + u * (25.0 if q % 2 else 27.0), NEAR, u, (5.0, 5.0, 9.0 if q % 2 else 13.0), "ray")
    for a, lo, hi in ((-14.0, -60.0, -9.0), (-6.0, -60.0, -7.0), (2.0, -60.0, -6.0), (10.0, -60.0, -6.0), (18.0, -60.0, -7.0), (26.0, -60.0, -8.0), (34.0, -60.0, -10.0), (42.0, -59.0, -13.0), (50.0, -57.0, -18.0), (58.0, -53.0, -25.0)):
        f.plate(at(6.0 + a, (max(lo, -52.0) + hi) / 2 - 6.0), NEAR, UP, (7.4, 42.0 if -14 <= a <= 42 else 34.0, hi - max(lo, -52.0)), "pig")
    for m, (w, h) in enumerate(((36.0, 11.0), (40.0, 11.0), (38.0, 11.0), (30.0, 9.0))):    # the head, chin on the mud
        f.plate(at(-33.0 + 1.6 * m, -50.0 + 10.6 * m), NEAR, UP, (w, 34.0, h - 0.4), "head")
    for m in range(2):
        f.plate(at(-56.0 - 5.8 * m, -38.0), NEAR, UP, (5.7, 22.0 - 2.0 * m, 17.0 + 2.0 * m), "snout")
    for y in (-34.0, -41.0):
        f.plate(at(-66.0, y), RIGHT, UP, (4.0, 2.6, 4.0), "nostril")
    f.plate(at(-41.0, -29.0, 19.0), NEAR, UP, (5.6, 3.6, 5.6), "eye")
    for z in (-15.0, 18.0):
        for m, w in enumerate((16.0, 14.0, 8.0)):
            f.plate(at(-19.0 - 4.0 * m, -10.0 - 6.4 * m, z + (3.0 if z > 0 else -3.0)), NEAR, W.unit(at(-0.7, -1.0)), (w, 4.0, 7.4), "ear")
    chain(f, ((66.0, -28.0), (74.0, -24.0), (78.0, -14.0), (70.0, -10.0), (68.0, -19.0), (78.0, -22.0)), 4.6, 3.4, "tail", 4.6, step=6.0)
    for r, n in ((22.0, 7), (50.0, 14), (78.0, 20)):                     # the puddle
        for q in range(n):
            a = TAU * (q + 0.5) / n
            u = RIGHT * math.cos(a) + NEAR * 0.5 * math.sin(a)
            f.plate(at(4.0, -66.0) + u * r, UP, W.unit(u), (2 * r * math.tan(math.pi / n) * 0.96, 4.0, 27.0), "mud")
    for q in range(12):                                                   # splashes
        a = TAU * (q + 0.3) / 12
        u = RIGHT * math.cos(a) + NEAR * 0.5 * math.sin(a)
        h = 7.0 + 4.0 * (q % 3)
        f.plate(at(4.0, -62.0 + 0.5 * h) + u * 74.0, W.unit(u), UP, (6.0, 5.0, h), "splash")
        if q % 3 == 2 and math.sin(a) < 0.5:
            f.plate(at(4.0, -36.0) + u * 78.0, NEAR, UP, (5.0, 5.0, 5.0), "splash")
    for x, w in ((14.0, 18.0), (36.0, 14.0)):
        f.plate(at(x, -9.0), UP, RIGHT, (30.0, 5.0, w), "blob")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoSweat": (no_sweat, "A pig lying in a mud puddle under a hot sun.", "It cannot sweat, so it bought a coat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
