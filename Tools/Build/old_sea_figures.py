#!/usr/bin/env python3
"""Old forms: a wire coral, a powder puff and a stromatolite (FigureFlora).

    python3 Tools/Build/old_sea_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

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
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W

GOLD = 2.39996


def wire_coral():
    """A wire coral: one long whip wound up and out into a coil round the crystal, small flowers all along its outer side."""
    f = Figure()
    turns, steps = 3.6, 86
    pts = []
    for j in range(steps + 1):
        t = j / steps
        a = turns * TAU * t
        r = 14.6 + 3.0 * math.sin(math.pi * t) + 9.0 * max(0.0, t - 0.78) / 0.22
        pts.append(polar(r, a) + UP * (-17.0 + 54.0 * t))
    for j in range(steps):
        c, d = (pts[j] + pts[j + 1]) / 2, pts[j + 1] - pts[j]
        L, g, t = float(W.np.linalg.norm(d)), W.unit(d), j / steps
        o = square_to(polar(1, turns * TAU * (t + 0.5 / steps)), g)
        w = 3.2 - 1.7 * t
        f.plate(c, o, g, (w, w, L * 0.95), "whip", j == 0)
        v = W.unit(W.np.cross(g, o))
        if j % 2:                                                # a flower: three arms, up, out and down
            for s in (-1, 0, 1):
                e = W.unit(o + v * s * 0.95)
                f.plate(c + e * (w * 0.5 + 2.2), square_to(g, e), e, (1.4, 1.0, 3.8 - 1.0 * t), "polyp")
    for i in range(5):                                           # what it holds on with
        b = polar(1, i * TAU / 5)
        g = W.unit(b - UP * 0.35)
        f.plate(pts[0] + g * 3.4 - UP * 0.6, square_to(UP, g), g, (3.0, 1.6, 5.2), "foot", True)
    return f.finish(12.0, heart=ROOM)


def powder_puff():
    """A powder puff: a low spreading bush, a round burst of long threads at the end of every branch, leaves like feathers."""
    f = Figure()
    n = 5
    for i in range(n):
        a = 0.3 + i * TAU / n
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        S = (1.0, 1.25, 0.85, 1.15, 0.95)[i]
        k = round(8 * S)
        bough = walk(b * 5.0 - UP * 18.0, lambda t, b=b, v=v, i=i: b * (1.25 - 0.75 * t) + UP * (0.45 + 0.9 * t) + v * 0.3 * math.sin(4 * t + i), k, 5.6)
        stalk(f, bough, lambda t: 3.4 - 1.5 * t, "bough")
        c0, g = tip(bough)
        x, z = frame(g)
        lathe(f, c0, g, [(0, 1.6), (3.0, 2.8)], 6, "cup", 1.2)
        o = c0 + g * 3.0
        m = 34
        for q in range(m):                                       # the burst: threads to every side but back down the branch
            h = 1.0 - 1.45 * (q + 0.5) / m
            r = math.sqrt(max(0.0, 1 - h * h))
            d = W.unit(g * h + ring(g, x, z, q * GOLD) * r)
            L = (15.0 if q % 3 else 17.6) * S ** 0.5
            f.plate(o + d * (2.4 + L * 0.25), square_to(g + x * 0.01, d) if abs(h) < 0.98 else x, d, (0.8, 0.8, L * 0.48), "thread")
            f.plate(o + d * (2.4 + L * 0.76), square_to(g + x * 0.01, d) if abs(h) < 0.98 else x, d, (0.8, 0.8, L * 0.48), "thread")
            f.plate(o + d * (3.2 + L), square_to(g + x * 0.01, d) if abs(h) < 0.98 else x, d, (1.9, 1.9, 1.4), "dust")
        for j in range(2, k - 1):                                # feather leaves, one a node, side after side
            s = 1 if j % 2 else -1
            d = W.unit(v * s + b * 0.35 + UP * 0.25)
            rib = walk(bough[j][0] + d * 1.8, lambda t, d=d: d - UP * 0.5 * t, 3, 5.2)
            stalk(f, rib, lambda t: 0.9, "rib", False)
            for c, h, L, t in rib:
                w = W.unit(W.np.cross(h, UP))
                for e in (-1, 1):
                    for u in (-0.25, 0.25):
                        dd = W.unit(w * e + h * 0.45)
                        f.plate(c + h * L * u + dd * 2.9, square_to(UP, dd), dd, (1.7, 0.7, 4.8 - 1.4 * t), "leaf")
    return f.finish(12.0, heart=ROOM)


def stromatolite():
    """A stromatolite: a ring of stone cushions, each built of thin floors laid one on the last, the tops still alive."""
    f = Figure()
    domes = [(22.6, 0.2, 9.8, 7), (22.0, 1.45, 7.6, 4), (23.4, 2.65, 10.4, 10), (21.4, 3.95, 7.8, 3), (22.6, 5.15, 9.0, 6)]
    for k, (r, a, wide, floors) in enumerate(domes):
        at = polar(r, a) - UP * 17.0
        for j in range(floors + 3):                              # flat round floors, each of three planks, the last three a dome
            over = max(0, j - floors + 1)
            R = wide * (0.84 + 0.16 * math.sin(math.pi * 0.8 * j / floors)) * (1.0 if j % 2 else 0.88)
            R = R if not over else wide * math.sqrt(max(0.05, 1.0 - (over / 3.6) ** 2)) * 0.92
            y = 3.0 * j - 0.25 * over * over
            live = j >= floors
            u = k + (j % 3) * 0.5                                # a round floor from three planks, turned a little each time
            b, v = polar(1, u), polar(1, u + math.pi / 2)
            for s, wd, ln in ((0, 0.76, 1.92), (-1, 0.50, 1.36), (1, 0.50, 1.36)):
                f.plate(at + b * s * R * 0.655 + UP * y, UP, v, (R * wd, 2.0 if j % 2 else 1.4, R * ln), "mat" if live else ("floor" if j % 2 else "seam"), j == 0)
        top = at + UP * (3.0 * (floors + 2) - 1.0)
        for i in range(7):                                       # threads that catch the sand
            b = polar(1, i * TAU / 7 + 2 * k)
            g = W.unit(UP + b * 0.7)
            f.plate(top + b * wide * 0.34 + g * 3.4, square_to(b, g), g, (0.9, 0.9, 5.4), "hair")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "WireCoral": (wire_coral, "one long whip wound into a coil round the crystal, with small flowers all along it",
        "One stem, no branches, no hurry. It has gone round three and a half times so far. Each element is its own plant."),
    "PowderPuff": (powder_puff, "a low bush with a round burst of long threads at the end of every branch",
        "Every flower is a small explosion that has been asked to wait. Each element is its own plant."),
    "Stromatolite": (stromatolite, "a ring of stone cushions built of thin floors, with the tops still alive",
        "The oldest thing alive here. It has been building the same step for three billion years. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
