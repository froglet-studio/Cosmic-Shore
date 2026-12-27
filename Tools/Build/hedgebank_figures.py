#!/usr/bin/env python3
"""Gooseberries, a sweet violet and a vanilla vine (FigureFlora).

    python3 Tools/Build/hedgebank_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from hedgerow_figures import around, leaflet
from holdfast_figures import NEAR, RIGHT, string, turned
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def gooseberry():
    """Gooseberries: three clear round berries hanging from a thorny twig, striped from pole to pole like lanterns, each with the dry brown wisp of its flower still on the end, and small leaves cut in lobes."""
    f = Figure()
    twig = [RIGHT * -146.0 + UP * 64.0, RIGHT * -78.0 + UP * 88.0, UP * 92.0, RIGHT * 76.0 + UP * 80.0, RIGHT * 140.0 + UP * 46.0]
    twig = [p - NEAR * 12.0 for p in twig]
    string(f, twig, [8.4, 7.8, 7.0, 6.2, 5.0], 0.95, "twig", root=True)
    for j, q in ((0, 0.45), (1, 0.12), (1, 0.55), (2, 0.42), (3, 0.05), (3, 0.6)):          # thorns in threes
        p = twig[j] * (1 - q) + twig[j + 1] * q
        for a in (-0.75, 0.0, 0.75):
            d = UP * math.cos(a) + RIGHT * math.sin(a)
            string(f, [p + d * 4.0, p + d * (27.0 if a == 0.0 else 20.0)], [3.0, 1.6], 0.9, "thorn", step=9.0)
    for x, y, r, j, q in ((-84.0, -16.0, 38.0, 0, 0.93), (4.0, -42.0, 46.0, 2, 0.04), (88.0, -20.0, 36.0, 3, 0.08)):
        p = twig[j] * (1 - q) + twig[j + 1] * q
        c = RIGHT * x + UP * y
        string(f, [p, c + UP * (r * 1.12 + 2.0)], [3.6, 3.6], 0.95, "stalk")
        for k in range(12):          # stripes, dark between them
            d = turned(k, 12)
            for i in range(9):
                a = math.pi * (i + 0.5) / 9
                n = W.unit(d * math.sin(a) + UP * math.cos(a) * 0.9)
                f.plate(c + d * r * math.sin(a) + UP * r * 1.12 * math.cos(a), n, flat(-d * math.cos(a) + UP * math.sin(a), n), (2.4 + 3.2 * math.sin(a), 2.4, math.pi * r * 1.06 / 9 * 0.94), "stripe")
        for z in (0.0,):          # one faint belt holds it round
            for k in range(24):
                d = turned(k, 24, 0.13)
                f.plate(c + d * r, d, np.cross(UP, d), (2.0, 1.8, TAU * r / 24 * 0.8), "belt")
        b = c - UP * r * 1.12
        string(f, [b, b - UP * 9.0], [8.0, 6.0], 0.95, "wisp", step=6.0)
        for k in range(5):
            d = turned(k, 5, 0.2)
            string(f, [b - UP * 8.0, b - UP * 24.0 + d * 8.0], [3.0, 1.8], 0.9, "wisp", step=8.0)
    for p, a, size in ((twig[1], -0.5, 1.0), (twig[2], 0.15, 1.1), (twig[3], 0.62, 1.0)):          # lobed leaves
        d = UP * math.cos(a) + RIGHT * math.sin(a)
        e = p + d * 32.0 + NEAR * 3.0
        string(f, [p, e], [3.4, 3.2], 0.9, "stalk", step=9.0)
        for v, long in ((0.0, 42.0), (0.95, 34.0), (-0.95, 34.0)):
            g = UP * math.cos(a + v) + RIGHT * math.sin(a + v)
            leaflet(f, e + g * 3.0, g, NEAR, long * size, 21.0 * size, 4)
    return f.finish(18.0, heart=ROOM)


def heart_leaf(f, base, d, n, long, part="leaf"):
    """A heart: two round shoulders behind the stalk and one point ahead."""
    s = np.cross(n, d)
    rows = 9
    for i in range(rows):
        q = (i + 0.5) / rows
        y = -0.20 + 1.2 * q
        w = long * 1.02 * (math.sqrt(max(0.0, 1.0 - ((q - 0.30) / 0.36) ** 2)) if q < 0.30 else (1.0 - (q - 0.30) / 0.70) ** 0.78)
        inner = max(0.0, 0.17 - q) * long * 1.2
        for e in (-1.0, 1.0):
            a, b = inner, w / 2
            if b - a < 3.0:
                continue
            m = max(1, round((b - a) / 14.0))
            for k in range(m):
                x = a + (b - a) * (k + 0.5) / m
                nn = W.unit(n - s * e * 0.28)
                f.plate(base + d * y * long + s * e * x + n * x * 0.26, nn, flat(d, nn), ((b - a) / m * 0.93, 1.9, 1.2 * long / rows * 0.94), part)


def violet():
    """A sweet violet: one nodding flower on a stalk bent like a crook, two petals up, two to the sides and one broad lip below with fine lines on it, a blunt spur behind, over three heart-shaped leaves."""
    f = Figure()
    foot = UP * -158.0 - NEAR * 10.0
    string(f, [foot, UP * -84.0 - NEAR * 26.0 + RIGHT * 6.0, UP * 10.0 - NEAR * 40.0 + RIGHT * 6.0, UP * 58.0 - NEAR * 36.0, UP * 60.0 - NEAR * 22.0, UP * 30.0 - NEAR * 14.0, UP * 6.0 - NEAR * 16.0], [6.0, 5.4, 5.0, 4.8, 4.8, 4.8, 6.0], 0.95, "stalk", root=True)
    for a, long, wide, lift in ((0.44, 88.0, 47.0, 4.0), (-0.44, 88.0, 47.0, 4.0), (1.80, 80.0, 42.0, 10.0), (-1.80, 80.0, 42.0, 10.0), (math.pi, 94.0, 66.0, 14.0)):
        d = UP * math.cos(a) + RIGHT * math.sin(a)
        s = np.cross(NEAR, d)
        rows = 8
        for i in range(rows):
            q = (i + 0.5) / rows
            w = wide * (0.30 + 0.70 * math.sin(math.pi * min(1.0, 0.04 + 0.74 * q))) * (1.0 if q < 0.9 else 0.7)
            lip = a == math.pi
            m = max(2, round(w / 14.0))
            for k in range(m):
                x = ((k + 0.5) / m - 0.5) * w
                if lip and q < 0.55 and abs(x) < 3.0:
                    continue
                n = W.unit(NEAR - d * 0.22 - s * 0.010 * x)
                f.plate(d * (17.0 + (long - 17.0) * q) + s * x + NEAR * (lift * q - 5.0), n, flat(d, n), (w / m * 0.92, 1.9, (long - 17.0) / rows * 0.94), "petal")
    for k in range(6):          # behind the face: green cup and spur
        o = around(TAU * k / 6)
        f.plate(o * 15.0 - NEAR * 9.0, W.unit(o - NEAR * 0.3), NEAR, (13.0, 2.2, 11.0), "cup")
    string(f, [-NEAR * 14.0 - UP * 8.0, -NEAR * 34.0 - UP * 12.0, -NEAR * 52.0 - UP * 4.0], [10.0, 9.0, 11.0], 0.95, "spur", step=9.0)
    for v, a, r, long in ((-1.0, 0.95, 92.0, 80.0), (1.0, 1.02, 96.0, 84.0), (-1.0, 1.72, 60.0, 62.0)):
        d = RIGHT * v * math.sin(a) + UP * math.cos(a)
        e = foot + d * r
        string(f, [foot, foot + d * r * 0.55 + UP * 12.0, e], [5.0, 4.4, 4.4], 0.95, "stalk")
        g = W.unit(d + RIGHT * v * 0.2)
        string(f, [e, e + g * long * 0.85], [3.4, 2.4], 0.7, "rib")
        heart_leaf(f, e + NEAR * 2.0, g, NEAR, long)
    return f.finish(18.0, heart=ROOM)


def vanilla():
    """A vanilla vine: a thick green stem that climbs in zigzags with one fleshy leaf at every bend, one orchid flower with a frilled trumpet of a lip, and a bunch of long thin pods hanging like fingers."""
    f = Figure()
    bends = [UP * -170.0 + RIGHT * 10.0, UP * -112.0 - RIGHT * 20.0, UP * -50.0 + RIGHT * 20.0, UP * 12.0 - RIGHT * 24.0, UP * 72.0 + RIGHT * 20.0, UP * 130.0 - RIGHT * 14.0]
    bends = [p - NEAR * 26.0 for p in bends]
    string(f, bends, [10.0, 10.0, 9.4, 8.6, 7.4, 5.4], 0.95, "stem", root=True)
    for i in range(1, 6):
        v = -1.0 if i % 2 else 1.0
        d = W.unit(RIGHT * v + UP * (0.52 if i > 3 else 0.10))
        if i in (2, 3):          # the pods hang here, the flower opens there
            continue
        leaflet(f, bends[i] + d * 5.0, d, W.unit(NEAR + UP * 0.12), 104.0 - 5.0 * i, 36.0, 8)
        o = bends[i] - d * 4.0          # a clinging root, opposite the leaf
        string(f, [o, o - RIGHT * v * 14.0 - UP * 12.0, o - RIGHT * v * 16.0 - UP * 32.0], [3.0, 2.6, 2.0], 0.95, "root", step=9.0)
    hub = bends[3] - RIGHT * 6.0
    c = UP * 24.0 - RIGHT * 100.0 + NEAR * 4.0          # the flower
    string(f, [hub, hub - RIGHT * 24.0 + NEAR * 8.0, c - NEAR * 8.0], [5.0, 4.6, 5.0], 0.95, "stalk")
    for a in (0.0, 0.98, -0.98, 1.92, -1.92):          # five narrow sepals and petals, all above and beside
        d = UP * math.cos(a) + RIGHT * math.sin(a)
        s = np.cross(NEAR, d)
        for i in range(7):
            q = (i + 0.5) / 7
            w = 19.0 * math.sin(math.pi * (0.16 + 0.76 * q)) ** 0.8
            m = 2 if w > 9.0 else 1
            for k in range(m):
                f.plate(c + d * (13.0 + 62.0 * q) + s * ((k + 0.5) / m - 0.5) * w - NEAR * 5.0 * q, NEAR, d, (w / m * 0.93, 1.9, 62.0 / 7 * 0.94), "petal")
    ax = W.unit(-UP + NEAR * 0.45)          # the lip: a trumpet hanging down out of the middle, its mouth frilled
    b1, b2 = RIGHT, np.cross(ax, RIGHT)
    for z, r, m in ((6.0, 9.0, 6), (17.0, 11.0, 7), (28.0, 14.0, 8), (39.0, 18.5, 10), (49.0, 25.0, 13)):
        for k in range(m):
            t = TAU * (k + 0.5 * (int(z) % 2)) / m
            o = b1 * math.cos(t) + b2 * math.sin(t)
            n = W.unit(o - ax * (0.7 if z > 45.0 else 0.25))
            f.plate(c + ax * z + o * r, n, flat(ax, n), (TAU * r / m * 0.93, 1.9, 10.4), "lip")
            if z > 45.0:          # the frill
                for e in (-0.5, 0.5):
                    u = o + np.cross(ax, o) * e * 0.42
                    f.plate(c + ax * 57.0 + u * 31.0, n, flat(W.unit(ax + u * 0.7), n), (3.4, 1.8, 10.0), "frill")
    base = bends[2] + RIGHT * 6.0          # the pods, from the bend itself
    head = base + RIGHT * 50.0 + NEAR * 8.0 + UP * 2.0
    string(f, [base, base + RIGHT * 22.0 + UP * 8.0 + NEAR * 4.0, head], [5.4, 5.0, 6.0], 0.95, "stalk")
    for i, a in enumerate((-0.42, -0.22, -0.04, 0.16, 0.38)):
        d = -UP * math.cos(a) + RIGHT * math.sin(a)
        z = NEAR * (7.0 * (i % 2))
        long = 142.0 - 8.0 * abs(i - 2)
        string(f, [head, head + d * 26.0 + z, head + d * long * 0.6 + z, head + d * long + z + RIGHT * 7.0 * math.copysign(1.0, a)], [4.0, 6.6, 7.0, 4.4], 0.95, "pod", step=11.0)
    return f.finish(18.0, heart=ROOM)


SPECIES = {
    "Gooseberry": (gooseberry, "round berries striped from pole to pole like lanterns, with the dry wisp of the flower on the end, under a thorny twig",
        "Hold one to the light and you can count what it is thinking. Each element is its own plant."),
    "Violet": (violet, "one nodding flower on a stalk bent like a crook, over heart-shaped leaves",
        "You smell it once and then it takes your nose away for a minute. Each element is its own plant."),
    "Vanilla": (vanilla, "a thick stem climbing in zigzags, one orchid with a frilled trumpet, and a bunch of long thin pods",
        "It opens for one morning and somebody has to be there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
