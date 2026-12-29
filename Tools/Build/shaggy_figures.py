#!/usr/bin/env python3
"""Shaggy bodies: a sea palm, a tree aeonium and an old man cactus (FigureFlora).

    python3 Tools/Build/shaggy_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All of them stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and
+y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from crop_figures import tip
from curious_figures import square_to
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W

GOLD = 2.39996


def sea_palm():
    """A stand of sea palms: smooth thick stalks on a clutch of gripping roots, each with a mop of ribbed ribbons pouring off its top."""
    f = Figure()
    for i in range(5):
        a = i * TAU / 5
        S = (1.0, 0.66, 0.86, 0.58, 0.76)[i]
        b = polar(1, a)
        foot = b * 17.0 - UP * 18.0
        k = round(9 * S)
        trunk = walk(foot, lambda t, b=b: UP + b * (0.10 + 0.42 * t), k, 6.0)
        stalk(f, trunk, lambda t, S=S: (5.4 - 2.0 * t) * (0.6 + 0.4 * S), "stalk")
        for q in range(7):                                       # the holdfast: short roots that grip
            d = polar(1, q * TAU / 7 + a)
            for m, (r, y) in enumerate(((3.4, 1.6), (6.0, -0.4))):
                g = W.unit(d - UP * (0.35 + 0.5 * m))
                f.plate(foot + d * r + UP * y, square_to(UP, g), g, (1.9 - 0.5 * m, 1.9 - 0.5 * m, 3.4), "grip")
        o, g = tip(trunk)
        x, z = frame(g)
        n = 26
        for q in range(n):                                       # the mop
            h = (q + 0.5) / n
            d0 = W.unit(ring(g, x, z, q * GOLD) * (0.35 + 0.75 * h) + g * (1.15 - 0.8 * h))
            side = W.unit(W.np.cross(d0, UP))
            L = (4.6 + 1.2 * math.sin(q * 1.7)) * (0.55 + 0.45 * S)
            blade = walk(o + d0 * 1.2, lambda t, d0=d0: d0 * (1.0 - 0.72 * t) - UP * (2.3 * t ** 1.1), 7, L)
            for m, (c, h2, l, t) in enumerate(blade):
                w = (1.4, 2.1, 2.5, 2.6, 2.4, 1.9, 1.1)[m]
                f.plate(c, W.unit(W.np.cross(h2, side)), h2, (w, 0.7, l * 0.94), "blade")
    return f.finish(12.0, heart=ROOM)


def aeonium():
    """A tree aeonium: bare stems that fork like candlesticks, and flat on the end of every one a dish of spoon leaves."""
    f = Figure()

    def dish(o, g, R, turn):
        x, z = frame(g)
        n = 30
        for q in range(n):                                       # small and upright in the middle, broad and flat at the rim
            h = (q + 0.5) / n
            d = ring(g, x, z, turn + q * GOLD)
            lift = 1.25 * (1 - h) ** 1.6 + 0.10
            v = W.unit(d + g * lift)
            L = R * (0.34 + 0.62 * h)
            side = W.unit(W.np.cross(g, d))
            up = W.unit(W.np.cross(v, side))
            at = o + g * (1.4 * (1 - h)) + d * R * 0.10
            w = R * (0.13 + 0.24 * h)
            f.plate(at + v * L * 0.30, up, v, (w * 0.62, 0.9, L * 0.56), "leaf")
            f.plate(at + v * L * 0.78, up, v, (w, 1.0, L * 0.42), "leaf")

    def grow(at, d, level, L, w, turn, S, root=False):
        limb = walk(at, lambda t, d=d: W.unit(d) + UP * (0.95 * t if level else 0.15 * t), 4, L / 4)
        stalk(f, limb, lambda t: w * (1 - 0.18 * t), "stem", root)
        o, g = tip(limb)
        if level == 2:
            dish(o + g * 0.6, W.unit(g + UP * 0.6), (12.6, 9.6)[int(turn * 7) % 2] * S, turn)
            return
        m = 3 if level == 0 else 2
        for q in range(m):
            e = polar(1, turn + q * TAU / m)
            grow(o, UP * (0.55 + 0.20 * q) + e * (1.0 if level == 0 else 0.85), level + 1, L * (0.80 + 0.10 * q), w * 0.74, turn + 1.9 + 1.3 * q, S * (1.0, 0.86, 0.95)[q])

    for i in range(2):
        a = 0.5 + i * TAU / 2
        S = (1.0, 0.78)[i]
        b = polar(1, a)
        grow(b * 21.0 - UP * 18.0, UP + b * 0.42, 0, 24.0 * S, 5.0 * S, a, S, True)
    return f.finish(12.0, heart=ROOM)


def old_man_cactus():
    """A family of old man cacti: ribbed columns under a long white beard that hangs in locks from the crown to the knees."""
    f = Figure()
    for i in range(3):
        a = 0.2 + i * TAU / 3
        S = (1.0, 0.50, 0.74)[i]
        foot = polar(23.0, a) - UP * 18.0
        H, R = 84.0 * S, 6.0 * (0.62 + 0.38 * S)
        k = max(4, round(H / 6.5))
        lean = polar(0.05, a)
        col = walk(foot, lambda t, lean=lean: UP + lean, k, H / k)
        for m, (c, g, l, t) in enumerate(col):
            x, z = frame(g)
            r = R * (1.0 if t < 0.86 else 0.78)
            for q in range(9):                                   # the ribs
                d = ring(g, x, z, q * TAU / 9)
                f.plate(c + d * (r - 1.0), d, g, (2.7 * r / R, 2.4, l * 0.95), "rib", m == 0)
        o, g = tip(col)
        x, z = frame(g)
        for q in range(7):                                       # the bare crown
            d = ring(g, x, z, q * TAU / 7)
            h = W.unit(d * 0.8 + g)
            f.plate(o + d * R * 0.42 + g * 0.8, square_to(g, h), h, (2.0, 1.4, 3.6), "crown")
        n = round(80 * (0.35 + 0.65 * S))
        for q in range(n):                                       # the beard, thickest at the top
            h = ((q + 0.5) / n) ** 1.25
            at = o - UP * (H * 0.62 * h - 1.0)
            d = polar(1, q * GOLD)
            lock = walk(at + d * (R + 0.6), lambda t, d=d: d * (0.75 - 1.15 * t) + UP * (0.45 - 2.9 * t ** 0.5), 5, 4.8 * (0.7 + 0.3 * S))
            stalk(f, lock, lambda t: 1.5 - 0.8 * t, "beard", False)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "SeaPalm": (sea_palm, "a stand of smooth stalks, each with a mop of ribbons pouring off its top",
        "It has chosen the one rock where the waves hit hardest, and it is having a lovely time. Each element is its own plant."),
    "Aeonium": (aeonium, "bare forking stems with a flat dish of spoon leaves on the end of every one",
        "A candlestick with a green plate on every arm. Nobody has come to dinner yet. Each element is its own plant."),
    "OldManCactus": (old_man_cactus, "ribbed columns under a long beard that hangs in locks",
        "The beard is for shade. The advice is free. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
