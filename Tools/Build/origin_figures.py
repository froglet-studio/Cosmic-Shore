#!/usr/bin/env python3
"""Light through two doors and a cell sharing itself out (FigureFlora).

    python3 Tools/Build/origin_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, smooth, spot
from small_figures import cord
from wild_figures import ROOM
import world as W

np = W.np


def two_doors():
    """Light going through two doors at once: straight waves come up to a wall with two gaps in it, and from each gap a set of half rings spreads out beyond, the one set crossing the other, until they reach a screen where bright bands stand with dark ones between. The crystal is just beyond the wall, between the doors."""
    f = Figure()
    ahead, up, out = X, Y, F
    wall, gap = -22.0, 34.0

    def put(a, u, z=0.0):
        return ahead * a + up * u + out * z
    for k in range(4):          # the straight waves coming in
        a = wall - 12.0 - 12.0 * k
        for i in range(17):
            f.plate(put(a, (i - 8) * 9.0), out, up, (3.6, 9.0, 8.6), "straight wave")
    for i in range(-9, 10):          # the wall and its two doors
        u = i * 8.6
        if min(abs(u - gap), abs(u + gap)) < 7.0:
            continue
        for z in (-9.0, 0.0, 9.0):
            f.plate(put(wall, u, z), ahead, up, (8.4, 5.0, 8.2), "wall", root=(i == 0 and z == 0.0))
    for s in (-1.0, 1.0):          # half rings from each door
        for k in range(7):
            r = 12.0 + 12.0 * k
            n = max(4, round(math.pi * r / 9.0))
            for i in range(n):
                a = math.pi * ((i + 0.5) / n - 0.5) * 0.94
                c = put(wall + r * math.cos(a), s * gap + r * math.sin(a), 3.6 * s)
                if abs(s * gap + r * math.sin(a)) > 82.0:
                    continue
                f.plate(c, out, -ahead * math.sin(a) + up * math.cos(a), (3.4, 4.6, math.pi * r / n * 0.88), "ring")
    screen = wall + 94.0
    for i in range(-9, 10):          # the screen, with its bands
        u = i * 8.6
        bright = math.cos(TAU * gap * 2.0 * u / math.hypot(94.0, u) / 34.0) > -0.1
        for z in ((-9.0, 0.0, 9.0) if bright else (0.0,)):
            f.plate(put(screen, u, z), ahead, up, (8.4 if bright else 3.0, 5.0 if bright else 2.4, 8.2), "bright band" if bright else "dark band")
    return f.finish(13.0, heart=ROOM)


def fair_shares():
    """A cell sharing itself out, as in the best frame of the film: a round wall just beginning to narrow at its waist, a star of threads at each end, long threads bowing from star to star, and between them two sets of little bent rods being drawn apart, elbows first. The crystal is in the middle, where they have just let go."""
    f = Figure()
    wall = []
    for q in np.linspace(0, TAU, 400):
        c, s = math.cos(q), math.sin(q)
        r = 1.0 / math.sqrt((c / 98.0) ** 2 + (s / 68.0) ** 2) * (1.0 - 0.14 * math.exp(-(c / 0.22) ** 2))
        wall.append((r * c, r * s))
    ribbon(f, np.array(wall), (-9.0, 0.0, 9.0), 8.4, 3.8, "wall", step=8.6)
    pole = 72.0
    for s in (-1.0, 1.0):
        for k in range(14):          # the star at each end
            a = k * TAU / 14 + 0.2
            d = X * math.cos(a) + Y * math.sin(a)
            if math.cos(a) * -s > 0.72:
                continue
            bar(f, spot(s * pole, 0.0, 0.0) + d * 4.6, spot(s * pole, 0.0, 0.0) + d * (13.0 if math.cos(a) * s > 0 else 18.0), 2.0, 2.0, "star", step=7.0)
        for e in (0.0, 1.0):
            f.plate(spot(s * pole, 0.0, -2.0 + 4.0 * e), F, W.unit(X + Y * e), (5.0, 3.6, 5.0), "pole")
    for k, bow in enumerate((-49.0, -32.0, -16.0, 16.0, 32.0, 49.0)):          # the threads from pole to pole
        line = np.array([spot(pole * 0.95 * -math.cos(t), bow * math.sin(t) ** 0.9, 4.0 * (-1) ** k) for t in np.linspace(0.05, math.pi - 0.05, 200)])
        cord(f, line, 2.4, 2.4, "thread", step=8.0, toward=lambda p: F, root=(abs(bow) < 17.0))
    for s in (-1.0, 1.0):          # the bent rods, elbows toward their pole, arms trailing
        for k, v in enumerate((-38.0, -23.0, -8.0, 8.0, 23.0, 38.0)):
            u = 42.0 - 0.13 * abs(v) - (3.0 if k % 2 else 0.0)
            elbow = np.array([s * u, v * 0.92])
            for e in (-1.0, 1.0):
                line = smooth([tuple(elbow), (elbow[0] - s * 7.0, elbow[1] + e * 3.4), (elbow[0] - s * 21.0, elbow[1] + e * 5.2)], closed=False, passes=2)
                ribbon(f, line, (-3.0 * (-1) ** k,), 7.0, 4.8, "rod", step=7.4)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "TwoDoors": (two_doors, "straight waves coming up to a wall with two gaps, half rings spreading from each gap and crossing, and a screen of bands beyond",
        "It went through both. It always does, until you look. Each element is its own plant."),
    "FairShares": (fair_shares, "an oval wall narrowing at its waist, a star at each end, threads bowing between them, and two sets of bent rods drawn apart",
        "One for you and one for you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
