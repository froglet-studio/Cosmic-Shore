#!/usr/bin/env python3
"""Six plants known by their outline alone: a tree the wind has combed, a raised arm, a turning star, a torn paddle, a hung cluster and a chain of coins (FigureFlora).

    python3 Tools/Build/shape_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

WindPine stands on a cliff or a dune's lip, Saguaro on dry ground, SpiralAloe among stones, Banana in wet forest, Grapevine on a ruin, Halimeda on a sea floor.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from plain_figures import around, stalk, tip
from wild_figures import ROOM, UP, strap, walk
import world as W


def wind_pine():
    """A pine on a cliff's edge: a bent trunk, every bough gone downwind, and flat clouds of needles in steps."""
    f = Figure()
    wind, side = polar(1, 0.0), polar(1, math.pi / 2)

    def cloud(c, R, thick=1.5):
        """A flat pad: a ring of boughlets under two decks of needle tufts, longer on the lee side."""
        for deck, (share, lift, count) in enumerate(((1.0, 0.0, 13), (0.56, 3.0, 8))):
            for i in range(count):
                b = (i + 0.5 * deck) * TAU / count
                d = wind * math.cos(b) * 1.25 + side * math.sin(b)
                e = W.unit(d + UP * 0.10)
                r = R * share
                f.plate(c + d * r * 0.62 + UP * lift, square(UP, e), e, (r * 0.40, thick, r * 0.66), "needles")
                g = W.unit(d + UP * 0.45)
                f.plate(c + d * r * 1.02 + UP * (lift + 1.2), square(UP, g), g, (r * 0.24, thick * 0.7, r * 0.26), "needles")
        f.plate(c + UP * 4.4, UP, wind, (R * 0.42, thick, R * 0.42), "needles")

    for a, tall, s, off in ((0.0, 92.0, 1.0, polar(26.0, math.pi)), (0.0, 46.0, 0.66, polar(16.0, 1.9))):
        n = round(tall / 5.6)
        path = walk(off - UP * 8.0, lambda t: UP * (1.0 - 0.45 * t) + wind * (0.28 + 0.75 * t) + side * 0.45 * math.sin(5.0 * t), n, tall / n)
        for j, (c, g, L, t) in enumerate(path):            # bark in three staves
            r = s * (4.2 - 2.9 * t)
            x, z = around(g, side)
            for i in range(3):
                b = i * TAU / 3 + 0.35 * j
                d = x * math.cos(b) + z * math.sin(b)
                f.plate(c + d * r * 0.5, d, g, (r * 1.45, r * 0.55, L * 0.93), "trunk", j == 0 and i == 0)
        for q, (at, out, sway, R) in enumerate(((0.36, 24.0, 1.1, 14.0), (0.54, 27.0, -1.2, 15.5), (0.72, 24.0, 1.0, 13.0), (0.86, 20.0, -0.9, 11.0))):
            c, g, _, t = path[min(n - 1, int(at * n))]
            bough = walk(c, lambda u: wind * 1.1 + side * sway * (1.2 - u) + UP * (0.35 - 0.5 * u), 4, out * s / 4 * 1.25)
            stalk(f, bough, side, 2.0 * s, 1.3 * s, "bough", False)
            p, _ = tip(bough)
            cloud(p + UP * 2.6 * s, R * s)
        p, _ = tip(path)
        cloud(p + UP * 2.4 * s, 13.0 * s)
        for i, e in enumerate((wind * -1 + side * 0.4, side * -1, side + wind * 0.4)):   # roots over the edge
            root = walk(off - UP * 6.0 + W.unit(e) * 3.4 * s, lambda t: W.unit(e) + UP * (0.25 - 0.9 * t), 3, 5.0 * s)
            stalk(f, root, UP, 2.2 * s, 1.2 * s, "root", False)
    return f.finish(12.0, heart=ROOM)


