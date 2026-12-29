#!/usr/bin/env python3
"""Plants that read from far away: few, large, plain shapes (FigureFlora).

    python3 Tools/Build/bold_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Past about 300 units fine detail closes up, so each of these is one outline first and detail after. Written into the game by
author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W


def square(v, go):
    """The part of v that is square to go, one unit long."""
    return W.unit(v - go * float(np.dot(v, go)))


def dragon_tree():
    """A dragon tree: one stout trunk that forks, forks and forks again, and holds up a flat umbrella of blades."""
    f = Figure()
    for k in range(6):                                     # the foot: six ribs that lean together over the crystal
        o = polar(1, k * TAU / 6)
        for j, (c, go, L, t) in enumerate(walk(o * 9.6 - UP * 7.0, lambda t, o=o: UP - o * (1.0 * max(0.0, t - 0.45) ** 0.6), 6, 4.6)):
            f.plate(c, square(o, go), go, (4.6 - 0.9 * t, 1.6, L * 0.92), "trunk", j == 0)
    top = UP * 17.0
    for j in range(4):                                     # the bole
        for k in range(5):
            o = polar(1, k * TAU / 5 + 0.3 * j)
            f.plate(top + UP * (2.6 + 5.2 * j) + o * 3.0, o, UP, (3.1, 1.6, 4.8), "trunk")
    tips = [(top + UP * 20.0, UP, 3.0)]
    for level, (spread, long, m) in enumerate(((0.62, 17.0, 4), (0.42, 13.0, 2), (0.36, 10.0, 2))):
        grown = []
        for i, (p, go, r) in enumerate(tips):
            a0 = (0.4 if level == 0 else math.atan2(go[2], go[0]) + (math.pi / 2 if level == 1 else 0.0))
            for k in range(m):
                o = polar(1, a0 + k * TAU / m)
                way = W.unit(go + o * spread * (1.15 if level else 1.75))
                way = W.unit(way + UP * 0.30)
                rr = r * 0.74
                x, y = W.tangent_pair(way)
                n = 3 if level < 2 else 2
                for j in range(n):
                    c = p + way * long * (j + 0.55) / n + square(o, way) * 0.5
                    for s in range(2):                     # two plates back to back in a cross: a bough with body
                        f.plate(c, (x, y)[s], way, (rr * 1.5, 0.9 if s == 0 else 0.7, long / n * 0.92), "bough")
                grown.append((p + way * long, way, rr))
        tips = grown
    high = max(p[1] for p, _, _ in tips)
    for i, (p, go, r) in enumerate(tips):                  # the rosettes: together they are one flat roof
        c = np.array([p[0], p[1] + 0.55 * (high - p[1]), p[2]])
        for k in range(9):
            a = k * TAU / 9 + 0.7 * i
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            inner = k % 3 == 0
            strap(f, walk(c + o * 1.4, lambda t, o=o, inner=inner: o * (0.75 if inner else 1.0) + UP * ((1.15 if inner else 0.62) - (0.7 if inner else 1.05) * t), 3, 4.2),
                  side, lambda t: 3.8 - 2.2 * t, thick=0.7, part="blade", fill=0.94)
    return f.finish(13.0, heart=ROOM)


def protea():
    """A king protea: a bowl of broad pointed bracts, tier inside tier, round a dome of fine silk."""
    f = Figure()
    for tier, (n, r0, y0, rise, bend, long, wide) in enumerate(((9, 8.4, 3.0, 1.55, 0.35, 6.2, 8.2), (11, 11.6, 0.2, 1.05, 0.55, 6.6, 9.4), (13, 14.4, -3.4, 0.55, 0.62, 6.6, 10.0))):
        for k in range(n):
            a = (k + 0.5 * (tier % 2)) * TAU / n
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            strap(f, walk(o * r0 + UP * y0, lambda t, o=o, rise=rise, bend=bend: o * (0.55 + bend * t) + UP * (rise * (1.0 - 0.35 * t)), 5, long), side,
                  lambda t, wide=wide: wide * (0.70 + 0.80 * t - 1.28 * t ** 4), lanes=2, thick=0.8, keel=0.24, part="bract", root=tier == 0, fill=0.93)
    for k in range(46):                                    # the silk: a dome over the crystal
        q = (k + 0.5) / 46
        a, th = k * W.GOLDEN, 1.08 * math.sqrt(q)
        d = polar(math.sin(th), a, math.cos(th))
        c = d * (12.0 + 6.0 * math.cos(th)) + UP * 2.0
        f.plate(c, square(polar(1, a), d) if abs(d[1]) < 0.999 else polar(1, a), d, (1.4, 0.8, 9.0), "silk", k == 0)
    for k in range(7):                                     # the stalk and the collar of leaves under it
        o = polar(1, k * TAU / 7 + 0.2)
        side = polar(1, k * TAU / 7 + 0.2 + math.pi / 2)
        strap(f, walk(o * 10.0 - UP * 9.0, lambda t, o=o: o + UP * (-0.55 + 0.5 * t), 5, 5.4), side, lambda t: 2.4 + 9.5 * math.sin(math.pi * min(1.0, 0.18 + 0.82 * t)) * (1 - 0.35 * t), lanes=2, thick=0.7, keel=0.2, part="leaf", root=k == 0, fill=0.93)
    for j in range(6):
        for k in range(4):
            o = polar(1, k * TAU / 4 + 0.4 * j)
            f.plate(o * 2.6 - UP * (10.5 + 5.4 * j), o, UP, (3.4, 1.0, 5.0), "stalk")
    return f.finish(11.0, heart=ROOM)


def monstera():
    """A monstera: a few enormous heart-shaped leaves on arching stalks, each cut to the rib in slots so the light comes through."""
    f = Figure()
    for k in range(8):
        a, high = k * W.GOLDEN, k % 2
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        tall = 21.0 + 3.6 * k
        path = walk(o * 8.4 - UP * 7.0, lambda t, o=o, high=high: UP * (1.15 - 0.75 * t) + o * (0.10 + (0.95 - 0.35 * high) * t), 6, tall / 5)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, square(o, go), go, (1.8, 1.4, L * 0.92), "stalk", j == 0)
        base = path[-1][0] + path[-1][1] * path[-1][2] / 2
        big = 1.0 + 0.045 * k
        rib = walk(base, lambda t, o=o: o + UP * (0.22 - 1.05 * t), 7, 3.9 * big)
        for j, (c, go, L, t) in enumerate(rib):            # the midrib, and off it a lobe to each side with a slot between
            up = square(UP + o * 0.3, go)
            f.plate(c, up, go, (1.5 - 0.7 * t, 1.1, L * 0.94), "rib")
            reach = big * (12.5, 15.0, 14.6, 13.0, 10.4, 7.0, 3.2)[j]
            for m in (-1, 1):
                out = W.unit(side * m + go * (-0.32 + 0.95 * t) - up * 0.10)
                n = 3 if reach > 9 else 2 if reach > 5 else 1
                for i in range(n):
                    if n == 3 and i == 0 and j in (1, 3):  # the holes beside the rib
                        continue
                    v = W.unit(out - up * (0.05 + 0.20 * i))
                    f.plate(c + out * (1.4 + reach * (i + 0.5) / n) - up * (0.5 * i * i), W.unit(square(up, v)), v, (L * (0.86 - 0.20 * (i == n - 1)), 0.7, reach / n * 0.93), "leaf")
    return f.finish(10.0, heart=ROOM)


def bird_of_paradise():
    """A bird of paradise: tall stalks that end in a crane's head, a long beak and a flame of a crest, among great paddle leaves."""
    f = Figure()
    for k in range(5):                                     # the birds
        a = k * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        tall = (52.0, 40.0, 47.0, 36.0, 44.0)[k]
        path = walk(o * 8.6 - UP * 7.0, lambda t, o=o: UP + o * (0.10 + 0.30 * t), 8, tall / 8)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, square(o, go), go, (2.0 - 0.5 * t, 1.6, L * 0.92), "stalk", j == 0)
        neck = path[-1][0] + path[-1][1] * path[-1][2] / 2
        beak = W.unit(o + UP * 0.16)
        for j in range(6):                                 # the beak: a keel of two cheeks, to a point
            t = j / 5
            for m in (-1, 1):
                f.plate(neck + beak * (4.1 * j - 2.0) + side * m * 1.5 * (1 - 0.75 * t) + UP * 0.4, W.unit(side * m + UP * 0.45), beak, (4.6 * (1 - 0.72 * t), 0.8, 3.9), "beak")
        for i in range(5):                                 # the crest: a fan of flames standing on the beak
            th = 1.95 - 0.36 * i
            go0 = o * math.cos(th) + UP * math.sin(th)
            strap(f, walk(neck + beak * (0.4 + 2.2 * i) + UP * 3.0, lambda t, go0=go0, o=o: go0 + o * 0.12 * t, 4, (5.2, 6.4, 6.6, 5.8, 4.4)[i]), side,
                  lambda t: 1.6 + 4.0 * math.sin(math.pi * min(1.0, 0.25 + 0.72 * t)), thick=0.8, part="flame", fill=0.94)
    for k in range(5):                                     # the leaves: paddles between them
        a = (k + 0.5) * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        path = walk(o * 9.4 - UP * 7.0, lambda t, o=o: UP * (1 - 0.35 * t) + o * (0.35 + 0.50 * t), 9, 4.5 + 0.5 * (k % 2))
        for j, (c, go, L, t) in enumerate(path[:4]):
            f.plate(c, square(o, go), go, (1.7, 1.3, L * 0.92), "stalk", j == 0)
        strap(f, path[4:], side, lambda t: 15.0 * math.sin(math.pi * min(1.0, 0.10 + 0.95 * (t - 0.42) / 0.58)) ** 0.7 + 1.0, lanes=2, thick=0.7, keel=0.32, part="leaf", fill=0.93)
    return f.finish(10.0, heart=ROOM)


SPECIES = {
    "DragonTree": (dragon_tree, "a stout trunk that forks three times and holds up a flat umbrella of blades",
        "One stout trunk that forks, forks and forks again, and holds up a flat umbrella of blades. There is always shade under it. Each element is its own plant."),
    "Protea": (protea, "a bowl of broad pointed bracts, tier inside tier, round a dome of silk",
        "A flower like a crown: a bowl of broad pointed bracts, tier inside tier, round a dome of fine silk. Each element is its own plant."),
    "Monstera": (monstera, "a few enormous heart-shaped leaves on arching stalks, slotted to the rib",
        "A few enormous leaves on arching stalks, each cut to the rib in slots and holes so that the light comes through. Each element is its own plant."),
    "BirdOfParadise": (bird_of_paradise, "tall stalks that end in a crane's head with a beak and a crest of flame, among paddle leaves",
        "Tall stalks that each end in a crane's head, a long beak and a crest of flame, standing among great paddle leaves. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
