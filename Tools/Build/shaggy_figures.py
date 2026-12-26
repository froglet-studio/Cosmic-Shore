#!/usr/bin/env python3
"""Shaggy bodies: a sea palm, a Chinese lantern plant and an old man cactus (FigureFlora).

    python3 Tools/Build/shaggy_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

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
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W

GOLD = 2.39996


def sea_palm():
    """A stand of sea palms: smooth thick stalks on a clutch of gripping roots, each with a mop of ribbed ribbons pouring off its top."""
    f = Figure()
    for i in range(5):
        a = i * TAU / 5
        S = (1.0, 0.66, 0.86, 0.58, 0.76)[i]
        b = polar(1, a)
        foot = b * 17.0 - UP * 18.0
        k = round(9 * S)
        trunk = walk(foot, lambda t, b=b: UP + b * (0.10 + 0.42 * t), k, 6.0)
        stalk(f, trunk, lambda t, S=S: (5.4 - 2.0 * t) * (0.6 + 0.4 * S), "stalk")
        for q in range(7):                                       # the holdfast: short roots that grip
            d = polar(1, q * TAU / 7 + a)
            for m, (r, y) in enumerate(((3.4, 1.6), (6.0, -0.4))):
                g = W.unit(d - UP * (0.35 + 0.5 * m))
                f.plate(foot + d * r + UP * y, square_to(UP, g), g, (1.9 - 0.5 * m, 1.9 - 0.5 * m, 3.4), "grip")
        o, g = tip(trunk)
        x, z = frame(g)
        n = 26
        for q in range(n):                                       # the mop
            h = (q + 0.5) / n
            d0 = W.unit(ring(g, x, z, q * GOLD) * (0.35 + 0.75 * h) + g * (1.15 - 0.8 * h))
            side = W.unit(W.np.cross(d0, UP))
            L = (4.6 + 1.2 * math.sin(q * 1.7)) * (0.55 + 0.45 * S)
            blade = walk(o + d0 * 1.2, lambda t, d0=d0: d0 * (1.0 - 0.72 * t) - UP * (2.3 * t ** 1.1), 7, L)
            for m, (c, h2, l, t) in enumerate(blade):
                w = (1.4, 2.1, 2.5, 2.6, 2.4, 1.9, 1.1)[m]
                f.plate(c, W.unit(W.np.cross(h2, side)), h2, (w, 0.7, l * 0.94), "blade")
    return f.finish(12.0, heart=ROOM)


def physalis():
    """A Chinese lantern plant: arching stems hung with papery five-sided lanterns, big ones first, a berry lit inside every one."""
    f = Figure()
    for i in range(3):
        a = 0.3 + i * TAU / 3
        S = (1.0, 0.80, 1.16)[i]
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        k = 19
        stem = walk(b * 13.0 - UP * 18.0, lambda t, b=b: UP * (1.6 - 1.95 * t ** 1.5) + b * (0.02 + 0.95 * t), k, 7.0 * S)
        stalk(f, stem, lambda t: 2.6 - 1.4 * t, "stem")
        for j in range(4, k):
            c, g, l, t = stem[j]
            s = 1 if j % 2 else -1
            d0 = W.unit(v * s + g * 0.3 + UP * 0.45)             # one leaf up and to the side at every joint
            leaf = walk(c + d0 * 1.2, lambda t2, d0=d0: d0 - UP * 0.9 * t2, 3, 4.4 * S * (1.1 - 0.4 * t))
            for m, (cc, h, l2, tt) in enumerate(leaf):
                side = W.unit(W.np.cross(h, UP))
                w = (3.6, 4.8, 2.6)[m] * S * (1.1 - 0.4 * t)
                for e in (-1, 1):
                    w2 = W.unit(side * e + UP * 0.25)
                    f.plate(cc + w2 * w * 0.5, W.unit(W.np.cross(h, w2)), h, (w * 0.95, 0.7, l2 * 0.95), "leaf")
            if j < 7 or j % 3 != 1:
                continue
            size = S * (1.65 - 0.75 * t)                         # and a lantern under every third
            cord = walk(c - UP * 0.6, lambda t2, v=v, s=s: -UP + v * s * 0.12, 3, 3.6)
            stalk(f, cord, lambda t2: 0.9, "cord", False)
            p, _ = tip(cord)
            prof = ((0.6, 0.0), (5.2, -2.0), (6.4, -7.0), (4.6, -12.0), (0.5, -17.0))
            for q in range(5):
                c1 = a + q * TAU / 5
                d = polar(1, c1)
                for m in range(4):
                    (r0, y0), (r1, y1) = prof[m], prof[m + 1]
                    A, B = p + (d * r0 + UP * y0) * size, p + (d * r1 + UP * y1) * size
                    h = W.unit(B - A)
                    side = polar(1, c1 + math.pi / 2)
                    w = 2 * math.tan(math.pi / 5) * (r0 + r1) / 2 * size
                    f.plate((A + B) / 2, W.unit(W.np.cross(h, side)), h, (max(0.9, w * 0.90), 0.7, float(W.np.linalg.norm(B - A)) * 0.95), "paper")
            f.plate(p - UP * 7.4 * size, polar(1, a), UP, (3.4 * size, 3.4 * size, 3.4 * size), "berry")
    return f.finish(12.0, heart=ROOM)


def old_man_cactus():
    """A family of old man cacti: ribbed columns under a long white beard that hangs in locks from the crown to the knees."""
    f = Figure()
    for i in range(3):
        a = 0.2 + i * TAU / 3
        S = (1.0, 0.50, 0.74)[i]
        foot = polar(23.0, a) - UP * 18.0
        H, R = 84.0 * S, 6.0 * (0.62 + 0.38 * S)
        k = max(4, round(H / 6.5))
        lean = polar(0.05, a)
        col = walk(foot, lambda t, lean=lean: UP + lean, k, H / k)
        for m, (c, g, l, t) in enumerate(col):
            x, z = frame(g)
            r = R * (1.0 if t < 0.86 else 0.78)
            for q in range(9):                                   # the ribs
                d = ring(g, x, z, q * TAU / 9)
                f.plate(c + d * (r - 1.0), d, g, (2.7 * r / R, 2.4, l * 0.95), "rib", m == 0)
        o, g = tip(col)
        x, z = frame(g)
        for q in range(7):                                       # the bare crown
            d = ring(g, x, z, q * TAU / 7)
            h = W.unit(d * 0.8 + g)
            f.plate(o + d * R * 0.42 + g * 0.8, square_to(g, h), h, (2.0, 1.4, 3.6), "crown")
        n = round(80 * (0.35 + 0.65 * S))
        for q in range(n):                                       # the beard, thickest at the top
            h = ((q + 0.5) / n) ** 1.25
            at = o - UP * (H * 0.62 * h - 1.0)
            d = polar(1, q * GOLD)
            lock = walk(at + d * (R + 0.6), lambda t, d=d: d * (0.75 - 1.15 * t) + UP * (0.45 - 2.9 * t ** 0.5), 5, 4.8 * (0.7 + 0.3 * S))
            stalk(f, lock, lambda t: 1.5 - 0.8 * t, "beard", False)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "SeaPalm": (sea_palm, "a stand of smooth stalks, each with a mop of ribbons pouring off its top",
        "It has chosen the one rock where the waves hit hardest, and it is having a lovely time. Each element is its own plant."),
    "Physalis": (physalis, "arching stems hung with papery lanterns, a berry lit inside every one",
        "The lanterns are lit from inside. Nobody has been seen lighting them. Each element is its own plant."),
    "OldManCactus": (old_man_cactus, "ribbed columns under a long beard that hangs in locks",
        "The beard is for shade. The advice is free. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
