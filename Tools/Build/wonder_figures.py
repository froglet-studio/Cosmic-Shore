#!/usr/bin/env python3
"""Odd bodies: a Medusa's head, a crested cactus, a medinilla and a reindeer lichen (FigureFlora).

    python3 Tools/Build/wonder_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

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


def medusas_head():
    """A Medusa's head: thick knobbed arms snaking out of one low crown, every one with a tuft of thin leaves at its tip."""
    f = Figure()
    for i in range(24):                                          # the crown the arms come out of, studded
        h = (i + 0.5) / 24
        d = W.unit(polar(math.sqrt(h) * 1.0, i * GOLD) + UP * 0.35)
        f.plate(polar(11.5 * math.sqrt(h), i * GOLD) - UP * (15.5 + 3.0 * h), square_to(UP + polar(0.1, i), d), d, (3.8, 3.8, 3.4), "crown", i % 4 == 0)
    n = 21
    for i in range(n):
        a = i * TAU / n
        tier = i % 3
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        L, up = (58.0, 48.0, 40.0)[tier], (0.45, 1.0, 1.7)[tier]
        k = round(L / 5.0)
        s = 1 if i % 2 else -1
        arm = walk(b * (13.0 + 0.6 * tier) - UP * (17.0 - 1.6 * tier), lambda t, b=b, v=v, up=up, s=s, i=i: b + UP * (up * (1 - 1.7 * t) + 1.5 * max(0.0, t - 0.7)) + v * s * 0.95 * math.sin(TAU * 0.9 * t + 0.4 * i), k, L / k)
        stalk(f, arm, lambda t: 4.6 - 1.9 * t, "arm")
        for j, (c, g, l, t) in enumerate(arm):
            x, z = frame(g)
            for q in range(3):                                   # knobs, winding round it
                d = ring(g, x, z, (j * 3 + q) * GOLD)
                w = 4.6 - 1.9 * t
                f.plate(c + g * (q - 1) * 1.5 + d * (w * 0.5 + 0.8), g, d, (1.9, 1.9, 1.7), "knob")
        o, g = tip(arm)
        x, z = frame(g)
        for q in range(6):
            d = W.unit(ring(g, x, z, q * TAU / 6) * 0.75 + g)
            f.plate(o + d * 2.8, square_to(g, d), d, (1.0, 0.5, 5.0), "tuft")
    return f.finish(12.0, heart=ROOM)


def crested_cactus():
    """A crested cactus: one growing point stretched into a line, so the plant is a tall folded wall that curls round the crystal."""
    f = Figure()
    n = 66
    lo, hi = -2.45, 2.45
    def plan(u, t):
        a = lo + (hi - lo) * u
        r = 20.0 + 1.5 * t + (1.2 + 6.0 * t) * math.sin(a * 7.0)
        return polar(r, a * (0.72 + 0.30 * t))
    for i in range(n):
        u = (i + 0.5) / n
        tall = 24.0 + 16.0 * math.sin(math.pi * u) + 2.6 * math.sin(23.0 * u)
        k = 6
        pts = [plan(u, t / k) + UP * (-18.0 + tall * (t / k)) for t in range(k + 1)]
        for j in range(k):
            t = (j + 0.5) / k
            c, d = (pts[j] + pts[j + 1]) / 2, pts[j + 1] - pts[j]
            along = plan(min(1.0, u + 0.4 / n), t) - plan(max(0.0, u - 0.4 / n), t)
            out = W.unit(W.np.cross(d, along))
            out = out if float(W.np.dot(out, polar(1, lo + (hi - lo) * u))) > 0 else -out
            wide = float(W.np.linalg.norm(along)) / 0.8
            f.plate(c, square_to(out, W.unit(d)), W.unit(d), (max(1.2, min(4.4, wide * 0.92)), 3.4 - 1.0 * t, float(W.np.linalg.norm(d)) * 0.95), "wall" if j < k - 1 else "crest", j == 0)
            if (i + j) % 2 == 0:                                 # a small star of spines on each side of the wall
                for s in (-1, 1):
                    g = W.unit(out * s + UP * 0.3)
                    f.plate(c + out * s * 1.9 + g * 1.6, square_to(UP, g), g, (0.6, 0.6, 3.0), "spine")
        top = pts[-1]
        f.plate(top + UP * 1.0, square_to(polar(1, i), UP), UP, (1.5, 1.5, 1.8), "bud")
    return f.finish(12.0, heart=ROOM)


