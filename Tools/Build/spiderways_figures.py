#!/usr/bin/env python3
"""Four spiders and how each hunts: in a round web, by jumping, from inside a flower and with a thrown net."""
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




def four_ways_to_catch_a_fly(seed=0):
    """Four spiders and how each hunts, two above two: one hung in the middle of a round web; one that jumps, in the air
    over a leap with a thread behind it; a crab spider sat in a flower with its front legs wide; and one that throws a net
    held between its feet."""
    f = Figure()

    def fly(x, y, k=1.0, z=0.0):
        orb(f, x, y, z, 3.6 * k, "fly")
        orb(f, x + 5.6 * k, y, z, 2.8 * k, "fly's head")
        for d in (2.2, 1.6):
            bar(f, at(x, y + 3 * k, z), at(x + 13 * k * math.cos(d), y + 3 * k + 13 * k * math.sin(d), z), 3.4, 1.8, "fly's wing", 4.6)
    # round web
    ox, oy = -58.0, 48.0
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy) + u * 14, at(ox, oy) + u * 48, 1.5, 1.8, "spoke of the web", 6.4)
    for r in (24.0, 34.0, 44.0):
        rim(f, [(ox + r * math.cos(TAU * (i + 0.5) / 8), oy + r * math.sin(TAU * (i + 0.5) / 8)) for i in range(8)], "ring of the web", 1.4, 1.8, step=6.4)
    orb(f, ox, oy + 3, 5.0, 6.6, "spider")
    orb(f, ox, oy - 8, 5.0, 4.0, "spider's head")
    for s in (-1.0, 1.0):
        for d, L in ((0.95, 24), (0.35, 20), (-0.35, 20), (-0.95, 24)):
            chain(f, ((ox + s * 4, oy - 3, 6), (ox + s * 0.6 * L * math.cos(d) + s * 3, oy - 1 + 0.75 * L * math.sin(d) + 3, 9), (ox + s * L * math.cos(d), oy - 2 + L * math.sin(d), 6)), 2.2, 1.8, "leg", 2.4, step=4.8)
    # jumper
    ox, oy = 58.0, 52.0
    shape(f, ((-13, -6), (-13, 6), (-4, 9), (2, 4), (2, -5), (-5, -9)), ox - 10, oy + 6, 1.0, "jumping spider", 9.0, 2.9)
    shape(f, ((-7, -7), (-8, 5), (0, 9), (8, 6), (9, -5), (2, -9)), ox + 1, oy + 12, 1.0, "big face", 10.0, 2.7, holes=((4.5, 2, 2.5),))
    for x, y, p, q in ((4, 6, (15, 19), (26, 13)), (3, 5, (15, 9), (24, 1)), (-7, 2, (-10, -9), (-22, -14)), (-11, 2, (-22, -2), (-34, -8))):
        for z in (5, -5):
            chain(f, ((ox + x, oy + y, z), (ox + p[0], oy + p[1] + 0.4 * z, 1.4 * z), (ox + q[0], oy + q[1] + 0.8 * z, 1.4 * z)), 2.6, 2.2, "leg flung out", 2.8, step=4.8)
    chain(f, ((ox - 22, oy + 4, 0), (ox - 36, oy + 1, 0), (ox - 48, oy - 12, 0), (ox - 52, oy - 28, 0)), 1.4, 1.4, "thread behind", 1.8, step=6.4)
    bar(f, at(ox - 60, oy - 31), at(ox - 24, oy - 31), 5.0, 9.0, "ledge it left", 6.4)
    fly(ox + 40, oy - 21)
    bar(f, at(ox + 26, oy - 31), at(ox + 60, oy - 31), 5.0, 9.0, "ledge with the fly", 6.4)
    # crab spider in a flower
    ox, oy = -52.0, -58.0
    for i in range(8):
        a = TAU * i / 8 + 0.39
        u = at(math.cos(a), math.sin(a))
        c = at(ox, oy)
        v = at(-math.sin(a), math.cos(a))
        rim(f, [tuple((c + u * r + v * w)[[0, 1]]) for r, w in ((18, -3.4), (30, -7.4), (41, -4.6), (44, 0), (41, 4.6), (30, 7.4), (18, 3.4))], "petal", 2.0, 2.6, step=5.2, closed=False)
    rim(f, [(ox + 14 * math.cos(TAU * i / 10), oy + 14 * math.sin(TAU * i / 10)) for i in range(10)], "eye of the flower", 5.0, 6.0, step=5.0)
    n = 10
    shape(f, [(10 * math.cos(TAU * i / n), 9 * math.sin(TAU * i / n)) for i in range(n)], ox, oy - 4, 1.2, "crab spider", 6.0, 2.8)
    orb(f, ox, oy + 9, 5.0, 5.0, "spider's head")
    for s in (-1.0, 1.0):
        for a, b in (((19, 14), (27, 32)), ((25, 7), (38, 19)), ((13, -9), (19, -16)), ((9, -13), (12, -22))):
            chain(f, ((ox + s * 4, oy + 5, 6), (ox + s * a[0], oy + a[1], 8), (ox + s * b[0], oy + b[1], 6)), 3.0, 2.2, "leg held wide", 3.0, step=4.8)
    # net thrower
    ox, oy = 58.0, -66.0
    shape(f, ((-3, 28), (-5, 14), (-4, 2), (4, 2), (5, 14), (3, 28)), ox, oy, 1.0, "net-throwing spider", 7.0, 2.7)
    shape(f, ((-6, 3), (6, 3), (7, -4), (0, -9), (-7, -4)), ox, oy - 2, 1.0, "big-eyed head", 8.0, 2.5, holes=((-3, -2, 1.8), (3, -2, 1.8)))
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 4, oy + 1, 3), (ox + s * 19, oy + 5, 5), (ox + s * 21, oy - 10, 6)), 2.4, 2.0, "leg holding the net", 2.6, step=4.8)
        chain(f, ((ox + s * 4, oy - 2, 5), (ox + s * 14, oy - 7, 6), (ox + s * 20, oy - 26, 6)), 2.4, 2.0, "leg holding the net", 2.6, step=4.8)
        chain(f, ((ox + s * 4, oy + 4, 0), (ox + s * 20, oy + 22, 1), (ox + s * 32, oy + 40, 0)), 2.4, 2.0, "back leg", 2.6, step=4.8)
        chain(f, ((ox + s * 3, oy + 6, 0), (ox + s * 9, oy + 28, 1), (ox + s * 13, oy + 41, 0)), 2.4, 2.0, "back leg", 2.6, step=4.8)
    for k in range(5):
        bar(f, at(ox - 20 + 10 * k, oy - 11, 6), at(ox - 20 + 10 * k, oy - 28, 6), 1.5, 1.8, "net", 5.4)
    for k in range(3):
        bar(f, at(ox - 21, oy - 11 - 8.5 * k, 6), at(ox + 21, oy - 11 - 8.5 * k, 6), 1.5, 1.8, "net", 5.4)
    bar(f, at(ox - 40, oy + 43), at(ox + 40, oy + 43), 2.4, 2.8, "line it hangs from", 6.0)
    fly(ox - 2, oy - 43)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysToCatchAFly": (four_ways_to_catch_a_fly, "Four spiders and how each hunts: in a round web, by jumping, from inside a flower and with a thrown net.", "The fly was only looking. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
