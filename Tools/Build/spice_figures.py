#!/usr/bin/env python3
"""From the spice stall: a fennel bulb, a hand of ginger and persimmons on a bare twig (FigureFlora).

    python3 Tools/Build/spice_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

None of them needs ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X, rind
from flora_figure import TAU, Figure, polar
from market_figures import bent
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def fennel():
    """A fennel bulb: fat ribbed sheaths wrapped one over another into a bulb, five round stalks standing out of its top like the fingers of a hand, and a cloud of thread-fine leaves on each."""
    f = Figure()
    lathe(f, [-UP * 43.0, -UP * 37.0], [15.0, 21.0], 12, 2.6, "foot", root=True)
    rind(f, UP * 0.0, UP, ((-35.0, 24.0), (-28.0, 35.0), (-12.0, 43.0), (6.0, 41.0), (22.0, 33.0), (36.0, 27.0), (44.0, 25.0)), 30, "sheath", lobes=6, deep=0.20, door=-FACE, turn=0.62)
    for k in range(5):
        a = (k - 2) * 0.27
        d = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * (0.16 if k % 2 else -0.12))
        p0 = UP * 44.0 + X * 11.0 * (k - 2) + FACE * (5.0 if k % 2 else -4.0)
        tall = (42.0, 60.0, 72.0, 56.0, 46.0)[k]
        P, r = bent([p0 - d * 6.0, p0 + d * tall * 0.5, p0 + d * tall], [7.6, 6.2, 4.6], 8.5)
        lathe(f, P, r, 7, 2.2, "stalk")
        side = W.unit(np.cross(d, FACE))
        for h, far in ((1, 1.0), (2, 0.86), (3, 0.70)):          # plumes: a rib, and threads off both sides of it
            for s in (-1.0, 1.0) if h > 1 else (0.0,):
                e = W.unit(d * 0.9 + side * s * 0.8 + FACE * 0.12 * s)
                q = P[-h]
                for j in range(5):
                    n = q + e * 9.0 * far
                    bar(f, q, n, FACE, 1.5, 1.4, "rib")
                    for t in (-1.0, 1.0):
                        g = W.unit(e * 0.7 + W.unit(np.cross(e, FACE)) * t)
                        long = (15.0 - 2.2 * j) * far
                        bar(f, n, n + g * long, FACE, 1.1, 1.0, "thread")
                    q = n
    return f.finish(12.0, heart=ROOM)


def ginger():
    """A hand of ginger: fat knuckles of root grown out of one another in a flat lumpy hand, each ringed all the way along and ending in a blunt cut or a round bud."""
    f = Figure()
    lay = -FACE * 2.0

    def finger(points, girth, part="root", n=12, root=False):
        P, r = bent(points, girth, 7.0)
        r = [w * (1.0 + (0.09 if k % 2 else -0.05)) for k, w in enumerate(r)]          # the rings
        end = W.unit(P[-1] - P[-2])
        P, r = list(P) + [P[-1] + end * 4.0, P[-1] + end * 6.0], list(r) + [r[-1] * 0.72, r[-1] * 0.26]
        lathe(f, P, r, n, 2.4, part, root=root)

    at = lambda x, y: X * x + UP * y + lay
    finger([at(39, 9), at(56, 16), at(74, 24), at(95, 33)], [20.0, 21.5, 22.0, 15.0], n=14, root=True)
    # the middle knuckle, hollow round the crystal and open at the back
    rind(f, UP * 0.0, W.unit(X + UP * 0.22), ((-38.0, 14.0), (-34.0, 22.0), (-26.0, 26.0), (-18.0, 24.5), (-10.0, 27.5), (-2.0, 26.0), (6.0, 28.0), (14.0, 25.5), (22.0, 27.0), (30.0, 25.0), (37.0, 22.0)), 20, "root", door=-FACE, row=7.6)
    finger([at(-40, -9), at(-56, -15), at(-76, -16), at(-98, -8)], [14.0, 19.0, 19.0, 13.0], n=14)
    # keep each finger all steeper or all flatter than 30 degrees: frame() turns over at that slope
    finger([at(-20, 24), at(-32, 40), at(-46, 54)], [17.0, 18.0, 13.0], n=13)          # lobes, short and fat, no two alike and all in one plane
    finger([at(10, 30), at(14, 44)], [15.0, 12.0], n=12)
    finger([at(60, 42), at(53, 57), at(50, 71)], [14.0, 14.5, 10.0], n=12)
    finger([at(16, -26), at(34, -33), at(56, -36)], [16.0, 16.0, 11.0], n=12)
    finger([at(-60, -40), at(-50, -54)], [14.0, 11.0], n=11)
    finger([at(88, 14), at(104, 4)], [12.0, 9.0], n=10)
    finger([at(-82, -2), at(-88, 14)], [10.0, 7.0], n=9)
    finger([at(-6, -32), at(-14, -42)], [10.0, 7.0], n=9)
    return f.finish(12.0, heart=ROOM)


def persimmon():
    """Persimmons on a bare twig: squat round fruit, each hung from a great flat collar of four broad leaves that curl at the edge, and not a leaf left on the tree."""
    f = Figure()
    back = -FACE * 12.0
    twig = [back - X * 96.0 + UP * 62.0, back - X * 52.0 + UP * 56.0, back - X * 6.0 + UP * 68.0, back + X * 40.0 + UP * 62.0, back + X * 84.0 + UP * 82.0, back + X * 112.0 + UP * 80.0]
    P, r = bent(twig, [5.8, 5.4, 5.0, 4.2, 3.0, 1.8])
    lathe(f, P, r, 6, 2.2, "twig", root=True)
    for x, d, long in ((-36.0, UP + X * 0.5, 34.0), (22.0, UP * 1.0 - X * 0.5, 40.0), (66.0, UP * 0.5 + X * 1.0 - FACE * 0.4, 32.0)):          # bare side twigs
        p = min(P, key=lambda p: abs(float(np.dot(p, X)) - x))
        lathe(f, *bent([p + W.unit(d) * 4.0, p + W.unit(d) * long * 0.6, p + W.unit(d) * long + X * 5.0], [2.6, 2.0, 1.2], 8.0), 4, 1.6, "twig")
    for x, c, lean, s in ((-2.0, UP * 0.0, 0.05, 1.0), (60.0, X * 78.0 + UP * 18.0 - FACE * 14.0, -0.14, 0.78), (-68.0, -X * 78.0 + UP * 2.0 - FACE * 12.0, 0.12, 0.74)):
        ax = W.unit(UP + X * lean)
        g = min(P, key=lambda p: abs(float(np.dot(p, X)) - x)) - UP * 5.0
        lathe(f, *bent([g, c + ax * 34.0 * s], [3.0, 3.6], 7.5), 5, 1.8, "stalk")
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        for i in range(4):          # the collar: four broad leaves
            a = (i + 0.5) * TAU / 4 + 0.25
            o, w = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            for j, (r0, r1, half, h0, h1) in enumerate(((5.0, 15.0, 8.0, 32.0, 32.0), (15.0, 26.0, 13.0, 32.0, 30.5), (26.0, 36.0, 9.5, 30.5, 34.0))):
                for t in (-1.0, 1.0):
                    p, q = (c + ax * h * s + (o * rr + w * t * half * 0.5) * s for rr, h in ((r0, h0), (r1, h1)))
                    bar(f, p, q, ax, half * 0.94 * s, 2.0, "collar")
        body = ((28.0, 6.0), (28.5, 18.0), (25.0, 32.0), (14.0, 42.0), (0.0, 45.0), (-14.0, 41.0), (-25.0, 29.0), (-29.0, 15.0), (-29.0, 4.0))
        rind(f, c, ax, [(h * s, w * s) for h, w in body], 26 if s == 1.0 else 20, "skin", lobes=4, deep=0.05, door=-FACE if s == 1.0 else None)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Fennel": (fennel, "fat ribbed sheaths wrapped into a bulb, five round stalks standing out of the top like fingers, a cloud of thread-fine leaves on each",
        "Prometheus carried the fire down from heaven hidden in the stalk of one. The bulb is only leaves holding on to each other. Each element is its own plant."),
    "GingerRoot": (ginger, "fat ringed knuckles of root grown out of one another in a flat lumpy hand, ending in blunt cuts and round buds",
        "It is not a root. It is a stem that decided to stay in bed, and every knuckle is a year. Each element is its own plant."),
    "Persimmon": (persimmon, "squat round fruit hung from great four-leaved collars on a bare twig",
        "A day too early it turns your mouth to felt. After the first frost, with the leaves all gone, it is honey. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
