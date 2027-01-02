#!/usr/bin/env python3
"""A world that takes equal shares of its ring in equal times, and light brought to a point (FigureFlora).

    python3 Tools/Build/school_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from orbit_figures import globe
from primer_figures import F, X, Y, ribbon, spot
from wild_figures import ROOM
import world as W

np = W.np


def hoop(f, c, axis, r, wide, thick, part, step=9.0, root=False, skip=None):
    """A flat ring of pieces about an axis."""
    e1 = W.unit(np.cross(axis, F + X * 0.13))
    e2 = np.cross(axis, e1)
    n = max(6, round(TAU * r / step))
    for i in range(n):
        a = (i + 0.5) * TAU / n
        o = e1 * math.cos(a) + e2 * math.sin(a)
        p = c + o * r
        if skip and skip(p):
            continue
        f.plate(p, o, np.cross(axis, o), (wide, thick, TAU * r / n * 0.93), part, root=root and i % 4 == 0)


def to_a_point():
    """Light brought to a point: five rays come in side by side, go through a bulging glass, lean together, meet, cross and part again. The crystal is where they meet."""
    f = Figure()
    glass, tall = -60.0, 46.0

    def bulge(r):
        return 13.0 * (1.0 - (r / tall) ** 2)
    for s in (-1.0, 1.0):          # the glass, in rings on both faces
        for r in (6.0, 15.0, 24.0, 33.0, 42.0):
            c = X * (glass + s * bulge(r))
            tilt = math.atan(2 * 13.0 * r / tall ** 2)
            n = max(6, round(TAU * r / 9.0))
            for i in range(n):
                q = (i + 0.5) * TAU / n
                o = Y * math.cos(q) + F * math.sin(q)
                f.plate(c + o * r, W.unit(X * s * math.cos(tilt) + o * math.sin(tilt)), np.cross(X, o), (8.0, 2.6, TAU * r / n * 0.93), "glass")
    for v in (-34.0, -17.0, 0.0, 17.0, 34.0):
        p = Y * v + X * glass
        bar(f, Y * v + X * (glass - 52.0), p - X * (bulge(abs(v)) + 3.5), 4.0, 4.0, "ray", step=9.4)
        d = W.unit(-p)
        clear = 13.0 if v == 0.0 else 17.0
        bar(f, d * -clear, p + d * (bulge(abs(v)) + 5.0), 4.0, 4.0, "ray", step=9.4, root=v == 0.0)
        bar(f, d * clear, d * 88.0, 4.0, 4.0, "ray", step=9.4, root=True)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "ToAPoint": (to_a_point, "five straight rays side by side, a glass bulging on both faces, and the rays leaning together beyond it, crossing and parting",
        "Everything in here is aimed at you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
