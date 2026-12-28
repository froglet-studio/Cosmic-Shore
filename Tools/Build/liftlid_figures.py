#!/usr/bin/env python3
"""Three mushrooms cut in half to show what is under the cap: gills, a sponge of tubes, and hanging teeth."""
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




def lift_the_lid(seed=0):
    """What is under a mushroom's cap, in three mushrooms cut in half side by side: thin upright gills like the pages of a
    book; a thick sponge of fine tubes; and a hedge of hanging teeth."""
    f = Figure()

    def cap(ox, w, h, base):
        pts = [(w * math.cos(math.pi * i / 14), base + h * math.sin(math.pi * i / 14) ** 0.85) for i in range(15)]
        shape(f, pts, ox, 0, 1.0, "cap", 8.0, 3.8)

    def stem(ox, w, top):
        for x in (-1.0, 0.0, 1.0):
            bar(f, at(ox + x * w * 0.62, -118), at(ox + x * w * 0.5, top), w * 0.56, 7.0, "stem", 6.2)
        for s in (-1.0, 1.0):
            chain(f, ((ox + s * w, -118, 0), (ox + s * (w + 8), -126, 0), (ox + s * (w + 20), -129, 0)), 3.0, 2.0, "thread in the ground", 3.0, step=5.0)
    # gills
    ox = -76.0
    cap(ox, 34, 30, 40)
    stem(ox, 6.0, 35)
    for i in range(17):
        x = -33.6 + 4.2 * i
        L = 15 * math.sqrt(max(0.12, 1 - (x / 36.0) ** 2))
        if abs(x) > 7:
            bar(f, at(ox + x, 36), at(ox + x, 36 - L), 1.7, 16.0, "thin gill", 7.0)
    # tubes
    ox = 0.0
    cap(ox, 34, 26, 46)
    stem(ox, 11.5, -11)
    holes = tuple((x, y, 1.9) for i, x in enumerate(range(-30, 31, 6)) for y in (22, 28, 34, 40))
    for i in range(13):
        x = -33 + 5.5 * i
        top, bot = 42.0, 16.0 + 0.008 * x * x
        for k in range(5):
            y = bot + (top - bot) * (k + 0.5) / 5
            if (k + i) % 2 == 0:
                f.plate(at(ox + x, y), NEAR, UP, (5.0, 14.0, (top - bot) / 5 * 0.95), "wall between the tubes")
    # teeth
    ox = 76.0
    cap(ox, 34, 30, 40)
    stem(ox, 6.5, 35)
    for i in range(8):
        x = -32 + 9.14 * i
        L = 44 * math.sqrt(max(0.1, 1 - (x / 42.0) ** 2))
        if abs(x) > 8:
            chain(f, ((ox + x, 36, 0), (ox + x, 36 - L, 0)), 6.4, 1.4, "long hanging tooth", 5.0, step=5.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LiftTheLid": (lift_the_lid, "Three mushrooms cut in half to show what is under the cap: gills, a sponge of tubes, and hanging teeth.", "Always look underneath. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
