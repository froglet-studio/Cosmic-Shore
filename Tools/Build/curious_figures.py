#!/usr/bin/env python3
"""Curious growers: a jaboticaba, a pipe coral, a cordyceps and a saffron crocus (FigureFlora).

    python3 Tools/Build/curious_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All of them stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and
+y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W


def square_to(v, d):
    """The part of v that is square to d, one long."""
    return W.unit(v - d * float(W.np.dot(v, d)))


def jaboticaba():
    """A jaboticaba: four smooth trunks from one foot, black berries growing straight out of the bark, a thin crown."""
    f = Figure()
    for i in range(4):
        a = 0.5 + i * TAU / 4
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        S = (1.0, 0.86, 1.1, 0.92)[i]
        n = round(9 * S)
        trunk = walk(b * 7.0 - UP * 19.0, lambda t, b=b, v=v, i=i: UP + b * (0.95 - 1.15 * t) + v * 0.28 * math.sin(4 * t + i), n, 6.0)
        wide = lambda t, S=S: (4.6 - 2.2 * t) * S
        for j, (c, g, L, t) in enumerate(trunk):                 # a round trunk: five staves a storey
            x, z = frame(g)
            r = wide(t)
            for q in range(5):
                o = ring(g, x, z, q * TAU / 5 + 0.3 * j)
                f.plate(c + o * r, o, g, (r * 1.36, 1.4, L * 0.96), "bark", j == 0)
            if j and j < n - 1:                                  # the berries sit right on it, crowded and at every angle
                for q in range(5):                               # each is one stout block, so it reads as solid fruit
                    u = j * 2.39996 + q * TAU / 5
                    o = ring(g, x, z, u)
                    k = (3.6, 2.8, 4.2, 3.0, 3.9)[(j * 2 + q) % 5]
                    at = c + o * (r + 0.7 + k * 0.62) + g * ((q * 2) % 5 - 2) * 0.7
                    if float(W.np.linalg.norm(at)) < 15.0:
                        continue
                    m = W.unit(W.np.cross(g, o) + g * (0.4 + 0.3 * (q % 3)))
                    f.plate(at, square_to(m, o), o, (k, k, k), "berry")
        top, g = tip(trunk)
        for q in range(3):                                       # a thin crown
            d = W.unit(ring(g, *frame(g), q * TAU / 3 + i) + g * 0.9)
            twig = walk(top + d * 1.0, lambda t, d=d: d + UP * 0.3 * t, 3, 5.2)
            stalk(f, twig, lambda t: 1.9 - 0.8 * t, "twig", False)
            for j, (c, h, L, t) in enumerate(twig):
                e0 = W.unit(W.np.cross(h, UP))
                for s in (-1, 1):
                    e = W.unit(e0 * s + h * 0.6)
                    f.plate(c + e * 4.4, square_to(UP, e), e, (3.4, 1.0, 7.2), "leaf")
            e, _ = tip(twig)
            f.plate(e + d * 3.6, square_to(UP, d), d, (3.4, 1.0, 7.2), "leaf")
    return f.finish(12.0, heart=ROOM)


def pipe_coral():
    """An organ-pipe coral: a crowd of upright tubes held together by thin floors, an eight-armed flower open on every pipe."""
    f = Figure()
    pipes = [(14.6, 0.2 + i * TAU / 7, 5 - (i % 2)) for i in range(7)] + [(23.4, 0.6 + i * TAU / 10, 3 + (i * 3) % 3) for i in range(10)]
    base = -15.0
    for k, (r, a, n) in enumerate(pipes):
        at = polar(r, a) + UP * base
        lathe(f, at, UP, [(5.6 * j, 2.5) for j in range(n + 1)], 6, "pipe", 1.0, 0.92)
        top = at + UP * 5.6 * n
        for q in range(8):                                       # the flower: eight arms, up and out
            b = polar(1, q * TAU / 8 + k)
            g = W.unit(b + UP * 0.55)
            f.plate(top + b * 3.4 + UP * 1.9, square_to(UP, g), g, (1.5, 0.9, 5.0), "polyp")
    for h, foot in ((base + 0.6, True), (base + 11.6, False)):   # the floors: a thin ring the pipes stand through
        for r, m, wide in ((19.0, 14, 5.0),):
            for i in range(m):
                a = (i + 0.5) * TAU / m
                f.plate(polar(r, a) + UP * h, UP, polar(1, a + math.pi / 2), (wide, 1.0, TAU * r / m * 0.94), "floor", foot and r < 20)
    return f.finish(12.0, heart=ROOM)


def cordyceps():
    """A cordyceps: three tall clubs, rough with spores, growing up out of what used to be a caterpillar."""
    f = Figure()
    n = 9
    line = []
    for j in range(n + 1):                                       # it lies in a crescent under the crystal
        a = -1.35 + 2.7 * j / n
        line.append(polar(19.0, a) - polar(8.0, 0.0) + UP * (-18.0 + 1.6 * math.sin(j * 1.2)))
    for j in range(n):
        d = W.unit(line[j + 1] - line[j])
        L = float(W.np.linalg.norm(line[j + 1] - line[j]))
        r = 5.2 * (0.62 + 0.38 * math.sin(math.pi * (j + 0.8) / (n + 0.6)))
        lathe(f, line[j], d, [(0.2, r * 0.82), (L * 0.5, r), (L * 0.95, r * 0.80)], 8, "husk", 1.2)          # one swollen ring after another
        if j in (1, 2, 3, 5, 6):                                 # stub feet
            out = square_to(polar(1, -1.35 + 2.7 * (j + 0.5) / n), d)
            f.plate((line[j] + line[j + 1]) / 2 + out * (r + 1.8) - UP * 2.4, UP, W.unit(out - UP * 0.5), (2.2, 1.6, 4.0), "foot", True)
    head = line[-1]
    d = W.unit(line[-1] - line[-2])
    lathe(f, head, d, [(0, 3.6), (2.6, 4.0), (5.4, 1.6)], 7, "head", 1.3)
    for i, (j, a, high, lean) in enumerate(((8, 1.5, 9, 0.30), (4, 0.0, 12, 0.36), (1, -1.5, 7, 0.44))):
        o = polar(1, a)
        foot = line[j] + UP * 4.0
        stem = walk(foot, lambda t, o=o, i=i, lean=lean: UP + o * lean * math.cos(2.6 * t) + polar(0.22 * math.sin(5 * t + i), a + 1.6), high, 5.4)
        stalk(f, stem, lambda t: 2.8 - 0.9 * t, "stem", False)
        c0, g = tip(stem)
        S = (1.0, 1.2, 0.86)[i]
        prof = [(0, 1.8 * S), (4.6 * S, 4.2 * S), (10.0 * S, 5.0 * S), (15.4 * S, 4.2 * S), (19.4 * S, 1.5 * S)]
        lathe(f, c0, g, prof, 8, "club", 1.2)
        x, z = frame(g)
        for q in range(26):                                      # the rough: small studs all over the club
            h = (1.6 + 16.6 * (q + 0.5) / 26) * S
            r = next(r0 + (r1 - r0) * (h - h0) / (h1 - h0) for (h0, r0), (h1, r1) in zip(prof, prof[1:]) if h0 <= h <= h1)
            b = ring(g, x, z, q * 2.39996)
            f.plate(c0 + g * h + b * (r + 1.5), square_to(g, b), b, (1.5, 1.5, 2.2), "stud")
    return f.finish(12.0, heart=ROOM)


def crocus():
    """A saffron crocus: six broad petals round the crystal, three long threads hanging out over the rim, leaves like grass."""
    f = Figure()
    foot = -UP * 34.0
    lathe(f, foot, UP, [(0, 6.4), (4.4, 7.4), (9.0, 3.6)], 8, "bulb", 1.6)
    stalk(f, walk(foot + UP * 8.4, lambda t: UP, 2, 5.2), lambda t: 4.0, "tube", False)
    for i in range(6):                                           # the cup: three petals inside, three outside
        a = 0.2 + i * TAU / 6
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        o = 1.6 * (i % 2)
        rib = walk(b * (2.6 + o * 0.4) - UP * 15.6, lambda t, b=b: b * (1.10 - 1.25 * t + 0.7 * t * t) + UP * (0.45 + 0.9 * t), 8, 6.0)
        for j, (c, g, L, t) in enumerate(rib):
            half = 10.6 * math.sin(math.pi * (0.10 + 0.78 * t)) ** 0.85
            out = W.unit(W.np.cross(v, g)) * (1 if float(W.np.dot(W.np.cross(v, g), b)) > 0 else -1)
            for q in range(4):                                   # four strips, curved in at the edges
                s = (q - 1.5) / 2.0
                m = W.unit(out + v * s * 0.7)
                f.plate(c + out * o + v * s * half - out * (0.16 * half * s * s), m, g, (half * 0.47, 1.1, L * 0.95), "vein" if q in (1, 2) and j < 6 else "petal", j == 0)
    for i in range(3):                                           # the saffron: a thread between two petals, out over the rim and down
        a = 0.2 + TAU / 12 + i * TAU / 3
        b = polar(1, a)
        thread = walk(b * 13.2 - UP * 3.0, lambda t, b=b: b * (0.10 + 2.0 * t) + UP * (1.0 - 2.5 * t * t), 9, 5.0)
        stalk(f, thread, lambda t: 1.1 + 1.5 * t, "thread", False)
        c, g = tip(thread)
        for q in range(3):
            v = polar(1, a + math.pi / 2)
            e = W.unit(g + v * (q - 1) * 0.7)
            f.plate(c + e * 2.6, square_to(b, e), e, (1.6, 1.0, 5.0), "thread")
    for i in range(9):                                           # leaves like grass, each with a pale line down it
        a = 0.5 + i * TAU / 9
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        n = 9 + (i * 2) % 4
        leaf = walk(foot + b * 4.6 + UP * 6.4, lambda t, b=b: b * (0.55 + 1.0 * t) + UP * (1.0 - 1.35 * t * t), n, 5.4)
        for j, (c, g, L, t) in enumerate(leaf):
            m = square_to(UP, g) if abs(g[1]) < 0.9 else square_to(b, g)
            for s in (-1, 1):
                f.plate(c + v * s * 1.35, m, g, (1.7 * (1 - 0.5 * t), 0.9, L * 0.95), "leaf")
            f.plate(c + m * 0.5, m, g, (0.8, 0.9, L * 0.95), "line")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Jaboticaba": (jaboticaba, "four smooth trunks with black berries growing straight out of the bark",
        "It could not wait for the twigs. The fruit is on the trunk, and the trunk is on the ground. Each element is its own plant."),
    "PipeCoral": (pipe_coral, "a crowd of upright pipes on thin floors, with a flower open on every one",
        "An organ with no keys. It plays when the current does. Each element is its own plant."),
    "Cordyceps": (cordyceps, "three rough clubs growing up out of what used to be a caterpillar",
        "The caterpillar had plans. These are not them. Each element is its own plant."),
    "Crocus": (crocus, "a cup of six petals with three long threads hanging out over the rim",
        "Three threads to a flower, and it is counting them. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