def saguaro():
    """Saguaros: pleated columns that stand like a crowd with its hands up, combs of thorns on the pleats and a wreath of flowers on every top."""
    f = Figure()

    def column(path, r0, ribs, root=False):
        for j, (c, g, L, t) in enumerate(path):
            r = r0 * (0.80 + 0.28 * math.sin(math.pi * min(1.0, 0.18 + 0.80 * t))) * (1.0 if t < 0.90 else 0.80)
            x, z = around(g, polar(1, 0.7))
            for i in range(ribs):
                b = i * TAU / ribs
                d, y = x * math.cos(b) + z * math.sin(b), z * math.cos(b) - x * math.sin(b)
                f.plate(c + d * r * 0.86, y, g, (r * 0.52, 1.1, L * 0.95), "pleat", root and j == 0 and i % 3 == 0)
                if (i + 2 * j) % 4 == 0:                   # thorns, three to a comb
                    e = W.unit(d + g * 0.25)
                    f.plate(c + d * (r * 1.12 + 1.5), g, e, (1.9, 0.5, 2.3), "thorn")
            for i in range(ribs):                          # the valley between two pleats
                b = (i + 0.5) * TAU / ribs
                d = x * math.cos(b) + z * math.sin(b)
                f.plate(c + d * r * 0.66, d, g, (TAU * r * 0.66 / ribs * 0.66, 0.7, L * 0.95), "valley")
        p, g = tip(path)
        x, z = around(g, polar(1, 0.7))
        for i in range(ribs):                              # the pleats close over the top
            b = i * TAU / ribs
            d, y = x * math.cos(b) + z * math.sin(b), z * math.cos(b) - x * math.sin(b)
            e = W.unit(g * 0.8 - d * 0.75)
            f.plate(p + d * r0 * 0.44 + g * 1.4, y, e, (r0 * 0.36, 1.0, r0 * 0.62), "pleat")
        for i in range(6):                                 # flowers, wide open
            b = (i + 0.25) * TAU / 6
            d, y = x * math.cos(b) + z * math.sin(b), z * math.cos(b) - x * math.sin(b)
            c = p + d * r0 * 0.62 + g * 3.4
            h = W.unit(g + d * 0.7)
            f.plate(c, d, h, (1.5, 1.5, 3.2), "tube")
            for m in range(4):
                u, v = around(h, d)
                e0 = u * math.cos(m * TAU / 4) + v * math.sin(m * TAU / 4)
                e = W.unit(e0 + h * 0.5)
                f.plate(c + h * 2.2 + e * 1.9, square(h, e), e, (1.9, 0.5, 2.8), "petal")

    for a, off, tall, r, arms in ((0.0, 14.0, 108.0, 6.8, ((0.36, 1.5, 44.0), (0.48, -1.6, 30.0))), (3.3, 15.0, 52.0, 5.4, ((0.40, 1.5, 14.0),))):
        o = polar(off, a)
        n = round(tall / 8.4)
        trunk = walk(o - UP * 8.0, lambda t: UP, n, tall / n)
        column(trunk, r, 8, True)
        for at, turn, long in arms:                        # an arm: out, then up like an elbow
            c, g, _, _ = trunk[int(at * n)]
            d = polar(1, a + turn)
            m = max(5, round((long + 24.0) / 7.0))
            col = walk(c + d * r * 1.05, lambda t: d * max(0.0, 1.0 - (long + 24.0) / 25.0 * t) + UP * min(1.0, 0.05 + (long + 24.0) / 34.0 * t), m, (long + 24.0) / m)
            column(col, r * 0.62, 6)
    return f.finish(12.0, heart=ROOM)


def spiral_aloe():
    """A spiral aloe: five arms of fat pointed leaves that turn about the crystal like water going down."""
    f = Figure()
    rows, arms = 11, 5
    for j in range(rows):
        t = j / (rows - 1)
        r, y = 9.4 + 25.0 * t, 10.0 * (1 - t) ** 1.2 - 8.0 * t
        rise = 1.7 * (1 - t) ** 1.1 + 0.22
        long, wide = 11.0 + 13.0 * t, 7.4 + 11.0 * t
        for s in range(arms):
            a = s * TAU / arms + 0.21 * j
            d, side = polar(1, a), polar(1, a + math.pi / 2)
            leaf = walk(d * r + UP * y, lambda u: d + UP * (rise + 0.35 * u) + side * 0.10, 4, long / 4)
            for i, (c, g, L, u) in enumerate(leaf):
                w = wide * (0.92 - 0.80 * u)
                v = square(UP, g)
                for m in (-1, 1):                          # keeled below, like a boat
                    e = W.unit(side * m + v * 0.38)
                    f.plate(c + e * w * 0.25, W.unit(np.cross(g, e)) * m, g, (w * 0.47, 1.5 - 0.8 * u, L * 0.94), "leaf", j == 0 and i == 0 and m == 1)
                if i in (1, 2) and j > 2:                  # pale teeth along the edge
                    for m in (-1, 1):
                        e = W.unit(side * m + g * 0.6)
                        f.plate(c + side * m * w * 0.53 + v * w * 0.16 + e * 0.9, v, e, (1.2, 0.5, 1.9), "tooth")
            c, g = tip(leaf)
            f.plate(c + g * 1.7, square(UP, g), g, (1.1, 0.9, 3.4), "thorn")
    return f.finish(12.0, heart=ROOM)


