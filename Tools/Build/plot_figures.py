#!/usr/bin/env python3
"""From the vegetable plot and its hedge: a leek, a head of celery and hazelnuts on the twig (FigureFlora).

    python3 Tools/Build/plot_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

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


def beard(f, y, wide, many, long, steps=3):
    """Rootlets hung from under a plate `wide` across at height y."""
    for i in range(many):
        a = i * W.GOLDEN
        r = wide * math.sqrt((i + 0.5) / many)
        p = polar(r, a, y)
        d = W.unit(polar(0.55 * r / wide + 0.1, a, -1.0))
        for k in range(steps):
            q = p + d * long / steps
            bar(f, p, q, polar(1.0, a), 1.5, 1.4, "beard")
            p, d = q, W.unit(d + polar(0.24, a + 1.2 * (k % 2 * 2 - 1)))


def leek():
    """A leek: a long straight shaft with a small swollen foot and a beard of roots, opening at the top into a flat fan of long folded strap leaves with bent tips."""
    f = Figure()
    shaft = [-UP * h for h in (126.0, 118.0, 108.0, 90.0, 70.0, 50.0, 32.0, 18.0)]
    lathe(f, *bent(shaft, [9.0, 14.0, 14.0, 11.6, 11.6, 12.0, 12.8, 14.0], 9.0), 11, 2.6, "shaft", root=True)
    beard(f, -127.0, 9.0, 22, 27.0)
    for k in range(9):          # the fan, all in one plane, one leaf to the left and the next to the right
        a = (k - 4) * 0.17
        d = W.unit(UP * math.cos(a) + X * math.sin(a))
        p = -UP * 19.0 + X * 3.4 * (k - 4) + FACE * (3.0 if k % 2 else -3.0)
        long = 118.0 - 5.0 * abs(k - 4)
        n = 13
        side = 1.0 if a >= 0 else -1.0
        for j in range(n):
            t = j / n
            d = W.unit(d + (X * side * 0.05 * t) - UP * (0.30 * max(0.0, t - 0.55)) + X * side * (0.10 * max(0.0, t - 0.5)))
            q = p + d * long / n
            half = 8.8 * (1.0 - 0.80 * max(0.0, (t - 0.45) / 0.55) ** 1.4)
            flat = W.unit(np.cross(d, FACE))
            for s in (-1.0, 1.0):          # folded along the middle like a gutter
                e = W.unit(flat * s + FACE * 0.45 * (1.0 if k % 2 else -1.0))
                f.plate((p + q) / 2 + e * half / 2, W.unit(np.cross(d, e)), d, (half, 1.8, long / n * 0.94), "leaf")
            p = q
    return f.finish(12.0, heart=ROOM)


def celery():
    """A head of celery: thick ribbed stalks standing close in a ring, each a deep gutter open to the middle, of uneven heights, with cut leaves at the tips and on side shoots; the crystal stands between them."""
    f = Figure()
    lathe(f, [-UP * 84.0, -UP * 76.0, -UP * 66.0], [12.0, 19.0, 22.0], 14, 2.8, "foot", root=True)
    for k in range(10):          # short ones outside, tall ones inside them, no two the same height
        a = (k + 0.5) * TAU / 10
        o, side = polar(1.0, a), polar(1.0, a + math.pi / 2)
        inner = k % 2
        tall = (104.0 if inner else 58.0) + 14.0 * (k * 3 % 5) / 4
        near = 22.0 if inner else 27.0
        line = [-UP * 66.0 + o * 20.0, -UP * 40.0 + o * near, UP * 0.0 + o * near, UP * 34.0 + o * (near + 1.0), UP * tall + o * (near + (6.0 if inner else 13.0))]
        P, r = bent(line, [8.4, 8.0, 7.2, 6.4, 3.4], 10.0)
        for p, q, w in zip(P[:-1], P[1:], r):          # the back of the gutter, and its two lips turned in
            bar(f, p, q, o, w * 1.1, 2.6, "stalk")
            for s in (-1.0, 1.0):
                e = side * s * w * 0.86 - o * 2.2
                bar(f, p + e, q + e, W.unit(o + side * s * 1.1), w * 0.72, 2.4, "stalk")

        def spray(at, up, size):          # one cut leaf: three leaflets on a stalk
            bar(f, at, at + up * 9.0, o, 2.2, 2.0, "vein")
            for bend, long in ((0.0, 1.0), (0.85, 0.8), (-0.85, 0.8)):
                d = W.unit(up * math.cos(bend) + side * math.sin(bend) + o * 0.12)
                blade(f, at + up * 9.0, d, W.unit(o + up * 0.2), size * long, 6.6 * size / 24.0, 5, 0.1, wave=0.14)
        spray(P[-1], W.unit(P[-1] - P[-2]), 25.0)
        for s, h in ((1.0, 3), (-1.0, 5)) if inner else ((1.0, 2),):          # and side shoots below the tip
            spray(P[-h] + side * s * 4.0, W.unit(side * s * 0.8 + UP + o * 0.5), 17.0)
    return f.finish(12.0, heart=ROOM)


def hazel():
    """Hazelnuts: round nuts with a little point, each sitting in a ragged frilled cup torn into long teeth, three to a bunch under broad round leaves."""
    f = Figure()
    back = -FACE * 12.0
    twig = [back - X * 84.0 + UP * 60.0, back - X * 40.0 + UP * 72.0, back + UP * 72.0, back + X * 44.0 + UP * 78.0, back + X * 88.0 + UP * 70.0]
    P, r = bent(twig, [5.4, 5.0, 4.6, 3.8, 2.6])
    lathe(f, P, r, 6, 2.2, "twig", root=True)
    at = lambda x: min(P, key=lambda p: abs(float(np.dot(p, X)) - x))
    for x, c, lean, s in ((2.0, UP * 0.0, 0.0, 1.0), (22.0, X * 56.0 + UP * 14.0 - FACE * 12.0, 0.55, 0.80), (-18.0, -X * 56.0 + UP * 12.0 - FACE * 10.0, -0.55, 0.80)):
        ax = W.unit(-UP + X * lean)          # the way the nut points: down and out
        top = c - ax * 33.0 * s
        g = at(x) - UP * 4.0
        lathe(f, *bent([g, (g + top) / 2, top], [2.4, 2.2, 3.0], 7.5), 5, 1.8, "stalk")
        body = ((-30.0, 5.0), (-28.0, 14.0), (-16.0, 25.0), (0.0, 29.0), (14.0, 25.0), (25.0, 14.0), (30.0, 6.0), (36.0, 2.0))
        rind(f, c, ax, [(h * s, w * s) for h, w in body], 18 if s == 1.0 else 14, "nut", door=-FACE if s == 1.0 else None)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        n = 14
        for i in range(n):          # the cup, and its teeth of two lengths flaring out past the nut
            a = i * TAU / n
            o = u * math.cos(a) + v * math.sin(a)
            if s == 1.0 and float(np.dot(o, -FACE)) > 0.80:
                continue
            line = [c - ax * 33.0 * s + o * 8.0 * s, c - ax * 24.0 * s + o * 25.0 * s, c - ax * 8.0 * s + o * 35.0 * s, c + ax * 10.0 * s + o * 40.0 * s, c + ax * (28.0 if i % 2 else 20.0) * s + o * (52.0 if i % 2 else 46.0) * s]
            L, wide = bent(line, [6.0, 11.0, 14.0, 10.0, 3.0], 9.5)
            for p, q, w in zip(L[:-1], L[1:], wide[1:]):
                bar(f, p, q, o, w * s, 2.0, "husk")
    for x, a, long in ((-74.0, -0.62, 50.0), (-28.0, -0.22, 54.0), (24.0, 0.18, 54.0), (80.0, 0.66, 50.0)):
        d = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * 0.2)
        p = at(x) + d * 4.0
        bar(f, p, p + d * 9.0, FACE, 2.0, 1.8, "stalk")
        blade(f, p + d * 9.0, d, W.unit(FACE + UP * 0.2), long, 21.0, 6, 0.2, wave=0.12)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Leek": (leek, "a long straight shaft with a beard of roots below, opening at the top into a flat fan of long folded strap leaves",
        "Soldiers wore one in the hat so they would know each other in the dark. It is mostly leaves, rolled up tight. Each element is its own plant."),
    "Celery": (celery, "thick ribbed stalks standing close in a ring, each a deep gutter open to the middle, under sprays of cut leaves",
        "The strings are pipes. Stand it in ink and you can watch it drink. Each element is its own plant."),
    "Hazelnut": (hazel, "round nuts with a little point, each in a ragged frilled cup torn into long teeth, a bunch of three under broad round leaves",
        "It flowers in January, when nothing is awake to see. By September the squirrels have counted every one. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
