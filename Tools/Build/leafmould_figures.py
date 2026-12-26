#!/usr/bin/env python3
"""From the autumn wood and the market: a maple twig with its keys, a bunch of enoki and an onion cut down the middle (FigureFlora).

    python3 Tools/Build/leafmould_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X
from flora_figure import TAU, Figure
from market_figures import bent
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def maple():
    """A maple twig: one big leaf of five pointed, toothed lobes with a vein down each, and under it pairs of winged keys hanging by threads."""
    f = Figure()
    n = W.unit(FACE + X * 0.55 + UP * 0.15)          # the way the leaf looks
    foot = -n * 21.0 - UP * 22.0
    P, r = bent([foot - X * 92.0 - UP * 18.0, foot - X * 52.0 - UP * 34.0, foot - X * 10.0 - UP * 46.0, foot + X * 36.0 - UP * 40.0], [4.6, 4.2, 3.6, 2.8], 8.5)
    lathe(f, P, r, 6, 2.0, "twig", root=True)

    def leaf(p, foot, d, size):
        """One leaf: a stalk from p to its foot, five veins standing proud, and the blade in rows cut to the outline."""
        d = W.unit(d - n * float(np.dot(d, n)))
        s = np.cross(d, n)
        line, _ = bent([p, (p + foot) / 2 - n * 3.0, foot], [1.0, 1.0, 1.0], 8.0)
        for a, b in zip(line[:-1], line[1:]):
            bar(f, a, b, n, 3.0, 2.6, "stalk")
        for x, y in ((0.0, 0.92), (0.80, 0.56), (-0.80, 0.56), (0.62, -0.13), (-0.62, -0.13)):
            g = d * y + s * x
            m = max(3, round(size * float(np.linalg.norm(g)) / 11.0))
            for i in range(m):
                bar(f, foot + g * size * (i + 0.1) / m + n * 2.6, foot + g * size * (i + 1) / m + n * 2.6, n, 3.4 - 1.8 * i / m, 2.4, "vein")
        half = ((0.0, 1.0), (0.09, 0.80), (0.22, 0.82), (0.17, 0.62), (0.21, 0.42), (0.40, 0.56), (0.42, 0.68), (0.60, 0.60), (0.90, 0.63), (0.76, 0.44), (0.84, 0.34), (0.60, 0.22), (0.44, 0.12), (0.72, -0.15), (0.50, -0.14), (0.42, -0.26), (0.18, -0.15), (0.0, -0.05))
        edge = [*half, *[(-x, y) for x, y in half[-2:0:-1]]]
        row = 7.4 / size
        y = -0.26 + row / 2
        while y < 1.0:
            cut = sorted(x0 + (y - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(edge, edge[1:] + edge[:1]) if (y0 > y) != (y1 > y))
            for a, b in zip(cut[::2], cut[1::2]):
                if (b - a) * size < 6.0:          # a sliver at the end of a lobe
                    continue
                m = max(1, round((b - a) * size / 10.5))
                for k in range(m):
                    x = a + (b - a) * (k + 0.5) / m
                    f.plate(foot + (d * y + s * x) * size, n, d, ((b - a) * size / m * 0.93, 1.5, 6.9), "leaf")
            y += row

    leaf(P[len(P) // 2], foot, UP * 1.0 + X * 0.22, 104.0)

    for o, drop, turn in ((-X * 34.0, 46.0, 0.0), (X * 30.0 + FACE * 4.0, 30.0, 0.0)):          # the keys, two and two
        end = P[-1] + o * 0.92 + FACE * 6.0 - UP * drop
        line, _ = bent([P[-1], P[-1] + o * 0.6 - UP * drop * 0.35, end + UP * 5.0], [1.0, 1.0, 1.0], 8.0)
        for a, b in zip(line[:-1], line[1:]):
            bar(f, a, b, FACE, 1.7, 1.7, "stalk")
        for e in (-1.0, 1.0):
            side = X * e
            c = end + side * 6.0 - UP * 1.0
            lathe(f, [c - side * 6.0, c, c + side * 7.0], [2.4, 5.4, 2.4], 6, 2.2, "nut")
            q = c + side * 5.0
            m = 6
            for i in range(m):          # the wing: a thick front edge and a thin sail behind it
                t = i / m
                g = W.unit(side * math.cos(0.45 + 0.75 * t + turn * e) - UP * math.sin(0.45 + 0.75 * t + turn * e))
                q1 = q + g * 7.4
                up = W.unit(np.cross(FACE, g)) * e          # toward the front edge, above
                up = up if up[1] > 0 or abs(up[0]) > 0.7 else -up
                bar(f, q, q1, FACE, 3.2, 3.2, "edge")
                sail = 17.0 * math.sin(math.pi * (0.16 + 0.72 * (t + 0.5 / m)) ** 0.8) ** 0.7
                f.plate((q + q1) / 2 - up * (1.8 + sail / 2), FACE, g, (sail, 1.4, 6.9), "sail")
                q = q1
    return f.finish(12.0, heart=ROOM)


def enoki():
    """A bunch of enoki: dozens of long pale threads rising from one matted foot, close together, each with its own small round cap at its own height."""
    f = Figure()
    lathe(f, [-UP * 84.0, -UP * 76.0, -UP * 68.0, -UP * 60.0], [17.0, 20.0, 19.0, 16.0], 16, 3.0, "foot", root=True)
    n = 34
    for k in range(n):
        r = math.sqrt((k + 0.5) / n)
        a = k * W.GOLDEN
        o = X * math.cos(a) + FACE * math.sin(a)
        tall = 62.0 - 46.0 * r ** 2 + 13.0 * math.sin(k * 2.4)
        spread = 15.0 + 27.0 * r
        clear = o * max(spread, 17.0)
        line = [o * 15.0 * r - UP * 60.0, o * (15.0 * r + 2.0) - UP * 48.0, clear * 0.92 - UP * 18.0, clear + UP * 8.0, o * (10.0 + 48.0 * r) + UP * tall] if tall > 22.0 else [o * 15.0 * r - UP * 60.0, o * (15.0 * r + 3.0) - UP * 46.0, o * spread * 0.95 - UP * 20.0, o * (12.0 + 50.0 * r) + UP * tall]
        P, w = bent(line, [2.2] * len(line), 9.0)
        for p, q in zip(P[:-1], P[1:]):
            bar(f, p, q, o, 3.2, 3.2, "thread")
        d = W.unit(P[-1] - P[-2])
        size = 6.4 + 1.8 * math.sin(k * 1.7)
        lathe(f, [P[-1] - d * 2.0, P[-1] + d * 2.5, P[-1] + d * (4.0 + 0.55 * size)], [size, size * 0.92, size * 0.30], 7, 2.2, "cap")
    return f.finish(12.0, heart=ROOM)


def onion():
    """An onion cut down the middle: ring inside ring, each the bulb's own shape and set a little deeper than the last, with a papery neck above and a beard of roots below."""
    f = Figure()
    n = W.unit(FACE + X * 0.45 + UP * 0.12)          # the way the cut looks
    s = W.unit(np.cross(UP, n))
    up = np.cross(n, s)
    shape = [(0.0, -0.80), (0.42, -0.74), (0.78, -0.48), (0.97, -0.08), (0.93, 0.26), (0.66, 0.60), (0.32, 0.84), (0.10, 1.12)]
    shape = np.array([(x, y, 0.0) for x, y in shape + [(-x, y) for x, y in shape[-1:0:-1]]])
    for k, (size, deep, sink) in enumerate(((74.0, 34.0, 13.0), (61.0, 23.0, 11.0), (48.0, 21.0, 9.0), (35.0, 12.0, 7.0))):
        w = W.resample(np.vstack([shape, shape[:1]]) * size, 8.4)
        m = len(w) - 1
        for i in range(m):
            p, q = w[i], w[i + 1]
            mid = (p + q) / 2
            along = s * (q - p)[0] + up * (q - p)[1]
            long = float(np.linalg.norm(q - p))
            out = W.unit(np.cross(along, n))
            for j in range(max(1, round(deep / 11.0))):          # the wall of the ring, leaning in as it goes back
                tall = deep / max(1, round(deep / 11.0))
                f.plate((s * mid[0] + up * (mid[1])) * (1.0 - 0.10 * j) - n * (sink - 9.0 + tall * (j + 0.5)), W.unit(out - n * 0.2 * j), W.unit(along), (tall * 0.93, 2.6, long * (0.94 - 0.10 * j)), "ring", root=k == 0 and i == 0 and j == 0)
    for i in range(4):          # what ties the rings together: the root plate, and one stave behind on each side
        f.plate(-up * (32.5 + 8.4 * i) - n * 24.0, n, up, (8.0 + 3.2 * i, 2.4, 7.8), "plate")
        for e in (-1.0, 1.0):
            f.plate(s * e * (39.0 + 8.6 * i) - n * 25.0, n, s, (9.0, 2.4, 8.0), "plate")
    top = up * 1.10 * 74.0 - n * 12.0
    for k in range(7):          # the dry neck, twisted and split
        a = (k - 3) * 0.17
        g = W.unit(up * math.cos(a) + s * math.sin(a) + n * 0.25 * math.sin(k * 2.0))
        line, r = bent([top - up * 6.0 + s * (k - 3) * 2.0, top + g * 14.0, top + g * (30.0 + 9.0 * math.sin(k * 1.9)) + s * (k - 3) * 2.4], [6.0, 5.0, 2.0], 8.0)
        for a0, b0, wide in zip(line[:-1], line[1:], r):
            bar(f, a0, b0, n, wide, 2.0, "neck")
    foot = -up * 0.80 * 74.0 - n * 12.0
    for k in range(15):          # the beard
        a = (k - 7) * 0.15
        g = W.unit(-up * math.cos(a) + s * math.sin(a) + n * 0.35 * math.sin(k * 2.4))
        p0 = foot + s * (k - 7) * 2.6 - up * 1.0
        long = 21.0 + 7.0 * math.sin(k * 1.7)
        line, _ = bent([p0, p0 + g * long * 0.5, p0 + g * long + s * 3.0 * math.sin(k * 3.1)], [1.0, 1.0, 1.0], 8.0)
        for a0, b0 in zip(line[:-1], line[1:]):
            bar(f, a0, b0, n, 2.0, 1.8, "root")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Maple": (maple, "a twig with one big leaf of five toothed lobes, and pairs of winged keys hanging from threads",
        "It invented the helicopter and then let children throw it off bridges. Each element is its own plant."),
    "Enoki": (enoki, "dozens of long threads from one matted foot, each with a small round cap at its own height",
        "Kept in the dark it grows tall and pale and keeps looking for a door. Each element is its own plant."),
    "Onion": (onion, "cut down the middle, ring inside ring to the crystal, with a papery neck above and a beard of roots below",
        "Every layer is hiding another layer that is also hiding something. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
