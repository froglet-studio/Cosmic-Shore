#!/usr/bin/env python3
"""Plants out of old tales: a beanstalk going up and up and a world tree as deep as it is tall (FigureFlora).

    python3 Tools/Build/tale_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import RIGHT, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def heart_leaf(f, c, d, nrm, long, wide):
    """A heart-shaped leaf in three columns: lobes at the stalk, one point at the tip, folded a little along the middle."""
    s = np.cross(nrm, d)
    for i, (q, w) in enumerate(((0.05, 0.74), (0.21, 0.98), (0.38, 1.0), (0.55, 0.80), (0.72, 0.52), (0.89, 0.20))):
        cell = long * 0.16
        g = c + d * long * q - nrm * 5.0 * q * q
        f.plate(g, nrm, d, (wide * 0.20 + 1.0, 2.0, cell), "leaf")
        for e in (-1.0, 1.0):
            ww = wide * w * 0.5 - wide * 0.10
            many = 0 if ww < 2.4 else max(1, round(ww / 9.6))
            for j in range(many):
                x = wide * 0.11 + ww * (j + 0.5) / many
                f.plate(g + s * e * x + nrm * (0.6 + 0.10 * x) - d * (3.0 if i == 0 else 0.0), W.unit(nrm - s * e * 0.10), d, (ww / many * 0.95, 1.8, cell), "leaf")


def beanstalk():
    """The beanstalk of the tale: two stems as thick as trunks winding round each other and up, broad heart leaves standing out like landings, tendrils in springs, and the top still going."""
    f = Figure()
    low, high = -150.0, 158.0
    turns = 2.35
    ways = []
    for k in range(2):
        pts, rad = [], []
        for q in np.linspace(0.0, 1.0, 46):
            a = q * turns * TAU + k * math.pi
            r = 27.0 - 13.0 * q
            pts.append(turned(0, 1, a) * r + UP * (low + (high - low) * q))
            rad.append(11.5 - 7.4 * q)
        P, r = bent(pts, rad, 8.8)
        lathe(f, P, r, 9, 3.2, "stem", root=(k == 0))
        ways.append(P)
    for way in ways:          # roots at the foot of each
        for k in range(6):
            o = turned(k, 6, 0.4)
            if float(np.dot(o, way[0] - UP * way[0][1])) < -12.0:
                continue
            string(f, [way[0] + o * 9.0 + UP * 5.0, way[0] + o * 20.0 - UP * 2.0, way[0] + o * 38.0 - UP * 6.0], [7.0, 6.0, 3.0], 0.9, "root")
    for i in range(15):          # the landings
        q = 0.10 + 0.84 * i / 14
        way = ways[i % 2]
        b = way[int(len(way) * q)]
        o = W.unit(b - UP * b[1])
        side = np.cross(UP, o) * (1.0 if i % 4 < 2 else -1.0)
        d = W.unit(o + side * 0.35 + UP * 0.10)
        size = 1.0 - 0.45 * q
        c = b + d * (17.0 + 6.0 * size) + UP * 5.0
        string(f, [b + o * 6.0, (b + c) / 2 + UP * 3.0, c], [4.6, 4.0, 3.6], 0.9, "stalk")
        heart_leaf(f, c + d * 2.0, W.unit(d - UP * 0.12), W.unit(UP + d * 0.12), 62.0 * size, 58.0 * size)
    for i in range(6):          # tendrils, wound like springs
        q = 0.18 + 0.72 * i / 5
        way = ways[(i + 1) % 2]
        b = way[int(len(way) * q)]
        o = W.unit(b - UP * b[1])
        s = np.cross(UP, o)
        pts = [b + o * 6.0] + [b + o * (12.0 + 24.0 * t) + (s * math.cos(t * 3.0 * TAU) + UP * math.sin(t * 3.0 * TAU)) * 6.4 * (1.0 - 0.4 * t) for t in np.linspace(0.0, 1.0, 25)]
        string(f, pts, [2.6] * len(pts), 0.9, "tendril", step=6.0)
    for i in range(6):          # pods
        q = 0.24 + 0.60 * i / 5
        way = ways[i % 2]
        b = way[int(len(way) * q)]
        o = W.unit(b - UP * b[1])
        a = b + o * 15.0
        string(f, [b + o * 7.0, a, a - UP * 16.0 + o * 3.0, a - UP * 34.0 + o * 2.0, a - UP * 48.0 - o * 3.0], [2.6, 3.0, 7.4, 7.4, 3.0], 0.7, "pod")
    return f.finish(13.0, heart=ROOM)


def world_tree():
    """A world tree, as deep as it is tall: a trunk of twisted strands with the crystal held inside it, boughs forking up into a round crown and roots forking down into the same round, bare."""
    f = Figure()
    n = 9
    for k in range(n):          # the trunk, strands that open round the crystal
        pts = []
        for q in np.linspace(-1.0, 1.0, 13):
            a = k * TAU / n + q * 1.15
            r = 17.0 + 12.0 * math.cos(q * math.pi / 2) ** 2
            pts.append(turned(0, 1, a) * r + UP * 46.0 * q)
        string(f, pts, [9.0] * 13, 0.75, "trunk", root=(k == 0))
    ends = []
    for e in (1.0, -1.0):          # up, and down
        for k in range(6):
            a = k * TAU / 6 + e * 1.15
            o = turned(0, 1, a)
            s = np.cross(UP, o)
            steep = (0.95, 0.35, 0.62)[k % 3]
            b = o * 13.0 + UP * e * 47.0
            g = o * (30.0 + 26.0 * (1.0 - steep)) + UP * e * (58.0 + 20.0 * steep)
            way = string(f, [b, (b + g) / 2 + UP * e * 2.0, g], [11.0, 9.0, 8.0], 0.85, "bough" if e > 0 else "root")
            for z in (-1.0, 1.0):          # forks
                d = W.unit(o * (1.0 - 0.45 * steep) + s * z * 0.55 + UP * e * steep)
                h = g + d * 28.0
                string(f, [g, (g + h) / 2 + UP * e * 2.0, h], [7.0, 6.0, 5.0], 0.9, "bough" if e > 0 else "root")
                for y in (-1.0, 0.0, 1.0):          # and forks again
                    t = W.unit(np.cross(d, s * z + UP * 0.1))
                    v = W.unit(d + s * z * 0.42 * (y + 0.2) + t * 0.5 * (1.0 if y else -1.0) * z)
                    m = h + v * 25.0
                    m = m * min(1.25, 116.0 / float(np.linalg.norm(m)))
                    string(f, [h, (h + m) / 2 + UP * e * 1.5, m], [4.8, 3.8, 2.4], 0.9, "twig" if e > 0 else "root")
                    if e > 0:
                        ends.append(m)
                    else:
                        string(f, [m, m + v * 8.0 + UP * -3.0, m + v * 17.0 - o * 3.0 - UP * 9.0], [2.6, 2.2, 1.6], 0.9, "root")
    for j, m in enumerate(ends):          # the leaves, in a spray at every end
        out = W.unit(m)
        for i in range(11):
            a = i * W.GOLDEN + j
            u = W.unit(np.cross(out, UP + RIGHT * 0.2))
            v = np.cross(out, u)
            z = math.sqrt((i + 0.4) / 11)
            d = W.unit(u * math.cos(a) + v * math.sin(a))
            c = m + d * z * 19.0 + out * (6.0 - 9.0 * z * z)
            f.plate(c, W.unit(out + d * 0.35), W.unit(d + out * 0.15), (7.8, 1.8, 9.6), "leaf")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Beanstalk": (beanstalk, "two stems as thick as trunks winding round each other and up, broad heart leaves standing out like landings, tendrils wound like springs",
        "Planted on a bad bargain. It has not finished. Each element is its own plant."),
    "WorldTree": (world_tree, "a trunk of twisted strands with the crystal held inside, boughs forking up into a round crown and roots forking down into the same round, bare",
        "As deep as it is tall. From far enough away you cannot tell which end is up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
