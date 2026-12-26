#!/usr/bin/env python3
"""Plants that lean on a warm garden wall: a fig cut open and a hollyhock (FigureFlora).

    python3 Tools/Build/wall_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

The hollyhock stands on the ground; the fig is a cut bough and suits any place. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from market_figures import bent, blade
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np
X, FACE = polar(1.0, 0.0), -polar(1.0, math.pi / 2)          # across the picture, and out of it


def round_the(a):
    """The way out from the middle of a cut face: a = 0 is up, growing to the right."""
    return X * math.sin(a) + UP * math.cos(a)


def fig():
    """Half a fig cut open on its twig: a tear of a skin, a pale wall, a red crowd of seeds on threads all pointing in at the crystal; a whole one beside it, and lobed leaves."""
    f = Figure()

    def wide(a):          # the tear: round below, drawn up into a neck
        a = (a + math.pi) % TAU - math.pi
        return 42.0 + 27.0 * math.exp(-(a / 0.36) ** 2)

    fine = np.linspace(0.0, TAU, 721)
    walk = np.r_[0.0, np.cumsum([float(np.linalg.norm(round_the(b) * wide(b) - round_the(a) * wide(a))) for a, b in zip(fine[:-1], fine[1:])])]

    def turns(n):          # n + 1 angles, the same length of edge between each two
        return np.interp(np.linspace(0.0, walk[-1], n + 1), walk, fine)

    for j, n in enumerate((44, 42, 36, 28, 18, 8)):          # the skin behind the cut, row by row
        s = (j + 0.5) * math.pi / 2 / 6
        for a0, a1 in zip(turns(n)[:-1], turns(n)[1:]):
            i = 0 if a0 == 0.0 else 1
            p, q = (round_the(a) * wide(a) * math.cos(s) - FACE * 37.0 * math.sin(s) for a in (a0, a1))
            m = (a0 + a1) / 2
            bar(f, p, q, round_the(m) * math.cos(s) - FACE * math.sin(s), 9.8, 2.4, "skin", root=j == 0 and i == 0)
    for a0, a1 in zip(turns(42)[:-1], turns(42)[1:]):          # the pale wall, on the cut
        p, q = (round_the(a) * (wide(a) - 5.4) + FACE * 2.0 for a in (a0, a1))
        bar(f, p, q, FACE, 5.0, 2.6, "wall")
    for i in range(30):          # threads, every one with its seed held in at the middle
        a = (i + 0.5) * TAU / 30
        o, far = round_the(a), wide(a) - 9.4
        near = (16.6, 21.0, 18.4)[i % 3]
        steps = max(1, round((far - near - 4.6) / 9.0))
        cut = np.linspace(far, near + 4.6, steps + 1)
        for r0, r1 in zip(cut[:-1], cut[1:]):
            bar(f, o * r0 + FACE * 0.6, o * r1 + FACE * 0.6, FACE, 1.5 + 0.03 * r0, 1.9, "thread")
        bar(f, o * (near + 4.6) + FACE * 1.4, o * near + FACE * 1.4, FACE, 3.0, 3.4, "seed", fill=1.0)
    neck = [UP * 68.0 - FACE * 2.0, UP * 78.0 - FACE * 4.0, UP * 90.0 - FACE * 9.0]
    lathe(f, *bent(neck, [5.0, 3.6, 4.2]), 6, 2.0, "stalk")
    c = neck[-1]
    twig = [c - X * 60.0 - UP * 10.0, c - X * 34.0 - UP * 2.0, c, c + X * 28.0 + UP * 2.0, c + X * 58.0 + UP * 10.0, c + X * 80.0 + UP * 24.0]
    P, r = bent(twig, [5.4, 5.0, 4.6, 4.0, 3.4, 2.6])
    lathe(f, P, r, 6, 2.0, "bough")
    g = c + X * 50.0 + UP * 6.0          # a whole one, hanging
    hang = [g, g - UP * 12.0 + X * 2.0]
    lathe(f, *bent(hang, [2.6, 2.8]), 5, 1.8, "stalk")
    whole = ((0.0, 3.4), (8.0, 5.6), (16.0, 9.4), (24.0, 15.0), (32.0, 20.0), (40.0, 22.6), (48.0, 22.0), (55.0, 17.4), (60.5, 10.0), (62.0, 3.4))
    for n, (a, b) in ((6, (0, 2)), (13, (2, 7)), (7, (7, 9))):
        lathe(f, [hang[-1] - UP * h for h, _ in whole[a:b + 1]], [w for _, w in whole[a:b + 1]], n, 2.2, "skin", 0.96)

    def leaf(p, d, face, size):          # five fingers with round ends, on a long stalk
        d = W.unit(d)
        bar(f, p, p + d * 9.0, face, 2.2, 2.0, "stalk")
        p = p + d * 9.0
        side = W.unit(np.cross(face, d))
        for turn, long, broad in ((0.0, 1.0, 7.6), (0.62, 0.84, 7.0), (-0.62, 0.84, 7.0), (1.30, 0.56, 6.0), (-1.30, 0.56, 6.0)):
            blade(f, p, W.unit(d * math.cos(turn) + side * math.sin(turn)), face, size * long, broad * size / 40.0, max(3, round(size * long / 8.0)), 0.25)

    leaf(P[1] + UP * 3.0, UP * 0.9 - X * 0.5 + FACE * 0.2, W.unit(FACE + UP * 0.2), 44.0)
    leaf(P[len(P) // 2] + UP * 3.0, UP + X * 0.25 + FACE * 0.1, W.unit(FACE + UP * 0.1), 48.0)
    leaf(P[-1], X * 0.8 + UP * 0.7, W.unit(FACE + UP * 0.3), 40.0)
    return f.finish(12.0, heart=ROOM)


def saucer(f, c, n, r0, big, cup, each=3):
    """A wide flower of five overlapping petals, open along n, the hole in the middle r0 wide."""
    u = W.unit(np.cross(n, UP) if abs(float(np.dot(n, UP))) < 0.9 else np.cross(n, X))
    v = np.cross(n, u)
    rows = max(2, round((big - r0) / 7.6))
    for i in range(5 * each):
        petal, s = i // each, (i % each + 0.5) / each * 2.0 - 1.0          # s: from one edge of the petal to the other
        a = (petal + 0.5 + 0.41 * s) * TAU / 5
        o = u * math.cos(a) + v * math.sin(a)
        far = big * (1.0 - 0.26 * abs(s) ** 2.0 - (0.07 if abs(s) < 0.2 else 0.0))          # a round end with a notch in it
        cut = np.linspace(r0, far, rows + 1)
        for k, (p, q) in enumerate(zip(cut[:-1], cut[1:])):
            A, B = (c + o * r + n * (cup * (r / big) ** 2 * big + 1.8 * (1.0 - abs(s))) for r in (p, q))
            bar(f, A, B, n, (p + q) / 2 * TAU / 5 * 0.82 / each * 0.96, 1.9, "eye" if k == 0 else "petal")


def hollyhock():
    """A hollyhock: one tall stiff spire, wide saucers up it on short stalks, the greatest round the crystal, then smaller, then tight buds; round leaves at the foot."""
    f = Figure()
    back = -FACE * 25.0
    line = [back - UP * 104.0, back - UP * 60.0, back, back + UP * 60.0 + X * 2.0, back + UP * 120.0 + X * 6.0, back + UP * 178.0 + X * 14.0]
    P, r = bent(line, [6.4, 5.6, 5.0, 4.2, 3.2, 1.8], 8.0)
    lathe(f, P, r, 6, 2.2, "stem", root=True)
    at = lambda h: min(P, key=lambda p: abs(float(np.dot(p, UP)) - h))
    for i in range(10):          # the cup behind the greatest flower
        a = (i + 0.5) * TAU / 10
        o = round_the(a)
        bar(f, back + FACE * 4.0 + o * 3.4, back + FACE * 13.0 + o * 10.4, o, 4.4, 2.0, "cup")
        bar(f, back + FACE * 13.0 + o * 10.4, back + FACE * 24.0 + o * 16.6, o, 7.0, 2.0, "cup")
    saucer(f, FACE * 1.0, FACE, 16.6, 41.0, 0.16, 5)
    for k, (h, turn, big) in enumerate(((56.0, 1.00, 25.0), (64.0, -1.05, 24.0), (99.0, 0.35, 21.0), (104.0, 2.30, 18.0), (124.0, -0.70, 16.0))):
        n = W.unit(FACE * math.cos(turn) + X * math.sin(turn) + UP * 0.10)
        p = at(h)
        c = p + n * 16.0
        bar(f, p + n * 3.6, c - n * 1.0, UP, 2.6, 2.6, "stem")
        for i in range(5):
            o = W.unit(np.cross(n, UP)) * math.cos(i * TAU / 5) + W.unit(np.cross(n, np.cross(n, UP))) * math.sin(i * TAU / 5)
            bar(f, c - n * 5.0 + o * 1.6, c - n * 0.6 + o * 5.0, n, 3.4, 1.8, "cup")
        bar(f, c - n * 1.0, c + n * 9.0, UP, 2.8, 2.8, "stamen")          # the club in the middle
        saucer(f, c, n, 4.2, big, 0.24, 2 if big < 17.0 else 3)
    for k in range(9):          # buds, tight, all the way to the top
        h = 140.0 + 4.4 * k
        turn = k * W.GOLDEN
        n = W.unit(FACE * math.cos(turn) + X * math.sin(turn) + UP * 0.5)
        p = at(h)
        s = 5.6 - 0.36 * k
        bar(f, p + n * 1.6, p + n * 5.0, UP, 2.0, 2.0, "stem")
        lathe(f, [p + n * 4.0, p + n * (4.0 + s), p + n * (4.0 + 2.1 * s)], [1.8, s * 0.85, 1.0], 5, 1.6, "cup")
    for k in range(6):          # round leaves on long stalks at the foot
        a = k * TAU / 6 + 0.3
        o = polar(1.0, a)
        p = at(-96.0 + 7.0 * (k % 3))
        d = W.unit(o + UP * 0.55)
        for j in range(3):
            bar(f, p + d * (4.0 + 7.0 * j), p + d * (11.0 + 7.0 * j), UP, 2.4, 2.2, "stem")
        q = p + d * 25.0
        up = W.unit(UP - o * 0.45)
        side = W.unit(np.cross(up, o))
        for turn, long in ((0.0, 30.0), (0.75, 27.0), (-0.75, 27.0), (1.5, 21.0), (-1.5, 21.0)):
            blade(f, q, W.unit(o * math.cos(turn) + side * math.sin(turn) + UP * 0.12), up, long, 9.4, 4, 0.35)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Fig": (fig, "half a fig cut open on its twig, a crowd of seeds on threads all pointing in at the crystal, a whole one beside it and lobed leaves",
        "The flowers are on the inside. A wasp the size of a comma climbs in to see to them, loses her wings in the doorway, and stays. Each element is its own plant."),
    "Hollyhock": (hollyhock, "one tall stiff spire of wide saucers, the greatest open round the crystal, smaller to the top and then tight buds, with round leaves at the foot",
        "Nobody plants it. It comes up in the crack between the wall and the pavement, two metres tall, and looks over the wall. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
