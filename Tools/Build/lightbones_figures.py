#!/usr/bin/env python3
"""A bird's bone beside a bear's, and a fish breathing."""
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


def light_enough():
    """Why a bird is light, two bones side by side, both sawn through and standing up: at the left a bird's, a thin wall round open space with slanting props across it from side to side; at the right a beast's of the same size, a thick wall round a narrow core packed full; above the left one a gull on spread wings, above the right one a bear walking."""
    f = Figure()
    def bone(X, wall, props):
        # a long bone split lengthways: flared ends, straight shaft
        side = ((-22, -44), (-13, -30), (-12, 24), (-21, 40), (-15, 50), (0, 45), (15, 50), (21, 40), (12, 24), (13, -30), (22, -44), (15, -54), (0, -50), (-15, -54))
        S = tuple((X + 1.45 * x, -46.0 + 1.0 * y) for x, y in side)
        n = len(S)
        for i in range(n):
            a, b = S[i], S[(i + 1) % n]
            bar(f, at(*a), at(*b), wall, 13.0, "wall", 6.4)
        if props:                                                        # props, slantwise, one against the next
            for i in range(8):
                y = -46.0 - 40.0 + 10.4 * i
                g = -1.0 if i % 2 else 1.0
                bar(f, at(X - 13.5 * g, y), at(X + 13.5 * g, y + 9.6), 2.8, 6.0, "prop", 7.0)
        else:                                                            # packed
            for i in range(17):
                y = -46.0 - 43.0 + 5.3 * i
                for x in (-12.4, -6.2, 0.0, 6.2, 12.4):
                    f.plate(at(X + x, y), NEAR, UP, (5.6, 11.0, 5.0), "core")
    bone(-48.0, 4.4, True)
    bone(48.0, 9.0, False)
    # the gull, from in front, wings in a flat M
    for g in (-1.0, 1.0):
        chain(f, ((-48.0 + 5.0 * g, 56.0, 0.0), (-48.0 + 20.0 * g, 68.0, 2.0), (-48.0 + 36.0 * g, 62.0, 0.0), (-48.0 + 47.0 * g, 52.0, -4.0)), 11.0, 3.6, "wing", 4.0, 5.6)
    shape(f, ((-6, -9), (-8, 2), (-5, 10), (0, 13), (5, 10), (8, 2), (6, -9), (0, -13)), -48.0, 55.0, 1.35, "gull", 5.0, 4.0, (), 1.0)
    f.plate(at(-48.0, 55.0, 12.0), NEAR, UP, (3.6, 6.0, 6.0), "bill")
    bear = ((-38, -20), (-36, 2), (-28, 14), (-10, 17), (6, 20), (14, 16), (20, 19), (24, 17), (28, 12), (39, 4), (39, -2), (28, -3), (20, -4), (18, -20), (26, -25), (10, -25), (6, -8), (-10, -8), (-18, -8), (-20, -20), (-13, -25), (-30, -25))
    shape(f, bear, 48.0, 52.0, 0.98, "bear", 6.0, 4.2, ((26.0, 9.0, 2.0),), 1.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def in_by_the_mouth():
    """How a fish breathes, in two pictures seen from above, one over the other, the fish cut level so that its head is open: above, the mouth wide, the flaps at the cheeks shut tight, arrows of water going in; below, the mouth shut, the flaps standing out from the head, and the arrows going out behind them past the red combs of the gills, four slanting bars on each side."""
    f = Figure()
    def fish(X, Y, inn):
        for g in (-1.0, 1.0):
            m = 9.0 if inn else 1.6
            chain(f, ((X + 74.0, Y + m * g, 0.0), (X + 60.0, Y + 19.0 * g, 0.0), (X + 40.0, Y + 25.0 * g, 0.0)), 5.0, 5.0, "head", 9.0, 6.0)
            if inn:
                chain(f, ((X + 38.0, Y + 25.5 * g, 0.0), (X + 20.0, Y + 27.0 * g, 0.0), (X + 6.0, Y + 24.0 * g, 0.0)), 5.0, 4.0, "flap", 9.0, 6.0)
            else:
                chain(f, ((X + 38.0, Y + 26.5 * g, 0.0), (X + 22.0, Y + 35.0 * g, 0.0), (X + 8.0, Y + 42.0 * g, 0.0)), 5.0, 4.0, "flap", 9.0, 6.0)
            for i in range(4):                                           # the combs
                x = X + 44.0 - 9.0 * i
                bar(f, at(x, Y + 6.0 * g), at(x - 6.0, Y + 18.0 * g), 4.2, 10.0, "gill", 6.0)
            f.plate(at(X + 53.0, Y + 26.0 * g, 3.0), NEAR, RIGHT, (6.0, 9.0, 7.0), "eye")
        body = ((4, 21), (-14, 19), (-40, 12), (-64, 5), (-80, 3), (-94, 12), (-90, 0), (-94, -12), (-80, -3), (-64, -5), (-40, -12), (-14, -19), (4, -21))
        shape(f, body, X, Y, 1.0, "body", 6.0, 4.6, (), 1.0)
        if inn:
            arrow(f, at(X + 88.0, Y), at(X + 52.0, Y), 4.0, "water")
            for i in range(4):                                           # and on down the throat
                f.plate(at(X + 40.0 - 9.0 * i, Y), NEAR, RIGHT, (3.6, 5.0, 5.0), "water")
        else:
            for g in (-1.0, 1.0):
                arrow(f, at(X + 14.0, Y + 30.0 * g), at(X - 24.0, Y + 38.0 * g), 4.0, "water")
    fish(0.0, 48.0, True)
    fish(0.0, -52.0, False)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LightEnough": (light_enough, "A bird's bone and a bear's, both cut open, with their owners above.", "Most of it is not there. Each element is its own plant."),
    "InByTheMouth": (in_by_the_mouth, "A fish from above, breathing in and breathing out.", "It has never held its breath. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
