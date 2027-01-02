#!/usr/bin/env python3
"""Four that spit: a cobra, an archerfish and its fly, a cross llama and an elephant with a trunkful."""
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




def rather_rude(seed=0):
    """Four that spit or squirt, two above two: a cobra with its hood spread, spitting; an archerfish shooting a drop up out
    of the water at a fly on a leaf; a llama with its ears back, spitting; and an elephant blowing a trunkful of water over its own back."""
    f = Figure()

    def spray(x, y, d, L, n=3, spread=0.16, part="spit"):
        for k in range(n):
            a = d + spread * (k - (n - 1) / 2) * 2
            for r in range(3):
                t = L * (0.3 + 0.33 * r)
                f.plate(at(x + t * math.cos(a), y + t * math.sin(a), 2), NEAR, at(math.cos(a), math.sin(a)), (2.0 + 0.4 * r, 3.0, 5.4), part)
    # cobra
    ox, oy = -62.0, 46.0
    shape(f, ((-6, -10), (-15, 6), (-15, 20), (-7, 30), (7, 30), (15, 20), (15, 6), (6, -10)), ox - 8, oy, 1.0, "hood", 6.0, 3.3)
    shape(f, ((-7, -4), (-6, 6), (4, 8), (15, 4), (15, -1), (4, -6)), ox - 4, oy + 33, 1.0, "head", 10.0, 2.7, holes=((4, 3, 2.0),))
    chain(f, ((ox - 8, oy - 10, 0), (ox - 8, oy - 20, 0)), 9.0, 9.0, "neck", 8.0, step=4.6)
    chain(f, ((ox - 38, oy - 24, 0), (ox - 10, oy - 24, 0), (ox + 22, oy - 24, 0)), 8.0, 8.0, "coil", 10.0, step=5.2)
    chain(f, ((ox - 28, oy - 33, 0), (ox + 14, oy - 33, 0), (ox + 38, oy - 32, 0), (ox + 50, oy - 28, 0)), 8.0, 3.0, "coil", 10.0, step=5.2)
    spray(ox + 12, oy + 35, 0.05, 44)
    # archerfish
    ox, oy = 62.0, 44.0
    shape(f, ((20, 12), (8, 8), (-8, -4), (-18, -14), (-8, -16), (6, -14), (16, -4)), ox - 16, oy - 16, 1.0, "archerfish", 8.0, 2.9, holes=((12, 3, 2.0),))
    for d in (3.3, 4.2):
        bar(f, at(ox - 34, oy - 31), at(ox - 34 + 13 * math.cos(d), oy - 31 + 13 * math.sin(d)), 4.4, 3.0, "tail", 4.8)
    bar(f, at(ox - 16, oy - 31), at(ox - 12, oy - 38), 3.6, 2.6, "fin", 4.4)
    for r in range(6):
        f.plate(at(ox + 9 + 4.4 * r, oy + 1 + 6.6 * r), NEAR, at(0.55, 0.83), (2.2, 3.0, 5.4), "shot of water")
    for k in range(11):
        f.plate(at(ox - 50 + 10.0 * k, oy - 2.5 + 1.2 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, 8.4), "top of the water")
    shape(f, ((-22, 0), (-8, 8), (10, 8), (22, 0), (10, -7), (-8, -7)), ox + 32, oy + 55, 1.0, "leaf", 3.4, 3.2)
    chain(f, ((ox + 54, oy + 55, 0), (ox + 62, oy + 50, 0)), 2.8, 2.8, "leaf stalk", 3.0, step=4.8)
    orb(f, ox + 36, oy + 45, 4.0, 3.4, "fly")
    for d in (3.7, 5.6):
        bar(f, at(ox + 36, oy + 43, 4), at(ox + 36 + 10 * math.cos(d), oy + 43 + 10 * math.sin(d), 4), 3.0, 1.8, "fly's wing", 4.4)
    # llama
    ox, oy = -62.0, -74.0
    shape(f, ((-16, -34), (-14, -8), (-10, 14), (-6, 28), (6, 32), (22, 27), (29, 20), (26, 13), (12, 12), (8, 0), (8, -20), (10, -34)), ox - 8, oy, 1.0, "llama", 9.0, 3.4, holes=((6, 23, 2.4),))
    for x in (-13, -5):
        chain(f, ((ox + x, oy + 30, 3), (ox + x - 6, oy + 40, 4), (ox + x - 11, oy + 44, 4)), 4.4, 3.0, "ear laid back", 3.4, step=4.6)
    for k in range(5):
        bar(f, at(ox - 23 + 2.2 * k, oy - 28 + 11 * k), at(ox - 33 + 2.2 * k, oy - 31 + 11 * k), 6.0, 5.0, "shaggy neck", 5.0)
    spray(ox + 20, oy + 17, -0.06, 40)
    # elephant
    ox, oy = 56.0, -98.0
    shape(f, ((-44, 16), (-46, 34), (-36, 46), (-16, 48), (-2, 42), (2, 20), (-8, 14), (-32, 14)), ox, oy, 1.0, "elephant", 8.0, 3.8)
    shape(f, ((-11, -10), (-12, 8), (-3, 17), (9, 14), (15, 2), (8, -11)), ox + 11, oy + 41, 1.0, "head", 1.0, 2.9, holes=((7, 4, 2.9),))
    shape(f, ((-12, -12), (-15, 4), (-8, 14), (3, 9), (4, -8), (-3, -17)), ox - 2, oy + 37, 1.0, "ear", 20.0, 3.2)
    chain(f, ((ox + 23, oy + 39, 0), (ox + 34, oy + 46, 0), (ox + 36, oy + 60, 0), (ox + 27, oy + 70, 0), (ox + 16, oy + 71, 0)), 8.0, 4.4, "trunk", 6.4, step=4.8)
    chain(f, ((ox + 19, oy + 30, 5), (ox + 30, oy + 27, 6), (ox + 38, oy + 33, 6)), 3.4, 2.4, "tusk", 3.2, step=4.8)
    for x in (-40, -30, -12, -3):
        bar(f, at(ox + x, oy + 15), at(ox + x, oy + 0), 7.4, 7.0, "leg", 5.0)
    chain(f, ((ox - 46, oy + 36, 0), (ox - 53, oy + 17, 0)), 2.0, 2.4, "tail", 2.4, step=4.8)
    for k, (px, py) in enumerate(((10, 76), (2, 78), (-7, 77), (-15, 73), (-22, 67), (8, 69), (-1, 70), (-10, 68), (-17, 62), (-3, 62), (-10, 58))):
        f.plate(at(ox + px, oy + py), NEAR, at(-1.0, 0.25 - 0.09 * k % 1), (2.6, 3.0, 5.0), "water")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RatherRude": (rather_rude, "Four that spit: a cobra, an archerfish and its fly, a cross llama and an elephant with a trunkful.", "Stand to one side. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
