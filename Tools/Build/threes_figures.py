#!/usr/bin/env python3
"""A trillium (FigureFlora).

    python3 Tools/Build/threes_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def trillium():
    """A trillium: everything in threes, one bare stalk, three broad pointed leaves in one ring at its top, and before them on a short neck, turned to stand between, one flower of three wide white petals with three thin green ones showing between."""
    f = Figure()
    foot, ring = -UP * 156.0 - NEAR * 84.0, UP * 34.0 - NEAR * 46.0
    string(f, [foot, (foot + ring) / 2 - NEAR * 16.0, ring], [8.0, 7.0, 7.0], 0.95, "stem", root=True)
    n1 = W.unit(UP * 0.16 + NEAR)
    u, v = RIGHT, W.unit(np.cross(n1, RIGHT))

    def blade(c, o, n, L, wide, part, rows, sag, peak):
        s = np.cross(n, o)
        for i in range(rows):
            q = (i + 0.5) / rows
            w = wide * max(0.10, math.sin(math.pi * q ** peak)) ** 0.8
            p = c + o * (L * q) - n * sag * q ** 2 + n * sag * 0.4 * q
            g = W.unit(o - n * sag * (2 * q - 0.4) / L)
            if part == "petal":          # a petal is one sheet, a leaf is two halves
                f.plate(p, n, g, (w * 0.56, 2.4, L / rows * 0.96), part)
                for e in (-1.0, 1.0):
                    f.plate(p + s * e * w * 0.39 + n * 2.0, W.unit(n - s * e * 0.4), g, (w * 0.22, 2.4, L / rows * 0.96), part)
                continue
            for e in (-1.0, 1.0):
                f.plate(p + s * e * (w / 4 + 0.7), W.unit(n - s * e * 0.28), g, (w / 2 * 0.95, 2.4, L / rows * 0.94), part)

    for k in range(3):
        a = math.pi / 2 + TAU * k / 3
        blade(ring + (u * math.cos(a) + v * math.sin(a)) * 5.0, u * math.cos(a) + v * math.sin(a), n1, 124.0, 92.0, "leaf", 9, -8.0, 0.80)
    c = UP * 44.0 + NEAR * 8.0
    string(f, [ring, (ring + c) / 2 - NEAR * 4.0, c - NEAR * 8.0], [5.0, 4.4, 5.0], 0.95, "stem")
    n2 = W.unit(NEAR + UP * 0.16)
    u2 = W.unit(np.cross(UP, n2)); v2 = np.cross(n2, u2)
    for k in range(3):
        a = math.pi / 2 + TAU * k / 3
        o = u2 * math.cos(a) + v2 * math.sin(a)
        blade(c + o * 7.0, o, n2, 86.0, 60.0, "petal", 8, -12.0, 0.95)
        o = u2 * math.cos(a + math.pi / 3) + v2 * math.sin(a + math.pi / 3)
        blade(c + o * 7.0 - n2 * 7.0, o, n2, 60.0, 18.0, "sepal", 6, -8.0, 0.85)
        for e in (-0.35, 0.35):
            g = W.unit(u2 * math.cos(a + e) + v2 * math.sin(a + e) + n2 * 1.1)
            string(f, [c + g * 3.0, c + g * 27.0], [3.0, 4.2], 0.95, "stamen", step=8.0)
    return f.finish(22.0, heart=ROOM)


SPECIES = {
    "Trillium": (trillium, "three broad leaves in a level ring, and over them one flower of three wide petals",
        "It counts to three and stops, well satisfied. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
