#!/usr/bin/env python3
"""Tangles and spires: a bramble, a quaking grass and a silversword (FigureFlora).

    python3 Tools/Build/thicket_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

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


def bramble():
    """A bramble: long thorny canes that arch right over and root again at the tip, leaves in threes, berries in clusters."""
    f = Figure()
    n = 5
    for i in range(n):
        a = 0.2 + i * TAU / n
        S = (1.0, 0.78, 1.12, 0.84, 0.95)[i]
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        k = round(22 * S)
        turn = 0.35 if i % 2 else -0.35
        cane = walk(b * 7.0 - UP * 18.0, lambda t, b=b, v=v, turn=turn: b * (0.30 + 0.62 * math.sin(math.pi * min(1, t * 1.05))) + UP * (1.7 * math.cos(math.pi * t)) + v * turn * t, k, 5.6)
        stalk(f, cane, lambda t: 3.3 - 1.5 * t, "cane")
        for j, (c, g, L, t) in enumerate(cane):
            x, z = frame(g)
            for q in range(2):                                   # thorns, hooked back down the cane
                d = ring(g, x, z, j * GOLD + q * math.pi)
                e = W.unit(d - g * 0.55)
                f.plate(c + g * (q - 0.5) * 2.4 + d * 1.0 + e * 1.7, square_to(g, e), e, (0.9, 0.9, 3.0), "thorn")
            if j < 3 or j > k - 3 or j % 2:
                continue
            s = 1 if (j // 2) % 2 else -1
            side = square_to(v * s + UP * 0.35, g)
            if (j // 2) % 3 == 2:                           # a bunch of berries hanging on short stalks
                for q, (u, w) in enumerate(((-0.8, 0.5), (0.1, 1.0), (0.9, 0.4))):
                    h = W.unit(side * 0.8 + g * u - UP * 0.35 * w)
                    twig = walk(c + side * 1.2, lambda t, h=h: h - UP * 0.9 * t, 2, 4.4)
                    stalk(f, twig, lambda t: 0.8, "twig", False)
                    o, _ = tip(twig)
                    o = o - UP * 3.4
                    for m in range(11):                          # a berry is a ball of beads
                        y = 1 - 2 * (m + 0.5) / 11
                        d = polar(math.sqrt(1 - y * y), m * GOLD) + UP * y
                        f.plate(o + d * 2.7, square_to(UP + b * 0.01, d) if abs(y) < 0.95 else b, d, (2.4, 2.4, 2.0), "bead")
            else:                                                # a leaf of three
                stem = walk(c + side * 1.0, lambda t, side=side: side + UP * 0.3 * (1 - t), 2, 4.2)
                stalk(f, stem, lambda t: 0.8, "twig", False)
                o, h = tip(stem)
                up = square_to(UP + side * 0.3, h) if abs(h[1]) < 0.95 else b
                across = W.unit(W.np.cross(h, up))
                for u in (-1.15, 0.0, 1.15):
                    d = W.unit(h * math.cos(u) + across * math.sin(u) - up * 0.12)
                    m = W.unit(W.np.cross(d, up))
                    size = 1.45 if u else 1.8
                    for e in (-1, 1):                            # each leaflet folded along its middle
                        w = W.unit(m * e + up * 0.35)
                        f.plate(o + d * (0.8 + 3.3 * size) + w * 1.25 * size, W.unit(W.np.cross(d, w)), d, (2.3 * size, 0.7, 5.8 * size), "leaf")
                    f.plate(o + d * (0.8 + 7.3 * size), up, d, (2.0 * size, 0.7, 2.6 * size), "leaf")
        o, g = tip(cane)                                         # and where it comes down it roots
        for q in range(4):
            d = W.unit(polar(1, a + q * TAU / 4) - UP * 0.5)
            f.plate(o + d * 2.6, square_to(UP, d), d, (1.1, 1.1, 4.4), "root")
    return f.finish(12.0, heart=ROOM)


def quaking_grass():
    """Quaking grass: a tuft of narrow blades, thin stems, and from every one a spray of flat plaited lockets on threads."""
    f = Figure()
    n = 9
    for i in range(n):
        a = i * GOLD
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        S = 0.78 + 0.34 * ((i * 5) % n) / (n - 1)
        k = round(12 * S)
        lean = 0.20 + 0.34 * ((i * 4) % n) / (n - 1)
        stem = walk(b * 9.0 - UP * 17.0, lambda t, b=b, lean=lean: UP + b * (0.75 * (1 - t) ** 2 + lean * t * 1.9), k, 5.8)
        stalk(f, stem, lambda t: 1.5 - 0.6 * t, "stem")
        for j in range(k - 5, k):
            c, g, L, t = stem[j]
            for s in (-1, 1):
                if j == k - 1 and s > 0:
                    continue
                d = W.unit(polar(1, a + math.pi / 2 * s + 0.7 * s * (j % 2)) + b * 0.35 + UP * 0.75)
                reach = 3 if j < k - 2 else 2
                hair = walk(c, lambda t, d=d: d - UP * 1.75 * t * t, reach, 4.6)
                stalk(f, hair, lambda t: 0.6, "hair", False)
                o, _ = tip(hair)
                z = 1.0 if j < k - 2 else 0.8                    # the locket: scales plaited left and right, wide above, a point below
                face = polar(1, a + 0.9 * s + j)
                w = polar(1, a + 0.9 * s + j + math.pi / 2)
                for q in range(6):
                    y = 1.2 + 2.1 * q
                    wide = (3.0, 4.0, 4.2, 3.6, 2.6, 1.5)[q] * z
                    for e in (-1, 1):
                        g2 = W.unit(w * e * 0.8 - UP * 0.75)
                        f.plate(o - UP * y * z + w * e * wide * 0.42 + face * 0.25 * e, square_to(face, g2), g2, (2.0 * z, 1.5, wide * 1.12), "scale")
    for i in range(26):                                          # the tuft
        a = i * GOLD + 0.4
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        L = 26.0 + 14.0 * ((i * 7) % 26) / 25
        blade = walk(b * (8.0 + 3.0 * (i % 3)) - UP * 18.0, lambda t, b=b, i=i: b * (0.55 + 0.25 * (i % 3) + 0.7 * t) + UP * (1.2 - 1.7 * t * t), 5, L / 5)
        for j, (c, g, l, t) in enumerate(blade):
            f.plate(c, square_to(b if abs(g[1]) > 0.6 else UP, g), g, (2.2 - 1.4 * t, 0.6, l * 0.95), "blade", j == 0)
    return f.finish(12.0, heart=ROOM)


def silversword():
    """A silversword: a ball of blades round the crystal, and standing out of the top of it one tall column of daisies."""
    f = Figure()
    m = 104
    for i in range(m):                                           # the ball of blades, every one curved up a little
        h = 0.93 - 1.42 * (i + 0.5) / m
        r = math.sqrt(1 - h * h)
        d = polar(r, i * GOLD) + UP * h
        L = 21.0 - 5.0 * max(0.0, h)
        blade = walk(d * 13.2, lambda t, d=d: d + UP * 0.55 * t, 3, L / 3)
        for j, (c, g, l, t) in enumerate(blade):
            o = square_to(UP if abs(g[1]) < 0.9 else polar(1, i * GOLD), g)
            f.plate(c, o, g, (3.0 - 1.8 * t, 0.9, l * 0.95), "sword", j == 0)
    spire = walk(UP * 13.5, lambda t: UP + polar(0.05, 5 * t), 13, 5.4)
    stalk(f, spire, lambda t: 5.4 - 3.4 * t, "spire")
    top = 44
    for i in range(top):                                         # the daisies, closer and smaller to the top
        t = (i + 0.5) / top
        y = 21.0 + 62.0 * t ** 0.92
        z = 1.75 - 0.85 * t
        a = i * GOLD
        b = polar(1, a)
        d = W.unit(b + UP * (0.1 + 1.1 * t ** 3))
        base = UP * y + b * (2.2 - 1.2 * t)
        reach = (11.0 - 6.6 * t)
        f.plate(base + d * reach / 2, square_to(UP, d), d, (1.0, 1.0, reach), "twig")
        o = base + d * reach
        x, w = frame(d)
        f.plate(o + d * 0.7, x, d, (3.0 * z, 3.0 * z, 1.5), "disc")
        rays = 9 if t < 0.75 else 7
        for q in range(rays):
            e = W.unit(ring(d, x, w, q * TAU / rays + i) + d * 0.25)
            f.plate(o + e * (1.3 * z + 2.2 * z), square_to(d, e), e, (1.35 * z, 0.6, 3.9 * z), "ray")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Bramble": (bramble, "thorny canes that arch over and root again at the tip, with leaves in threes and berries in clusters",
        "It walks. One arch a year, and it has never once asked whose garden this is. Each element is its own plant."),
    "QuakingGrass": (quaking_grass, "thin stems, each with a spray of flat plaited lockets hanging on threads",
        "Nothing is wrong. It always shakes like that. Each element is its own plant."),
    "Silversword": (silversword, "a ball of narrow blades with one tall column of daisies standing out of it",
        "It waits fifty years, flowers once, and does not do it quietly. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
