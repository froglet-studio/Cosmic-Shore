#!/usr/bin/env python3
"""A wombat plugging its burrow with its own hard rump, and its square droppings."""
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


def shuts_its_own_door(seed=0):
    """A wombat's back door: the ground cut open, a burrow just as wide as the wombat, and the wombat in it head down the
    hole with its broad hard rump filling the way in, a wild dog with its nose to it; on top of a stone above, the wombat's
    droppings, neat cubes in a pile."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p + RIGHT * 13.0 + UP * -13.0, n, a, tuple(0.9 * v for v in s), part)
    def top(x):
        return 26.0 + 5.0 * math.sin(0.03 * x)
    path = ((-60.0, 8.0), (-36.0, -8.0), (0.0, -24.0), (40.0, -40.0), (74.0, -46.0))
    def off(x, y):
        best = 1e9
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)))
            best = min(best, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)) - 30.0)
        return best
    s = 6.6
    for i in range(-14, 15):
        for j in range(-15, 6):
            x, y = s * i, s * j
            if y > top(x) - 5.0 or x < -46.0 + 0.0 * y or y < -96.0:
                continue
            d = off(x, y)
            if d < 1.0:
                continue
            if d < 7.6:
                f.plate(at(x, y, 4.0), NEAR, UP, (s * 0.94, 14.0, s * 0.94), "burrow wall")
            elif (i + j) % 2 == 0:
                f.plate(at(x, y, -2.0), NEAR, UP, (s * 0.8, 3.0, s * 0.8), "earth")
    for i in range(18):
        x = -26.0 + 6.8 * i
        if x < -14.0:
            continue
        f.plate(at(x, top(x), 0.0), UP, RIGHT, (30.0, 4.4, 6.4), "turf")
    # the wombat, a barrel on short legs, going away down the hole
    c, sn = math.cos(-0.36), math.sin(-0.36)
    wom = ((-42, 6), (-38, 18), (-26, 24), (0, 25), (20, 23), (28, 25), (29, 35), (35, 38), (40, 34), (41, 24), (50, 18), (58, 12), (61, 3), (57, -6), (44, -10), (32, -12), (30, -24), (18, -24), (16, -14), (-12, -15), (-14, -25), (-28, -25), (-30, -14), (-40, -8))
    shape(f, [(c * x - sn * y, sn * x + c * y) for x, y in wom], 14.0, -27.0, 0.98, "wombat", 11.0, 4.6, holes=((c * 44 - sn * 13, sn * 44 + c * 13, 6.4),))
    f.plate(at(14.0 + c * 61 - sn * 5, -27.0 + sn * 61 + c * 5, 0.0), W.unit(at(c, sn)), UP, (13.0, 5.0, 9.0), "nose")
    # the wild dog, legs braced, nose to the rump
    dog = ((-36, 8), (-28, 13), (-10, 12), (4, 14), (10, 20), (13, 29), (18, 23), (22, 29), (26, 20), (34, 14), (46, 8), (45, 3), (32, 0), (22, -2), (17, -12), (18, -28), (24, -34), (14, -35), (10, -16), (6, -8), (-12, -7), (-22, -8), (-22, -20), (-28, -28), (-24, -34), (-35, -34), (-36, -22), (-32, -8))
    shape(f, dog, -76.0, 6.0, 0.98, "wild dog", 7.0, 4.0, holes=((24, 13, 3.8),))
    chain(f, ((-111, 13, 0), (-120, 20, 0), (-124, 32, 0), (-120, 42, 0)), 8.0, 4.0, "tail", 7.0, step=5.0)
    for i in range(10):
        f.plate(at(-116.0 + 7.4 * i, -32.0, 0.0), UP, RIGHT, (30.0, 5.0, 7.0), "doorstep")
    # the stone and its cubes
    for k in range(7):
        a = math.pi * (k + 0.5) / 7
        o = at(math.cos(a), math.sin(a))
        f.plate(at(38.0 + 30.0 * math.cos(a), 32.0 + 16.0 * math.sin(a)), W.unit(at(0.55 * math.cos(a), math.sin(a))), W.unit(at(-math.sin(a), 0.55 * math.cos(a))), (30.0, 4.0, 11.0), "stone")
    for x, y, t in ((24.0, 60.0, 0.1), (38.0, 61.0, -0.05), (52.0, 60.0, 0.15), (31.0, 74.0, 0.3), (45.0, 74.0, -0.2), (39.0, 88.0, 0.5)):
        u, v = at(math.cos(t), math.sin(t)), at(-math.sin(t), math.cos(t))
        for g in (1.0, -1.0):
            f.plate(at(x, y, 5.0 * g), NEAR * g, v, (11.0, 2.0, 11.0), "cube")
            f.plate(at(x, y) + u * (5.0 * g), u * g, v, (8.0, 2.0, 11.0), "cube")
            f.plate(at(x, y) + v * (5.0 * g), v * g, u, (8.0, 2.0, 8.0), "cube")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ShutsItsOwnDoor": (shuts_its_own_door, "A wombat plugging its burrow with its own hard rump, and its square droppings.", "Everything behind is gristle, and it does not mind being bitten there. The cubes are so they will not roll away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
