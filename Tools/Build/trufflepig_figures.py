#!/usr/bin/env python3
"""A pig and two truffles."""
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


def finders_keepers():
    """A pig hunting truffles: a stout pig side on with its flat snout down to the grass at the foot of an oak; the ground is cut right through, and in the gap under the pig's snout hang two knobbly truffles on the tree's roots against the dark; two short wavy lines rise from the truffles to the snout for the smell."""
    f = Figure()
    G = -68.0
    for a, lo, hi in ((-20.0, 6.0, 38.0), (-12.0, 2.0, 43.0), (-4.0, 0.0, 45.0), (4.0, -1.0, 46.0), (12.0, -1.0, 46.0), (20.0, 0.0, 45.0), (28.0, 2.0, 43.0), (36.0, 5.0, 38.0), (44.0, 11.0, 31.0)):
        f.plate(at(22.0 + a, G + 16.0 + (lo + hi) / 2), NEAR, UP, (7.4, 32.0, hi - lo), "pig")
    d = W.unit(at(-1.0, -0.62))                                          # the head, held low
    n = W.unit(at(-0.62, 1.0))
    for m, h in enumerate((36.0, 35.0, 30.0, 23.0, 17.0)):
        f.plate(at(-4.0, G + 36.0) + d * (6.0 + 7.4 * m), NEAR, n, (7.0, 27.0, h), "head")
    f.plate(at(-4.0, G + 36.0) + d * 42.8, NEAR, n, (6.0, 22.0, 25.0), "snout")
    f.plate(at(-4.0, G + 36.0) + d * 20.0 + n * 8.0 + NEAR * 15.0, NEAR, UP, (5.4, 3.6, 5.4), "eye")
    for z in (-14.0, 15.0):
        for m, w in enumerate((15.0, 13.0, 7.0)):
            f.plate(at(-6.0 - 5.0 * m, G + 58.0 - 5.0 * m, z), NEAR, W.unit(at(-0.8, -0.8)), (w, 4.0, 7.4), "ear")
    for x, z in ((4.0, 9.0), (54.0, 9.0), (12.0, -9.0), (62.0, -9.0)):
        for m in range(3):
            f.plate(at(x, G + 15.0 - 7.0 * m, z), NEAR, UP, (11.0 - 1.4 * m, 11.0 - 1.4 * m, 6.7), "leg")
    chain(f, ((69.0, G + 42.0), (77.0, G + 46.0), (80.0, G + 56.0), (72.0, G + 59.0), (70.0, G + 50.0), (79.0, G + 48.0)), 4.6, 3.4, "tail", 4.6, step=6.0)
    for m in range(9):                                                   # the grass, whole, and the ground, cut open under the snout
        x = -80.0 + 20.0 * m
        f.plate(at(x, G - 5.0), UP, NEAR, (19.4, 6.0, 40.0), "grass")
        for q in range(3):
            if x in (-60.0, -40.0, -20.0) and q < 2:
                continue
            f.plate(at(x, G - 15.0 - 13.6 * q), NEAR, UP, (19.4, 32.0, 13.0), "soil")
    for x, y, r in ((-50.0, G - 21.0, 8.0), (-28.0, G - 21.0, 6.5)):
        for m, w in enumerate((0.7, 1.0, 0.95, 0.6)):
            f.plate(at(x + 0.12 * r * (-1) ** m, y + r * (0.5 * m - 0.75), 6.0), NEAR, UP, (2.0 * r * w, 14.0, 0.47 * r), "truffle")
    for m, (w, h) in enumerate(((30.0, 9.0), (24.0, 13.0), (21.0, 13.0), (20.0, 13.0), (20.0, 13.0), (20.0, 13.0), (20.0, 13.0), (20.0, 13.0))):   # the oak
        f.plate(at(-76.0, G + 3.0 + 13.0 * m), NEAR, UP, (w, 0.9 * w, h * 0.95), "trunk")
    for x, y, w, h in ((-76.0, G + 104.0, 34.0, 15.0), (-62.0, G + 119.0, 66.0, 15.0), (-56.0, G + 134.0, 82.0, 15.0), (-60.0, G + 149.0, 64.0, 15.0)):
        n = max(2, round(w / 17.0))
        for m in range(n):
            f.plate(at(x + w * ((m + 0.5) / n - 0.5), y, 3.0 * (m % 2)), NEAR, UP, (w / n * 0.96, 30.0, h * 0.95), "crown")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FindersNotKeepers": (finders_keepers, "A pig sniffing out truffles under an oak.", "It finds them. Somebody else has the omelette. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
