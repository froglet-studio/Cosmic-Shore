#!/usr/bin/env python3
"""Plants of rivers and still water, each with one bold outline (FigureFlora).

    python3 Tools/Build/river_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

GiantPad floats, Papyrus and Cattail stand in the shallows, TravellersPalm on the bank. Few, large, plain shapes, as in bold_figures.py.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W


def giant_pad():
    """A giant water lily: round trays with turned-up rims at three heights, and one many-petalled flower standing over them."""
    f = Figure()
    trays = [(0.2, 27.0, 17.0, 0.0), (1.55, 31.0, 20.0, -3.0), (2.9, 26.0, 15.0, 2.0), (4.05, 32.0, 19.0, -1.5), (5.2, 27.0, 14.0, 3.0)]
    for a, far, R, y in trays:
        o = polar(1, a)
        c = o * far - UP * (12.0 - y)
        rings = round(R / 5.2)
        for ring in range(rings):                          # the floor: rings of wedges out to the rim, split by one notch that faces the flower
            r = R * (ring + 0.62) / (rings + 0.12)
            n = max(5, round(TAU * r / 6.6))
            for i in range(n):
                b = a + math.pi + (i + 0.5) * TAU / n
                v = polar(1, b)
                if r > 6 and math.cos(b - a) < -0.985:
                    continue
                f.plate(c + v * r, UP, v, (TAU * r / n * (0.80 if ring == 0 else 0.90), 0.9, R / (rings + 0.12) * 0.90), "pad", ring == 0 and i == 0)
        n = round(TAU * R / 6.0)
        for i in range(n):                                 # the rim, standing up
            b = a + math.pi + (i + 0.5) * TAU / n
            if math.cos(b - a) < -0.985:
                continue
            v = polar(1, b)
            f.plate(c + v * (R + 0.2) + UP * 2.2, v, UP, (TAU * R / n * 0.92, 0.9, 4.2), "rim")
        for k in range(6):                                 # its stalk, from under the heart out to the pad's middle
            t = (k + 0.5) / 6
            p = o * (4.0 + (far - 4.0) * t) - UP * (13.0 - y + 7.0 * math.sin(math.pi * t))
            q = o * (4.0 + (far - 4.0) * (t + 0.01)) - UP * (13.0 - y + 7.0 * math.sin(math.pi * (t + 0.01)))
            go = W.unit(q - p)
            f.plate(p, square(UP, go), go, (1.4, 1.4, 4.2), "stalk")
    for row, (n, r, lift, long, w) in enumerate(((8, 8.4, 0.40, 5.2, 7.4), (8, 8.0, 0.95, 4.8, 6.6), (6, 7.6, 2.1, 4.0, 5.6))):
        for k in range(n):                                 # the flower holds the crystal
            a = (k + 0.5 * (row % 2)) * TAU / n + 0.2 * row
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            strap(f, walk(o * r + UP * (2.0 * row - 3.4), lambda t, o=o, lift=lift: o + UP * lift * (0.7 + 1.1 * t), 4, long), side,
                  lambda t, w=w: w * math.sin(math.pi * min(1.0, 0.22 + 0.72 * t)) ** 0.7, thick=0.8, part="petal", root=row == 0)
    return f.finish(14.0, heart=ROOM)


def papyrus():
    """A stand of papyrus: tall bare three-sided stems, each ending in one great round burst of threads."""
    f = Figure()
    for k in range(9):
        a = k * W.GOLDEN + 0.4
        o = polar(1, a)
        tall = 42.0 + 34.0 * ((k * 0.618) % 1)
        lean = 0.10 + 0.26 * ((k * 0.37) % 1)
        base = o * (8.0 + 1.7 * k) - UP * 9.0
        steps = round(tall / 6.0)
        path = walk(base, lambda t, o=o, lean=lean: UP + o * lean * (0.3 + 1.5 * t), steps, tall / steps)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, square(polar(1, a + 0.6 * j), go), go, (1.9 - 0.7 * t, 1.5 - 0.5 * t, L * 0.92), "stem", j == 0)
        c, go, L, _ = path[-1]
        top = c + go * L / 2
        x, y = W.tangent_pair(go)
        for i in range(30):                                # the burst: a ball of threads, open underneath
            h = 1.0 - 1.35 * (i + 0.5) / 30
            r = math.sqrt(1 - h * h)
            b = i * W.GOLDEN
            v = W.unit(go * h + (x * math.cos(b) + y * math.sin(b)) * r)
            droop = W.unit(v - UP * 0.22)
            f.plate(top + v * 4.4, square(UP + x * 0.1, v), v, (0.95, 0.6, 6.0), "thread")
            f.plate(top + v * 7.6 + droop * 3.2, square(UP + x * 0.1, droop), droop, (0.8, 0.5, 6.0), "thread")
        for i in range(3):                                 # three narrow leaves under it
            b = i * TAU / 3 + k
            v = W.unit(x * math.cos(b) + y * math.sin(b) + go * 0.15 - UP * 0.25)
            f.plate(top + v * 5.4 - go * 1.6, square(go, v), v, (2.0, 0.6, 8.0), "bract")
    return f.finish(12.0, heart=ROOM)


def cattail():
    """A bed of cattails: fat velvet clubs on straight canes, among long blades that bend at the tip."""
    f = Figure()
    for k in range(8):                                     # the canes and their clubs
        a = k * W.GOLDEN
        o = polar(1, a)
        tall = 40.0 + 22.0 * ((k * 0.618 + 0.3) % 1)
        foot = o * (8.4 + 1.5 * k) - UP * 9.0
        up = W.unit(UP + o * 0.07)
        n = round(tall / 6.5)
        for j in range(n):
            f.plate(foot + up * (tall * (j + 0.5) / n), square(polar(1, a + j), up), up, (1.4, 1.2, tall / n * 0.92), "cane", j == 0)
        for j in range(4):                                 # the club: a six-sided drum, narrower at its ends
            r = 2.5 if j in (1, 2) else 2.1
            for i in range(6):
                v = square(polar(1, i * TAU / 6 + 0.26 * j), up)
                f.plate(foot + up * (tall + 2.6 + 4.3 * j) + v * r, v, up, (r * 1.02, 0.9, 3.9), "club")
        f.plate(foot + up * (tall + 22.0), polar(1, a), up, (0.9, 0.9, 6.0), "spike")
    for k in range(18):                                    # the blades
        a = k * W.GOLDEN + 1.1
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        long = 5.2 + 2.6 * ((k * 0.414) % 1)
        bend = 0.25 + 0.9 * ((k * 0.707) % 1)
        strap(f, walk(o * (8.8 + 0.75 * k) - UP * 9.0, lambda t, o=o, bend=bend: UP * (1 - 0.9 * bend * t ** 3) + o * (0.10 + bend * t ** 2.4), 9, long), side,
              lambda t: 3.1 * (1 - t) ** 0.55 + 0.3, thick=0.7, part="blade", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def travellers_palm():
    """A traveller's palm: one flat fan of paddle leaves on long stalks, all in a single plane, over a braided foot."""
    f = Figure()
    x, z = polar(1, 0.0), polar(1, math.pi / 2)
    for j in range(5):                                     # the trunk, slim, under the crystal
        for i in range(4):
            o = polar(1, i * TAU / 4 + 0.35 * j)
            f.plate(o * (2.9 + 0.12 * (4 - j)) - UP * (34.0 - 5.6 * j), o, UP, (4.4, 1.3, 5.2), "trunk", j == 4 and i == 0)
    n = 15
    for k in range(n):
        u = 2 * k / (n - 1) - 1                            # -1 .. 1 across the fan
        th = u * 1.42
        out = x * math.sin(th) + UP * math.cos(th)
        flat = x * math.cos(th) - UP * math.sin(th)
        fore = 1.0 if k % 2 else -1.0                      # stalks pass by turns in front and behind, as in the real one
        base = z * fore * 1.7 - UP * 3.0
        for j in range(6):                                 # the stalk, wide and sheathed at the foot
            f.plate(base + out * (11.4 + 4.9 * j), z, out, (3.3 - 0.36 * j, 1.5, 4.6), "stalk", j == 0)
        steps = 9
        for j in range(steps):                             # the paddle: two halves folded along the midrib, with a slit torn here and there
            t = (j + 0.5) / steps
            wide = 14.5 * math.sin(math.pi * min(1.0, 0.16 + 0.78 * t)) ** 0.55
            torn = (k * 5 + j * 3) % 7 == 0 and 1 < j < 8
            for s in (-1, 1):
                across = W.unit(flat * s + z * fore * 0.38)
                w = wide / 2 * (0.62 if torn and s == (1 if k % 2 else -1) else 0.95)
                f.plate(base + out * (40.6 + 4.3 * j) + across * (w / 2 + 0.45) + z * fore * (3.4 * t * t), W.unit(np.cross(out, across)), out, (w, 0.8, 4.05), "paddle")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "GiantPad": (giant_pad, "round trays with turned-up rims round one great flower",
        "Round trays with turned-up rims, wide enough to land a thought on, floating round one great many-petalled flower. Each element is its own plant."),
    "Papyrus": (papyrus, "tall bare stems, each ending in a round burst of threads",
        "A stand of tall bare stems, each ending in one great round burst of threads. Fly between the stems and look up. Each element is its own plant."),
    "Cattail": (cattail, "fat clubs on straight canes among long bending blades",
        "Fat velvet clubs on straight canes, standing among long blades that bend at the tip. Each element is its own plant."),
    "TravellersPalm": (travellers_palm, "one flat fan of paddle leaves on long stalks",
        "One vast flat fan of torn paddle leaves on long stalks. From the side it is almost not there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
