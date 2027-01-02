#!/usr/bin/env python3
"""The long way round inside a kidney (FigureFlora).

    python3 Tools/Build/passing_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from orbit_figures import globe
from primer_figures import F, X, Y, ribbon, smooth, spot
from wild_figures import ROOM
import world as W

np = W.np


def turned(f, line, axis, start, part, thick=3.2, tile=10.2, root=None):
    """A skin turned about an axis: `line` is a run of (how far along, how wide)."""
    e1 = W.unit(np.cross(axis, F + Y * 0.21))
    e2 = np.cross(axis, e1)
    for k, ((h0, r0), (h1, r1)) in enumerate(zip(line, line[1:])):
        r = (r0 + r1) / 2
        n = max(4, round(TAU * r / tile))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) * TAU / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            p, q = start + o * r0 + axis * h0, start + o * r1 + axis * h1
            d = W.unit(q - p)
            f.plate((p + q) / 2, W.unit(o - d * float(o @ d)), d, (TAU * r / n * 0.93, thick, float(np.linalg.norm(q - p)) * 0.95), part, root=k == root and i % 4 == 0)


def long_way_round():
    """What a kidney is made of a million times over: a ball of fine vessels held in a cup, a pipe that leaves the cup and wriggles, runs straight down in a long hairpin and back up, wriggles again, and empties into a wide drain that takes from many. The crystal is in the hairpin."""
    f = Figure()
    c = (-62.0, 64.0)
    cup = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for r, run in ((25.0, np.linspace(1.02 * math.pi, 2.42 * math.pi, 30)),) for a in run]
    ribbon(f, np.array(cup), (5.0, -5.0), 9.6, 3.6, "cup", step=8.6)
    globe(f, spot(c[0], c[1], 0.0), 14.0, "knot", Y)
    for v in (-1.0, 1.0):          # the vessels in and out
        a = 0.72 * math.pi + v * 0.17
        ribbon(f, np.array([(c[0] + r * math.cos(a + v * 0.004 * (r - 18.0)), c[1] + r * math.sin(a + v * 0.004 * (r - 18.0))) for r in np.linspace(20.0, 48.0, 12)]), (0.0,), 6.0, 5.0, "vessel", step=8.0)
    first = [(-41.0, 46.0), (-30.0, 60.0), (-26.0, 82.0), (-12.0, 82.0), (-10.0, 58.0), (2.0, 50.0), (6.0, 34.0), (-10.0, 26.0), (-19.0, 14.0), (-19.0, -10.0), (-19.0, -50.0), (-19.0, -92.0), (-14.0, -108.0), (0.0, -113.0),
             (14.0, -108.0), (19.0, -92.0), (19.0, -50.0), (19.0, -10.0), (19.0, 22.0), (24.0, 38.0), (24.0, 62.0), (30.0, 78.0), (44.0, 78.0), (46.0, 56.0), (58.0, 50.0), (66.0, 50.0)]
    ribbon(f, smooth(first, closed=False, passes=3), (0.0,), 8.6, 7.4, "pipe", step=8.8, root=False)
    for s in (-1.0, 1.0):
        f.plate(spot(s * 19.0, 0.0, 6.0), F, Y, (4.0, 2.4, 6.0), "pipe", root=True)
    for s in (-1.0, 1.0):
        ribbon(f, np.array([(74.0 + s * 6.0, y) for y in np.linspace(96.0, -118.0, 40)]), (0.0,), 13.0, 4.0, "drain", step=9.6)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "LongWayRound": (long_way_round, "a ball in a cup, a pipe that wriggles, runs down in a long hairpin and back, wriggles again and joins a wide drain",
        "Nothing is let go until it has been all the way down and back. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
