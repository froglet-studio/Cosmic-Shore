#!/usr/bin/env python3
"""A thing outrunning its own noise, the wall of a cell with a way through it, and the twisted ladder coming undone (FigureFlora).

    python3 Tools/Build/haste_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, spot
from small_figures import cord
from wild_figures import ROOM
import world as W

np = W.np


def outrun():
    """A dart going faster than the noise it makes: every ring of noise it left behind is still spreading, the oldest the widest, and they have piled up along two straight lines that meet at its nose. The crystal is between two of the rings."""
    f = Figure()
    tip, s = 120.0, 0.56
    lean = math.asin(s)
    for k, r in enumerate((13.0, 25.0, 37.0, 49.0, 61.0)):
        c = tip - r / s
        ring = np.array([(c + r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.pi, math.pi + TAU, 60)])
        ribbon(f, ring, (0.0,), 7.0, 3.6, "ring", step=8.4, root=r > 30.0)
    for side in (-1.0, 1.0):          # the two lines they pile up on
        d = np.array([-math.cos(lean), side * math.sin(lean)])
        o = np.array([math.sin(lean), side * math.cos(lean)]) * 4.6
        run = [np.array([tip, 0.0]) + d * q + o for q in np.linspace(28.0, 172.0, 24)]
        ribbon(f, np.array(run), (4.0, -4.0), 7.6, 5.0, "shock", step=9.0)
    for q, size in ((20.0, 5.0), (10.6, 9.0), (0.6, 11.0), (-9.4, 11.0)):          # and the dart itself
        f.plate(spot(tip + 6.0 + q, 0.0, 0.0), F, X, (size, size, 9.4), "dart")
    for v in (-1.0, 1.0):          # swept wings
        for k in range(3):
            f.plate(spot(tip + 5.0 - 6.4 * k, v * (9.5 + 6.6 * k), 0.0), F, W.unit(-X * 0.72 + Y * v * 0.7), (11.0 - 2.0 * k, 3.0, 8.8), "dart")
    return f.finish(13.0, heart=ROOM)


def way_through():
    """The wall of a living cell, close up: two sheets of round heads back to back, each head with two wavering tails hanging into the middle, and one ring of tall staves standing right through both. The crystal hangs in the ring."""
    f = Figure()
    ahead = W.unit(F * 0.90 + Y * 0.44)
    up = W.unit(Y - ahead * float(Y @ ahead))
    x = np.cross(up, ahead)
    for i in range(8):          # the ring of staves
        a = (i + 0.5) * TAU / 8
        o = x * math.cos(a) + ahead * math.sin(a)
        bar(f, o * 20.0 - up * 46.0, o * 20.0 + up * 46.0, 12.6, 4.0, "stave", step=9.4, face=o, root=True)
    for i in range(-6, 7):
        for j in range(-2, 3):
            u, v = i * 13.4 + (6.7 if j % 2 else 0.0), j * 12.6
            if math.hypot(u, v) < 32.0 or abs(u) > 82.0:
                continue
            for s in (-1.0, 1.0):
                head = x * u + ahead * v + up * s * 31.0
                f.plate(head, ahead, up, (9.6, 9.6, 9.6), "head")
                for t in (-1.0, 1.0):
                    a = head - up * s * 5.4 + x * t * 2.7
                    m = a - up * s * 10.0 + x * t * 1.2
                    b = m - up * s * 11.0 - x * t * (2.0 if (i + j) % 2 else 0.4)
                    for p, q in ((a, m), (m, b)):
                        d = W.unit(q - p)
                        f.plate((p + q) / 2, W.unit(ahead - d * float(ahead @ d)), d, (3.0, 3.0, float(np.linalg.norm(q - p)) * 0.94), "tail")
    return f.finish(13.0, heart=ROOM)


def undone():
    """The twisted ladder coming undone so that it can be copied: below, two rails wound round each other with a rung at every step; above, the rails parted like the two arms of a Y, each still carrying its half of every rung. The crystal is in the fork."""
    f = Figure()
    r, fork, low, high = 25.0, -14.0, -108.0, 92.0

    def rail(y, s):
        if y < fork:
            a = (y - fork) / 62.0 * TAU * 0.86
            return X * s * r * math.cos(a) + F * s * r * math.sin(a) + Y * y
        t = (y - fork) / (high - fork)
        return X * s * (r + 40.0 * t ** 0.85 + 8.0 * math.sin(t * math.pi)) + Y * y + F * s * 7.0 * math.sin(t * TAU)
    for s in (-1.0, 1.0):
        cord(f, [rail(y, s) for y in np.linspace(low, high, 400)], 9.6, 4.6, "rail", step=9.4,
             toward=lambda p: W.unit(np.array(p - Y * float(p @ Y)) + F * 0.01), root=False)
    for k in range(9):          # whole rungs below
        y = fork - 8.0 - 10.4 * k
        a, b = rail(y, -1.0), rail(y, 1.0)
        d = W.unit(b - a)
        bar(f, a + d * 4.0, b - d * 4.0, 4.6, 4.6, "rung", step=10.4, face=Y, root=k == 0)
    for k in range(9):          # and halves above
        y = fork + 13.0 + 10.4 * k
        for s in (-1.0, 1.0):
            a = rail(y, s)
            bar(f, a - X * s * 4.0, a - X * s * (20.0 if (k + (s > 0)) % 2 else 25.0), 4.6, 4.6, "half rung", step=10.4, face=Y, root=k == 1)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Outrun": (outrun, "five rings, each wider than the last and all touching the same two straight lines, which meet at the nose of a small dart",
        "You will hear it when it has gone. Each element is its own plant."),
    "WayThrough": (way_through, "two sheets of round heads back to back, two thin tails hanging inward from every head, and a ring of tall staves standing through both",
        "Everything alive is on one side of this or the other. Here is the way through. Each element is its own plant."),
    "Undone": (undone, "a ladder twisted below and parted like a Y above, each rail still carrying its half of every rung",
        "One of it, about to be two. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
