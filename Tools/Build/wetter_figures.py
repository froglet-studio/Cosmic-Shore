#!/usr/bin/env python3
"""A stream with and without its beavers."""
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


def tree(f, x, y, h, w, part="tree", bare=False, z=0.0):
    """A small standing tree: a fir of three skirts, or a dead one with two broken arms."""
    if bare:
        chain(f, ((x, y), (x + 1.5, y + h)), 4.6, 2.6, "dead", 4.6, z=z)
        for g, q in ((-1.0, 0.5), (1.0, 0.68)):
            chain(f, ((x + 1.0, y + h * q), (x + 9.0 * g, y + h * q + 6.0)), 2.8, 2.2, "dead", 3.0, z=z)
        return
    chain(f, ((x, y), (x, y + h * 0.3)), 5.0, 5.0, "dead", 5.0, z=z)
    n = max(3, round(h * 0.75 / 6.2))
    for i in range(n):
        q = (i + 0.5) / n
        f.plate(at(x, y + h * (0.26 + 0.74 * q), z), NEAR, RIGHT, (h * 0.74 / n * 0.9, 9.0, w * (1.04 - q) * (1.0 - 0.18 * (i % 2))), part)


def leaves_it_wetter():
    """What beavers do to a stream, in two pictures one over the other, each the ground cut through: above, no beavers, a thin stream far down in a deep bare gully with two dead trees on its banks; below, a dam of crossed sticks holds a wide deep pool, a dome of sticks stands in it with a beaver swimming towards it, and firs grow on both banks."""
    f = Figure()
    n = 17
    for i in range(n):                                                   # above: a gully
        x = -88.0 + 11.0 * i
        cut = max(0.0, 1.0 - (abs(x) / 32.0) ** 2.2)
        top = 48.0 - 30.0 * cut + 1.4 * math.sin(2.0 * i)
        f.plate(at(x, (top + 12.0) / 2), NEAR, UP, (10.3, 40.0, top - 12.0), "ground")
    for x in (-8.0, 0.0, 8.0):
        f.plate(at(x, 24.5), UP, RIGHT, (40.0, 3.4, 7.4), "stream")
    tree(f, -60.0, 50.0, 46.0, 0.0, bare=True)
    tree(f, 58.0, 50.0, 36.0, 0.0, bare=True)
    for i in range(n):                                                   # below: a pool behind a dam
        x = -88.0 + 11.0 * i
        top = -58.0 if abs(x) > 72.0 else -86.0 if x < 44.0 else -80.0
        f.plate(at(x, (top - 104.0) / 2), NEAR, UP, (10.3, 40.0, top + 104.0), "ground")
    for i in range(10):                                                  # the pool, right up to the brim
        x = -66.0 + 10.4 * i
        f.plate(at(x, -74.0, -2.0), NEAR, UP, (9.8, 32.0, 24.0 - 1.2 * (i % 2)), "pool")
    for j in range(7):                                                   # the dam: sticks laid crosswise, layer on layer, narrowing up
        w = 32.0 - 3.0 * j
        for m in range(3 if j < 4 else 2):
            g = -1.0 if (j + m) % 2 else 1.0
            f.plate(at(48.0 + (m - (1.0 if j < 4 else 0.5)) * w * 0.42, -78.0 + 5.2 * j, 13.0 - 6.0 * (m % 2)), NEAR, W.unit(at(1.0, 0.34 * g)), (4.4, 26.0, w * 0.62), "stick")
    for i in range(3):                                                   # what gets through
        f.plate(at(62.0 + 5.0 * i, -74.0 + 1.0 * i), UP, RIGHT, (34.0, 3.0, 5.0), "stream")
    for j in range(5):                                                   # the lodge
        r = 21.0 * math.cos(j / 5.0 * 1.35)
        for m in range(max(2, round(r / 4.0))):
            k = max(2, round(r / 4.0))
            u = (m + 0.5) / k * 2.0 - 1.0
            f.plate(at(-40.0 + u * r, -57.0 + 5.4 * j, 11.0 * math.cos(u * 1.3) * math.cos(j * 0.27)), W.unit(NEAR + RIGHT * 0.6 * u), W.unit(at(0.9 * (-1.0) ** (m + j), 0.5)), (4.0, 3.4, 11.0), "lodge")
    for i, (w, h, y) in enumerate(((11.0, 9.0, -54.0), (15.0, 14.0, -52.0), (16.0, 13.0, -53.0), (18.0, 13.0, -54.0), (20.0, 14.0, -54.0), (20.0, 13.0, -55.0), (16.0, 10.0, -56.0))):       # the beaver, nose left
        f.plate(at(-11.0 + 6.0 * i, y, 12.0), NEAR, UP, (5.6, w, h), "beaver")
    f.plate(at(36.0, -56.0, 12.0), W.unit(UP + NEAR * 0.9), RIGHT, (14.0, 3.4, 18.0), "tail")
    f.plate(at(-2.0, -43.0, 14.0), NEAR, UP, (4.4, 5.0, 5.4), "beaver")
    f.plate(at(-7.0, -51.0, 21.0), NEAR, UP, (3.0, 3.0, 3.0), "beaver")
    tree(f, -82.0, -58.0, 60.0, 34.0)
    tree(f, 84.0, -58.0, 54.0, 31.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LeavesItWetter": (leaves_it_wetter, "One stream twice: a thin trickle in a bare gully, and the same place with a beaver, a dam, a pool and trees.", "One small builder, no plans. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
