#!/usr/bin/env python3
"""Plants off a warm terrace: a lemon cut across on its bough and a snake plant (FigureFlora).

    python3 Tools/Build/terrace_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

The snake plant stands on the ground; the lemon is a cut bough and suits any place. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from market_figures import bent, blade
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def lemon():
    """Half a lemon on its bough, cut across: eight wedges round the crystal, open pith, a solid rind with its nipple behind; and one still whole."""
    f = Figure()
    X, Z = polar(1.0, 0.0), -polar(1.0, math.pi / 2)
    prof = ((0.0, 46.0), (-7.0, 45.6), (-14.0, 43.6), (-21.0, 40.0), (-27.0, 35.0), (-33.0, 28.0), (-38.0, 20.5), (-42.0, 13.0), (-48.0, 7.5), (-54.0, 4.0))
    for n, (a, b) in ((26, (0, 4)), (18, (4, 6)), (11, (6, 9))):          # the rind, in fewer staves as it closes to its nipple
        lathe(f, [Z * z for z, _ in prof[a:b + 1]], [q for _, q in prof[a:b + 1]], n, 2.4, "rind", 0.96, root=a == 0)
    N = 8
    for i in range(N):
        a = i * TAU / N
        o = X * math.cos(a) + UP * math.sin(a)
        for r0, r1 in ((15.0, 25.0), (25.0, 35.0), (35.0, 44.0)):          # the skin between two wedges
            bar(f, o * r0, o * r1, Z, 1.6, 3.0, "skin")
        for r0, r1, n in ((15.5, 22.0, 1), (22.5, 30.0, 1), (30.5, 37.0, 1)):          # the pulp
            for j in range(n):
                b = a + TAU / N * (0.5 + (j - (n - 1) / 2) * 0.78 / n)
                u = X * math.cos(b) + UP * math.sin(b)
                wide = ((r0 + r1) / 2 * TAU / N - 6.4) / n
                bar(f, u * r0 - Z * 1.5, u * r1 - Z * 1.5, Z, wide, 2.6, "pulp")
    tip = Z * -54.0
    stalk = [tip, tip - Z * 9.0 + UP * 12.0, tip - Z * 6.0 + UP * 34.0, tip + Z * 10.0 + UP * 56.0, tip + Z * 24.0 + UP * 70.0]
    lathe(f, *bent(stalk, [2.4, 2.2, 2.2, 2.4, 2.8]), 5, 1.8, "stalk")
    c = stalk[-1]
    bough = [c - X * 74.0 + UP * 16.0, c - X * 44.0 + UP * 12.0, c - X * 18.0 + UP * 5.0, c, c + X * 22.0 - UP * 1.0, c + X * 52.0 - UP * 5.0, c + X * 82.0 - UP * 16.0]
    P, r = bent(bough, [4.4, 4.0, 3.6, 3.2, 2.9, 2.5, 2.0])
    lathe(f, P, r, 6, 2.0, "bough")
    for k, i in enumerate(range(1, len(P) - 1, 2)):          # leaves, both sides of it
        a = (0.9, -0.9, 2.3, -2.3)[k % 4]
        d = W.unit(X * math.cos(a) * 0.7 + Z * math.sin(a) + UP * 0.7)
        p = P[i] + d * 4.0
        bar(f, p, p + d * 7.0, UP, 2.0, 1.8, "stalk")
        blade(f, p + d * 7.0, d, UP, 40.0, 11.0, 5, 0.8)
    g = P[-1]          # the whole one
    drop = [g, g + X * 5.0 - UP * 10.0, g + X * 6.0 - UP * 20.0]
    lathe(f, *bent(drop, [2.0, 1.9, 2.2]), 5, 1.7, "stalk")
    q = drop[-1]
    whole = ((0.0, 3.0), (3.0, 8.0), (8.0, 14.0), (15.0, 20.0), (23.0, 24.5), (31.0, 25.6), (39.0, 25.0), (47.0, 22.4), (54.0, 17.0), (60.0, 11.0), (66.0, 6.0), (73.0, 2.4), (80.0, 0.7))
    for n, (a, b) in ((7, (0, 2)), (15, (2, 8)), (7, (8, 10)), (4, (10, 12))):
        lathe(f, [q - UP * h for h, _ in whole[a:b + 1]], [w for _, w in whole[a:b + 1]], n, 2.2, "rind", 0.96)
    return f.finish(12.0, heart=ROOM)


def snake_plant():
    """A snake plant: a crowd of stiff narrow sword leaves standing nearly straight up round the crystal, each with a hard edge, a twist and zigzag bands."""
    f = Figure()
    lathe(f, [UP * -100.0, UP * -92.0, UP * -84.0], [13.0, 17.0, 14.0], 11, 2.4, "root", root=True)
    LONG = (196.0, 132.0, 170.0, 104.0, 184.0, 146.0, 88.0, 162.0, 118.0)
    for k, long in enumerate(LONG):
        a = k * TAU / len(LONG) + 0.2
        out = polar(1.0, a)
        steps = round(long / 8.6)
        step = long / steps
        p = out * 15.0 - UP * 87.0
        lean = (0.03, 0.20, 0.10, 0.34, 0.05, 0.15, 0.42, 0.10, 0.24)[k]
        twist = (0.9, -0.7)[k % 2]
        for j in range(steps):
            t = (j + 0.5) / steps
            d = W.unit(UP + out * (0.16 * max(0.0, 1.0 - 4.0 * t) + lean * (0.5 + 0.7 * t)))
            q = p + d * step
            n = W.unit(square(polar(1.0, a + twist * t), d))
            side = W.unit(np.cross(d, n))
            half = 8.6 * min(1.0, 0.66 + 1.2 * t) * (1.0 if t < 0.66 else max(0.08, 1.0 - ((t - 0.66) / 0.35) ** 1.6))
            m = (p + q) / 2
            for s in (-1, 1):
                e = W.unit(side * s + n * 0.34)          # a gutter down the middle
                bar(f, p + e * half, q + e * half, n, 2.0, 2.6, "edge")
                if half > 2.4:
                    dark = (j + (s > 0)) % 2          # zigzag bands: one side a step behind the other
                    f.plate(m + e * half * 0.46, W.unit(np.cross(d, e)), W.unit(d - e * 0.35), (half * 0.74, 2.6 if dark else 1.0, step * (0.80 if dark else 0.60)), "band" if dark else "leaf")
            p = q
        bar(f, p, p + W.unit(UP + out * lean) * 8.0, out, 2.0, 1.8, "edge")
    return f.finish(12.0, heart=ROOM)


def square(v, d):
    """The part of v square to d."""
    return v - d * float(np.dot(v, d))


SPECIES = {
    "Lemon": (lemon, "half a lemon cut across on its bough, eight wedges round the crystal inside a solid rind, and one still whole",
        "It has no wild parent. Somebody crossed two trees, once, and every lemon since is a cutting of a cutting. Each element is its own plant."),
    "SnakePlant": (snake_plant, "a crowd of stiff narrow sword leaves standing nearly straight up round the crystal, banded in zigzags from foot to tip",
        "It breathes at night, when it is cooler, and can be forgotten for a month. People find this restful. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
