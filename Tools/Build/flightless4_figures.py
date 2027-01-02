#!/usr/bin/env python3
"""Four birds that cannot fly: an ostrich, a kiwi, a cassowary in its helmet and a penguin."""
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



def prefer_to_walk(seed=0):
    """Four birds that cannot fly, side on, all facing right, two over two on strips of ground: an ostrich with a long bare
    neck and long legs; a kiwi, a round ball with a long thin bill to the ground; a cassowary with a tall helmet on its head;
    and a penguin standing upright."""
    f = Figure()

    def ground(ox, y):
        chain(f, ((ox - 42, y - 1, 0), (ox, y + 1, 0), (ox + 42, y - 1, 0)), 5.0, 5.0, "ground", 10.0, step=7.0)

    def leg(ox, oy, hip, knee, foot, w, z):
        chain(f, ((ox + hip[0], oy + hip[1], z), (ox + knee[0], oy + knee[1], z), (ox + foot, oy + 6, z)), w, 0.7 * w, "leg", 0.7 * w, step=5.0)
        for d in (4, 9):
            chain(f, ((ox + foot, oy + 5, z), (ox + foot + d, oy + 4, z + (d - 6))), 3.0, 2.4, "toe", 2.8, step=5.0)
    # ostrich
    ox, oy = -56.0, 10.0
    ground(ox, oy)
    leg(ox, oy, (-8, 36), (-13, 20), -4, 6.0, 5)
    leg(ox, oy, (-2, 36), (3, 21), 12, 6.0, -5)
    shape(f, ((-34, 44), (-31, 56), (-16, 63), (4, 60), (15, 52), (12, 40), (0, 33), (-18, 33)), ox, oy, 1.0, "round feathered body", 8.0, 3.7)
    for a, y in ((2.7, 52), (3.0, 47), (3.3, 42)):
        chain(f, ((ox - 33, oy + y, 0), (ox - 33 + 15 * math.cos(a), oy + y + 15 * math.sin(a), 0)), 5.4, 6.4, "tail plume", 3.6, step=5.2)
    chain(f, ((ox + 13, oy + 50, 0), (ox + 22, oy + 62, 0), (ox + 19, oy + 80, 0), (ox + 22, oy + 95, 0)), 6.0, 4.6, "long bare neck", 5.4, step=5.0)
    shape(f, ((-6, -4), (-6, 5), (1, 8), (8, 5), (18, 1), (17, -3), (6, -5)), ox + 24, oy + 99, 1.0, "small flat head", 3.0, 2.4)
    # kiwi
    ox, oy = 52.0, 32.0
    ground(ox, oy)
    leg(ox, oy, (-8, 20), (-12, 13), -5, 6.4, 5)
    leg(ox, oy, (0, 20), (2, 13), 8, 6.4, -5)
    shape(f, ((-31, 30), (-27, 44), (-12, 53), (4, 50), (13, 44), (22, 43), (27, 36), (24, 29), (14, 27), (4, 19), (-12, 16), (-25, 20)), ox, oy, 1.0, "round ball of a bird", 1.0, 3.7, holes=((19, 36, 4.0),))
    f.plate(at(ox + 19, oy + 36, 3), NEAR, UP, (3.4, 4.0, 3.4), "eye")
    chain(f, ((ox + 26, oy + 32, 0), (ox + 34, oy + 20, 0), (ox + 39, oy + 5, 0)), 3.4, 2.4, "long thin bill", 3.0, step=5.0)
    # cassowary
    ox, oy = -56.0, -104.0
    ground(ox, oy)
    leg(ox, oy, (-8, 32), (-13, 18), -4, 7.0, 5)
    leg(ox, oy, (-1, 32), (4, 19), 12, 7.0, -5)
    shape(f, ((-36, 32), (-33, 46), (-20, 58), (-2, 59), (12, 52), (14, 40), (4, 30), (-14, 26)), ox, oy, 1.0, "shaggy body", 7.0, 3.7)
    for i in range(7):
        chain(f, ((ox - 34 + 6.4 * i, oy + 36 - 1.0 * i, 6), (ox - 38 + 6.4 * i, oy + 24 - 0.6 * i, 7)), 3.6, 2.2, "hanging feather", 2.6, step=5.0)
    chain(f, ((ox + 12, oy + 49, 0), (ox + 21, oy + 58, 0), (ox + 23, oy + 72, 0)), 8.6, 7.4, "thick neck", 6.0, step=4.4)
    shape(f, ((-7, -5), (-7, 6), (3, 8), (10, 4), (21, -2), (8, -5)), ox + 24, oy + 75, 1.0, "head", 1.0, 2.7, holes=((3, 2, 3.0),))
    shape(f, ((-7, 0), (-6, 9), (0, 15), (5, 8), (6, 0)), ox + 24, oy + 82, 1.0, "tall helmet", 3.0, 2.8)
    for x in (18, 23):
        chain(f, ((ox + x, oy + 60, 5), (ox + x + 1, oy + 50, 6)), 3.4, 4.4, "wattle", 3.4, step=4.6)
    # penguin
    ox, oy = 52.0, -100.0
    ground(ox, oy)
    shape(f, ((-17, 8), (-21, 26), (-19, 44), (-11, 58), (-8, 70), (1, 77), (10, 74), (21, 68), (11, 64), (11, 56), (18, 42), (19, 24), (13, 8), (-2, 4)), ox, oy, 1.0, "upright body", 1.0, 3.7, holes=((3, 68, 4.0),))
    f.plate(at(ox + 3, oy + 68, 3), NEAR, UP, (3.2, 4.0, 3.2), "eye")
    chain(f, ((ox - 13, oy + 52, 7), (ox - 27, oy + 38, 9), (ox - 33, oy + 22, 9)), 8.4, 4.0, "flipper", 3.4, step=5.0)
    chain(f, ((ox + 16, oy + 48, -6), (ox + 28, oy + 36, -8), (ox + 32, oy + 24, -8)), 7.0, 4.0, "far flipper", 3.4, step=5.0)
    for x in (-8, 7):
        chain(f, ((ox + x, oy + 5, 4), (ox + x + 9, oy + 4, 6)), 5.4, 6.4, "webbed foot", 3.4, step=5.0)
    chain(f, ((ox - 18, oy + 10, 0), (ox - 27, oy + 4, 0)), 5.0, 3.0, "stub of a tail", 3.6, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PreferToWalk": (prefer_to_walk, "Four birds that cannot fly: an ostrich, a kiwi, a cassowary in its helmet and a penguin.", "They have looked into it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
