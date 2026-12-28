#!/usr/bin/env python3
"""A waterfall on its way upstream, and an octopus that is not there."""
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


def a_step_back_every_year():
    """How a waterfall moves upstream, in two pictures, one over the other, the rock cut open from the side: above, a river running over a hard thick lid of rock and falling straight over its edge into a pool, the soft beds under the lid eaten away behind the water; below, the lid has broken off, its blocks lie in the pool, and the fall stands further back, with an arrow showing which way it went."""
    f = Figure()
    def scene(Y, edge, fallen):
        n = int((edge + 98.0) / 9.0)
        for i in range(n):                                               # the hard lid, two courses of big blocks
            x = edge - 4.5 - 9.0 * i
            f.plate(at(x, Y + 28.0, 0.0), UP, RIGHT, (24.0, 9.4, 8.6), "lid")
            for g in (-1.0, 1.0):
                f.plate(at(x, Y + 36.4 + 0.8 * math.sin(1.3 * i), 5.4 * g), UP, RIGHT, (9.6, 3.0, 8.4), "river")
        for j in range(5):                                               # the soft beds, bitten back in a hollow
            back = (9.0, 20.0, 24.0, 20.0, 10.0)[j]
            m = int((edge - back + 98.0) / 9.0)
            for i in range(m):
                f.plate(at(-98.0 + 4.5 + 9.0 * i, Y + 19.0 - 8.4 * j, 0.0), UP, RIGHT, (20.0, 5.0, 8.4), "soft")
        for i in range(24):                                              # the floor and the pool cut into it
            x = -93.5 + 8.4 * i
            if x > 98.0:
                break
            pool = edge - 8.0 < x < edge + 40.0
            if x > edge - 14.0 or pool:
                f.plate(at(x, Y - (28.0 if pool else 21.0), 0.0), UP, RIGHT, (20.0, 5.0, 8.0), "floor")
                f.plate(at(x, Y - 17.0 + 1.0 * math.sin(1.7 * i), 0.0), UP, RIGHT, (15.0, 3.0, 8.0), "pool")
        for g in (-1.0, 0.0, 1.0):                                       # the water coming down
            pts = [(edge + 2.0, Y + 36.0), (edge + 8.0, Y + 31.0), (edge + 11.0, Y + 20.0), (edge + 12.0, Y + 4.0), (edge + 12.0, Y - 12.0)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                bar(f, at(x0, y0, 7.6 * g), at(x1, y1, 7.6 * g), 6.6, 3.0, "fall", 7.4)
        for i in range(5):                                               # spray at its foot
            a = -1.2 + 0.6 * i
            f.plate(at(edge + 14.0 + 11.0 * math.sin(a), Y - 13.0 + 8.0 * math.cos(a), 9.0 * (-1) ** i), W.unit(at(math.sin(a), math.cos(a))), RIGHT if abs(math.sin(a)) < 0.7 else UP, (4.0, 4.0, 4.0), "spray")
        if fallen:
            for x, y, a in ((edge + 30.0, Y - 12.0, 0.4), (edge + 43.0, Y - 11.0, -0.5), (edge + 37.0, Y - 2.0, 0.9)):
                f.plate(at(x, y, 0.0), at(-math.sin(a), math.cos(a)), at(math.cos(a), math.sin(a)), (20.0, 9.4, 11.0), "fallen")
            arrow(f, at(edge + 46.0, Y + 28.0), at(edge + 16.0, Y + 28.0), 6.2, "back")
    scene(52.0, 28.0, False)
    scene(-62.0, -14.0, True)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def nobody_here_but_ink():
    """How an octopus gets away, in two pictures, one over the other: above, an octopus sitting on a rock, tall soft head and eight curling arms, with a shark coming at it from the right; below, where it sat there is only a dark-hearted cloud of ink with the shark's nose in it, and far off at the left the octopus shooting away head first with all its arms trailing together behind it."""
    f = Figure()
    shark = ((-48, 4), (-34, 11), (-14, 15), (-6, 15), (4, 29), (8, 14), (28, 8), (42, 4), (54, 22), (52, 2), (56, -8), (42, -3), (22, -7), (2, -10), (-4, -26), (-14, -11), (-28, -9), (-38, -8), (-30, 1))
    shape(f, shark, 42.0, 62.0, 0.94, "shark", 8.0, 4.8, ((-34.0, 5.0, 2.2),), 1.0)
    for g in (-1.0, 1.0):
        for s in (-1.0, 1.0):                                            # its two eyes, standing up
            f.plate(at(-53.0 + 6.0 * s, 60.0, 14.0 * g), NEAR * g, UP, (5.0, 4.0, 5.0), "eye")
    shape(f, shark, 68.0, -58.0, 0.72, "shark", 7.0, 4.4, ((-34.0, 5.0, 2.2),), 1.0)
    # above: at home on its rock
    X, Y = -56.0, 44.0
    for i in range(7):
        f.plate(at(X - 30.0 + 10.0 * i, Y - 13.0 - 5.0 * abs(math.sin(1.1 * i)), 0.0), UP, RIGHT, (20.0, 8.0, 9.6), "rock")
    head = ((-10, 8), (-12, 18), (-15, 30), (-13, 42), (-4, 49), (7, 47), (14, 38), (15, 26), (11, 16), (10, 8))
    shape(f, head, X, Y, 1.0, "octopus", 9.0, 4.4, ((3.0, 17.0, 9.0),), 1.0)
    for i in range(8):
        s = -1.0 if i < 4 else 1.0
        k = i % 4
        z = (-9.0, 9.0, -4.0, 4.0)[k]
        r = (34.0, 28.0, 20.0, 13.0)[k]
        chain(f, ((X + 5.0 * s, Y + 7.0, z), (X + 0.55 * r * s, Y + 5.0, z * 1.3), (X + r * s, Y - 4.0, z * 1.6), (X + (r + 7.0) * s, Y + 1.0, z * 1.6), (X + (r + 4.0) * s, Y + 8.0, z * 1.5)), 6.0, 3.0, "arm", 5.0, 5.0)
    # below: gone
    for x, y, z, r in ((4.0, -58.0, 0.0, 17.0), (15.0, -42.0, 5.0, 12.0), (10.0, -78.0, -4.0, 13.0), (-9.0, -44.0, -4.0, 11.0), (-8.0, -73.0, 6.0, 11.0)):
        puffs(f, x, y, z, r, "ink", 6.6)
    for i, (x, y) in enumerate(((-24.0, -54.0), (-20.0, -34.0), (2.0, -27.0), (28.0, -30.0), (31.0, -78.0), (22.0, -95.0), (0.0, -94.0), (-22.0, -84.0), (-29.0, -66.0), (-13.0, -28.0))):   # wisps coming off it
        a = 1.3 * i
        f.plate(at(x, y, 6.0 * math.sin(2.1 * i)), W.unit(at(math.cos(a), math.sin(a), 1.0)), W.unit(np.cross(at(math.cos(a), math.sin(a), 1.0), UP)), (5.0, 4.0, 5.0), "ink")
    X, Y = -78.0, -66.0
    a = math.radians(98.0)
    c, s = math.cos(a), math.sin(a)
    def to(x, y):
        return (X + 0.9 * (x * c - (y - 25.0) * s), Y + 0.9 * (x * s + (y - 25.0) * c))
    slim = ((-7, 6), (-10, 18), (-11, 32), (-8, 44), (0, 50), (8, 44), (11, 32), (10, 18), (7, 6))
    shape(f, tuple(to(x, y) for x, y in slim), 0.0, 0.0, 1.0, "octopus", 7.0, 4.4, (), 1.0)
    for i in range(5):
        q = -2.0 + i
        p = [to(2.6 * q, 7.0), to(4.6 * q, -3.0), to(6.6 * q, -13.0), to(7.4 * q, -24.0)]
        chain(f, tuple((x, y, 3.0 * q) for x, y in p), 4.2, 2.8, "arm", 4.6, 5.4)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AStepBackEveryYear": (a_step_back_every_year, "How a waterfall moves upstream: the soft rock goes, the hard lid breaks, and the fall stands further back.", "In a great hurry, going nowhere fast. Each element is its own plant."),
    "NobodyHereButInk": (nobody_here_but_ink, "How an octopus gets away: a shark comes, and then there is only a cloud of ink.", "It left you something to look at. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
