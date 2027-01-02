#!/usr/bin/env python3
"""A splash caught as it opens (FigureFlora).

    python3 Tools/Build/aloft_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def around(a):
    return A * math.cos(a) + B * math.sin(a)


def splash():
    """The moment after a drop falls in still water: a crown of it standing up from the surface with a thin wall, the lip drawn out into points and a bead thrown off each one, one round drop hanging over the middle, and rings going out flat across the water."""
    f = Figure()
    low = -88.0
    first = True
    for q in range(10):          # the water round it, in two swells
        rr = 64.0 + 8.7 * q
        n = round(TAU * rr / 9.2)
        tilt = math.cos(q * TAU / 4.5)
        for i in range(n):
            o = around((i + 0.5 * (q % 2)) * TAU / n)
            f.plate(o * rr + UP * (low + 5.0 * math.sin(q * TAU / 4.5)), W.unit(UP - o * 0.55 * tilt), W.unit(np.cross(o, UP)), (8.8, 2.4, 8.4), "ring", root=first)
            first = False
    points = 13
    for g in range(9):          # the crown's wall, leaning out
        v = g / 8
        r = 57.0 + 7.0 * math.cos(v * 3.0) + 21.0 * v * v
        y = low + 2.0 + 66.0 * v
        n = round(TAU * r / 8.8)
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            lip = 0.5 + 0.5 * math.cos(points * a)
            if v > 0.72 and lip < (v - 0.72) * 2.0:
                continue
            o = around(a)
            f.plate(o * r + UP * y, W.unit(o - UP * (0.55 * v - 0.12)), W.unit(np.cross(o, UP)), (8.5, 3.0 - 0.8 * v, 8.2), "crown")
    for i in range(points):          # points and their beads
        o = around(i * TAU / points)
        tall = 27.0 + 6.0 * math.sin(i * 2.6)
        P = [o * (72.0 + 17.0 * u) + UP * (low + 66.0 + tall * u) for u in (0.0, 0.33, 0.66, 1.0)]
        for s in range(3):
            bar(f, P[s], P[s + 1], o, 6.4 - 1.6 * s, 4.2 - 0.8 * s, "crown")
        c = P[-1] + W.unit(o * 0.5 + UP) * 6.4
        for e in range(6):
            z = 1.0 - 2.0 * (e + 0.5) / 6
            d = UP * z + around(e * W.GOLDEN) * math.sqrt(1 - z * z)
            f.plate(c + d * 4.6, d, W.unit(np.cross(d, UP + A * 0.01)), (5.6, 2.6, 5.6), "bead")
    P = [UP * (low + 4.0 + 8.8 * s) for s in range(9)]          # the column that comes back up, and the drop over it
    for s in range(8):
        w = 13.0 * (1.0 - s / 9.5) ** 1.4 + 3.4
        n = max(4, round(TAU * w / 7.0))
        for i in range(n):
            o = around((i + 0.5 * (s % 2)) * TAU / n)
            f.plate(P[s] + o * w, o, UP, (6.4, 2.6, 8.4), "drop")
    for r in range(6):
        rr = 14.0 + 8.6 * r
        n = round(TAU * rr / 9.0)
        for i in range(n):
            o = around(i * TAU / n + 0.2 * r)
            f.plate(o * rr + UP * (low + 1.0), UP, W.unit(np.cross(o, UP)), (8.4, 2.2, 8.2), "ring")
    c = UP * 0.0          # the drop hangs round the crystal
    for i in range(54):
        z = 1.0 - 2.0 * (i + 0.5) / 54
        d = UP * z + around(i * W.GOLDEN) * math.sqrt(1 - z * z)
        f.plate(c + d * 18.0, d, W.unit(np.cross(d, UP + A * 0.01)), (7.6, 3.0, 7.6), "drop")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SplashCrown": (splash, "the moment after a drop falls in still water, a thin crown standing up from the surface with a bead thrown off every point and rings going out across it",
        "It has not finished happening. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
