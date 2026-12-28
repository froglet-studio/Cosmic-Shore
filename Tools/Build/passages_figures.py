#!/usr/bin/env python3
"""More lessons: a sea turtle's life, a pine's life, four shapes of tree."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from lifetimes_figures import Wall
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def turtle(f, o, d, s, up, part, stroke=0.0):
    """A sea turtle swimming along d with its back to up, s its size: a domed shell of plates, a blunt head and four flippers."""
    d = W.unit(d)
    e = W.unit(np.cross(up, d))
    n = W.unit(np.cross(d, e))
    m = max(6, int(round(9 * s ** 0.5)))
    for i in range(m):
        q = (i + 0.5) / m
        w = 25.0 * s * math.sin(math.pi * (0.10 + 0.86 * q)) ** 0.75 * (1.0 - 0.18 * (1 - q))
        c = max(3, int(round(2 * w / (6.6 * s ** 0.5))))
        for k in range(c):
            u = (k + 0.5) / c * 2.0 - 1.0
            h = 12.0 * s * math.sqrt(max(0.05, 1.0 - u * u)) * math.sin(math.pi * (0.12 + 0.76 * q))
            for g in (1.0, -0.45):
                f.plate(o + d * (31.0 * s - 62.0 * s * (1 - q)) * 1.0 + e * w * u + n * h * g, W.unit(n * g + e * u * 0.7), d, (2 * w / c * 0.90, 2.6, 62.0 * s / m * 0.90), part)
    h = o + d * 39.0 * s + n * 2.0 * s
    shell(f, h, d, e, n, 11.0 * s, 8.4 * s, 7.4 * s, max(4, int(6 * s)), max(7, int(12 * s ** 0.5)), "head", thick=2.4)
    for g in (-1.0, 1.0):
        a = o + d * 20.0 * s + e * 19.0 * s * g
        string(f, [a, a + e * 21.0 * s * g + d * 9.0 * s + n * stroke * s, a + e * 38.0 * s * g - d * 10.0 * s + n * stroke * 2.0 * s, a + e * 44.0 * s * g - d * 28.0 * s + n * stroke * 2.4 * s], [9.0 * s + 1.0, 12.0 * s + 1.0, 9.4 * s + 1.0, 4.0 * s + 1.0], 0.4, "flipper", step=max(4.6, 6.4 * s))
        b = o - d * 25.0 * s + e * 12.0 * s * g
        string(f, [b, b + e * 9.0 * s * g - d * 12.0 * s, b + e * 11.0 * s * g - d * 22.0 * s], [6.0 * s + 1.0, 8.4 * s + 1.0, 4.4 * s + 1.0], 0.4, "flipper", step=max(4.4, 6.0 * s))


def turtle_ages():
    """The ages of a sea turtle in a ring: round eggs heaped in a pit in the sand, a hatchling breaking out of its shell, three small ones racing down the beach to the first wave, and the grown turtle swimming, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    c.ring((52.0, -40.0, -124.0, 142.0), 28.0)
    X, Y, N = c.at, c.V, c.N
    for i in range(-9, 10):                                      # the pit, the sand cut open
        for k in range(-3, 6):
            x, y = 6.0 * i, 84.0 + 6.4 * k
            if (x / 34.0) ** 2 + ((y - 122.0) / 34.0) ** 2 < 1.0:
                continue
            f.plate(X(x, y, 1.5 * math.sin(i + 1.7 * k)), c.N, Y, (5.6, 4.0, 6.0), "sand")
    for x, y, z in ((-19.0, 101.0, 0.0), (0.0, 97.0, 3.0), (19.0, 101.0, 0.0), (-10.0, 113.0, 4.0), (10.0, 113.0, 3.0), (0.0, 128.0, 2.0)):
        shell(f, X(x, y, z), Y, RIGHT, c.N, 9.4, 9.4, 9.4, 5, 10, "egg", thick=2.6)
    o = X(106.0, -6.0)                                           # hatching
    for i in range(9):
        t = math.pi * (0.46 + 0.54 * (i + 0.5) / 9)
        r = 27.0 * math.sin(t)
        m = max(4, int(TAU * r / 6.6))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            if i == 0 and k % 2:
                continue                                         # a broken edge
            v = RIGHT * math.cos(b) * math.sin(t) + c.N * math.sin(b) * math.sin(t) + Y * math.cos(t)
            f.plate(o + v * 27.0, v, W.unit(np.cross(v, RIGHT * -math.sin(b) + c.N * math.cos(b))), (TAU * r / m * 0.9, 3.0, 6.6), "shell")
    turtle(f, o + Y * 17.0, W.unit(Y + RIGHT * 0.16), 0.62, c.N, "young", stroke=3.0)
    for j, (x, y) in enumerate(((-24.0, -102.0), (6.0, -124.0), (-26.0, -146.0))):      # three running down to the water, their tracks behind them
        turtle(f, X(x, y), RIGHT, 0.44, N, "young", stroke=2.0)
        for k in range(4):
            for g in (-1.0, 1.0):
                f.plate(X(x - 25.0 - 8.4 * k, y + 6.4 * g + (1.6 if k % 2 else -1.6)), N, W.unit(RIGHT + Y * 0.5 * g), (3.4, 2.4, 5.4), "track")
    for i in range(3):                                           # the first wave, in three lines
        string(f, [X(46.0 + 12.0 * i + 5.0 * math.sin(1.2 * k + 0.4 * i), -90.0 - 8.6 * k, 2.0 * i) for k in range(9)], [5.0 + 2.0 * i] * 9, 0.7, "wave", step=6.4)
    turtle(f, X(-104.0, 4.0), W.unit(Y + RIGHT * 0.10), 1.06, c.N, "turtle", stroke=3.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def pine_ages():
    """The ages of a pine in a ring: a closed cone, a seed coming down on its one wing, a seedling with a single star of needles, and the tall tree in its steps, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    c.ring((52.0, -34.0, -122.0, 140.0), 28.0)
    X, Y, N = c.at, c.V, c.N
    for i in range(11):                                          # the cone, hung from its twig
        q = (i + 0.5) / 11
        r = float(np.interp(q, [0, 0.2, 0.5, 0.8, 1.0], [11.0, 20.0, 21.0, 14.0, 4.0]))
        m = max(4, int(round(TAU * r / 11.0)))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(b) + N * math.sin(b)
            f.plate(X(0.0, 138.0 - 56.0 * q) + v * r, W.unit(v * 0.8 + Y * 0.6), W.unit(-Y + v * 0.8), (9.6, 4.0, 9.4), "scale")
    string(f, [X(-30.0, 146.0), X(0.0, 144.0), X(26.0, 150.0)], [5.0, 5.0, 3.4], 0.95, "twig", step=6.0)
    for k in range(10):
        f.plate(X(-26.0 + 6.0 * k, 151.0 + 0.6 * k), N, W.unit(Y + RIGHT * (0.7 if k % 2 else -0.7)), (1.8, 1.8, 14.0), "needle")
    o = X(104.0, -20.0)                                          # the seed and its wing
    v, e = W.unit(Y + RIGHT * 0.45), W.unit(RIGHT - Y * 0.45)
    shell(f, o, v, e, N, 11.0, 7.4, 5.4, 6, 11, "seed", thick=2.8)
    for i in range(11):
        q = (i + 0.5) / 11
        w = 13.0 * math.sin(math.pi * (0.16 + 0.80 * q)) ** 0.8
        m = max(2, int(round(2 * w / 6.4)))
        for k in range(m):
            u = (k + 0.5) / m * 2.0 - 1.0
            f.plate(o + v * (12.0 + 52.0 * q) + e * (w * u + 7.0 * math.sin(math.pi * q)) + N * 3.0 * u * u, W.unit(N - e * u * 0.3), v, (2 * w / m * 0.92, 2.2, 4.5), "wing")
    for i in range(3):                                           # the seedling
        for k in range(9):
            f.plate(X(-34.0 + 8.6 * k, -128.0 + 1.6 * math.sin(k + i), -9.4 + 9.4 * i), Y, RIGHT, (8.8, 3.4, 8.2), "soil")
    hose(f, [X(0.0, -126.0), X(1.0, -112.0), X(0.0, -94.0)], 3.0, 2.6, 7, "stem", around=6)
    for k in range(11):
        b = TAU * k / 11
        u = W.unit(RIGHT * math.cos(b) + N * math.sin(b) + Y * 0.62)
        string(f, [X(0.0, -95.0), X(0.0, -95.0) + u * 14.0, X(0.0, -95.0) + u * 27.0 + Y * 3.0], [2.4, 2.4, 1.8], 0.9, "needle", step=6.4)
    for k in range(5):
        f.plate(X(0.0, -88.0) + RIGHT * 2.0 * math.cos(k * 1.26) + N * 2.0 * math.sin(k * 1.26), N, W.unit(Y + RIGHT * 0.3 * math.cos(k * 1.26)), (2.0, 2.0, 12.0), "needle")
    tx = -104.0                                                  # the tree
    hose(f, [X(tx, -58.0), X(tx, -20.0), X(tx, 62.0)], 5.4, 1.6, 21, "trunk", around=8)
    for i in range(7):
        q = i / 6
        y, r = -34.0 + 88.0 * q, 35.0 * (1.0 - q) ** 0.85 + 6.0
        m = max(5, int(round(TAU * r / 14.0)))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(b) + N * math.sin(b)
            for j in range(max(1, int(r / 9.0))):
                rr = r - 9.0 * j
                f.plate(X(tx, y + 0.42 * (r - rr)) + v * (rr - 3.0), W.unit(Y + v * 0.42), W.unit(v - Y * 0.42), (max(5.0, TAU * rr / m * 0.72), 3.0, 8.6), "bough")
    f.plate(X(tx, 66.0), N, Y, (3.0, 3.0, 10.0), "bough")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_trees():
    """Four shapes of tree on four small plots: a fir in steps, a palm with its head of feathers and a bent trunk, a weeping willow hanging to the ground, and a cypress like a candle flame."""
    f = Figure()

    def plot(x, y):
        for i in range(3):
            for k in range(8):
                f.plate(at(x - 31.5 + 9.0 * k, y + 1.4 * math.sin(k + i), -9.4 + 9.4 * i), UP, RIGHT, (9.0, 4.0, 8.6), "plot")
    x, y = -62.0, 6.0                                            # the fir
    plot(x, y)
    hose(f, [at(x, y + 2.0), at(x, y + 50.0), at(x, y + 104.0)], 4.6, 1.6, 17, "trunk", around=7)
    for i in range(8):
        q = i / 7
        yy, r = y + 20.0 + 78.0 * q, 34.0 * (1.0 - q) ** 0.9 + 5.0
        m = max(5, int(round(TAU * r / 13.0)))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(b) + NEAR * math.sin(b)
            for j in range(max(1, int(r / 9.0))):
                rr = r - 9.0 * j
                f.plate(at(x, yy + 0.55 * (r - rr)) + v * (rr - 3.0), W.unit(UP + v * 0.55), W.unit(v - UP * 0.55), (max(5.0, TAU * rr / m * 0.74), 3.0, 8.6), "fir")
    x, y = 60.0, 6.0                                             # the palm
    plot(x, y)
    way = [at(x - 14.0, y + 2.0), at(x - 7.0, y + 30.0), at(x + 1.0, y + 58.0), at(x + 6.0, y + 86.0)]
    hose(f, way, 5.0, 3.4, 17, "palm", around=8)
    for k in range(11):
        b = TAU * (k + 0.2) / 11
        v = RIGHT * math.cos(b) + NEAR * math.sin(b) * 0.8
        s = [way[-1], way[-1] + v * 17.0 + UP * 13.0, way[-1] + v * 34.0 + UP * 7.0, way[-1] + v * 45.0 - UP * 13.0]
        string(f, s, [3.0, 3.0, 2.6, 2.0], 0.9, "rib", step=6.4)
        e = W.unit(np.cross(v, UP))
        for j in range(6):
            q = (j + 0.8) / 6 * 3
            i = min(2, int(q))
            p = s[i] * (1 - q + i) + s[i + 1] * (q - i)
            for g in (-1.0, 1.0):
                f.plate(p + e * g * 5.4 - UP * 2.4, W.unit(UP + e * g * 0.5), W.unit(e * g - UP * 0.5 + v * 0.5), (3.6, 2.0, 9.4 - 0.8 * abs(j - 2)), "frond")
    for a in (0.6, 2.4, 4.4):
        shell(f, way[-1] - UP * 4.0 + RIGHT * 6.0 * math.cos(a) + NEAR * 6.0 * math.sin(a), UP, RIGHT, NEAR, 4.4, 4.4, 4.4, 3, 7, "nut", thick=2.4)
    x, y = -62.0, -114.0                                         # the willow
    plot(x, y)
    hose(f, [at(x + 3.0, y + 2.0), at(x, y + 26.0), at(x - 3.0, y + 48.0)], 7.0, 5.0, 9, "trunk", around=9)
    for ring, (n, r, top, low) in enumerate(((13, 47.0, 66.0, 9.0), (9, 30.0, 78.0, 25.0), (6, 14.0, 86.0, 44.0))):
        for k in range(n):
            b = TAU * (k + 0.5 * ring) / n
            v = RIGHT * math.cos(b) + NEAR * math.sin(b) * 0.72
            drop = low + 6.0 * math.sin(k * 2.3)
            s = [at(x - 3.0, y + 48.0 + 9.0 * ring), at(x - 3.0, y + top) + v * r * 0.55, at(x - 3.0, y + top - 13.0) + v * r, at(x - 3.0, y + 0.5 * (top + drop)) + v * r * 1.08, at(x - 3.0, y + drop) + v * r * 1.05]
            string(f, s, [3.0, 5.0, 5.6, 5.0, 2.6], 0.55, "willow", step=6.0)
    x, y = 62.0, -114.0                                          # the cypress
    plot(x, y)
    hose(f, [at(x, y + 2.0), at(x, y + 10.0), at(x, y + 20.0)], 4.6, 4.0, 4, "trunk", around=8)
    for i in range(15):
        q = (i + 0.5) / 15
        r = 18.0 * math.sin(math.pi * (0.10 + 0.88 * q ** 0.85)) ** 0.8 + 1.0
        m = max(4, int(round(TAU * r / 7.4)))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(b) + NEAR * math.sin(b)
            f.plate(at(x, y + 17.0 + 91.0 * q) + v * r, W.unit(v + UP * 0.2 + RIGHT * 0.2 * math.sin(3.0 * k + i)), W.unit(UP + v * 0.25), (6.6, 3.0, 9.0), "cypress")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TurtleAges": (turtle_ages, "a pit of round eggs, a small one half out of its shell, three small ones running for the wave, and the great one that has been round the world",
        "One in a thousand comes back to dig here. Each element is its own plant."),
    "PineAges": (pine_ages, "a shut fist of scales, one seed on one wing, a green star on a stick, and the tall one in its steps",
        "The first year it is all of an inch. Each element is its own plant."),
    "FourTrees": (four_trees, "four small plots with a tree on each: a stair, a mop on a bent pole, a fountain that never lands, and a flame",
        "Each one knows what its weather is like. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
