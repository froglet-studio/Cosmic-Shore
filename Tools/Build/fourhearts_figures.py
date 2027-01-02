#!/usr/bin/env python3
"""Four hearts with their rooms: a fish's with two, a frog's with three, a lizard's with half a wall, a bird's with four."""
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




def rooms_of_the_heart(seed=0):
    """Four hearts, each drawn as an open edge with its rooms, and a small sign of its owner above it: a fish's, two rooms in
    a line; a frog's, two small rooms over one large; a lizard's, the same with half a wall in the large one; a bird's, four
    rooms with the wall complete."""
    f = Figure()

    def room(ox, oy, rx, ry, part="room", w=3.4, a0=0.0, a1=TAU):
        n = max(8, round((a1 - a0) * (rx + ry) / 2 / 5.6))
        for i in range(n):
            t, r = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            p, q = at(ox + rx * math.cos(t), oy + ry * math.sin(t)), at(ox + rx * math.cos(r), oy + ry * math.sin(r))
            f.plate((p + q) / 2, NEAR, W.unit(q - p), (w, 9.0, float(np.linalg.norm(q - p)) * 0.92), part)

    def big(ox, oy, wall):
        rim(f, ((ox - 25, oy + 2), (ox - 23, oy - 14), (ox - 12, oy - 32), (ox + 2, oy - 40), (ox + 14, oy - 32), (ox + 24, oy - 14), (ox + 25, oy + 2)), "heart", 5.0, 10.0)
        for s in (-1.0, 1.0):
            room(ox + s * 13.5, oy + 14, 11.5, 9.5)
            chain(f, ((ox + s * 5, oy + 26, 3), (ox + s * 8, oy + 36, 3), (ox + s * 18, oy + 40, 3)), 4.0, 4.0, "vessel", 6.0, step=4.6)
        if wall:
            bar(f, at(ox, oy - 2 if wall > 0.9 else oy - 20), at(ox + 1, oy - 36), 4.4, 9.0, "wall", 5.0)
    # fish, top left
    ox, oy = -46.0, 40.0
    room(ox - 4, oy + 12, 15, 12)
    room(ox + 2, oy - 20, 19, 15, "heart", 5.0)
    chain(f, ((ox + 22, oy - 26, 3), (ox + 32, oy - 24, 3), (ox + 36, oy - 14, 3)), 4.0, 4.0, "vessel", 6.0, step=4.6)
    chain(f, ((ox - 18, oy + 18, 3), (ox - 28, oy + 22, 3)), 4.0, 4.0, "vessel", 6.0, step=4.6)
    shape(f, ((-20, 0), (-10, 8), (4, 9), (14, 2), (24, 10), (22, 0), (24, -10), (14, -2), (4, -8), (-10, -7)), ox, 92, 0.95, "fish", 3.0, 3.4)
    # frog, top right
    ox = 46.0
    big(ox, 30, 0)
    shape(f, ((-20, -6), (-22, 4), (-16, 12), (-10, 8), (0, 10), (10, 8), (16, 12), (22, 4), (20, -6), (0, -10)), ox, 93, 0.95, "frog", 3.0, 3.4)
    # lizard, lower left
    ox = -46.0
    big(ox, -78, 0.5)
    chain(f, ((ox - 34, -26, 0), (ox - 18, -20, 0), (ox, -24, 0), (ox + 16, -20, 0), (ox + 30, -22, 0)), 3.0, 8.0, "lizard", 6.0, step=4.6)
    for x, s in ((-12, -1), (-8, 1), (12, -1), (15, 1)):
        bar(f, at(ox + x, -22 + 4 * s), at(ox + x - 4, -22 + 14 * s), 2.6, 3.0, "lizard", 4.6)
    # bird, lower right
    ox = 46.0
    big(ox, -78, 1.0)
    shape(f, ((-26, 6), (-12, 1), (-2, 3), (3, 11), (9, 15), (15, 12), (25, 9), (16, 5), (13, -2), (6, -9), (-8, -10), (-18, -4)), ox, -23, 1.0, "bird", 3.0, 3.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoRoomsToFour": (rooms_of_the_heart, "Four hearts with their rooms: a fish's with two, a frog's with three, a lizard's with half a wall, a bird's with four.", "Each new wall buys a warmer animal. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
