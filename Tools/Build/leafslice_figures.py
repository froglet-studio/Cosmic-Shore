#!/usr/bin/env python3
"""A leaf cut across, very much enlarged: skin, tall green cells, a loose floor with a vein, and a pore below."""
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




def four_floors_of_green(seed=0):
    """A leaf cut across and very much enlarged, as every schoolbook draws it: a skin of flat blocks along the top, under it a
    row of tall cells standing shoulder to shoulder with green grains along their walls, then a loose floor of round cells
    with air between them and one vein cut across, and at the bottom another skin with a pore in it, two bent cells wide."""
    f = Figure()
    for i in range(9):                                                    # the two skins
        x = -80 + 20.0 * i
        for y, nm in ((94, "upper skin"), (-92, "lower skin")):
            if y < 0 and i in (5, 6):
                continue
            rim(f, ((x - 9, y - 7), (x + 9, y - 7), (x + 9, y + 7), (x - 9, y + 7)), nm, 3.0, 9.0)
    bar(f, at(-90, 106), at(90, 106), 4.0, 12.0, "wax", 7.0)
    for i in range(8):                                                    # the tall cells
        x = -77 + 22.0 * i
        rim(f, ((x - 9, 24), (x - 6, 20), (x + 6, 20), (x + 9, 24), (x + 9, 78), (x + 6, 82), (x - 6, 82), (x - 9, 78)), "tall cell", 3.0, 8.0)
        for y in range(30, 78, 11):
            for s in (-1.0, 1.0):
                f.plate(at(x + 4.0 * s, y + 3 * s, 2), NEAR, UP, (4.2, 4.4, 6.4), "green grain")
    for x, y, r in ((-70, -8, 14), (-38, -22, 13), (-68, -46, 14), (-32, -58, 14), (-66, -72, 9), (72, 0, 14), (76, -36, 13), (48, -58, 12), (76, -70, 11), (0, -62, 12)):
        n = max(8, round(TAU * r / 6.4))
        for i in range(n):
            a = TAU * i / n
            u = at(math.cos(a), math.sin(a))
            f.plate(at(x, y) + u * r, NEAR, W.unit(np.cross(u, NEAR)), (3.0, 8.0, TAU * r / n * 0.92), "round cell")
        for i in range(4 if r > 10 else 3):
            a = TAU * i / 4 + x
            f.plate(at(x + (r - 5) * math.cos(a), y + (r - 5) * math.sin(a), 2), NEAR, UP, (4.0, 4.4, 4.4), "green grain")
    # the vein, cut across, to the right of the crystal
    vx, vy = 34.0, -14.0
    n = 18
    for i in range(n):
        a = TAU * i / n
        u = at(math.cos(a), math.sin(a))
        f.plate(at(vx, vy) + u * 21.0, NEAR, W.unit(np.cross(u, NEAR)), (4.4, 9.0, TAU * 21.0 / n * 0.92), "vein's sheath")
    for x, y, r in ((-7, 7, 5.6), (7, 7, 5.6), (0, -4, 5.0)):
        for i in range(8):
            a = TAU * i / 8
            u = at(math.cos(a), math.sin(a))
            f.plate(at(vx + x, vy + y) + u * r, NEAR, W.unit(np.cross(u, NEAR)), (2.6, 9.0, TAU * r / 8 * 0.9), "water pipe")
    for x in (-8, 0, 8):
        f.plate(at(vx + x, vy - 14 + 0.05 * x * x), NEAR, UP, (4.6, 6.0, 4.6), "sugar pipe")
    for s in (-1.0, 1.0):                                                 # the pore
        rim(f, ((30 + 4 * s, -99), (30 + 13 * s, -99), (30 + 17 * s, -92), (30 + 13 * s, -84), (30 + 4 * s, -84), (30 + 8 * s, -92)), "pore's lip", 3.4, 9.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "KitchenWithTheWindowOpen": (four_floors_of_green, "A leaf cut across, very much enlarged: skin, tall green cells, a loose floor with a vein, and a pore below.", "All of dinner, for everyone, is cooked in here. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