def medinilla():
    """A medinilla: three arching stems with broad paired leaves, and from each a hanging chandelier of wide bracts over beads."""
    f = Figure()
    for i in range(3):
        a = 0.4 + i * TAU / 3
        S = (1.0, 0.82, 1.14)[i]
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        k = round(13 * S)
        stem = walk(b * 13.0 - UP * 18.0, lambda t, b=b: UP * (1.35 - 2.1 * t ** 1.6) + b * (0.02 + 0.85 * t), k, 6.0)
        stalk(f, stem, lambda t: 3.6 - 1.3 * t, "stem")
        for j in range(2, k - 2, 2):                             # broad leaves in pairs, crossed at every other joint
            c, g, L, t = stem[j]
            x, z = frame(g)
            for s in (-1, 1):
                d0 = W.unit((v if j % 4 else W.unit(W.np.cross(v, g))) * s + g * 0.35 + UP * 0.25)
                leaf = walk(c + d0 * 1.8, lambda t, d0=d0: d0 - UP * 0.75 * t, 4, 4.6 * S)
                for m, (cc, h, l, tt) in enumerate(leaf):
                    side = W.unit(W.np.cross(h, UP))
                    w = (3.4, 5.4, 5.0, 2.8)[m] * S
                    for e in (-1, 1):
                        w2 = W.unit(side * e + UP * 0.28)
                        f.plate(cc + w2 * w * 0.5, W.unit(W.np.cross(h, w2)), h, (w * 0.96, 0.8, l * 0.95), "leaf")
        o, g = tip(stem)                                         # the chandelier hangs from the end
        cord = walk(o, lambda t: -UP, 7, 5.0 * S)
        stalk(f, cord, lambda t: 1.6 - 0.7 * t, "cord", False)
        for m, (y, wide, long) in enumerate(((2.0, 8.4, 15.0), (11.0, 6.6, 11.5))):
            for q in range(4):                                   # four wide bracts, twice, like shades
                c = a + (q + 0.5 * m) * TAU / 4
                d0, side = polar(1, c), polar(1, c + math.pi / 2)
                shade = walk(o - UP * y * S + d0 * 1.0, lambda t, d0=d0: d0 * (1.1 - 0.5 * t) - UP * (0.15 + 1.1 * t), 4, long * S / 4)
                for r, (cc, h, l, tt) in enumerate(shade):
                    w = wide * S * (0.62, 1.0, 0.98, 0.58)[r]
                    for e in (-1, 1):
                        w2 = W.unit(side * e - d0 * 0.35 - UP * 0.1)
                        f.plate(cc + w2 * w * 0.25, W.unit(W.np.cross(h, w2)), h, (w * 0.5, 0.8, l * 0.95), "shade")
        for m in range(6):                                       # and under them whorls of beads on short arms, smaller to the point
            y = 14.0 + 3.9 * m
            rr = (7.6 - 1.15 * m) * S
            cnt = 7 - m // 2
            for q in range(cnt):
                d = W.unit(polar(1, q * TAU / cnt + m * 0.5) - UP * 0.35)
                f.plate(o - UP * y * S + d * rr * 0.5, square_to(UP, d), d, (0.7, 0.7, rr), "arm")
                f.plate(o - UP * y * S + d * (rr + 1.1), square_to(UP, d), d, (2.3, 2.3, 2.3), "bead")
    return f.finish(12.0, heart=ROOM)


def cladonia():
    """A reindeer lichen: a round cushion of hollow stems that fork in three, and fork again, down to tips like fine horns."""
    f = Figure()

    def grow(at, d, level, L, w, turn, root=False):
        bend = W.unit(d + UP * 0.10)
        mid = at + d * L * 0.5
        f.plate(mid, square_to(polar(1, turn) if abs(d[1]) > 0.6 else UP, d), d, (w, w, L * 0.96), ("stem", "fork", "fork", "twig", "horn")[level], root)
        end = at + d * L
        if level == 4:
            return
        x, z = frame(bend)
        m = 3
        for q in range(m):
            e = W.unit(bend + ring(bend, x, z, turn + q * TAU / m) * (0.62, 0.66, 0.72, 0.85)[level])
            grow(end, e, level + 1, L * (0.86, 0.80, 0.74, 0.62)[level], w * 0.70, turn + 1.1 + q)

    for i in range(8):
        a = i * TAU / 8
        out = 1.15 if i % 2 else 0.62
        d = W.unit(polar(out, a) + UP)
        grow(polar(12.5, a) - UP * 17.0, d, 0, 13.5 if i % 2 else 15.5, 3.0, a, True)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "MedusasHead": (medusas_head, "thick knobbed arms snaking out of one low crown, each with a tuft at its tip",
        "Do not worry about looking at it. It is far more interested in the ground. Each element is its own plant."),
    "CrestedCactus": (crested_cactus, "one tall folded wall that curls round the crystal, spines on both sides",
        "It was meant to be a column. Something went sideways, beautifully. Each element is its own plant."),
    "Medinilla": (medinilla, "arching stems with broad leaves, and from each a hanging chandelier of bracts over beads",
        "Somebody has hung the good chandeliers outside. Each element is its own plant."),
    "Cladonia": (cladonia, "a round cushion of stems that fork in three, again and again, down to fine horns",
        "Two living things in one coat, and slower than either. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
