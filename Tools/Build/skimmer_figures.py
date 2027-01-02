#!/usr/bin/env python3
"""A black skimmer flying with the long lower half of its bill in the water."""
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


def reads_by_touch(seed=0):
    """A black skimmer fishing: the bird flying left close over flat water, long narrow wings lifted, tail forked, the
    bill open and its lower half, much longer than the upper, ploughing through the water; a line of ripples behind it
    and a small fish just ahead of the tip."""
    f = Figure()
    bird = ((-50, 14), (-46, 22), (-36, 26), (-24, 23), (-8, 24), (14, 22), (36, 18), (62, 18), (82, 24), (68, 13), (84, 6), (62, 9), (36, 4), (12, 0), (-10, 1), (-26, 5), (-38, 7), (-47, 8))
    shape(f, bird, 6.0, -34.0, 1.0, "skimmer", 6.0, 3.8, holes=((-36, 17, 4.0),))
    f.plate(at(-30.0, -17.0, 4.0), NEAR, UP, (3.0, 3.0, 3.0), "eye")
    chain(f, ((-43, -17, 0), (-54, -21, 0), (-64, -27, 0)), 8.0, 4.0, "upper bill", 4.4, step=3.8)
    chain(f, ((-40, -26, 0), (-54, -38, 0), (-68, -52, 0), (-80, -65, 0)), 7.0, 4.0, "lower bill", 3.6, step=3.8)
    for g, tip in ((1.0, 0.0), (-1.0, -56.0)):
        A = at(-8.0, -12.0, 5.0 * g)
        B = at(8.0 + 0.3 * tip, 26.0 + 0.05 * -tip, 22.0 * g)
        C = at(56.0 + tip, 74.0, 34.0 * g)
        for a, b, w0, w1, n in ((A, B, 34.0, 28.0, 6), (B, C, 28.0, 5.0, 11)):
            d = W.unit(b - a)
            u = W.unit(RIGHT - d * float(RIGHT @ d)) if a is A else W.unit(at(0.75, -0.65) - d * float(at(0.75, -0.65) @ d))
            L = float(np.linalg.norm(b - a))
            for i in range(n):
                q = (i + 0.5) / n
                w = w0 + (w1 - w0) * q
                m = max(1, round(w / 7.0))
                for j in range(m):
                    f.plate(a + (b - a) * q + u * w * ((j + 0.5) / m), W.unit(np.cross(d, u)), d, (w / m * 0.9, 3.0, L / n * 0.92), "wing")
            for i in range(round(L / 6.0)):
                f.plate(a + d * 6.0 * (i + 0.5) - u * 2.0, W.unit(np.cross(d, u)), d, (4.6, 5.4, 5.6), "wing edge")
    for j in range(5):                                                    # the water, seen a little from above
        z = 34.0 - 17.0 * j
        for m in range(26):
            x = -94.0 + 7.4 * m
            if abs(z) < 9.0 and -86.0 < x < -66.0:
                continue
            f.plate(at(x, -62.0, z), UP, RIGHT, (15.0, 3.0, 6.9), "water")
    for i in range(6):                                                    # the wake
        for g in (-1.0, 1.0):
            f.plate(at(-64.0 + 13.0 * i, -59.0, g * (5.0 + 5.0 * i)), UP, W.unit(at(1.0, 0.0, 0.42 * g)), (3.4, 6.0, 12.0), "wake")
    for i, w in enumerate((3.4, 6.4, 7.4, 6.0, 3.6)):
        f.plate(at(-104.0 + 4.0 * i, -76.0), NEAR, RIGHT, (w, 5.0, 3.7), "fish")
    for g in (-1.0, 1.0):
        f.plate(at(-85.0, -76.0 + 2.6 * g), NEAR, W.unit(at(1.0, 0.8 * g)), (2.8, 3.0, 6.4), "fish")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ReadsByTouch": (reads_by_touch, "A black skimmer flying with the long lower half of its bill in the water.", "It snaps shut on whatever it bumps into. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
