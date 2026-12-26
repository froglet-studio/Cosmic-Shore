#!/usr/bin/env python3
"""Bodies made of holes: a corkscrew of lace, a double-walled cup and a leaf that is only its veins (FigureFlora).

    python3 Tools/Build/openwork_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All of them stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and
+y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from curious_figures import square_to
from flora_figure import TAU, Figure, polar
from garden_figures import stalk
from wild_figures import ROOM, UP, walk
import world as W


def bar(f, p, q, normal, width, thick, part, root=False, fill=0.94):
    """One prism from p to q, its face as near to `normal` as its own line allows."""
    d = q - p
    long = float(W.np.linalg.norm(d))
    d = d / long
    f.plate((p + q) / 2, W.unit(square_to(normal, d)), d, (width, thick, long * fill), part, root)


def archimedes():
    """Archimedes, a lace animal colony of the coal seas: a thick corkscrew with one lacy fan winding all the way up it."""
    f = Figure()
    per, turns, rise = 17, 4.6, 19.0
    n = round(per * turns)

    def rail(i):
        t = i / n
        y = -17.0 + rise * i / per
        r = 14.5 if y < 13.0 else 14.5 - 9.5 * min(1.0, (y - 13.0) / 42.0)
        return polar(r, i * TAU / per) + UP * y, t

    def edge(i, u):
        p, t = rail(i)
        L = (24.0 + 5.0 * math.sin(math.pi * min(1.0, 1.35 * t))) * (1.0 - 0.52 * t)
        out = polar(1, i * TAU / per)
        return p + out * (L * u) + UP * (L * (0.30 * u + 0.26 * u * u))
    rows = (0.0, 0.26, 0.51, 0.76, 1.0)
    for i in range(n):
        a, b = rail(i)[0], rail(i + 1)[0]
        bar(f, a, b, polar(1, (i + 0.5) * TAU / per), 5.2, 3.6, "screw", i % 3 == 0)
        for j in range(4):                                       # a rib out from the screw, thinner as it goes
            p, q = edge(i, rows[j]), edge(i, rows[j + 1])
            bar(f, p, q, UP - polar(0.5, i * TAU / per), 1.9 - 0.25 * j, 1.1, "rib")
        for j in (1, 2, 3, 4):                                   # and the crossbars that make the holes; the last is the rim
            p, q = edge(i, rows[j]), edge(i + 1, rows[j])
            bar(f, p, q, UP - polar(0.5, i * TAU / per), 2.6 if j == 4 else 1.4, 1.5 if j == 4 else 0.9, "rim" if j == 4 else "lace", fill=0.96 if j == 4 else 0.72)
    return f.finish(12.0, heart=ROOM)


def archaeocyath():
    """An archaeocyath, the first animal to build a reef: a stone cup inside a stone cup, thin walls full of holes between them."""
    f = Figure()

    def cup(foot, S, lean, septa, rows, top):
        axis = W.unit(UP + lean)

        def wall(y, a, r):
            return foot + axis * (y * S) + W.unit(square_to(polar(1, a), axis)) * (r * S)

        def outer(t):
            return 7.0 + 26.0 * t ** 0.72

        def inner(t):
            return max(0.0, 25.0 * (t - 0.06) ** 0.60 - 1.0) if t > 0.06 else 0.0
        H = top
        for j in range(rows):
            t0, t1 = j / rows, (j + 1) / rows
            tm = (t0 + t1) / 2
            for i in range(septa):
                a = i * TAU / septa
                side = polar(1, a + math.pi / 2)
                bar(f, wall(H * t0, a, outer(t0)), wall(H * t1, a, outer(t1)), polar(1, a), 2.4 * S, 1.6 * S, "stave", j == 0 and i % 3 == 0)
                b = a + TAU / septa                              # rungs between the staves: the holes of the outer wall
                bar(f, wall(H * t1, a, outer(t1)), wall(H * t1, b, outer(t1)), polar(1, a + TAU / septa / 2), 1.8 * S, 1.3 * S, "rung", fill=0.80)
                if inner(t0) > 3.0:
                    bar(f, wall(H * t0, a, inner(t0)), wall(H * t1, a, inner(t1)), polar(1, a), 1.9 * S, 1.2 * S, "lining")
                    if (i + j) % 2 == 0:                         # the wall between the walls, a plate with a gap over it
                        p, q = wall(H * tm, a, inner(tm) + 0.8), wall(H * tm, a, outer(tm) - 0.8)
                        bar(f, p, q, side, H * S / rows * 0.52, 0.8 * S, "septum")
        for i in range(septa):                                   # the rim: a flat ring joining the two cups
            a, b = i * TAU / septa, (i + 1) * TAU / septa
            m = (a + b) / 2
            bar(f, wall(H + 0.8, m, inner(1.0)), wall(H + 0.8, m, outer(1.0)), axis, 2 * math.pi * (inner(1.0) + outer(1.0)) / 2 * S / septa * 0.80, 1.4 * S, "rim")
        for i in range(6):                                       # holdfasts, like roots
            a = i * TAU / 6 + 0.4
            root = walk(foot + polar(5.0 * S, a) + UP * 1.6, lambda t, a=a: polar(1, a + 0.4 * math.sin(3 * t + i)) - UP * 0.10, 3, 5.0 * S)
            stalk(f, root, lambda t: (2.6 - 1.4 * t) * S, "root")
    cup(-UP * 19.0, 1.0, UP * 0.0, 16, 7, 56.0)
    cup(polar(41.0, 0.5) - UP * 19.0, 0.52, polar(0.30, 0.5), 12, 5, 56.0)
    cup(polar(38.0, 2.75) - UP * 19.0, 0.38, polar(0.40, 2.75), 10, 5, 56.0)
    for a, far in ((0.5, 36.0), (2.75, 34.0)):                   # a runner along the ground to each small one
        run = walk(polar(9.0, a) - UP * 18.4, lambda t, a=a: polar(1, a + 0.25 * math.cos(math.pi * t)), 6, (far - 9.0) / 6)
        stalk(f, run, lambda t: 3.4 - 1.0 * t, "runner")
    return f.finish(12.0, heart=ROOM)


def lace_plant():
    """The lace plant of Madagascar's rivers: a rosette of long leaves with nothing between the veins but water."""
    f = Figure()
    n = 8
    for i in range(n):
        a = i * TAU / n
        S = (1.0, 0.78, 0.92, 0.70)[i % 4]
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        up = (1.5, 2.5)[i % 2]
        stem = walk(b * 13.0 - UP * 18.0, lambda t, b=b, up=up: b * (0.5 + 0.4 * t) + UP * up, 3, 5.0 * S)
        stalk(f, stem, lambda t: 1.9, "stem")
        o, g0 = stem[-1][0] + stem[-1][1] * stem[-1][2] * 0.5, stem[-1][1]
        k = 10
        rib = walk(o, lambda t, b=b, up=up: b * (0.7 + 0.7 * t) + UP * (up * (1.0 - 1.35 * t) + 0.3 * math.sin(TAU * t)), k, 6.0 * S)
        pts = [o] + [c + g * l * 0.5 for c, g, l, t in rib]
        heads = [g0] + [g for c, g, l, t in rib]

        def at(m, u):
            t = m / k
            wide = 10.5 * S * math.sin(math.pi * (0.10 + 0.88 * t) ** 0.85)
            cup = 0.22 * wide * u * u + 0.10 * wide * math.sin(2.2 * m) * abs(u)
            nrm = W.unit(W.np.cross(v, heads[m]))
            return pts[m] + v * (wide * u) - nrm * cup
        lines = (-1.0, -0.5, 0.0, 0.5, 1.0)
        for m in range(k):
            nrm = W.unit(W.np.cross(v, heads[m + 1]))
            for u in lines:                                      # the long veins
                w = 2.4 if u == 0 else 1.7 if abs(u) == 1 else 1.0
                bar(f, at(m, u), at(m + 1, u), nrm, w * S, (1.6 if u == 0 else 1.0), "midrib" if u == 0 else "margin" if abs(u) == 1 else "vein")
            if m:
                for q in range(4):                               # and the cross veins: a ladder with holes
                    bar(f, at(m, lines[q]), at(m, lines[q + 1]), nrm, 1.0 * S, 0.8, "cross", fill=0.78)
    for s in (0, 1):                                             # a flower stem that forks into two curling combs
        a = 0.39 + s * math.pi
        b = polar(1, a)
        stem = walk(b * 12.6 - UP * 18.0, lambda t, b=b: UP + b * 0.10, 12, 5.4)
        stalk(f, stem, lambda t: 1.8 - 0.5 * t, "spike")
        o = stem[-1][0] + stem[-1][1] * stem[-1][2] * 0.5
        side = polar(1, a + math.pi / 2)
        for e in (-1, 1):
            comb = walk(o, lambda t, e=e: side * e * (0.9 - 0.9 * t) + UP * (0.8 + 0.4 * t) + b * 0.5 * t, 6, 3.6)
            for c, g, l, t in comb:
                f.plate(c, W.unit(square_to(b, g)), g, (1.4, 1.4, l * 0.9), "comb")
                for z in (-1, 1):
                    d = W.unit(W.np.cross(g, b) * z + UP * 0.4)
                    f.plate(c + d * 2.0, W.unit(square_to(b, d)), d, (1.3, 0.8, 2.6 - 1.0 * t), "petal")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Archimedes": (archimedes, "a thick corkscrew with one fan of lace winding all the way up it",
        "A staircase for something that never had feet. Each element is its own plant."),
    "Archaeocyath": (archaeocyath, "a stone cup inside a stone cup, with thin walls full of holes between them",
        "It built the first reef there ever was, and then did not stay to see what moved in. Each element is its own plant."),
    "LacePlant": (lace_plant, "a rosette of long leaves with nothing between the veins",
        "It left out everything it did not need, and what it did not need was the leaf. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
