#!/usr/bin/env python3
"""Plants that make a landscape: each one says at once what kind of country it stands in (FigureFlora).

    python3 Tools/Build/land_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Baobab and CenturyPlant for dry ground, Mangrove for a flood, Rafflesia for a dark floor. Few, large, plain shapes, as in bold_figures.py.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W


def bough(f, start, heading, steps, step, girth, part="bough"):
    """A round limb of two crossed plates a step, thinning along `heading`; returns where it ends and which way it points."""
    path = walk(start, heading, steps, step)
    for c, go, L, t in path:
        x, y = W.tangent_pair(go)
        r = girth * (1 - 0.5 * t)
        f.plate(c, x, go, (r * 1.5, r * 0.55, L * 0.93), part)
        f.plate(c, y, go, (r * 1.5, r * 0.45, L * 0.93), part)
    c, go, L, _ = path[-1]
    return c + go * L / 2, go


def baobab():
    """A baobab: a barrel of a trunk with the light inside it, and a small bare crown like roots in the air."""
    f = Figure()
    n = 11
    for k in range(n):                                     # the barrel: staves that belly out and close at the shoulder
        a = k * TAU / n
        o = polar(1, a)
        gate = k in (0, 1)                                 # two staves are open from knee to shoulder: the way in
        for j in range(9):
            t = (j + 0.5) / 9
            if gate and 1 <= j <= 5:
                continue
            r = 13.0 + 3.4 * math.sin(math.pi * min(1.0, t * 1.15)) - 9.2 * max(0.0, t - 0.62) ** 1.1 * 2.2
            dr = -9.2 * 2.42 * max(0.0, t - 0.62) ** 0.1 / 48 if t > 0.62 else 0.03
            go = W.unit(UP + o * dr * 1.3)
            f.plate(o * r - UP * 8.0 + UP * 48.0 * t, square(o, go), go, (TAU * r / n * 0.90, 1.6, 4.9), "trunk", j == 0)
    top = UP * 38.5
    for k in range(7):                                     # the crown: short thick boughs that fork twice
        o = polar(1, k * TAU / 7 + 0.3)
        lift = 0.55 + 0.35 * (k % 2)
        end, go = bough(f, top + o * 4.4, lambda t, o=o, lift=lift: o + UP * (lift + 0.5 * t), 3, 5.2, 3.0)
        for m in (-1, 1):
            side = polar(1, k * TAU / 7 + 0.3 + math.pi / 2)
            e2, g2 = bough(f, end + side * m * 1.2, lambda t, go=go, side=side, m=m: go + side * m * (0.75 - 0.3 * t) + UP * 0.15, 2, 4.8, 1.9)
            for i in range(6):                             # a flat tuft at each end
                v = W.unit(polar(1, i * TAU / 6 + k) + UP * 0.25)
                f.plate(e2 + v * 3.0 + UP * 0.8, square(UP, v), v, (2.6, 0.7, 4.2), "leaf")
    return f.finish(12.0, heart=ROOM)


def century_plant():
    """A century plant: a great wheel of stiff spined blades, and the one flower stalk of its life, a candelabrum of flat plates."""
    f = Figure()
    n = 26
    for k in range(n):
        q = (k + 0.5) / n
        a = k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        rise = 1.9 - 1.75 * q
        long = 4.6 + 1.0 * q
        strap(f, walk(o * (8.0 + 1.6 * q) - UP * (1.0 + 4.5 * q), lambda t, o=o, rise=rise: o + UP * rise * (1 - 0.25 * t), 7, long), side,
              lambda t: 7.2 * (1 - t) ** 0.8 * (0.75 + 0.9 * t) + 0.9, lanes=2, thick=0.9, keel=0.42, part="blade", root=q > 0.55, fill=0.93)
    for j in range(15):                                    # the stalk
        t = (j + 0.5) / 15
        for s in range(2):
            v = polar(1, 0.5 * j + s * math.pi / 2)
            f.plate(UP * (9.6 + 5.0 * j), v, UP, (3.4 - 1.8 * t, 1.0, 4.6), "stalk", j == 0 and s == 0)
    for j in range(11):                                    # its arms, longest a third of the way down, each with a level plate of blossom
        t = j / 10
        a = j * W.GOLDEN + 0.4
        o = polar(1, a)
        long = 17.0 * math.sin(math.pi * (0.30 + 0.62 * t))
        base = UP * (43.0 + 4.1 * j) + o * 1.4
        path = walk(base, lambda t, o=o: o + UP * (0.10 + 0.9 * t), 3, long / 3)
        for c, go, L, _ in path:
            f.plate(c, square(UP, go), go, (1.3, 1.0, L * 0.92), "arm")
        end = path[-1][0] + path[-1][1] * path[-1][2] / 2 + UP * 1.2
        for ring, (m, r) in enumerate(((1, 0.0), (6, 3.6))):
            for i in range(m):
                v = polar(1, i * TAU / 6 + 0.5 * j)
                f.plate(end + v * r * (0.65 + 0.35 * math.sin(math.pi * (0.25 + 0.6 * t))), UP, v, (3.2, 1.1, 3.2 if ring else 3.0), "blossom")
    return f.finish(10.0, heart=ROOM)


def mangrove():
    """A mangrove: a crown held out of the flood on a ring of arching stilts you can fly between, with bare breathing spikes round it."""
    f = Figure()
    hub = UP * 27.0
    for k in range(10):                                    # the stilts: out of the trunk, over and down
        a = k * TAU / 10 + 0.12 * math.sin(3.1 * k)
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        far = 27.0 if k % 2 else 18.0
        high = hub - UP * (1.0 if k % 2 else 8.0)
        pts = []
        for j in range(11):
            t = j / 10
            pts.append(high + o * (2.6 + (far - 2.6) * math.sin(t * math.pi / 2)) - UP * ((high[1] + 9.0) * t ** 2.1))
        for j in range(10):
            d = pts[j + 1] - pts[j]
            L = math.sqrt(float(d @ d))
            go = d / L
            f.plate((pts[j] + pts[j + 1]) / 2, square(o + UP * 0.2, go), go, (2.7 - 0.9 * j / 10, 1.8 - 0.5 * j / 10, L * 0.92), "stilt")
    for j in range(5):                                     # the trunk above them
        for k in range(4):
            o = polar(1, k * TAU / 4 + 0.5 * j)
            f.plate(UP * (20.0 + 5.0 * j) + o * 2.0, o, UP, (3.2, 1.1, 4.6), "trunk", j == 0)
    for k in range(8):                                     # the crown: boughs, each roofed with a pad of round leaves
        a = k * W.GOLDEN + 0.3
        o = polar(1, a)
        up = 0.35 + 0.16 * k
        end, go = bough(f, UP * (35.0 + 0.9 * k) + o * 2.4, lambda t, o=o, up=up: o + UP * (up - 0.35 * t), 3, 5.0 - 0.24 * k, 1.9)
        for i in range(13):
            r = 2.75 * math.sqrt(i)
            v = polar(1, i * W.GOLDEN + k)
            c = end + v * r * 1.05 + UP * (2.6 - 0.030 * r * r)
            n = W.unit(UP + v * 0.045 * r)
            f.plate(c, n, square(v, n), (3.7, 0.7, 4.3), "leaf")
    for k in range(16):                                    # the breathing spikes, bare, out in the water
        r, a = 31.0 + 6.5 * ((k * 0.618) % 1), k * W.GOLDEN + 0.7
        tall = 5.0 + 4.0 * ((k * 0.37) % 1)
        c = polar(r, a) - UP * 9.0
        f.plate(c + UP * tall / 2, polar(1, a), UP, (1.5, 1.5, tall), "spike")
    return f.finish(14.0, heart=ROOM, foot=9.0)


def rafflesia():
    """A rafflesia: the largest flower there is, flat on the floor: five warted lobes round a deep bowl, and spikes in the bowl."""
    f = Figure()
    for k in range(5):
        a = k * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for j in range(7):                                 # a lobe is wide as it is long: rows of four plates on a rolling skin
            t = (j + 0.5) / 7
            wide = 36.0 * math.sin(math.pi * min(1.0, 0.24 + 0.70 * t)) ** 0.62
            for i in range(4):
                u = (i - 1.5) / 4
                r = 20.0 + 4.7 * j
                y = 2.6 - 5.4 * t * t - 13.0 * (u * u) * (0.4 + t) + (1.4 if t > 0.86 else 0.0)
                n = W.unit(UP + o * (0.05 + 0.40 * t) + side * u * 0.95)
                go = square(o - side * u * 0.12 * (1 if t > 0.5 else -1), n)
                f.plate(o * r + side * u * wide + UP * y, n, go, (wide / 4 * 0.90, 1.1, 4.2), "lobe", j == 0 and i == 1)
        for i in range(9):                                 # the warts, standing clear of the skin
            t, u = 0.12 + 0.76 * ((i * 0.618) % 1), 0.62 * (((i * 0.414) % 1) - 0.5)
            wide = 36.0 * math.sin(math.pi * min(1.0, 0.24 + 0.70 * t)) ** 0.62
            f.plate(o * (17.6 + 33.0 * t) + side * u * wide + UP * (5.2 - 5.4 * t * t - 13.0 * u * u * (0.4 + t)), UP, o, (2.3, 1.5, 2.3), "wart")
    for row, (n, r, y, lean, h) in enumerate(((16, 14.4, -2.4, 0.18, 5.6), (16, 15.0, 3.4, -0.18, 5.4), (14, 12.6, 8.4, -0.95, 5.2))):
        for k in range(n):                                 # the bowl, closing over to a round mouth
            o = polar(1, (k + 0.5 * (row % 2)) * TAU / n)
            go = W.unit(UP + o * lean)
            f.plate(o * r + UP * y, square(o, go), go, (TAU * r / n * 0.88, 1.1, h * 0.93), "bowl", row == 0 and k % 3 == 0)
    for k in range(13):                                    # the spikes on the disc
        r = 2.9 * math.sqrt(k)
        c = polar(r * 0.86, k * W.GOLDEN) - UP * 9.4
        f.plate(c + UP * 0.6, polar(1, k * W.GOLDEN), UP, (1.3, 1.3, 4.4), "spike")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Baobab": (baobab, "a barrel of a trunk with the light inside and a small bare crown",
        "A barrel of a trunk with a way in and the light inside it, and on top a small bare crown like roots in the air. Each element is its own plant."),
    "CenturyPlant": (century_plant, "a wheel of stiff blades under one tall candelabrum of blossom",
        "A great wheel of stiff blades and, once in its life, a flower stalk taller than all the rest of it: a candelabrum of flat plates. Each element is its own plant."),
    "Mangrove": (mangrove, "a crown held out of the flood on a ring of arching stilts",
        "A crown held up out of the flood on a ring of arching stilts, wide enough to fly between, with bare spikes standing round it. Each element is its own plant."),
    "Rafflesia": (rafflesia, "five vast warted lobes flat on the floor round a deep bowl",
        "The largest flower there is, flat on the floor: five warted lobes round a deep bowl, and spikes in the bowl. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