def banana():
    """Bananas: smooth stems made of wrapped leaves, a crown of great paddles that arch over and are split into ribbons along the rib, and one long bunch of upturned hands hung from a bent rope with its pointed bud."""
    f = Figure()
    for q, (a, tall, count) in enumerate(((3.4, 62.0, 7), (5.7, 34.0, 5), (1.7, 20.0, 3))):
        o = polar(1, a)
        n = round(tall / 6.0)
        s = (tall / 62.0) ** 0.42
        path = walk(o * 12.0 - UP * 8.0, lambda t: UP + o * 0.10, n, tall / n)
        for j, (c, g, L, t) in enumerate(path):          # the stem: broad at the foot
            r = s * (5.6 - 2.6 * t)
            x, z = around(g, o)
            for i in range(5):
                b = (i + 0.5 * (j % 2)) * TAU / 5
                d = x * math.cos(b) + z * math.sin(b)
                f.plate(c + d * r * 0.86, d, g, (r * 1.06, 1.1, L * 0.94), "sheath", j == 0 and i == 0)
        p, g = tip(path)
        for k in range(count):
            b = a + 2.2 + k * TAU / count + 0.25 * (k % 2)
            d, side = polar(1, b), polar(1, b + math.pi / 2)
            up = 2.3 if k % 2 else 1.15          # every other one stands, the rest arch over
            m = 11
            long = s * (50.0 if k % 2 else 54.0)
            mid = walk(p + d * 2.0 * s + UP * (1.5 if k % 2 else 0.0), lambda t: d * (0.62 + 0.5 * t) + UP * (up - (1.5 + up) * t ** 1.5), m, long / m)
            for j, (c, h, L, t) in enumerate(mid):
                v = square(UP, h)
                f.plate(c - v * 0.8, v, h, (2.0 - 1.1 * t, 1.6 - 0.8 * t, L * 0.96), "midrib")
                if t < 0.14:
                    continue
                u = (t - 0.14) / 0.86
                w = s * 11.5 * (math.sin(math.pi * min(1.0, 0.14 + 0.80 * u)) ** 0.6)
                for i in (-1, 1):
                    e = W.unit(side * i + h * 0.22 + v * 0.30)          # a shallow gutter: the whole leaf reads as one blade
                    split = (j + 2 * k + (i > 0)) % 4 == 0          # with a wind-torn slit now and then
                    f.plate(c + e * (1.0 + w * 0.5), square(v, e), e, (L * (0.62 if split else 0.93), 0.7, w * 0.96), "blade")
        if q == 0:                                         # the bunch
            d, side = polar(1, a - math.pi), polar(1, a - math.pi / 2)
            rope = walk(p - g * 2.0 + d * 1.0, lambda t: UP * (0.5 - 3.8 * t) + d * (1.7 - 1.68 * t), 13, 5.6)
            stalk(f, rope, side, 2.4, 1.8, "rope", False)
            for h, (c, go, L, t) in enumerate(rope[5:11]):  # hands of fingers that bend up
                fingers = 9 - h
                for i in range(fingers):
                    b = (i + 0.5 * (h % 2)) * TAU / fingers
                    e = polar(1, b)
                    p0 = c + e * 2.4
                    for m, (rise, out) in enumerate(((-0.1, 1.0), (1.3, 0.8), (3.0, 0.4))):
                        way = W.unit(e * out + UP * rise)
                        f.plate(p0 + way * 1.7, square(e if rise > 1 else UP, way), way, (2.3 - 0.35 * m, 2.2 - 0.4 * m, 3.1), "finger")
                        p0 = p0 + way * 3.3
            c, go = tip(rope)
            for j, (r, y) in enumerate(((2.6, 1.4), (4.0, 5.4), (3.3, 9.4), (1.7, 13.2))):   # the bud
                for i in range(5):
                    e = polar(1, (i + 0.5 * (j % 2)) * TAU / 5)
                    f.plate(c - UP * y + e * r * 0.86, W.unit(e - UP * (0.0, 0.0, 0.3, 0.5)[j]), W.unit(UP + e * (0.0, 0.0, 0.3, 0.5)[j]), (r * 1.06, 1.0, 3.8), "bud")
    return f.finish(12.0, heart=ROOM)


