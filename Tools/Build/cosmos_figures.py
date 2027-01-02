#!/usr/bin/env python3
"""A spiral galaxy (FigureFlora).

    python3 Tools/Build/cosmos_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def galaxy():
    """A spiral galaxy tipped toward you: a round bulge of stars with the crystal at its heart, two broad arms winding out of it and a shorter spur off each, thick near the middle and breaking into loose stars at the ends, and dark lanes between them."""
    f = Figure()
    up = W.unit(UP * 0.80 + NEAR * 0.60)
    e1 = RIGHT
    e2 = W.unit(np.cross(up, e1))

    def at(r, a, h=0.0):
        return e1 * r * math.cos(a) + e2 * r * math.sin(a) + up * h
    n = 84
    for i in range(n):          # the bulge, flattened, with a way in at the poles
        z = 1.0 - 2.0 * (i + 0.5) / n
        if abs(z) > 0.86:
            continue
        a = i * W.GOLDEN
        s = math.sqrt(1 - z * z)
        d = at(s, a, z)
        f.plate(at(31.0 * s, a, 23.0 * z), d, W.unit(np.cross(d, up)), (8.2, 4.4, 8.2), "bulge", root=i == n // 2)
    k = 0
    for arm in range(4):
        spur = arm > 1
        start = arm * math.pi + (1.05 if spur else 0.0)
        steps = 30 if spur else 74
        for s in range(steps):
            t = (s + 0.5) / steps
            turn = (0.95 + 1.5 * t) if spur else 4.3 * t
            r0 = 31.0 * math.exp(turn * 0.335)
            wide = (13.0 if spur else 25.0) * (1.0 - 0.62 * t) * min(1.0, 0.4 + 3.0 * t)
            rows = max(1, round(wide / 8.0))
            for q in range(rows):
                k += 1
                off = (q - (rows - 1) / 2) * 8.4
                fade = max(0.0, (t - 0.72) / 0.28)
                r = r0 + off + 1.4 * math.sin(k * 2.3) * (1.0 + 0.7 * fade)
                a = start + turn + 0.02 * math.sin(k * 1.9)
                size = (8.8 - 2.6 * fade - 1.3 * abs(off) / 14.0)
                f.plate(at(r, a, 2.6 * math.sin(k * 1.7) * (1 - 0.4 * t)), W.unit(up + at(0.35 * math.sin(k * 2.9), k)), W.unit(at(-math.sin(a), 0.0) + e2 * math.cos(a)), (size, 3.6, size), "arm")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "PocketGalaxy": (galaxy, "a spiral galaxy tipped toward you, a round bulge with the crystal at its heart, two broad arms winding out of it with a spur off each, breaking into loose stars at the ends",
        "Two hundred billion suns, and room for a ship. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
