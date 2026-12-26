#!/usr/bin/env python3
"""From the greengrocer: a sweet pepper, a head of broccoli and apples on the bough (FigureFlora).

    python3 Tools/Build/pantry_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

None of them needs ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X, rind
from flora_figure import TAU, Figure, polar
from market_figures import bent, blade
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def pepper():
    """A sweet pepper: four blunt lobes with deep grooves between, a sunk shoulder, and a thick bent stalk on a flat green cap; a smaller one behind."""
    f = Figure()
    for c, ax, s in ((UP * 0.0, W.unit(UP + X * 0.06), 1.0), (X * 80.0 - UP * 14.0 - FACE * 26.0, W.unit(UP + X * 0.42 + FACE * 0.1), 0.74)):
        line = [c + ax * 38.0 * s, c + ax * 52.0 * s, c + ax * 64.0 * s + X * 6.0 * s, c + ax * 74.0 * s + X * 18.0 * s]
        lathe(f, *bent(line, [6.0 * s, 4.8 * s, 4.8 * s, 6.4 * s], 7.5), 6, 2.4, "stalk", root=s == 1.0)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        for i in range(10):          # the cap
            o = u * math.cos(i * TAU / 10) + v * math.sin(i * TAU / 10)
            bar(f, c + ax * 39.0 * s + o * 6.0 * s, c + ax * 42.0 * s + o * 18.0 * s, ax, 7.0 * s, 2.0, "cap")
        body = ((37.0, 12.0), (42.0, 26.0), (36.0, 39.0), (20.0, 44.0), (0.0, 43.0), (-20.0, 38.0), (-38.0, 31.0), (-48.0, 21.0), (-46.0, 9.0))
        rind(f, c, ax, [(h * s, w * s) for h, w in body], 32 if s == 1.0 else 24, "skin", lobes=4, deep=0.30, door=-FACE if s == 1.0 else None)
        if s == 1.0:          # the little one leans on the great one
            for a, b in ((40.0, 48.0), (48.0, 56.0)):
                bar(f, X * a - UP * 14.0 - FACE * a * 0.3, X * b - UP * 14.0 - FACE * b * 0.32, UP, 2.4, 2.0, "stalk")
    return f.finish(12.0, heart=ROOM)


def broccoli():
    """A head of broccoli: a thick cut stalk forking like a tree into stout arms, and on each arm a tight knobbled cushion of buds, the cushions together one dome."""
    f = Figure()
    lathe(f, *bent([-UP * 92.0, -UP * 66.0, -UP * 40.0], [15.0, 14.0, 15.5], 9.0), 12, 2.8, "stalk", root=True)
    heads = [(0.0, 0.0, 34.0)] + [(1.0, k * TAU / 6 + 0.2, 27.0) for k in range(6)]
    for ring, a, big in heads:
        o = polar(1.0, a) if ring else UP * 0.0
        c = o * 46.0 + UP * (42.0 if not ring else 14.0)
        foot = -UP * 44.0 + o * 9.0
        n = W.unit(UP * 1.0 + o * 0.75)
        if ring:
            lathe(f, *bent([foot, (foot + c) / 2 + o * 6.0 - UP * 4.0, c - n * 4.0], [7.4, 6.4, 8.0], 8.5), 7, 2.4, "arm")
        else:
            for k in range(4):          # the middle arms go round the crystal
                w = polar(1.0, k * TAU / 4 + 0.6)
                lathe(f, *bent([-UP * 42.0 + w * 5.0, -UP * 14.0 + w * 19.0, UP * 14.0 + w * 20.0, c + w * 8.0], [4.4, 3.8, 3.8, 4.4], 8.5), 5, 2.0, "arm")
        u = W.unit(np.cross(n, FACE))
        v = np.cross(n, u)
        many = 46 if ring else 64
        for i in range(many):          # buds: solid knobs laid out as a seed head over a cushion
            t = (i + 0.5) / many
            s = math.sqrt(t) * 1.45
            w = u * math.cos(i * W.GOLDEN) + v * math.sin(i * W.GOLDEN)
            d = W.unit(n * math.cos(s) + w * math.sin(s))
            r = big * (1.0 + 0.07 * math.sin(i * 2.4))
            p = c + d * r * 0.86 - n * big * 0.12
            bar(f, p, p + d * 7.6, w, 7.4, 7.4, "bud", fill=1.0)
    return f.finish(12.0, heart=ROOM)


def apple():
    """Apples on the bough: broad shoulders with a deep dimple where the short stalk goes in, a narrower foot with five bumps, and round-ended leaves."""
    f = Figure()
    back = -FACE * 10.0
    twig = [back - X * 96.0 + UP * 52.0, back - X * 48.0 + UP * 64.0, back + UP * 66.0, back + X * 50.0 + UP * 70.0, back + X * 100.0 + UP * 60.0]
    P, r = bent(twig, [6.4, 5.8, 5.2, 4.4, 3.2])
    lathe(f, P, r, 6, 2.2, "bough", root=True)
    at = lambda x: min(P, key=lambda p: abs(float(np.dot(p, X)) - x))
    for x, c, lean, s in ((-4.0, UP * 0.0, 0.06, 1.0), (74.0, X * 84.0 + UP * 6.0 - FACE * 14.0, -0.18, 0.84), (-66.0, -X * 78.0 - UP * 4.0 - FACE * 12.0, 0.16, 0.78)):
        ax = W.unit(UP + X * lean)
        pit = c + ax * 23.0 * s
        g = at(x) - UP * 5.0
        lathe(f, *bent([g, (g + pit) / 2 + X * 4.0, pit], [2.4, 1.9, 2.0], 7.5), 5, 1.6, "stalk")
        body = ((22.0, 4.0), (30.0, 11.0), (36.0, 21.0), (32.0, 34.0), (16.0, 43.0), (-4.0, 43.0), (-22.0, 35.0), (-36.0, 23.0), (-40.0, 14.0), (-34.0, 6.0))
        rind(f, c, ax, [(h * s, w * s) for h, w in body], 25 if s == 1.0 else 20, "skin", lobes=5, deep=0.07, door=-FACE if s == 1.0 else None)
    for x, a, long in ((-88.0, -0.75, 40.0), (-40.0, -0.25, 44.0), (16.0, 0.30, 46.0), (46.0, -0.20, 40.0), (94.0, 0.90, 42.0), (34.0, 2.60, 34.0), (-34.0, -2.60, 34.0)):
        d = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * 0.25)
        p = at(x) + d * 4.0
        bar(f, p, p + d * 9.0, FACE, 2.0, 1.8, "stalk")
        blade(f, p + d * 9.0, d, W.unit(FACE + UP * 0.2), long, 14.0, 5, 0.2)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "BellPepper": (pepper, "a sweet pepper of four blunt lobes with deep grooves between, a thick bent stalk on a flat cap, and a smaller one leaning on it",
        "Green, yellow and red are the same pepper on different days. It is a berry, and hollow, and it squeaks. Each element is its own plant."),
    "Broccoli": (broccoli, "a head of broccoli: a thick cut stalk forking like a tree into arms, each under a tight knobbled cushion of buds, all one dome",
        "Every knob is a flower that was picked the week before it opened. Leave it a few days and the whole head turns yellow and hums with bees. Each element is its own plant."),
    "Apple": (apple, "apples on the bough, broad at the shoulder with a deep dimple for the stalk, among round-ended leaves",
        "Plant the pips and you will never get the same apple back. Every one you know by name is a cutting of a cutting of one tree. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