def grapevine():
    """A vine with nothing left to lean on: two twisted trunks that arch and meet, five-pointed leaves above, clusters below."""
    f = Figure()

    def leaf(c, n0, d, R):
        """Five points on one palm."""
        y = W.unit(np.cross(n0, d))
        f.plate(c, n0, d, (R * 0.60, 0.8, R * 0.60), "leaf")
        for i, (b, long) in enumerate(((0.0, 1.0), (0.95, 0.84), (-0.95, 0.84), (1.95, 0.62), (-1.95, 0.62))):
            e = W.unit(d * math.cos(b) + y * math.sin(b) - n0 * 0.14)
            f.plate(c + e * R * (0.36 + long * 0.27), square(n0, e), e, (R * 0.36, 0.7, R * long * 0.50), "leaf")
            f.plate(c + e * R * (0.36 + long * 0.66), square(n0, e), e, (R * 0.20, 0.6, R * long * 0.22), "leaf")

    def cluster(c, s):
        for j, (count, r) in enumerate(((3, 2.3), (6, 4.7), (6, 4.9), (5, 4.0), (3, 2.5), (1, 0.0))):
            for i in range(count):
                e = polar(1, (i + 0.5 * (j % 2)) * TAU / count + 0.3 * j)
                f.plate(c - UP * 4.0 * j * s + e * r * s, W.unit(e + UP * 0.4) if count > 1 else polar(1, 0), W.unit(UP - e * 0.4) if count > 1 else UP, (3.7 * s, 3.7 * s, 3.7 * s), "grape")

    for q, a in enumerate((0.4, 0.4 + math.pi)):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n = 17
        path = walk(o * 27.0 - UP * 8.0 + side * 2.5, lambda t: UP * math.cos(1.62 * t ** 1.7) - o * math.sin(1.62 * t ** 1.7) * 0.95 + side * 0.34 * math.sin(9 * t + q), n, 76.0 / n)
        for j, (c, g, L, t) in enumerate(path):            # two strands wound round each other
            x, z = around(g, o)
            r = 2.5 - 1.3 * t
            for i in range(2):
                b = i * math.pi + 0.75 * j
                d = x * math.cos(b) + z * math.sin(b)
                f.plate(c + d * r * 0.72, d, W.unit(g + (z * math.cos(b) - x * math.sin(b)) * 0.35), (r * 1.5, r * 0.95, L * 0.90), "wood", j == 0 and i == 0)
        for k in range(8):
            c, g, L, t = path[4 + round(k * 12 / 8)]
            m = 1 if k % 2 else -1
            shoot = walk(c, lambda u: side * m * (1.2 - 0.3 * u) + UP * (1.2 - 1.0 * u) + o * 0.5 * math.sin(k * 2.1), 3, 5.0 + 1.6 * (k % 3))
            stalk(f, shoot, UP, 1.2, 0.9, "shoot", False)
            p, h = tip(shoot)
            leaf(p + h * 1.0, W.unit(UP + side * m * 0.35), W.unit(side * m + o * 0.5 * math.sin(k * 2.1)), 14.5)
            if k in (2, 6):                                # a second leaf across the arch
                leaf(c + UP * 6.8, W.unit(UP + o * 0.3), W.unit(o * (1 if k % 4 else -1) + side * m * -0.5), 13.0)
            if k in (3, 5, 6, 7):
                hang = walk(c - UP * 1.4, lambda u: side * -m * 0.45 - UP, 2 + k % 2, 4.6)
                stalk(f, hang, side, 1.1, 0.9, "shoot", False)
                p, _ = tip(hang)
                cluster(p - UP * 2.0, 0.70 + 0.06 * (k % 3))
        for k, t0 in enumerate((6, 10)):                   # a tendril, wound like a spring
            c, g, _, _ = path[t0]
            axis = W.unit(o + UP * 0.4 + side * (0.6 if k else -0.6))
            x, z = around(axis, UP)
            pts = [c + axis * (2.0 + 1.15 * i) + (x * math.cos(1.05 * i) + z * math.sin(1.05 * i)) * min(2.6, 0.6 * i) for i in range(15)]
            f.rod(pts, 0.8, 0.8, 2.6, normal=lambda m: axis, part="tendril")
    return f.finish(12.0, heart=ROOM)


