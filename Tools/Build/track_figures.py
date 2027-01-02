#!/usr/bin/env python3
"""What is left by things too small and quick to see, one becoming two becoming four, and the small hard middle of an atom (FigureFlora).

    python3 Tools/Build/track_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from orbit_figures import globe
from primer_figures import F, X, Y, ribbon, spot
from wild_figures import ROOM
import world as W

np = W.np


def curl(start, heading, bend, tight, steps, size=2.0):
    """A track that bends more and more as the thing slows down: points in the picture's plane."""
    p, a, k = np.array(start, float), heading, bend
    out = [p.copy()]
    for _ in range(steps):
        p = p + size * np.array([math.cos(a), math.sin(a)])
        a += k * size
        k *= tight
        out.append(p.copy())
    return np.array(out)


def soon_gone():
    """The trails of small quick things in a bath of bubbles: a sheaf of nearly straight ones going up through it side by side, small tight curls knocked off two of them, and out of one bare place a pair that bend away from each other, one to the left in a wide curl and one to the right in a tight one. The crystal is in the open just above the place where the pair began."""
    f = Figure()
    for x0, x1, z in ((-96.0, -84.0, -8.0), (-74.0, -66.0, 7.0), (-40.0, -52.0, -8.0), (61.0, 77.0, 6.0), (71.5, 87.5, 1.0)):          # going through
        ribbon(f, np.array([(x0 + (x1 - x0) * q + 2.0 * math.sin(q * 2.6), -118.0 + 236.0 * q) for q in np.linspace(0.0, 1.0, 80)]), (z,), 3.4, 3.4, "through", step=9.6)
    pair = (4.0, -34.0)
    ribbon(f, curl((pair[0] - 2.6, pair[1] + 3.0), math.pi / 2 + 0.34, 0.0128, 1.0118, 196), (0.0,), 5.0, 4.4, "curl", step=8.0, root=True)
    ribbon(f, curl((pair[0] + 2.6, pair[1] + 3.0), math.pi / 2 - 0.34, -0.0225, 1.0175, 116), (2.0,), 5.0, 4.4, "curl", step=8.0, root=True)
    ribbon(f, curl((66.0, -92.0), math.pi / 2 + 1.0, 0.085, 1.035, 40, 1.8), (5.0,), 3.4, 3.4, "small curl", step=6.0)
    ribbon(f, curl((-68.0, 70.0), math.pi / 2 - 1.0, -0.07, 1.03, 44, 1.8), (5.0,), 3.4, 3.4, "small curl", step=6.0)
    return f.finish(13.0, heart=ROOM)


def two_four_eight():
    """How anything begins: one round cell, then two in the same coat, then four, then eight, then a ball of many, set out in a ring like the hours of a clock. Each is held in a thin hoop. The crystal is in the middle of the ring."""
    f = Figure()
    around, coat = 67.0, 29.0
    cells = [[(0.0, 0.0, 0.0, 19.0)], [(0.0, -11.4, 0.0, 11.4), (0.0, 11.4, 0.0, 11.4)],
             [(-10.6, -10.6, 0.0, 9.6), (10.6, -10.6, 0.0, 9.6), (-10.6, 10.6, 0.0, 9.6), (10.6, 10.6, 0.0, 9.6)],
             [(17.6 * math.cos(a + 0.4), 17.6 * math.sin(a + 0.4), 4.0, 7.6) for a in (0.0, TAU / 4, TAU / 2, 3 * TAU / 4)] + [(17.6 * math.cos(a + 1.18), 17.6 * math.sin(a + 1.18), -4.0, 7.6) for a in (0.0, TAU / 4, TAU / 2, 3 * TAU / 4)],
             [(0.0, 0.0, 8.0, 5.6)] + [(11.6 * math.cos(k * TAU / 6), 11.6 * math.sin(k * TAU / 6), 4.0, 5.6) for k in range(6)] + [(19.0 * math.cos((k + 0.5) * TAU / 9), 19.0 * math.sin((k + 0.5) * TAU / 9), -6.0, 5.0) for k in range(9)]]
    for k, group in enumerate(cells):
        a = math.pi / 2 - (k + 0.0) * TAU / 5
        c = np.array([around * math.cos(a), around * math.sin(a)])
        hoop = np.array([(c[0] + coat * math.cos(b), c[1] + coat * math.sin(b)) for b in np.linspace(a + math.pi, a + math.pi + TAU, 60)])
        ribbon(f, hoop, (0.0,), 7.0, 2.8, "coat", step=8.6, root=True)
        for u, v, z, r in group:
            at = spot(c[0] + u, c[1] + v, z)
            if r < 8.0:
                f.plate(at, F, Y, (r * 1.5,) * 3, "cell")          # the small ones are one block each
            else:
                globe(f, at, r, "cell", Y)
        b = a - TAU / 10          # an arrow to the next
        if k < 4:
            m, d = np.array([math.cos(b), math.sin(b)]) * around, np.array([math.sin(b), -math.cos(b)])
            n = np.array([-d[1], d[0]])
            for t in (-1.0, 1.0):
                e = d * 0.70 - n * t * 0.72
                p = m + n * t * 4.6 + d * 1.0
                f.plate(spot(p[0], p[1], 0.0), F, X * e[0] + Y * e[1], (4.0, 4.0, 11.0), "arrow")
    return f.finish(13.0, heart=ROOM)


def mostly_empty():
    """How the middle of an atom was found: small quick things fired side by side at one tiny heavy ball. The outer ones hardly notice, the nearer ones swing wide, and the one that goes straight at it is thrown back the way it came. The crystal is inside the ball."""
    f = Figure()
    globe(f, X * 0.0, 13.5, "ball", W.unit(Y + F * 0.4), root=True)
    push = 8.0
    for b in (-4.0, 9.0, -14.0, 20.0, -25.0, 32.0, -37.0, 45.0, -50.0):
        for s in (1.0,):
            p, v, out = np.array([-118.0, s * b]), np.array([1.0, 0.0]), []
            for _ in range(900):
                out.append(p.copy())
                r = float(np.linalg.norm(p))
                v = v + push * p / r ** 3 * 0.5
                p = p + v * 0.5
                if len(out) > 60 and (abs(p[0]) > 112.0 or abs(p[1]) > 104.0) and float(p @ v) > 0:
                    break
            run = np.array(out)
            ribbon(f, run, (0.0,), 4.4, 4.4, "path", step=9.2)
            end, d = run[-1], (run[-1] - run[-8]) / float(np.linalg.norm(run[-1] - run[-8]))
            n = np.array([-d[1], d[0]])
            for t in (-1.0, 1.0):          # an arrowhead at the end of every path
                e = d * 0.76 - n * t * 0.65
                z = end + n * t * 5.2 - d * 0.4
                f.plate(spot(z[0], z[1], 0.0), F, X * e[0] + Y * e[1], (4.4, 4.4, 12.0), "arrow")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SoonGone": (soon_gone, "a sheaf of long straight lines, small tight curls beside two of them, and one pair of lines bending away from each other out of one place, wide to the left and tight to the right",
        "It was here for less than no time, and it signed its name. Each element is its own plant."),
    "TwoFourEight": (two_four_eight, "five hoops in a ring with an arrow from each to the next: one ball in the first, then two, four, eight and a great many",
        "You did this once. Everyone does. Each element is its own plant."),
    "MostlyEmpty": (mostly_empty, "nine paths side by side coming at one small ball, the outer ones nearly straight, the nearer ones swung wide and one thrown back, with arrowheads",
        "Nearly all of them went straight through. It was the others that mattered. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
