#!/usr/bin/env python3
"""A raven pulling the tail of a wolf that is eating."""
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


def pulls_the_tail(seed=0):
    """A raven pulling a wolf's tail: the wolf side on, facing left with its head down over a big bone, its tail
    stretched out behind it; at the right the raven braced on both feet, leaning back, wings half open, the tip of the
    tail in its heavy bill."""
    f = Figure()
    wolf = ((-58, -14), (-52, -4), (-42, 3), (-38, 12), (-33, 4), (-27, 8), (-14, 11), (0, 10), (14, 11), (25, 8), (34, 2), (48, 0), (62, -6), (70, -12), (60, -15), (46, -12), (32, -8), (28, -16), (26, -28), (27, -40), (19, -40), (18, -28), (13, -16), (4, -10), (-8, -11), (-13, -15), (-14, -27), (-13, -40), (-21, -40), (-22, -27), (-24, -14), (-30, -8), (-40, -12), (-50, -18))
    shape(f, wolf, -14.0, 22.0, 1.42, "wolf", 7.0, 4.0, holes=((-46, -5, 4.2),))
    f.plate(at(-14.0 - 46.0 * 1.42, 22.0 - 5.0 * 1.42, 4.0), NEAR, UP, (3.0, 3.0, 3.0), "eye")
    for x, dx in ((-12.0, -5.0), (30.0, 6.0)):
        chain(f, ((x, 8, -10), (x + dx, -14, -10), (x + 2 * dx, -35, -10)), 11.0, 7.0, "far leg", 6.0, step=5.0)
    raven = ((-30, 5), (-18, 14), (-8, 18), (3, 14), (12, 4), (24, -8), (40, -24), (36, -29), (22, -22), (10, -24), (-2, -18), (-8, -8), (-14, 2), (-28, 1))
    shape(f, raven, 112.0, 4.0, 0.98, "raven", 8.0, 3.8, holes=((-8, 9.5, 3.8),))
    shape(f, ((0, 0), (8, 14), (22, 30), (34, 34), (36, 20), (28, 4), (16, -8)), 112.0, 2.0, 0.9, "raven wing", 1.0, 3.6)
    for x in (108.0, 118.0):
        chain(f, ((x, -16, 5), (x - 8, -26, 5), (x - 4, -36, 5)), 3.6, 3.4, "raven leg", 3.4, step=5.0)
        for g in (-1.0, 0.0, 1.0):
            f.plate(at(x - 9.0, -37.0, 5.0 + 4.0 * g), UP, W.unit(at(-1.0, 0.0, 0.5 * g)), (2.6, 2.6, 11.0), "raven foot")
    chain(f, ((-104, -33, 10), (-66, -29, 10)), 6.0, 6.0, "bone", 6.0, step=5.0)
    for x in (-106.0, -64.0):
        for g in (-1.0, 1.0):
            orb(f, x, -31.0 + 5.0 * g, 10.0, 5.0, "bone", 2.4)
    for m in range(35):
        f.plate(at(-114.0 + 7.4 * m, -42.0 + 1.6 * math.sin(1.7 * m)), UP, RIGHT, (46.0, 5.0, 6.8), "ground")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PullsTheTail": (pulls_the_tail, "A raven pulling the tail of a wolf that is eating.", "When he turns round, somebody else has the bone. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
