#!/usr/bin/env python3
"""Four tongues at work: a chameleon's, a giraffe's, a snake's and a frog's."""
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




def said_with_feeling(seed=0):
    """Four tongues at work, each head side on and facing right, one under another: a chameleon shooting a tongue longer than
    itself with a club on its end at a fly, a giraffe curling its long tongue round a sprig of leaves, a snake flicking a
    forked one, and a frog at the bottom with a sticky flap out for a moth."""
    f = Figure()

    def leafy(x, y, d, L=11.0, w=5.4):
        u = at(math.cos(d), math.sin(d))
        f.plate(at(x, y) + u * L / 2, NEAR, u, (w, 2.8, L), "leaf")
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p + UP * 6.0, n, a, s, part)
    # chameleon
    head = ((-88, 74), (-90, 92), (-80, 110), (-66, 104), (-48, 94), (-34, 87), (-36, 82), (-54, 80), (-34, 77), (-42, 71), (-62, 68))
    shape(f, head, 0.0, 0.0, 1.0, "chameleon", 4.0, 3.4)
    orb(f, -57, 91, 9, 6.6, "turret eye")
    f.plate(at(-55, 91, 17), NEAR, UP, (3.0, 2.8, 3.0), "pupil")
    chain(f, ((-34, 80, 0), (0, 82, 0), (42, 88, 0)), 3.6, 3.6, "tongue", 3.6, step=5.4)
    orb(f, 49, 89, 0, 6.6, "tongue's club")
    orb(f, 64, 92, 0, 5.4, "fly")
    for s in (-1.0, 1.0):
        f.plate(at(66 + 4 * s, 103, 3 * s), NEAR, at(0.4 * s, 1), (6.4, 2.2, 14.0), "fly's wing")
    for k in (-1.0, 0.0, 1.0):
        bar(f, at(64 + 4 * k, 87), at(65 + 9 * k, 78), 1.6, 1.8, "fly's leg", 4.8)
    del f.plate
    # giraffe
    head = ((-88, 20), (-88, 46), (-76, 54), (-64, 52), (-44, 40), (-24, 32), (-18, 24), (-22, 17), (-44, 17), (-66, 20), (-74, 8))
    shape(f, head, 0.0, 0.0, 1.0, "giraffe", 4.0, 3.4, holes=((-61, 41, 4.0),))
    for x in (-77, -67):
        f.plate(at(x, 55, 6), NEAR, UP, (4.0, 4.4, 4.6), "horn")
        f.plate(at(x - 1, 60, 6), NEAR, UP, (6.4, 6.0, 4.6), "horn's knob")
    chain(f, ((-82, 50, 8), (-96, 54, 10)), 6.4, 3.0, "ear", 4.0, step=5.0)
    chain(f, ((-22, 21, 3), (-4, 16, 5), (12, 20, 7), (22, 32, 8), (32, 32, 4), (33, 22, 0), (25, 18, -4)), 6.0, 3.0, "tongue", 3.6, step=4.8)
    chain(f, ((26, 60, 0), (28, 40, 0), (27, 20, 0), (32, 0, 0)), 3.4, 2.4, "sprig", 3.6, step=5.4)
    for i, y in enumerate((54, 46, 38, 12, 5)):
        for s in (0.5, math.pi - 0.5):
            leafy(27.5 + (2 if math.cos(s) > 0 else -2), y, s)
    # snake
    head = ((-88, -34), (-70, -30), (-50, -24), (-34, -24), (-18, -32), (-14, -38), (-22, -42), (-44, -44), (-66, -46), (-88, -46))
    shape(f, head, 0.0, 0.0, 1.0, "snake", 4.0, 3.2, holes=((-34, -33, 4.2),))
    chain(f, ((-13, -38, 0), (14, -36, 0), (30, -38, 0)), 3.0, 2.6, "tongue", 3.0, step=5.0)
    chain(f, ((32, -37, 0), (46, -28, 0), (56, -26, 0)), 2.4, 1.6, "tongue's fork", 2.6, step=4.8)
    chain(f, ((32, -39, 0), (46, -48, 0), (57, -48, 0)), 2.4, 1.6, "tongue's fork", 2.6, step=4.8)
    # frog
    head = ((-88, -104), (-86, -84), (-70, -72), (-50, -74), (-26, -84), (-22, -88), (-40, -89), (-60, -91), (-40, -95), (-26, -96), (-36, -106), (-60, -111))
    shape(f, head, 0.0, 0.0, 1.0, "frog", 4.0, 3.3)
    orb(f, -57, -72, 6, 8.0, "frog's eye")
    f.plate(at(-55, -72, 15), NEAR, UP, (5.4, 2.8, 2.6), "pupil")
    chain(f, ((-30, -92, 0), (-6, -86, 0), (16, -83, 0), (34, -86, 0)), 5.4, 11.0, "tongue", 3.6, step=5.0)
    chain(f, ((41, -80, 0), (42, -90, 0), (42, -104, 0)), 6.4, 3.4, "damselfly", 5.0, step=4.6)
    orb(f, 42, -73, 0, 4.4, "damselfly's head")
    for s in (-1.0, 1.0):
        for y, d in ((-80, 0.32), (-86, -0.12)):
            u = at(s * math.cos(d), math.sin(d))
            bar(f, at(42 + 4 * s, y), at(42 + 4 * s, y) + u * 26.0, 5.4, 2.4, "damselfly's wing", 5.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaidWithFeeling": (said_with_feeling, "Four tongues at work: a chameleon's, a giraffe's, a snake's and a frog's.", "One shoots, one curls, one smells, one sticks. Nobody asked them to talk. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
