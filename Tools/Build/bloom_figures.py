#!/usr/bin/env python3
"""Two plants drawn prism by prism for the cells they are the small of: the Rose and the Brain Coral (FigureFlora).

    python3 Tools/Build/bloom_figures.py [Rose BrainCoral] [--elements]      # pictures, as fungi_figures.py makes them

Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is up.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from flora_figure import TAU, Figure, polar
import ground as G
import world as W

UP = np.array([0.0, 1.0, 0.0])
ROOM = fungi_figures.ROOM


def rose():
    """A garden rose: petals a golden angle apart, cupped round the crystal, lips rolled back, on a thorned stem."""
    f = Figure()
    n = 17
    for k in range(n):
        t = k / (n - 1)
        a0, r, reach, wide = k * W.GOLDEN, 8.6 + 16.5 * t, 0.72 + 1.02 * t ** 0.9, 1.02 - 0.24 * t
        base = 2.45

        def at(u, v):
            x = 2 * u - 1
            lip = max(0.0, v - 0.66) / 0.34
            th = base + (reach - base) * v * (1 - 0.10 * x * x * v)
            a = a0 + x * wide * (0.60 + 0.40 * math.sin(math.pi * min(1, 0.15 + 0.80 * v))) / max(0.62, math.sin(th) + 0.10)
            q = r + 0.8 * x * x + (0.8 + 2.4 * t) * lip * lip
            return polar(q * math.sin(th), a, q * math.cos(th))
        f.skin(at, 4 + (k > 5) + (k > 11), 4 + (k > 4) + (k > 10), 0.6, fill=0.88, closed=False, part="petal")
        for i in range(len(f.c)):
            f.first[i] = f.first[i] or (k < 3 and f.part[i] == "petal" and f.c[i][1] < -3)
    for k in range(5):                                         # sepals
        o = polar(1, (k + 0.5) * TAU / 5)
        for j, wd in enumerate((4.4, 5.0, 3.4, 1.6)):
            a = 2.80 - 0.23 * j
            q = 27.4 + 0.7 * j * j * 0.5
            c = o * q * math.sin(a) + UP * q * math.cos(a)
            f.plate(c, W.unit(c), W.unit(o - UP * 0.4), (wd, 0.7, 5.2), "sepal")
    stem = lambda t: np.array([3.0 * math.sin(2.4 * t), -26.5 - 34 * t, 2.4 * math.sin(3.1 * t)])
    f.rod([stem(t) for t in np.linspace(0, 1, 24)], 2.4, 2.4, 4.6, part="stem")
    for k in range(6):                                         # thorns, hooked down
        c = stem(0.14 + 0.14 * k)
        o = polar(1, k * W.GOLDEN)
        f.plate(c + o * 3.4 - UP * 0.5, polar(1, k * W.GOLDEN + math.pi / 2), W.unit(o - UP * 0.35), (1.5, 0.6, 3.4), "thorn")
    for k, (t, a) in enumerate(((0.42, 0.7), (0.68, 3.6))):    # two leaves, folded along the rib
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for j, wd in enumerate((2.6, 4.2, 4.6, 3.6, 1.8)):
            c = stem(t) + o * (4.0 + 3.7 * j) + UP * (1.6 * j - 0.42 * j * j)
            go = W.unit(o * 3.7 + UP * (1.6 - 0.84 * j))
            for m in (-1, 1):
                f.plate(c + side * m * wd * 0.52 + UP * wd * 0.16, W.unit(np.cross(go, side) * -1 - side * m * 0.35), go, (wd, 0.6, 3.4), "leaf")
    return f.finish(10.5, heart=ROOM)


def brain_coral():
    """A brain coral: a dome of tall walls that wind and never cross, the crystal alight behind the folds."""
    f = Figure()
    runs, _field = G.maze(12, 10.6, turns=4)
    for d in W.fibonacci(46):                                  # the old coral within, that the limbs run through
        if d[1] > -0.35:
            f.plate(d * 11.0, d, W.tangent_pair(d)[0], (3.0, 1.0, 3.0), "core", True)
    for run in runs:
        length = np.linalg.norm(np.diff(run, axis=0), axis=1).sum()
        if length < 0.7:
            continue
        for lay, (r, high, thick) in enumerate(((19.4, 3.3, 1.5), (23.0, 3.2, 1.2), (25.6, 1.4, 2.6))):    # a wall in two courses under a round lip
            p = W.resample(run, length / max(6, round(length * r / 3.5)))
            for a, b in zip(p[:-1], p[1:]):
                c = W.unit(a + b)
                L = np.linalg.norm(b - a) * r
                if c[1] < -0.30 or L < 1.2:                    # it sits on a flat foot
                    continue
                f.plate(c * r, np.cross(b - a, c), b - a, (high, thick, L * 0.88), ("foot", "wall", "lip")[lay])
    return f.finish(11.5, heart=ROOM)


# species -> (drawing, one line: the feature that names it)
SPECIES = {
    "Rose": (rose, "a cupped bloom of rolled petals round the light, on a thorned stem"),
    "BrainCoral": (brain_coral, "a dome of winding walls that never cross, lit from inside"),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
