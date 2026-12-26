#!/usr/bin/env python3
"""Five kitchen garden plants: Brussels sprouts, fiddleheads, turnips, cherries and aubergines (FigureFlora).

    python3 Tools/Build/kitchen_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All of them stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y
is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W

GOLD = 2.39996


def brussels_sprout():
    """Brussels sprouts: stalks hung from the ground up with tight round buds in rings, and a cap of big round leaves on top."""
    f = Figure()
    for k, (turn, rings, S) in enumerate(((0.5, 5, 1.0), (3.4, 3, 0.86))):
        o = polar(1, turn)
        stem = walk(o * 22.0 - UP * 13.0, lambda t, o=o: UP + o * 0.05 * t, 3 + 2 * rings, 5.8)
        stalk(f, stem, lambda t: (4.6 - 1.4 * t) * S, "stem")
        for j in range(rings):
            c, g = stem[1 + 2 * j][0], stem[1 + 2 * j][1]
            x, z = frame(g)
            for i in range(5):
                b = ring(g, x, z, (i + 0.5 * (j % 2)) * TAU / 5)
                R = (6.0 - 0.45 * j) * S
                d = W.unit(b + UP * 0.25)
                lathe(f, c + b * 2.4 * S, d, [(0, 0.30 * R), (0.55 * R, 0.92 * R), (1.25 * R, 0.92 * R), (1.85 * R, 0.25 * R)], 6, "sprout", 1.2)
        p, g = tip(stem)
        x, z = frame(g)
        for i in range(8):                                                               # the cap: round leaves on bare stalks
            b = ring(g, x, z, i * GOLD)
            up = 1.5 - 0.17 * i
            rib = walk(p + b * 1.4, lambda t, b=b, up=up, g=g: g * up + b, 3, 5.8)
            v = W.unit(W.np.cross(g, b))
            for c, d, L, t2 in rib:
                f.plate(c, v, d, (1.8, 1.8, L * 0.96), "rib", False)
            q, d = tip(rib)
            n = W.unit(W.np.cross(d, v))
            f.plate(q + d * 5.0, n, d, (1.1, 9.5, 11.0), "leaf")
            for s in (-1, 1):
                a = W.unit(v * s + n * 0.3)
                f.plate(q + d * 5.0 + a * 6.6, W.unit(W.np.cross(d, a)), d, (1.1, 3.8, 7.4), "leaf")
    return f.finish(12.0, heart=ROOM)


def fiddlehead():
    """Fiddleheads in spring: a ring of croziers of every height, each still wound up tight, its leaflets folded along the coil."""
    f = Figure()
    for k, (turn, tall, S) in enumerate(((0.2, 11, 1.25), (1.5, 6, 0.95), (2.6, 9, 1.10), (3.8, 4, 0.80), (4.9, 8, 1.0))):
        o = polar(1, turn)
        v = polar(1, turn + math.pi / 2)
        stem = walk(o * 13.4 - UP * 13.0, lambda t, o=o: UP + o * 0.42 * t, tall, 5.8)
        stalk(f, stem, lambda t, S=S: (3.4 - 0.8 * t) * S, "stem")
        p, g = tip(stem)
        # the coil: it leans out, then winds inward through two turns and a half, always in the one plane
        a0 = math.atan2(float(W.np.dot(g, UP)), float(W.np.dot(g, o)))
        steps, a = 23, a0
        for j in range(steps):
            t = j / (steps - 1)
            L = (5.6 - 3.6 * t) * S
            a -= (0.36 + 0.42 * t) if j else 0.0
            d = o * math.cos(a) + UP * math.sin(a)
            c = p + d * L * 0.5
            n = W.unit(W.np.cross(d, v))
            n = n if float(W.np.dot(n, o * math.cos(a + math.pi / 2) + UP * math.sin(a + math.pi / 2))) > 0 else -n      # the outside of the bend
            w = (2.7 - 1.5 * t) * S
            f.plate(c, v, d, (w * 1.5, w, L * 0.98), "coil", False)
            if j > 1:
                for s in (-1, 1):                               # a pair of folded leaflets, on either cheek of the coil
                    e = W.unit(v * s * 1.0 + n * 0.55 + d * 0.35)
                    m = (4.6 - 2.6 * t) * S
                    f.plate(c + v * s * w * 0.8 + e * m * 0.5, W.unit(d - e * float(W.np.dot(d, e))), e, (L * 0.62, 1.0, m), "leaflet")
            p = p + d * L
        for j in range(2, tall, 2):                             # brown paper scales up the stem
            c, g = stem[j][0], stem[j][1]
            b = W.unit(v * (1 if j % 4 else -1) + g * 1.1)
            f.plate(c + v * (1 if j % 4 else -1) * 2.2 * S + b * 2.0, square(o, b), b, (2.6 * S, 0.9, 5.0 * S), "scale")
    return f.finish(12.0, heart=ROOM)


def turnip():
    """Turnips that have pushed themselves half out of the ground: round shoulders, a whip of a root, and a shock of torn leaves."""
    f = Figure()
    for k, (turn, far, S, tilt) in enumerate(((0.4, 27.0, 1.15, 0.30), (2.6, 21.0, 0.75, 0.55), (4.5, 23.0, 0.92, 0.15))):
        o = polar(1, turn)
        ax = W.unit(UP + o * tilt)
        p = o * far - UP * 13.0 + UP * 9.0 * S
        x, z = frame(ax)
        prof = [(0, 1.6), (2.6, 7.6), (8.0, 12.6), (15.0, 13.4), (21.0, 9.6), (24.0, 3.4)]
        n = 12
        for j, ((h0, r0), (h1, r1)) in enumerate(zip(prof, prof[1:])):
            f.plate(p + ax * (h0 + h1) * 0.5 * S, x, ax, (4.0 * S, 4.0 * S, (h1 - h0) * 0.96 * S), "core", j == 0)
        lathe(f, p, ax, [(h * S, r * S) for h, r in prof], n, "skin", 1.6, 0.94)
        root = walk(p, lambda t, o=o, ax=ax: -ax + o * (0.2 + 1.5 * t) + polar(0.5 * math.sin(6 * t), turn + 1.57), 5, 5.0 * S)          # the root, dragged out sideways
        stalk(f, root, lambda t: (2.6 - 2.0 * t) * S, "root", False)
        c = p + ax * 23.6 * S
        for i in range(9):                                      # the leaves: a long rib, lobes in pairs, a big round end
            b = ring(ax, x, z, i * GOLD)
            up = 3.0 - 0.30 * i
            rib = walk(c + b * 1.6 * S, lambda t, b=b, up=up, ax=ax: ax * (up - 1.5 * t) + b * (0.8 + 0.8 * t), 6, 5.8 * S)
            v = W.unit(W.np.cross(ax, b))
            for j, (q, d, L, t) in enumerate(rib):
                f.plate(q, v, d, (1.7 * S, 1.7 * S, L * 0.96), "rib", False)
                if j > 1:
                    m = W.unit(W.np.cross(d, v))
                    w = (0, 0, 2.6, 4.4, 6.4, 6.0)[j] * S
                    for s in (-1, 1):
                        a = W.unit(v * s + d * 0.35 + m * 0.2)
                        f.plate(q + a * (w * 0.5 + 0.9 * S), W.unit(W.np.cross(d, a)), W.unit(d - a * float(W.np.dot(d, a))), (1.0, w, L * (0.60 if j < 4 else 0.98)), "leaf")
            q, d = tip(rib)
            f.plate(q + d * 2.4 * S, W.unit(W.np.cross(d, v)), d, (1.0, 7.0 * S, 5.0 * S), "leaf")
    return f.finish(12.0, heart=ROOM)


def blade(f, p, d, up, long, wide, part="leaf"):
    """One plain leaf from p along d, its face to `up`: a rib and four panels a side that widen, then close to a point."""
    n = max(3, round(long / 5.6))
    rib = walk(p, lambda t: d - up * 0.35 * t, n, long / n)
    v = W.unit(W.np.cross(up, d))
    for j, (c, g, L, t) in enumerate(rib):
        f.plate(c, v, g, (1.6, 1.6, L * 0.96), "rib", False)
        w = wide * math.sin(math.pi * (0.16 + 0.76 * (j + 0.5) / n)) ** 0.8
        for s in (-1, 1):
            a = W.unit(v * s + up * 0.25)
            f.plate(c + a * (w * 0.5 + 0.8), W.unit(W.np.cross(g, a)), g, (1.0, w, L * 0.95), part)


def cherry():
    """A cherry bough: fruit in pairs on long forked stems, each pair hung from a spur under its own two leaves."""
    f = Figure()
    side, wob = polar(1, 0.5), polar(1, 0.5 + math.pi / 2)
    lean = lambda t: 1.75 * max(0.0, (t - 0.2) / 0.8)
    bough = walk(side * -13.0 - UP * 13.0, lambda t: UP * math.cos(lean(t)) + side * math.sin(lean(t)) + wob * 0.18 * math.sin(7 * t), 21, 5.8)
    stalk(f, bough, lambda t: 5.0 - 2.6 * t, "bough")
    for j, a, S, long in ((9, 1.0, 1.0, 3), (12, -1.0, 1.1, 4), (15, 1.0, 1.0, 3), (18, -1.0, 0.92, 4), (20, 0.4, 0.85, 3)):
        c, g = bough[j][0], bough[j][1]
        d = W.unit(wob * a - UP * 0.5)
        spur = walk(c + d * 1.6, lambda t, d=d: d, 1, 4.4)
        stalk(f, spur, lambda t: 2.4, "bough", False)
        q = tip(spur)[0]
        for s in (-1, 1):                                      # two stems from one point, a cherry on the end of each
            e = W.unit(wob * a * 0.4 + g * s * 0.9)
            hang = walk(q, lambda t, e=e: e * (1.1 - 1.0 * t) - UP * (0.5 + 1.2 * t), long, 5.4)
            stalk(f, hang, lambda t: 1.1, "stem", False)
            p, h = tip(hang)
            R = 6.4 * S
            lathe(f, p + h * 0.2 * R, h, [(0.16 * R, 0.20 * R), (0.0, 0.62 * R), (0.55 * R, 1.02 * R), (1.25 * R, 1.0 * R), (1.80 * R, 0.62 * R), (2.0 * R, 0.10 * R)], 8, "cherry", 1.3)
        for s in (-1, 1):
            blade(f, q + UP * 1.6, W.unit(wob * a + g * s * 0.8 + UP * 0.5), UP, 20.0 * S, 6.4 * S)
    blade(f, tip(bough)[0], tip(bough)[1], W.unit(UP + side * 0.3), 20.0, 6.0)
    return f.finish(12.0, heart=ROOM)


def aubergine():
    """Aubergines: a short thick bush, and hanging from it three long swollen fruit, each in a cap with five points."""
    f = Figure()
    o = polar(1, 0.6)
    stem = walk(o * -13.0 - UP * 13.0, lambda t: UP + o * (0.04 + 0.16 * t), 12, 5.8)
    stalk(f, stem, lambda t: 4.6 - 1.4 * t, "stem")
    for j, a, S, reach in ((9, 2.6, 0.72, 3), (10, 4.9, 0.95, 4), (11, 0.7, 1.05, 5)):
        c = stem[j][0]
        d = polar(1, a)
        arm = walk(c + d * 2.0, lambda t, d=d: d * (1.0 - 0.75 * t) + UP * (0.9 - 2.3 * t), reach + 2, 5.6)
        stalk(f, arm, lambda t: 2.6 - 0.4 * t, "stem", False)
        p, h = tip(arm)
        x, z = frame(h)
        lathe(f, p, h, [(0, 1.8 * S), (3.0 * S, 4.8 * S), (12.0 * S, 6.2 * S), (22.0 * S, 9.0 * S), (30.0 * S, 9.4 * S), (36.0 * S, 6.2 * S), (38.6 * S, 1.6 * S)], 9, "fruit", 1.6)
        for i in range(5):                                     # the cap, its points lifting off the fruit
            b = ring(h, x, z, i * TAU / 5)
            e = W.unit(h + b * 0.42)
            f.plate(p + b * 4.4 * S + e * 4.6 * S, W.unit(b - e * float(W.np.dot(b, e))), e, (4.4 * S, 1.3, 8.0 * S), "cap")
            e2 = W.unit(h * 0.6 + b)
            f.plate(p + b * 7.8 * S + h * 9.6 * S + e2 * 1.6 * S, W.unit(b - e2 * float(W.np.dot(b, e2))), e2, (2.4 * S, 1.1, 4.4 * S), "cap")
    for i in range(9):                                         # big soft leaves
        c, g = stem[min(11, 6 + (i * 2) // 3)][0], stem[min(11, 6 + (i * 2) // 3)][1]
        d = polar(1, 1.6 + i * GOLD)
        e = W.unit(d + UP * (0.45 + 0.07 * i))
        twig = walk(c + d * 1.8, lambda t, e=e: e, 2, 5.4)
        stalk(f, twig, lambda t: 1.6, "stem", False)
        blade(f, tip(twig)[0], e, W.unit(UP - e * float(W.np.dot(UP, e))), 24.0, 9.4)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "BrusselsSprout": (brussels_sprout, "stalks studded with little cabbages under a loose head of leaves",
        "Forty little cabbages, and somebody has to eat them. Each element is its own plant."),
    "Fiddlehead": (fiddlehead, "a ring of tightly wound fern croziers, no two the same height",
        "Everything it is going to be is already in there, rolled up. Each element is its own plant."),
    "Turnip": (turnip, "round roots half out of the ground, each with a whip of a tail and a shock of leaves",
        "It could not wait to be pulled up. Each element is its own plant."),
    "Cherry": (cherry, "a bough with cherries in pairs, hung on forked stems under their leaves",
        "They only come in twos. Do not ask what happens to one on its own. Each element is its own plant."),
    "Aubergine": (aubergine, "a thick bush with three long swollen fruit in pointed caps",
        "Polished every morning. Nobody has seen by whom. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
