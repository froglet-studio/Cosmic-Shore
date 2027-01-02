#!/usr/bin/env python3
"""A coast that never gets any smoother, a moment between two particles, and a great many falls that come out as a hill (FigureFlora).

    python3 Tools/Build/curve_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, spot
from wild_figures import ROOM
import world as W

np = W.np


def endless_coast():
    """The curve that is all corners: a triangle with a smaller triangle standing on the middle of every side, and a smaller one on the middle of every side of that, and again. The line gets longer every time and never leaves the room. The crystal is in the open middle."""
    f = Figure()
    side = 180.0
    pts = [np.array([side / math.sqrt(3) * math.cos(a), side / math.sqrt(3) * math.sin(a)]) for a in (math.pi / 2, math.pi / 2 - TAU / 3, math.pi / 2 - 2 * TAU / 3)]
    for _ in range(3):
        out = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            d = (q - p) / 3
            n = np.array([-d[1], d[0]])
            out += [p, p + d, p + d * 1.5 + n * math.sqrt(3) / 2, p + d * 2]
        pts = out
    n = len(pts)
    near = sorted(range(n), key=lambda i: float(np.linalg.norm(pts[i] + pts[(i + 1) % n])))[:12:4]
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        m, d = (p + q) / 2, (q - p) / float(np.linalg.norm(q - p))
        for z in (0.0,):
            f.plate(spot(m[0], m[1], z), X * -d[1] + Y * d[0], X * d[0] + Y * d[1], (6.4, 2.4, float(np.linalg.norm(q - p)) * 0.80), "coast", root=i in near)
    return f.finish(13.0, heart=ROOM)


def for_a_moment():
    """A moment in the life of the very small, as physicists scribble it: two straight lines meet, a wavy line runs on from there, opens into a round loop, closes again, runs on wavy, and parts into two straight lines. Every straight line and the loop carry arrowheads. The crystal is in the loop."""
    f = Figure()
    r, end, far = 31.0, 74.0, 116.0
    loop = np.array([(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0.0, TAU, 60)])
    ribbon(f, loop, (0.0,), 7.0, 3.4, "loop", step=8.4, root=True)
    for s in (-1.0, 1.0):
        xs = np.linspace(r + 5.0, end, 90)
        wave = np.array([(s * x, 9.0 * math.sin((x - r - 5.0) / (end - r - 5.0) * 2.5 * TAU)) for x in xs])
        ribbon(f, wave, (0.0,), 6.0, 3.4, "wave", step=6.6)
        for v in (-1.0, 1.0):
            a, b = np.array([s * (end + 5.0), v * 3.0]), np.array([s * far, v * 62.0])
            bar(f, spot(a[0], a[1], 0.0), spot(b[0], b[1], 0.0), 7.0, 3.4, "line", step=9.0)
            d = (b - a) / float(np.linalg.norm(b - a)) * (1.0 if s * v > 0 else -1.0)          # which way it is going
            head(f, (a + b) / 2, d)
    for v in (-1.0, 1.0):
        head(f, np.array([0.0, v * r]), np.array([-v, 0.0]))
    return f.finish(13.0, heart=ROOM)


def head(f, at, d):
    """An arrowhead at a place in the picture's plane."""
    n = np.array([-d[1], d[0]])
    for t in (-1.0, 1.0):
        c = at + n * t * 6.4 - d * 2.6
        e = d * 0.72 - n * t * 0.70
        f.plate(spot(c[0], c[1], 0.0), F, X * e[0] + Y * e[1], (4.4, 4.4, 10.4), "arrow")


def mostly_middle():
    """A great many falls through rows of pegs, left or right by chance at every one, and a hill of them underneath: tall in the middle, falling away the same on both sides. The crystal is between the last pegs and the top of the hill."""
    f = Figure()
    for j in range(9):          # the pegs
        for i in range(j + 1):
            f.plate(spot((i - j / 2) * 15.2, 112.0 - 10.2 * j, 0.0), F, W.unit(X + Y), (5.4, 5.4, 5.4), "peg", root=j == 8 and i == 4)
    low = -104.0
    for i in range(-10, 11):          # what gathers under them
        tall = 5.0 + 82.0 * math.exp(-(i / 4.4) ** 2)
        n = max(1, round(tall / 10.0))
        for k in range(n):
            f.plate(spot(i * 8.8, low + tall * (k + 0.5) / n, 0.0), F, Y, (7.6, 9.0, tall / n * 0.95), "heap", root=abs(i) < 2 and k == n - 1)
    for i in range(-10, 12):          # the walls between the bins
        bar(f, spot((i - 0.5) * 8.8, low - 12.6, 0.0), spot((i - 0.5) * 8.8, low - 3.4, 0.0), 9.0, 2.0, "bin", step=9.4, face=X)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "EndlessCoast": (endless_coast, "a six-pointed line with a smaller point standing on every side, and a smaller one on every side of that",
        "It is longer than anything, and you can see all of it from here. Each element is its own plant."),
    "ForAMoment": (for_a_moment, "two straight lines meeting, a wavy line running on, a round loop, a wavy line again and two straight lines parting, with arrowheads",
        "It was never quite there, and everything depends on it. Each element is its own plant."),
    "MostlyMiddle": (mostly_middle, "a triangle of pegs over a row of columns, the middle ones tall and the rest falling away evenly to both sides",
        "Left or right, left or right. And then this, every time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