def halimeda():
    """Halimeda: chains of round green coins, each standing on the rim of the one below, that fork as they climb and spread into a fan."""
    f = Figure()

    def coin(c, n0, go, R):
        """A flat kidney of stone: a hub and seven tiles round it."""
        y = W.unit(np.cross(n0, go))
        f.plate(c, n0, go, (R * 0.86, 1.5, R * 0.86), "coin")
        for i in range(7):
            b = i * TAU / 7
            e = go * math.cos(b) + y * math.sin(b) * 1.18
            u = W.unit(e)
            f.plate(c + e * R * 0.76, n0, u, (R * 0.70, 1.2, R * 0.50), "coin")

    def chain(p, go, face, R, left, turn):
        c = p + go * R * 1.05
        coin(c, square(face, go), go, R)
        if left == 0:
            return
        y = W.unit(np.cross(square(face, go), go))
        top = c + go * R * 0.92
        split = (0.52, -0.52) if left in (4, 2) else (0.16 * turn,)
        for b in split:
            g = W.unit(go * math.cos(b) + y * math.sin(b) + UP * 0.10)
            f.plate(top + g * 0.9 + y * math.copysign(R * 0.42 if len(split) > 1 else 0.0, b), square(face, g), g, (1.6, 1.4, 1.9), "joint")
            w = W.unit(face + y * 0.25 * turn)
            chain(top + g * 1.9 + y * math.copysign(R * 0.42 if len(split) > 1 else 0.0, b), g, w, R * 0.90, left - 1, -turn)

    for q, (a, R, left, lean) in enumerate(((0.2, 7.2, 5, 0.20), (2.2, 6.4, 5, 0.45), (4.2, 6.0, 5, 0.55))):
        o = polar(1, a)
        foot = walk(o * 11.5 - UP * 8.0, lambda t: UP + o * lean * t, 2, 5.0)
        stalk(f, foot, o, 3.4, 2.4, "holdfast")
        for i in range(3):
            e = polar(1, a + i * TAU / 3)
            f.plate(o * 11.5 - UP * 7.4 + e * 3.6, UP, e, (2.6, 1.4, 3.8), "holdfast")
        p, g = tip(foot)
        chain(p, W.unit(UP + o * lean), polar(1, a + (0.0, 0.9, -0.7)[q]), R, left, 1 if q % 2 else -1)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "WindPine": (wind_pine, "a bent trunk with flat clouds of needles, all gone downwind",
        "A bent trunk and flat clouds of needles, every one of them gone downwind. The wind has stopped. Nobody has told the tree. Each element is its own plant."),
    "Saguaro": (saguaro, "tall pleated columns with raised arms",
        "Tall pleated columns with their arms up and a wreath of flowers on every top. It took them a hundred years to raise the first arm. Each element is its own plant."),
    "SpiralAloe": (spiral_aloe, "five turning arms of fat pointed leaves",
        "Five arms of fat pointed leaves that turn about the crystal. Look down the middle and see which way it is going. Each element is its own plant."),
    "Banana": (banana, "great torn paddles over a hanging bunch",
        "Great paddles torn to ribbons, and one heavy bunch on a rope with its bud still shut. The rain sounds different under here. Each element is its own plant."),
    "Grapevine": (grapevine, "a leafy arch hung with clusters",
        "Two twisted trunks that lean together into an arch, leaves above and clusters below. Whatever it climbed has gone. Each element is its own plant."),
    "Halimeda": (halimeda, "forking chains of round coins",
        "Chains of round coins, each one standing on the rim of the last. When it lets them go, they make the beach. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
