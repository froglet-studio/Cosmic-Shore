#!/usr/bin/env python3
"""Plants of ice and high cold ground (FigureFlora).

    python3 Tools/Build/cold_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

FrostFlower grows on new ice, CottonGrass in the bog beside it, Edelweiss and Gentian on the rock above. Low plants with one bold shape each.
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


def frost_flower():
    """A frost flower: feathers of ice that sprang up in a ring from new ice, each a stem with straight barbs at sixty degrees."""
    f = Figure()
    third = math.pi / 3
    for row, (n, lean, steps, r0, y0) in enumerate(((6, 0.42, 8, 8.4, 2.0), (6, 1.15, 9, 8.8, -1.6), (6, 3.2, 7, 9.2, -5.2))):
        for k in range(n):
            a = (k + 0.5 * (row % 2)) * TAU / n + 0.12 * row
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            for j, (c, go, L, t) in enumerate(walk(o * r0 + UP * y0, lambda t, o=o, lean=lean: UP + o * lean * (1 + 0.25 * t), steps, 5.0)):
                nrm = W.unit(np.cross(side, go))
                f.plate(c, nrm, go, (2.0 - 1.2 * t, 1.6 - 0.8 * t, L * 0.93), "stem", j == 0)
                if j == 0 or j == steps - 1:
                    continue
                long = 11.5 * (1 - t) ** 0.75 + 1.6
                for s in (-1, 1):                          # the barbs, dead straight
                    v = W.unit(go * math.cos(third) + side * s * math.sin(third))
                    base = c + side * s * 0.9
                    f.plate(base + v * (long / 2 + 0.4), nrm, v, (1.7, 0.7, long), "barb")
                    if long > 7.0:                         # and barbs on the barbs
                        for u in (0.42, 0.72):
                            w = W.unit(v * math.cos(third) + go * math.sin(third) * 0.9)
                            f.plate(base + v * (long * u + 0.4) + w * 1.9, nrm, w, (1.0, 0.6, 2.6), "spur")
    return f.finish(12.0, heart=ROOM)


def edelweiss():
    """An edelweiss: a flat many-pointed star of felted leaves, long and short by turns, round a cushion of small round heads."""
    f = Figure()
    tilt = W.unit(UP + polar(1, 0.6) * 0.22)
    x, z = W.tangent_pair(tilt)
    for row, (n, long, wide, y, droop) in enumerate(((8, 4.3, 9.6, -0.6, 0.20), (8, 3.1, 8.0, 3.2, 0.06))):
        for k in range(n):                                 # the star
            a = (k + 0.5 * row) * TAU / n + 0.05 * math.sin(3.7 * k)
            o = x * math.cos(a) + z * math.sin(a)
            side = -x * math.sin(a) + z * math.cos(a)
            L = long * (1.0 + 0.13 * math.sin(2.3 * k + row))
            strap(f, walk(o * 13.5 + tilt * y, lambda t, o=o, droop=droop: o + tilt * (0.16 - 2 * droop * t), 6, L), side,
                  lambda t, wide=wide: wide * math.sin(math.pi * min(1.0, 0.22 + 0.76 * t)) ** 0.75, lanes=2, thick=1.3, keel=0.16, part="star", root=row == 0, fill=0.93)
    heads = [(0.0, 0.0, 11.4)] + [(11.4, i * TAU / 6 + 0.2, 8.6) for i in range(6)]
    for r, a, y in heads:                                  # the heads: domes of upright scales, shoulder to shoulder
        c = (x * math.cos(a) + z * math.sin(a)) * r + tilt * y
        f.plate(c + tilt * 3.9, tilt, x, (3.6, 1.6, 3.6), "head")
        for n, q, h, lean, tall in ((6, 3.1, 2.2, 0.45, 3.4), (9, 4.7, -0.4, 0.15, 3.6)):
            for i in range(n):
                v = x * math.cos(i * TAU / n) + z * math.sin(i * TAU / n)
                g = W.unit(tilt - v * lean)
                f.plate(c + v * q + tilt * h, square(v, g), g, (TAU * q / n * 0.84, 1.1, tall), "head")
    for j in range(5):                                     # the short woolly stalk, under the star
        f.plate(-tilt * (9.0 + 4.6 * j), square(x, tilt), tilt, (3.0, 2.4, 4.2), "stalk", j == 0)
    for k in range(7):                                     # and narrow leaves at its foot
        a = k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * 3.4 - UP * (17.0 + 1.6 * k), lambda t, o=o: o + UP * (0.85 - 1.0 * t), 4, 4.6), side, lambda t: 3.6 * (1 - 0.6 * t), thick=0.9, part="leaf", fill=0.93)
    return f.finish(12.0, heart=ROOM)


def cotton_grass():
    """Cotton grass: thin stems all bent by the same wind, each flying one white tuft downwind like a flag."""
    f = Figure()
    wind = polar(1, 0.0)
    for k in range(9):
        a = k * W.GOLDEN + 0.3
        base = polar(8.4 + 2.9 * k, a) - UP * 9.0
        tall = 26.0 + 6.4 * ((k * 4) % 9)
        n = round(tall / 5.6)
        path = walk(base, lambda t: UP + wind * (0.05 + 0.62 * t ** 1.8), n, tall / n)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, square(polar(1, a + 0.7 * j), go), go, (1.3 - 0.4 * t, 1.1 - 0.3 * t, L * 0.93), "stem", j == 0)
        c, go, L, _ = path[-1]
        top = c + go * L / 2
        side = polar(1, math.pi / 2)
        for ring, (n, spread, long, w) in enumerate(((5, 0.16, 9.0, 1.9), (8, 0.52, 8.4, 1.8), (9, 0.98, 6.6, 1.6))):
            for i in range(n):                             # the tuft: a soft drop of fat threads, trailing downwind
                b = (i + 0.5 * ring) * TAU / n
                v = W.unit(wind * 1.0 - UP * 0.24 + (side * math.cos(b) + UP * math.sin(b)) * spread)
                q = W.unit(v + wind * 0.55 - UP * 0.10)
                nrm = square(side * math.cos(b) + UP * math.sin(b), v)
                f.plate(top + v * (long / 2 + 1.2 + 0.5 * ring), nrm, v, (w, 0.8, long * 0.93), "thread")
                f.plate(top + v * (long + 1.4 + 0.5 * ring) + q * long * 0.30, square(nrm, q), q, (w * 0.7, 0.7, long * 0.52), "thread")
    for k in range(14):                                    # the grass at their feet, bent the same way
        a = k * W.GOLDEN + 1.7
        base = polar(9.0 + 1.3 * k, a) - UP * 9.0
        strap(f, walk(base, lambda t: UP * (1 - 0.8 * t) + wind * (0.15 + 1.3 * t * t), 6, 3.4 + 1.3 * ((k * 0.414) % 1)), polar(1, math.pi / 2), lambda t: 1.9 * (1 - t) ** 0.6 + 0.3, thick=0.7, part="blade", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def gentian():
    """A gentian: a tight clump of deep trumpets, all looking up, each with five points and a fringe between them."""
    f = Figure()
    places = [(0.0, 0.0, 9.0, 1.15)] + [(21.5, k * TAU / 5 + 0.3, (0.0, 4.0, -2.0, 3.0, 1.0)[k], 0.92 + 0.05 * (k % 3)) for k in range(5)]
    for m, (r, a, y, s) in enumerate(places):
        o = polar(1, a)
        go = W.unit(UP + o * (0.34 if r else 0.0))
        c = o * r + UP * y - (UP * 6.0 if r else UP * 0.0)
        x, z = W.tangent_pair(go)
        rows = ((2.7, 3.2, 6.0), (3.2, 4.3, 6.4), (4.3, 6.3, 6.0))
        h = 0.0
        for row, (r1, r2, L) in enumerate(rows):           # the tube, pleated
            n = 10
            for i in range(n):
                v = x * math.cos(i * TAU / n) + z * math.sin(i * TAU / n)
                pleat = 0.34 if i % 2 else -0.34
                g = W.unit(go + v * (r2 - r1) / L)
                f.plate(c + go * (h + L / 2) * s + v * ((r1 + r2) / 2 + pleat) * s, square(v, g), g, (TAU * (r1 + r2) / 2 * s / n * 0.86, 0.8, L * s * 0.93), "tube", row == 0 and i == 0)
            h += L
        for i in range(10):                                # the mouth: five points turned out, five short fringes between
            v = x * math.cos(i * TAU / 10) + z * math.sin(i * TAU / 10)
            wide = i % 2 == 0
            g = W.unit(go * 0.55 + v)
            t = W.unit(np.cross(go, v))
            if wide:
                f.plate(c + go * (h + 0.8) * s + v * 6.4 * s + g * 2.6 * s, square(go, g), g, (6.4 * s, 0.9, 4.6 * s), "lobe")
                f.plate(c + go * (h + 0.8) * s + v * 6.4 * s + g * 7.2 * s, square(go, g), g, (4.4 * s, 0.9, 4.0 * s), "lobe")
                f.plate(c + go * (h + 0.8) * s + v * 6.4 * s + g * 11.0 * s, square(go, g), g, (2.2 * s, 0.9, 3.0 * s), "lobe")
            else:
                q = W.unit(go + v * 0.35)
                f.plate(c + go * (h + 1.6) * s + v * 7.0 * s, v, q, (1.6 * s, 0.7, 3.4 * s), "fringe")
        for i in range(5):                                 # the calyx
            v = x * math.cos((i + 0.5) * TAU / 5) + z * math.sin((i + 0.5) * TAU / 5)
            g = W.unit(go + v * 0.22)
            f.plate(c + go * 2.6 + v * (4.6 * s), square(v, g), g, (2.4, 0.9, 6.0), "calyx")
    for k in range(12):                                    # the cushion of leaves
        a = k * W.GOLDEN + 0.9
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * (11.0 + 0.9 * k) - UP * (10.5 + 0.2 * k), lambda t, o=o: o + UP * (0.35 - 0.7 * t), 3, 4.8), side, lambda t: 6.0 * (1 - 0.65 * t), thick=0.9, part="leaf", root=k < 5, fill=0.93)
    return f.finish(14.0, heart=ROOM)


SPECIES = {
    "FrostFlower": (frost_flower, "feathers of ice in a ring, barbed at sixty degrees",
        "Feathers of ice that sprang up in a ring from new ice, every barb dead straight. Do not breathe on it. Each element is its own plant."),
    "Edelweiss": (edelweiss, "a flat star of felted leaves round a cushion of small heads",
        "A flat many-pointed star of felted leaves round a cushion of small heads, as far up as anything grows. Each element is its own plant."),
    "CottonGrass": (cotton_grass, "thin stems bent by one wind, each flying a tuft like a flag",
        "Thin stems all bent by the same wind, each flying one soft tuft like a flag. Each element is its own plant."),
    "Gentian": (gentian, "a tight clump of deep pleated trumpets, all looking up",
        "A tight clump of deep pleated trumpets, all looking up, with a fringe between their points. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
