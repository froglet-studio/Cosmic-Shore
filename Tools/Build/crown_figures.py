#!/usr/bin/env python3
"""Plants that are one crown on one stem, for four kinds of country (FigureFlora).

    python3 Tools/Build/crown_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

TreeFern for a wet forest, TableCoral for a reef, Groundsel for high cold ground, Foxglove for a meadow or a clearing.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from land_figures import bough
from wild_figures import ROOM, UP, strap, walk
import world as W


def tree_fern():
    """A tree fern: a rough straight trunk, a wide umbrella of arching feathered fronds, and new ones still coiled in the middle."""
    f = Figure()
    for j in range(8):                                     # the trunk hangs under the crystal, shaggy with old leaf bases
        for i in range(5):
            o = polar(1, i * TAU / 5 + 0.63 * j)
            go = W.unit(UP + o * 0.28)
            f.plate(o * (3.0 + 0.10 * (7 - j)) - UP * (50.0 - 5.6 * j), square(o, go), go, (3.0, 1.1, 5.3), "trunk", j == 7 and i == 0)
    n = 13
    for k in range(n):
        a = k * TAU / n
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        rise = 0.95 if k % 2 else 0.45
        path = walk(o * 7.6 + UP * (1.0 if k % 2 else -2.2), lambda t, o=o, rise=rise: o + UP * (rise - 2.0 * t ** 1.4), 11, 4.9)
        for j, (c, go, L, t) in enumerate(path):
            nrm = square(UP, go)
            f.plate(c, nrm, go, (1.5 - 0.8 * t, 1.1, L * 0.92), "rachis", j == 0)
            if j == 0:
                continue
            long = 13.0 * math.sin(math.pi * min(1.0, 0.20 + 0.76 * t)) ** 0.8
            for s in (-1, 1):                              # the leaflets, combed forward and drooping
                v = W.unit(side * s + go * 0.42 - UP * 0.22)
                f.plate(c + side * s * 1.0 + v * (long / 2 + 0.3), square(nrm, v), v, (3.2, 0.6, long), "leaflet")
    for k in range(5):                                     # the croziers
        o = polar(1, k * TAU / 5 + 0.25)
        c = o * 4.6 + UP * 7.6
        for j in range(12):
            t = j / 11
            turn = 0.0 if j < 4 else 0.62 * (j - 3)
            go = W.unit(UP * math.cos(turn) - o * math.sin(turn))
            L = 4.4 if j < 4 else 3.4 - 0.22 * (j - 4)
            f.plate(c + go * L / 2, square(polar(1, k * TAU / 5 + 0.25 + math.pi / 2), go), go, (2.0 - 0.9 * t, 1.7 - 0.7 * t, L * 0.9), "crozier", j == 0)
            c = c + go * L
    return f.finish(12.0, heart=ROOM)


def table_coral():
    """A table coral: wide flat tables one above another on short leaning columns, their edges a fringe of blunt fingers."""
    f = Figure()
    tables = [(0.3, 15.0, 27.0, 2.0), (2.5, 19.0, 21.0, 16.0), (4.5, 17.0, 23.0, -9.0), (1.4, 13.0, 15.0, 29.0)]
    for m, (a, far, R, y) in enumerate(tables):
        o = polar(1, a)
        top = o * far + UP * y
        foot = polar(8.4, a) - UP * 14.0
        d = top - UP * 1.4 - foot
        n = max(2, round(float(np.linalg.norm(d)) / 5.0))
        go = W.unit(d)
        for j in range(n):                                 # the column flares into the table
            r = 2.2 + 1.8 * (j / n) ** 2
            for i in range(4):
                v = square(polar(1, i * TAU / 4 + 0.4 * j), go)
                f.plate(foot + d * ((j + 0.5) / n) + v * r * 0.8, v, go, (r * 1.35, 1.2, float(np.linalg.norm(d)) / n * 0.92), "column", j == 0 and i == 0)
        rings = round(R / 5.0)
        for ring in range(rings):
            r = R * (ring + 0.6) / rings
            cnt = max(5, round(TAU * r / 6.4))
            for i in range(cnt):
                b = (i + 0.5 * (ring % 2)) * TAU / cnt
                v = polar(1, b)
                wave = 0.9 * math.sin(3 * b + m) * (r / R) ** 2
                c = top + v * r + UP * (wave + 1.6 * (r / R) ** 2)
                if float(np.linalg.norm(c)) < 9.5:
                    continue
                f.plate(c, W.unit(UP - v * 0.12), v, (TAU * r / cnt * 0.90, 1.2, R / rings * 0.90), "table")
        cnt = round(TAU * R / 5.0)
        for i in range(cnt):                               # the fringe
            b = i * TAU / cnt
            v = polar(1, b)
            up = 0.35 + 0.5 * ((i * 0.618) % 1)
            g = W.unit(v + UP * up)
            f.plate(top + v * (R + 1.6) + UP * (2.6 + 0.9 * math.sin(3 * b + m)), square(UP, g), g, (1.9, 1.5, 4.4), "finger")
        for i in range(round(R * 0.9)):                    # and blunt knobs standing on the table
            r = 2.2 + (R - 5.0) * math.sqrt((i + 0.5) / (R * 0.9))
            v = polar(1, i * W.GOLDEN + m)
            c = top + v * r + UP * (3.4 + 1.6 * (r / R) ** 2 + 0.9 * math.sin(3 * (i * W.GOLDEN + m) + m) * (r / R) ** 2)
            if float(np.linalg.norm(c)) > 9.5:
                f.plate(c, v, UP, (1.5, 1.5, 3.4), "finger")
    return f.finish(14.0, heart=ROOM)


def groundsel():
    """A giant groundsel: a forked trunk in a coat of dead leaves, each arm ending in one tight cabbage of stiff blades."""
    f = Figure()

    def coat(start, heading, steps, girth):
        path = walk(start, heading, steps, 5.4)
        for j, (c, go, L, t) in enumerate(path):
            for i in range(6):                             # the dead leaves hang down like thatch
                v = square(polar(1, i * TAU / 6 + 0.52 * j), go)
                g = W.unit(-go + v * 0.30)
                f.plate(c + v * girth, square(v, g), g, (girth * 0.98, 0.9, L * 1.02), "thatch", j == 0 and i == 0)
        c, go, L, _ = path[-1]
        return c + go * L / 2, go

    def head(c, go, size):
        x, y = W.tangent_pair(go)
        for row, (n, lean, long, r) in enumerate(((12, 2.4, 11.0, 4.6), (10, 1.1, 10.4, 3.7), (8, 0.52, 8.8, 2.7), (5, 0.18, 6.6, 1.5))):
            for i in range(n):
                b = (i + 0.5 * (row % 2)) * TAU / n
                v = x * math.cos(b) + y * math.sin(b)
                g = W.unit(go + v * lean)
                s = np.cross(g, square(go, g))
                strap(f, walk(c + (v * r + go * 1.1 * row) * size, lambda t, g=g, go=go: g + go * 0.35 * t, 2, long * size / 2), s,
                      lambda t: 3.6 * size * (1.0 if t < 0.5 else 0.74), thick=0.9, part="blade", fill=0.93)

    for k in range(3):                                     # three trunks stand round the crystal; two of them fork
        a = k * TAU / 3 + 0.2
        o = polar(1, a)
        end, go = coat(o * 11.5 - UP * 12.0, lambda t, o=o: UP + o * (0.08 + 0.35 * t), 5 + k, 3.2)
        if k == 0:
            head(end + go * 0.6, go, 1.25)
            continue
        side = polar(1, a + math.pi / 2)
        for m in (-1, 1):
            e2, g2 = coat(end + side * m * 3.6 + go * 2.4, lambda t, go=go, side=side, m=m: go * (0.6 + 0.7 * t) + side * m * (0.9 - 0.6 * t), 3 + (m > 0), 2.4)
            head(e2 + g2 * 0.6, g2, 0.95)
    return f.finish(14.0, heart=ROOM)


def foxglove():
    """A foxglove: one tall spire hung on one side with open bells, large below and buds above, over a rosette of broad leaves."""
    f = Figure()
    bend = lambda y: polar(1, 0.0) * -4.0 * math.sin(math.pi * min(1.0, max(0.0, y - 9.4) / 100.0))
    for j in range(20):                                    # the stem, bent a little away from the side that carries the bells
        t = (j + 0.5) / 20
        y = 9.4 + 5.0 * j
        f.plate(UP * y + bend(y), polar(1, 0.7 * j), UP, (2.6 - 1.6 * t, 2.2 - 1.3 * t, 4.7), "stem", j == 0)
    rows = 14
    for j in range(rows):
        t = j / (rows - 1)
        a = 0.95 if j % 2 else -0.95                       # two files, one each side of the front, so a bell has room under the last
        o = polar(1, a)
        size = 1.0 - 0.74 * t
        y = 27.0 + 80.0 * (1 - (1 - t) ** 1.35) * 0.96
        at = UP * y + bend(y) + o * 1.6
        go = W.unit(o - UP * (0.62 - 0.75 * t))            # a bell hangs; a bud stands out
        x, z = W.tangent_pair(go)
        f.plate(at + go * 2.2, x, go, (1.4, 1.4, 3.6), "neck")
        if t > 0.72:
            f.plate(at + go * 6.4, x, go, (2.9 * size + 1.0, 2.9 * size + 1.0, 4.2), "bud")
            continue
        s = 1.25 * size
        z0 = 4.6
        for r, r2, L in ((2.3, 3.4, 5.0), (3.5, 4.3, 5.2), (4.4, 6.6, 3.8)):
            n = 6
            flare = (r2 - r) / L
            for i in range(n):
                v = x * math.cos(i * TAU / n) + z * math.sin(i * TAU / n)
                g = W.unit(go + v * flare)
                f.plate(at + go * (z0 + L * s / 2) + v * (r + r2) / 2 * s, square(v, g), g, (TAU * (r + r2) / 2 * s / n * 0.86, 0.8, L * s * 0.92), "bell")
            z0 += L * s
    for k in range(11):                                    # the rosette
        a = k * W.GOLDEN + 0.5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * 8.6 - UP * (2.0 + 0.45 * k), lambda t, k=k, o=o: o + UP * (0.75 - 0.05 * k - 1.2 * t), 6, 4.2 + 0.12 * k), side,
              lambda t: 10.5 * math.sin(math.pi * min(1.0, 0.14 + 0.80 * t)) ** 0.7, lanes=2, thick=0.8, keel=0.22, part="leaf", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "TreeFern": (tree_fern, "an umbrella of feathered fronds on a shaggy trunk",
        "A wide umbrella of arching feathered fronds on one shaggy trunk, with new ones still coiled in the middle. Each element is its own plant."),
    "TableCoral": (table_coral, "wide flat tables one above another, fringed with fingers",
        "Wide flat tables one above another on leaning columns, fringed all round with blunt fingers. There is room to fly between them. Each element is its own plant."),
    "Groundsel": (groundsel, "forked trunks in a coat of dead leaves, each ending in a tight cabbage of blades",
        "Forked trunks wrapped in their own dead leaves against the cold, each arm ending in one tight cabbage of stiff blades. Each element is its own plant."),
    "Foxglove": (foxglove, "a tall spire hung on one side with open bells",
        "One tall spire hung on one side with open bells, large below and only buds at the top, over a rosette of broad leaves. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
