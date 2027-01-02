#!/usr/bin/env python3
"""Where a spring comes from."""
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


def out_at_the_bottom():
    """Where a spring comes from: a hill cut open, rain falling on its top from a small cloud, the drops going down through loose ground, a layer beneath filled with water to a level line, a hard layer under that, and low on the hillside at the right, where the hard layer comes out, water running from the hill into a pool; a tree stands on the top with its roots going down to the water."""
    f = Figure()
    def top(x):                                                          # the hill's own line
        return 40.0 * math.exp(-((x + 56.0) / 34.0) ** 2) - 24.0 - 0.14 * max(0.0, x)
    def level(x):                                                        # the water under it
        return -40.0 + 9.0 * math.exp(-((x + 50.0) / 50.0) ** 2) - 0.08 * max(0.0, x)
    for i in range(24):
        x = -96.0 + 7.6 * i
        if x > 56.0:
            break
        f.plate(at(x, top(x)), W.unit(at(-0.010 * (top(x + 1) - top(x - 1)) * 50.0, 1.0)), W.unit(at(2.0, top(x + 1) - top(x - 1))), (24.0, 6.0, 7.9), "turf")
        if True:
            y = top(x) - 9.0
            j = 0
            while y > level(x) + 6.0:
                if (i + j) % 2 == 0:
                    f.plate(at(x, y), NEAR, W.unit(at(1.0, 0.4 * (-1) ** j)), (3.6, 6.0, 4.4), "stone")
                y -= 8.0; j += 1
        for k in range(3):                                               # water, close and level
            f.plate(at(x, level(x) - 3.0 - 7.2 * k), NEAR, RIGHT, (6.6, 10.0, 7.1), "water")
    for i in range(17):                                                  # the hard floor
        f.plate(at(-95.0 + 9.0 * i, -70.0 - 0.05 * max(0, i - 10) * 9.0), UP, RIGHT, (26.0, 7.0, 8.5), "clay")
    chain(f, ((-56.0, 18.0, 0.0), (-56.0, 40.0, 0.0)), 7.0, 5.0, "trunk", 7.0, 6.0)      # one tree on the top
    puffs(f, -56.0, 50.0, 0.0, 13.0, "crown", 6.2)
    for g in (-1.0, 1.0):                                                # its roots go down for the water
        chain(f, ((-56.0 + 2.0 * g, 10.0, 0.0), (-56.0 + 9.0 * g, -8.0, 0.0), (-56.0 + 12.0 * g, -26.0, 0.0)), 4.0, 2.4, "root", 4.0, 6.0)
    for x, y, q in ((-20.0, 88.0, 11.0), (0.0, 94.0, 16.0), (22.0, 91.0, 14.0), (40.0, 87.0, 9.0)):
        puffs(f, x, y, 0.0, q, "cloud", 6.4)
    for i in range(9):
        for j in range(3):
            x = -20.0 + 7.4 * i - 5.0 * j
            f.plate(at(x, 66.0 - 15.0 * j - 3.0 * (i % 2)), NEAR, W.unit(at(-0.3, -1.0)), (2.4, 3.0, 7.0), "rain")
    for z in (-7.0, 7.0):                                                # out it comes, in a long bow
        for i in range(8):
            f.plate(at(58.0 + 4.0 * i, -44.0 - 0.72 * i * i, z), NEAR, W.unit(at(4.0, -1.44 * i - 0.7)), (8.0, 9.0, 6.6), "spring")
    for i in range(6):                                                   # and runs off
        f.plate(at(62.0 + 6.4 * i, -86.0), UP, RIGHT, (30.0, 4.6, 6.0), "pool")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OutAtTheBottom": (out_at_the_bottom, "A hill cut open: rain sinking in, a tree drinking, and the spring where the water comes out.", "It rained here before you were born. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
