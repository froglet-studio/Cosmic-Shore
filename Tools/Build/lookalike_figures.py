#!/usr/bin/env python3
"""Flowers that pass for birds: a flying duck orchid and a white egret flower (FigureFlora).

    python3 Tools/Build/lookalike_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def turn(a):
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def shell(f, c, x, y, z, a, b, d, rows, m, part, thick=2.6, lo=0.0, hi=1.0, skip=None):
    """A closed skin round an egg: half sizes a along x, b along y, d along z; tiled in rows down the y axis."""
    for i in range(rows):
        t = math.pi * (lo + (hi - lo) * (i + 0.5) / rows)
        s, u = math.sin(t), math.cos(t)
        n = max(4, int(round(m * s ** 0.8)))
        for k in range(n):
            g = TAU * (k + 0.5 * (i % 2)) / n
            e = x * math.cos(g) * s * a + z * math.sin(g) * s * d
            p = c + e + y * u * b
            if skip and skip(p):
                continue
            o = W.unit(x * math.cos(g) * s / a + z * math.sin(g) * s / d + y * u / b)
            w = W.unit(z * math.cos(g) * d - x * math.sin(g) * a)
            wide = TAU / n * s * math.hypot(z.dot(w) * d, x.dot(w) * a)
            f.plate(p, o, np.cross(o, w), (max(2.0, wide * 0.94), thick, math.pi * (hi - lo) / rows * math.hypot(a * u, b * s) * 0.94), part)


def duck_orchid():
    """A flying duck orchid: on a wire of a stem hangs a flower that is a duck to the life: a round body, a neck stretched out in front with a smooth head and a flat bill, and two thin wings thrown up behind; a smaller duck and a bud above it."""
    f = Figure()
    stem = [RIGHT * 66.0 + UP * -150.0, RIGHT * 72.0 + UP * -70.0, RIGHT * 82.0 + UP * 20.0, RIGHT * 70.0 + UP * 110.0, RIGHT * 40.0 + UP * 176.0]
    line = string(f, stem, [6.4, 5.6, 5.0, 4.4, 3.4], 0.95, "stem", root=True)

    def duck(c, k, face, join, part):
        X = RIGHT * face
        lean = W.unit(X * -0.90 + UP * 0.44)                       # the way it is flying
        top = W.unit(UP * 0.90 + X * 0.44)
        shell(f, c, top, lean, NEAR, 30.0 * k, 47.0 * k, 32.0 * k, 9 if k > 0.8 else 6, 13 if k > 0.8 else 9, part, thick=3.0 * max(k, 0.7))
        neck = [c + lean * 43.0 * k, c + lean * 66.0 * k + top * 9.0 * k, c + lean * 80.0 * k + top * 34.0 * k, c + lean * 92.0 * k + top * 50.0 * k]
        string(f, neck, [17.0 * k, 12.0 * k, 11.0 * k, 12.0 * k], 0.95, "neck", step=8.6 if k > 0.8 else 7.0)
        h = neck[-1] + lean * 8.0 * k + top * 4.0 * k
        shell(f, h, top, lean, NEAR, 15.0 * k, 21.0 * k, 14.0 * k, 5, 8, "head")
        down = W.unit(lean - top * 0.30)
        f.plate(h + down * 32.0 * k + top * -1.0 * k, W.unit(top + lean * 0.30), down, (17.0 * k, 9.0 * k, 24.0 * k), "bill")
        f.plate(h + down * 46.0 * k - top * 2.0 * k, W.unit(top + lean * 0.30), down, (22.0 * k, 6.0 * k, 11.0 * k), "bill")
        for e in (-1.0, 1.0):                                    # the wings, up and back
            root = c + top * 24.0 * k + NEAR * e * 14.0 * k
            out = W.unit(top * 0.86 - lean * 0.40 + NEAR * e * 0.42)
            n = 9 if k > 0.8 else 6
            L = 112.0 * k
            for i in range(n):
                q = (i + 0.5) / n
                w = 31.0 * k * math.sin(math.pi * (0.14 + 0.84 * q)) ** 0.7
                p = root + out * L * q - lean * 26.0 * k * q * q
                g = W.unit(out * L - lean * 52.0 * k * q)
                f.plate(p, W.unit(np.cross(g, lean)), g, (w, 2.6, L / n * 1.0), "wing")
        tail = c - lean * 42.0 * k
        for e in (-0.5, 0.0, 0.5):
            g = W.unit(-lean + top * e * 0.9 - UP * 0.2)
            f.plate(tail + g * 11.0 * k, W.unit(np.cross(g, NEAR)), g, (9.0 * k, 2.4, 26.0 * k), "tail")
        string(f, [tail + UP * -4.0 * k, (tail + join) / 2 - UP * 9.0 * k, join], [6.0, 5.0, 4.6], 0.95, "stalk")
    duck(RIGHT * 0.0 + UP * 0.0, 1.0, 1.0, line[len(line) * 9 // 20], "body")
    duck(RIGHT * 116.0 + UP * 116.0, 0.52, -1.0, line[len(line) * 16 // 20], "body")
    shell(f, line[-1] + RIGHT * -4.0 + UP * 12.0, RIGHT, UP, NEAR, 8.0, 15.0, 8.0, 4, 6, "bud")
    n = W.unit(NEAR + UP * 0.2)
    for i in range(8):                                           # its one narrow leaf
        q = (i + 0.5) / 8
        p = stem[0] + UP * 4.0 + W.unit(RIGHT * -0.72 + UP * 0.7) * 92.0 * q + UP * -34.0 * q * q
        f.plate(p, n, W.unit(RIGHT * -0.72 + UP * (0.7 - 0.72 * q)), (9.0 * math.sin(math.pi * (0.12 + 0.85 * q)) + 2.0, 2.4, 11.2), "leaf")
    return f.finish(28.0, heart=ROOM)


def egret_orchid():
    """A white egret flower: one bloom like a white bird coming in to land, two broad wings held out and cut along the edge into long fine feathers, a slim body hanging between them, a small hooded head on top, on a thin stem with grassy leaves and a second bird behind."""
    f = Figure()

    def bird(c, k, n, right, fine):
        up = W.unit(np.cross(n, right)); up = up if up[1] > 0 else -up
        for e in (-1.0, 1.0):
            rays = 15 if fine else 9
            for i in range(rays):
                u = i / (rays - 1)
                a = 1.02 - 1.50 * u                                 # up beside the head round to a little below level
                o = right * e * math.cos(a) + up * math.sin(a)
                r0 = 11.0 * k
                L = (74.0 + 44.0 * math.sin(math.pi * (0.16 + 0.66 * u)) ** 1.4) * k
                base = c + o * r0 - n * 3.0 * k
                back = n * (-0.20 + 0.10 * math.sin(u * 5.0))
                for j in range(5):                               # the blade of the wing
                    q = (j + 0.5) / 5
                    r = r0 + (L * 0.56 - r0) * q
                    f.plate(c + o * r + back * r * 0.5, W.unit(n - back), W.unit(o + back * 0.5), (max(2.2, r * 1.50 / (rays - 1) * 1.06), 2.4, (L * 0.56 - r0) / 5 * 0.98), "wing")
                for s in ((-0.055, 0.055) if fine else (0.0,)):          # and its feathers, each cut free of the next
                    v = right * e * math.cos(a + s) + up * math.sin(a + s)
                    w = right * e * math.cos(a + s * 2.6) + up * math.sin(a + s * 2.6)
                    string(f, [c + v * L * 0.58 + back * L * 0.28, c + v * L * 0.80 + back * L * 0.36, c + w * L * 1.06 - up * 5.0 * k + back * L * 0.36], [4.2 * k, 3.4 * k, 2.2 * k], 0.8, "feather", step=9.0)
        for j in range(6):                                       # the body, a tongue hanging down
            q = (j + 0.5) / 6
            f.plate(c - up * (8.0 + 84.0 * q) * k + n * (6.0 + 6.0 * (1.0 - q)) * math.sin(q * 3.0) * k, n, up, ((15.0 - 9.0 * q) * k, 4.0, 13.4 * k), "body")
        for a, L, w in ((1.571, 40.0, 17.0), (1.571 - 0.42, 34.0, 13.0), (1.571 + 0.42, 34.0, 13.0)):   # the hood
            o = right * math.cos(a) + up * math.sin(a)
            for j in range(3):
                q = (j + 0.5) / 3
                f.plate(c + o * (8.0 + (L + 4.0) * q) * k + n * (8.0 + 12.0 * q * q) * k, W.unit(n - o * 0.5 * q), W.unit(o + n * 0.5 * q), (w * (1.0 - 0.45 * q) * k, 2.6, L / 2.6 * k), "hood")
        for a in (-0.95, math.pi + 0.95):                          # two narrow green sepals below the wings
            o = right * math.cos(a) + up * math.sin(a)
            f.plate(c + o * 42.0 * k - n * 5.0, n, o, (10.0 * k, 2.4, 32.0 * k), "sepal")
        return c - n * 12.0 * k, up
    n = W.unit(NEAR + UP * 0.12)
    c, up = bird(NEAR * -30.0, 1.0, n, RIGHT, True)
    foot = RIGHT * 14.0 + UP * -168.0 - NEAR * 16.0
    line = string(f, [foot, RIGHT * 16.0 + UP * -96.0 - NEAR * 44.0, RIGHT * 12.0 + UP * -34.0 - NEAR * 58.0, c + UP * -4.0 - NEAR * 12.0], [7.0, 6.0, 5.2, 4.6], 0.95, "stem", root=True)
    c2 = RIGHT * 112.0 + UP * 112.0 - NEAR * 56.0
    d, _ = bird(c2, 0.50, W.unit(NEAR + RIGHT * 0.25 + UP * 0.1), W.unit(RIGHT - NEAR * 0.25), False)
    string(f, [line[-6], RIGHT * 60.0 + UP * 24.0 - NEAR * 72.0, d - UP * 6.0], [4.6, 4.2, 3.4], 0.95, "stem")
    for x, L, b in ((-1.0, 104.0, 52.0), (1.0, 96.0, 60.0), (-0.5, 74.0, 24.0)):
        o = W.unit(RIGHT * x * 0.62 + UP * 0.8 + NEAR * 0.2)
        for i in range(9):
            q = (i + 0.5) / 9
            g = W.unit(o - UP * 1.1 * b / L * q)
            f.plate(foot + UP * 8.0 + o * L * q - UP * b * q * q, W.unit(np.cross(g, np.cross(UP, g))), g, (9.0 * math.sin(math.pi * (0.16 + 0.8 * q)) + 2.0, 2.4, L / 9), "leaf")
    return f.finish(28.0, heart=ROOM)


SPECIES = {
    "DuckOrchid": (duck_orchid, "a flower that is a duck in flight to the life, bill and all, on a wire of a stem",
        "It is not going anywhere. Each element is its own plant."),
    "EgretOrchid": (egret_orchid, "a white bird coming in to land, wings cut into feathers, on a thin stem",
        "Nobody has told it that it is a flower. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
