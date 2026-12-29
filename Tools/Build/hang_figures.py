#!/usr/bin/env python3
"""Three plants that hang from a roof, each with an outline that reads from far off (FigureFlora).

    python3 Tools/Build/hang_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Asked for by the caves, which had only GlowThreads to hang. A cell plants them on a ceiling with up pointing DOWN: +y is the fall.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W

X, Z = np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0])


def root_curtain():
    """A curtain of roots come through a cave roof: a broad flat sheet, long at both sides and short in the middle, so it hangs as a doorway."""
    f = Figure()
    half = 46.0
    n = 23
    for i in range(n):                                     # the beam: old thick roots lying along the roof
        t = (i + 0.5) / n
        x = -half + 2 * half * t
        for s in (-1, 1):
            if abs(x) < 7.0 and s < 0:
                continue
            z = s * (5.6 + 1.6 * math.sin(4.1 * t * TAU / 2 + s)) if abs(x) > 9 else s * 9.4
            f.plate(X * x + Z * z + UP * (-4.0 + 0.0022 * x * x), UP, X, (4.4, 3.0, 2 * half / n * 0.93), "beam", abs(x) < 12)
    k = 0
    for i in range(21):                                    # the roots that hang
        t = i / 20
        x = (2 * t - 1) * half
        for row in range(2):
            k += 1
            if row and i % 2 == 0:
                continue
            z = (-1) ** i * (5.0 if abs(x) > 9 else 9.6) * (1 if row == 0 else -1)
            edge = abs(2 * t - 1)
            long = (22.0 + 82.0 * edge ** 1.25) * (0.86 + 0.20 * math.sin(2.7 * k)) * (1.0 if row == 0 else 0.72)
            thick = 2.0 + 1.5 * abs(math.sin(1.9 * k)) + 0.8 * edge
            m = max(4, round(long / 6.2))
            path = walk(X * x + Z * z - UP * 1.6, lambda t, k=k: UP + X * 0.30 * math.sin(5.0 * t + 1.3 * k) * (0.4 + t) + Z * 0.26 * math.sin(4.0 * t + 2.1 * k), m, long / m)
            for j, (c, g, L, u) in enumerate(path):
                w = thick * (1.0 - 0.66 * u)
                f.plate(c, square(Z, g), g, (w, w * 0.8, L * 0.94), "root")
                if j == round(m * 0.55) and m > 6:         # one side root, thinner, falling beside it
                    s = 1 if k % 2 else -1
                    side = walk(c, lambda t, s=s: X * s * (1.0 - 1.1 * t) + UP * (0.5 + t), 5, long / m * 0.8)
                    for c2, g2, L2, u2 in side:
                        f.plate(c2, square(Z, g2), g2, (w * 0.55 * (1 - 0.5 * u2), 0.8, L2 * 0.92), "side")
            c, g, L, _ = path[-1]
            for q in (-1, 0, 1):                           # the hairs at the tip
                h = W.unit(g + X * 0.36 * q + Z * 0.2 * (q * q - 0.5))
                f.plate(c + g * L * 0.5 + h * 2.4, square(Z, h), h, (0.5, 0.5, 4.2), "hair")
    return f.finish(12.0, heart=ROOM)


def moss_beard():
    """A beard of moss: five shaggy tapering tassels under one mat, the middle one longest, each a coat of overlapping locks."""
    f = Figure()
    for r, m, w in ((9.4, 9, 6.6), (15.6, 14, 6.2), (21.0, 17, 5.0)):                                # the mat on the roof
        for k in range(m):
            a = (k + 0.5 * (r > 12)) * TAU / m
            f.plate(polar(r, a, -5.0 + 0.012 * (r - 9) ** 2 + 0.6 * math.sin(3 * a)), UP, polar(1, a + math.pi / 2), (w * 0.92, 1.4, TAU * r / m * 0.90), "mat", r < 10)
    tassels = [(0.0, 0.0, 104.0, 8.4)] + [(16.0, k * TAU / 5 + 0.3, (66.0, 46.0, 74.0, 38.0, 56.0)[k], 6.2) for k in range(5)]
    for q, (r, a, long, wide) in enumerate(tassels):
        o = polar(r, a)
        rows = round(long / 6.4)
        step = long / rows
        for j in range(rows):
            t = (j + 0.5) / rows
            belly = math.sin(math.pi * min(1.0, 0.24 + 0.80 * t)) ** 0.8
            w = max(0.7, wide * belly * (1.0 + 0.10 * math.sin(2.9 * j + q)))
            y = 2.0 + step * j
            if q == 0 and y < 10.0:                        # the middle one parts round the crystal
                w = 9.2
            sway = X * 1.6 * math.sin(2.2 * t * math.pi + q) * t + Z * 1.4 * math.sin(1.7 * t * math.pi + 2 * q) * t
            m = max(3, round(TAU * w / 5.2))
            for i in range(m):                             # a row of locks, each lying over the row below
                b = (i + 0.5 * (j % 2)) * TAU / m + 0.3 * j
                v = polar(1, b)
                g = W.unit(UP + v * (0.20 - 0.30 * t))
                L = step * (1.55 + 0.35 * math.sin(3.3 * i + 2.1 * j))
                f.plate(o + sway + v * w + UP * (y + L * 0.4), v, g, (min(4.4, TAU * w / m * 0.80), 0.9, L), "lock")
        end = o + UP * (2.0 + long)
        for i in range(3):
            h = W.unit(UP + polar(0.16, i * TAU / 3))
            f.plate(end + h * 3.0, polar(1, i), h, (0.7, 0.7, 6.4), "tip")
    return f.finish(12.0, heart=ROOM)


def fall_fern():
    """A fern that hangs: long toothed fronds that spring out from one crown under the roof and pour straight down, a fountain upside down."""
    f = Figure()
    n = 13
    for k in range(n):
        a = k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        inner = k % 3 == 2
        long = (92.0 if not inner else 62.0) * (0.84 + 0.18 * math.sin(2.3 * k + 0.6))
        m = round(long / 5.0)
        out = 1.0 if not inner else 0.45
        rib = walk(o * 8.8 - UP * 4.0, lambda t, o=o, side=side, k=k, out=out: UP * (0.16 + 1.5 * t ** 0.7) + o * out * (1.15 - 1.55 * min(1.0, 1.25 * t)) + side * 0.16 * math.sin(4 * t + k), m, long / m)
        for j, (c, g, L, t) in enumerate(rib):
            f.plate(c, square(o, g), g, (1.7 - 0.9 * t, 1.1, L * 0.93), "rib", j == 0)
            if j < 2:
                continue
            reach = 11.4 * math.sin(math.pi * min(1.0, 0.16 + 0.80 * t)) ** 0.8
            for s in (-1, 1):                              # the leaflets, in pairs, tipped down the frond
                h = W.unit(side * s + g * 0.46)
                face = square(np.cross(g, side), h)
                f.plate(c + h * (reach / 2 + 0.7), face, h, (3.1 * (1 - 0.35 * t), 0.7, reach), "leaflet")
        c, g, L, _ = rib[-1]
        f.plate(c + g * (L / 2 + 2.6), square(o, g), g, (2.0, 0.7, 5.0), "leaflet")
    for k in range(8):                                     # the crown: a knot of old stubs on the roof
        a = (k + 0.5) * TAU / 8
        o = polar(1, a)
        g = W.unit(o + UP * 0.25)
        f.plate(o * 11.4 - UP * 6.4, square(UP, g), g, (5.0, 2.4, 6.4), "crown", True)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "RootCurtain": (root_curtain, "a sheet of hanging roots, long at the sides, that makes a doorway",
        "Roots that came through the roof looking for water and kept going. They hang long at the sides and short in the middle, like a door somebody meant to leave open. Each element is its own plant."),
    "MossBeard": (moss_beard, "shaggy tapering tassels under one mat",
        "Shaggy tassels under one mat, the middle one longest. It has been growing since before the cave had an inside. Each element is its own plant."),
    "FallFern": (fall_fern, "toothed fronds that spring from the roof and pour down",
        "Toothed fronds that spring out from one crown under the roof and pour straight down. A fountain that forgot which way to fall, and was right. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
