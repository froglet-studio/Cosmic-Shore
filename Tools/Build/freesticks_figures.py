#!/usr/bin/env python3
"""A crocodile and an egret."""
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


def free_sticks():
    """A crocodile fishing with sticks: side on, almost wholly under a flat sheet of water, only its long snout, its eye bump and the ridges of its back above it; across the snout lie three short sticks; an egret, long legged and long necked with a dagger bill, stands in the shallows in front and bends down with a stick across its bill."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.84 * p + RIGHT * 2.0 - UP * 2.0, n, a, tuple(0.84 * v for v in s), part)
    S = -24.0                                                            # the water's top
    for m, w in enumerate((8.0, 10.0, 10.0, 9.0, 9.0, 10.0, 12.0, 17.0, 24.0, 25.0, 24.0, 27.0, 29.0, 28.0, 25.0, 20.0, 14.0)):   # snout to back, lying in it
        f.plate(at(-6.0 + 7.0 * m, S - 0.5 * w + 7.0 + (5.0 if 7 < m < 10 else 0.0)), NEAR, RIGHT, (w, 1.1 * w, 6.6), "croc")
    for m in range(9):                                                   # its teeth, down the closed jaw
        f.plate(at(-6.0 + 6.0 * m, S - 7.6 - 0.1 * m, 9.0), NEAR, UP, (2.6, 2.6, 5.0), "tooth")
    f.plate(at(54.0, S + 17.0, 0.0), NEAR, UP, (13.0, 16.0, 9.0), "eye")
    for m in range(4):
        f.plate(at(68.0 + 9.4 * m, S + 11.6), NEAR, UP, (5.0, 6.0, 9.0), "ridge")
    for x, y, d in ((4.0, S + 13.0, 0.16), (18.0, S + 14.0, -0.2), (32.0, S + 16.0, 0.1)):   # sticks over the snout
        for m in range(5):
            f.plate(at(x - 12.0 + 6.0 * m, y + d * (6.0 * m - 12.0), 3.0 * m - 6.0), NEAR, W.unit(at(1.0, d)), (3.8, 3.8, 5.8), "stick")
    for x in range(18):                                                  # the water, broken by the crocodile
        q = -102.0 + 12.0 * x
        if q < -12.0 or q > 100.0:
            f.plate(at(q, S - 2.0), NEAR, RIGHT, (3.4, 44.0, 11.4), "water")
        f.plate(at(q, S - 46.0 + 2.0 * math.sin(q)), NEAR, RIGHT, (9.0, 40.0, 11.4), "bed")
    for a, b in ((38.0, 30.0), (86.0, 94.0)):                            # its feet on the bed
        chain(f, ((a, S - 22.0, 12.0), (b, S - 30.0, 16.0), (b - 5.0, S - 40.0, 16.0)), 8.0, 6.0, "foot", 8.0, step=6.0)
    H = 44.0                                                             # the egret
    for m, w in enumerate((9.0, 16.0, 21.0, 24.0, 24.0, 21.0, 16.0, 11.0, 7.0)):
        f.plate(at(-48.0 - 6.0 * m, H - 1.0 * m), NEAR, W.unit(at(-1.0, -0.16)), (w, 0.7 * w, 5.8), "egret")
    chain(f, ((-48.0, H + 9.0), (-42.0, H + 19.0), (-33.0, H + 27.0), (-22.0, H + 26.0), (-16.0, H + 17.0), (-17.0, H + 5.0)), 6.4, 5.4, "neck", 6.4, step=6.0)
    f.plate(at(-16.4, H - 3.0), NEAR, W.unit(at(0.3, -1.0)), (10.0, 9.0, 11.0), "head")
    for m, w in enumerate((5.8, 4.8, 3.8)):
        f.plate(at(-12.6 + 2.2 * m, H - 13.0 - 7.0 * m), NEAR, W.unit(at(0.3, -1.0)), (w, w, 6.8), "bill")
    for g in (-1.0, 1.0):
        for m in range(2):
            f.plate(at(-6.6 + g * (5.0 + 6.4 * m), H - 31.0 + 1.4 * g * m), NEAR, W.unit(at(1.0, 0.16)), (4.0, 4.0, 6.0), "stick")
    for a, b in ((-66.0, -60.0), (-74.0, -80.0)):
        chain(f, ((a, H - 13.0), (b, S + 24.0), (a, S - 40.0)), 3.6, 3.4, "leg", 3.6, step=6.4)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FreeSticks": (free_sticks, "A crocodile with sticks on its snout, and an egret come to fetch one for its nest.", "Nesting season. Sticks are scarce. There is a very good offer by the water. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
