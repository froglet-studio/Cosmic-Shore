#!/usr/bin/env python3
"""A soursop (FigureFlora).

    python3 Tools/Build/bush_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def along(pts, n):
    """n + 1 even points on the smooth line through pts."""
    p = [2 * pts[0] - pts[1]] + list(pts) + [2 * pts[-1] - pts[-2]]
    out = []
    for i in range(12 * n + 1):
        t = min(i / (12 * n) * (len(pts) - 1), len(pts) - 1 - 1e-6)
        k = int(t); t -= k
        a, b, c, d = p[k:k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    far = np.concatenate([[0.0], np.cumsum([float(np.linalg.norm(b - a)) for a, b in zip(out[:-1], out[1:])])])
    return [out[int(np.argmin(np.abs(far - far[-1] * i / n)))] for i in range(n + 1)]


def blade(f, c, o, n, L, wide, rows, sag=0.0, peak=0.8, part="leaf"):
    """One leaf in two halves, wide(q) across, bending back by sag."""
    s = np.cross(n, o)
    for i in range(rows):
        q = (i + 0.5) / rows
        w = wide(q)
        p = c + o * (L * q) - n * sag * q * q
        g = W.unit(o - n * 2 * sag * q / L)
        for e in (-1.0, 1.0):
            f.plate(p + s * e * (w / 4 + 0.7), W.unit(n - s * e * 0.28), g, (w / 2 * 0.95, 2.4, L / rows * 0.94), part)


def soursop():
    """A soursop: one big lopsided heart of a fruit, fat at the top and drawn to a crooked tip, set all over with soft curved spines, hanging from a twig by a thick stalk under long smooth leaves."""
    f = Figure()
    twig = along([RIGHT * -120.0 + UP * 116.0, RIGHT * -40.0 + UP * 128.0, RIGHT * 40.0 + UP * 126.0, RIGHT * 124.0 + UP * 106.0], 20)
    string(f, twig, [9.0 - 4.0 * i / 20 for i in range(21)], 0.95, "twig", root=True)
    string(f, [twig[10], UP * 104.0, UP * 84.0], [8.0, 7.0, 9.0], 0.95, "stalk")
    rows, m = 12, 14
    def at(q, a):
        r = 66.0 * math.sin(math.pi * (0.10 + 0.86 * q) ** 0.72) ** 0.72 if q < 0.97 else 6.0
        mid = UP * (84.0 - 176.0 * q) + RIGHT * 16.0 * q ** 3 * 1.4
        o = RIGHT * math.cos(a) + NEAR * math.sin(a)
        return mid + o * r + UP * 14.0 * abs(math.cos(a)) * max(0.0, 1 - 3.2 * q), o, r
    for i in range(rows):
        q = (i + 0.5) / rows
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            p, o, r = at(q, a)
            u = at(min(0.995, q + 0.04), a)[0]; v = at(max(0.0, q - 0.04), a)[0]
            g = W.unit(v - u)
            s = W.unit(np.cross(g, np.cross(o, UP)) * -1.0)
            nn = W.unit(o - g * float(np.dot(o, g)))
            f.plate(p, nn, g, (TAU * r / m * 0.90, 3.0, 13.6), "skin")
            if r > 14.0:
                f.plate(p + nn * 6.0 - g * 1.5, W.unit(np.cross(nn, g)), W.unit(nn - g * 0.55), (3.6, 3.6, 12.0), "spine")
    n = W.unit(NEAR + UP * 0.3)
    for i, a, L in ((2, -2.5, 92.0), (5, -2.0, 84.0), (3, 2.3, 60.0), (15, 2.0, 84.0), (18, 2.5, 92.0), (17, -2.3, 60.0), (8, -0.5, 58.0), (13, 0.5, 58.0)):
        d = flat(UP * math.cos(a) + RIGHT * math.sin(a), n)
        string(f, [twig[i], twig[i] + d * 10.0], [3.4, 3.0], 0.9, "stalk", step=9.0)
        blade(f, twig[i] + d * 8.0, d, n, L, lambda q: 32.0 * math.sin(math.pi * (0.06 + 0.88 * q)) ** 0.75 + 2.0, 7, 8.0)
    return f.finish(24.0, heart=ROOM)


SPECIES = {
    "Soursop": (soursop, "a big lopsided heart of a fruit set with soft curved spines, hanging from a leafy twig",
        "Armour outside, custard inside. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
