#!/usr/bin/env python3
"""A dog rose and a string of redcurrants (FigureFlora).

    python3 Tools/Build/hedgerow_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string, turned
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def around(a):
    return RIGHT * math.cos(a) + UP * math.sin(a)


def leaflet(f, b, d, face, long, wide, rows=4):
    """One small pointed leaf in two halves, folded along the middle."""
    s = W.unit(np.cross(face, d))
    for i in range(rows):
        q = (i + 0.5) / rows
        w = wide * math.sin(math.pi * (0.12 + 0.80 * q)) ** 0.8 / 2
        for e in (-1.0, 1.0):
            f.plate(b + d * long * q + s * e * (w / 2 + 0.5) + face * w * 0.12, W.unit(face - s * e * 0.35), d, (w, 1.8, long / rows * 0.93), "leaf")


def dog_rose():
    """A dog rose, one wide open flower: five broad petals each notched like a heart, a ring of stamens round the crystal, five thin sepals showing between, on a thorned stem with leaves in fives."""
    f = Figure()
    rows = ((23.0, 10.0, 1, 0.0), (34.0, 24.0, 2, 0.0), (45.5, 38.0, 3, 0.0), (57.0, 51.0, 4, 0.0), (68.5, 61.0, 5, 0.0), (79.5, 65.0, 4, 1.0), (89.5, 57.0, 4, 12.0))
    for k in range(5):
        d = around(TAU * k / 5 + math.pi / 2)
        s = np.cross(NEAR, d)
        for r, wide, many, gap in rows:
            half = many // 2
            for j in range(many):
                if many == 1:
                    x, w = 0.0, wide
                elif many % 2:
                    w = wide / many
                    x = (j - half) * w
                else:
                    w = (wide - gap) / many
                    x = (gap / 2 + w * (j - half + 0.5)) if j >= half else -(gap / 2 + w * (half - j - 0.5))
                lift = 5.0 + 9.0 * ((r - 20.0) / 70.0) ** 2 + 0.006 * x * x
                f.plate(d * (r - 0.0022 * x * x) + s * x + NEAR * (lift + 2.2 * (k % 2)), W.unit(NEAR - s * x * 0.006 - d * 0.16), W.unit(d - s * x * 0.004), (w * 0.93, 1.8, 10.6), "petal")
        g = around(TAU * (k + 0.5) / 5 + math.pi / 2)          # a sepal in the gap
        string(f, [g * 22.0, g * 48.0 - NEAR * 1.0, g * 80.0 + NEAR * 1.0], [6.0, 6.0, 2.4], 0.35, "sepal", step=11.0)
        string(f, [d * 9.0 - NEAR * 16.0, d * 19.0 - NEAR * 8.0, d * 23.0 + NEAR * 1.0], [6.0, 6.0, 5.0], 0.7, "cup", step=7.0)
        string(f, [g * 9.0 - NEAR * 16.0, g * 19.0 - NEAR * 8.0, g * 23.0 - NEAR * 2.0], [6.0, 6.0, 5.0], 0.7, "cup", step=7.0)
    for i in range(24):          # the stamens
        d = around(TAU * i / 24)
        r = 25.0 + 7.0 * (i % 2)
        string(f, [d * 17.0 + NEAR * 9.0, d * r + NEAR * (22.0 - 3.0 * (i % 2))], [1.8, 1.8], 1.0, "stamen", step=8.0)
        f.plate(d * (r + 3.0) + NEAR * (24.0 - 3.0 * (i % 2)), NEAR, d, (4.6, 3.6, 4.6), "anther")
    way = [UP * -150.0 + RIGHT * 14.0 - NEAR * 6.0, UP * -112.0 + RIGHT * 15.0 - NEAR * 12.0, UP * -60.0 + RIGHT * 5.0 - NEAR * 18.0, UP * -5.0 - NEAR * 18.0]
    string(f, way, [6.4, 6.0, 5.4, 6.0], 0.9, "stem", root=True)
    for i, (q, e) in enumerate(((0.18, 1.0), (0.46, -1.0), (0.72, 1.0))):          # hooked thorns
        p = way[0] * (1 - q) + way[2] * q + RIGHT * 7.0 * math.sin(math.pi * q)
        string(f, [p + RIGHT * e * 2.0, p + RIGHT * e * 13.0 - UP * 5.0], [6.0, 3.0], 0.6, "thorn", step=7.0)
    for e, q in ((-1.0, 0.95), (1.0, 0.98)):          # leaves of five
        p = way[1] * 1.0 + UP * (4.0 if e > 0 else -8.0)
        d = W.unit(RIGHT * e + UP * -0.12)
        string(f, [p, p + d * 40.0, p + d * 62.0], [3.4, 2.8, 2.4], 0.9, "stem")
        leaflet(f, p + d * 60.0, d, NEAR, 34.0, 23.0)
        for r in (24.0, 47.0):
            for v in (-1.0, 1.0):
                leaflet(f, p + d * r + UP * v * 2.0, W.unit(d * 0.45 + UP * v), NEAR, 27.0, 18.0, 3)
    return f.finish(18.5, heart=ROOM)


def berry(f, c, r, part="berry"):
    """A round berry of three rings of tiles, a dry tuft at its foot."""
    for z, m in ((0.62, 5), (0.0, 7), (-0.62, 5)):
        h = math.sqrt(1.0 - z * z)
        for i in range(m):
            d = turned(i, m, z)
            n = d * h + UP * z
            f.plate(c + n * r, n, W.unit(UP - n * float(np.dot(UP, n))), (TAU * r * h / m * 0.86, 2.6, r * 0.62), part)
    f.plate(c - UP * (r + 2.6), RIGHT, UP, (3.6, 3.6, 5.0), "tuft")


def redcurrant():
    """Redcurrants: three long strings of round berries hung from one twig, big at the top and smaller to the end, under two broad leaves with three points."""
    f = Figure()
    twig = [RIGHT * -92.0 + UP * 96.0, RIGHT * -40.0 + UP * 106.0, RIGHT * 14.0 + UP * 104.0, RIGHT * 82.0 + UP * 118.0]
    string(f, twig, [9.0, 8.0, 7.0, 5.0], 0.9, "twig", root=True)
    for k, (x, y, n, near) in enumerate(((-60.0, 102.0, 7, 6.0), (0.0, 104.0, 9, -20.0), (58.0, 111.0, 7, 6.0))):
        top = RIGHT * x + UP * y
        pts, at = [top], top - UP * 14.0 + NEAR * near
        pts.append(at)
        for i in range(n):
            r = 13.0 - 0.75 * i
            e = 1.0 if i % 2 else -1.0
            at = at - UP * (r * 1.52)
            o = W.unit(RIGHT * e + NEAR * (0.5 if i % 3 else -0.5))
            c = at + o * (r + 3.0) - UP * 3.0
            string(f, [at + UP * 4.0, at + o * 4.0 + UP * 3.0], [2.4, 2.4], 1.0, "stalk", step=6.0)
            berry(f, c, r)
            pts.append(at)
        string(f, pts, [3.6] * 2 + [2.8] * n, 1.0, "stalk", step=8.0)
    for e, x, y in ((-1.0, -66.0, 104.0), (1.0, 62.0, 116.0)):          # the leaves, held up over the fruit
        b = RIGHT * x + UP * y - NEAR * 6.0
        d = W.unit(UP + RIGHT * e * 0.42)
        string(f, [b, b + d * 22.0], [3.6, 3.2], 0.9, "stalk")
        c = b + d * 24.0
        for t, long, wide in ((0.0, 66.0, 46.0), (0.86, 52.0, 38.0), (-0.86, 52.0, 38.0)):
            s = np.cross(NEAR, d)
            leaflet(f, c, W.unit(d * math.cos(t) + s * math.sin(t)), W.unit(NEAR + UP * 0.1), long, wide, 5)
    return f.finish(15.0, heart=ROOM)


SPECIES = {
    "DogRose": (dog_rose, "one wide open flower of five petals notched like hearts, a ring of stamens round the crystal, on a thorned stem with leaves in fives",
        "Every rose in every garden was talked out of being this one. Each element is its own plant."),
    "Redcurrant": (redcurrant, "strings of round berries hung from one twig, large at the top and small at the end, under leaves with three points",
        "Nobody has ever eaten one. It is always the whole string. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
