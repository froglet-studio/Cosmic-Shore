#!/usr/bin/env python3
"""Flowers dressed for their visitors: a honeysuckle for moths, a bee orchid for bees and a cornflower for anybody (FigureFlora).

    python3 Tools/Build/visitor_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from hedgerow_figures import around, leaflet
from holdfast_figures import NEAR, RIGHT, string, turned
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def honeysuckle():
    """A honeysuckle: a wheel of long thin trumpets round the crystal, each splitting at the mouth into a broad lip curled back and a narrow tongue, with threads hanging far out, over a pair of leaves on a twining stem."""
    f = Figure()
    for i in range(9):
        a = math.pi / 2 + TAU * (i + 0.5) / 9
        d = around(a)
        if d[1] < -0.86:
            continue
        s = np.cross(NEAR, d)
        up = s if float(np.dot(s, UP)) > 0 else -s          # the broad lip opens to the sky side
        z = 6.0 * (-1) ** i
        way = [d * 15.0 + NEAR * (z * 0.3), d * 40.0 + NEAR * z, d * 66.0 + NEAR * (z + 3.0) + up * 3.0, d * 84.0 + NEAR * (z + 5.0) + up * 8.0]
        string(f, way, [6.0, 6.6, 8.4, 12.0], 0.95, "tube", step=9.5)
        m = way[-1] + W.unit(d + up * 0.3) * 1.0
        for t0, r0, wide in ((0.05, 10.0, 9.0), (0.80, 10.0, 9.0), (0.0, 22.0, 10.0), (0.46, 22.0, 10.0), (0.92, 22.0, 10.0), (0.22, 33.0, 8.0), (0.72, 33.0, 8.0)):          # the broad lip, cut into fingers
            g = W.unit(d * math.cos(t0) + up * math.sin(t0))
            f.plate(m + g * r0 + NEAR * (r0 * 0.06), W.unit(NEAR + g * 0.2), g, (wide, 2.0, 10.6), "lip")
        string(f, [m - up * 7.0 + d * 3.0, m - up * 17.0 + d * 11.0, m - up * 31.0 + d * 8.0, m - up * 40.0 - d * 4.0], [8.0, 8.0, 7.0, 5.0], 0.35, "lip", step=9.0)
        for k in range(3):          # the threads
            w = (k - 1.0) * 0.30 - 0.25
            g = W.unit(d + up * w)
            string(f, [m + g * 7.0 + NEAR * 7.0, m + g * 34.0 + NEAR * 9.0 - UP * 1.0, m + g * 56.0 + NEAR * 8.0 - UP * 5.0], [2.0, 1.9, 1.8], 1.0, "thread", step=12.0)
            q = m + g * 59.0 + NEAR * 8.0 - UP * 5.0
            f.plate(q, NEAR, W.unit(np.cross(g, NEAR)), (3.4, 3.0, 7.0), "anther")
    for i in range(10):          # what they all stand on
        a, b = TAU * i / 10, TAU * (i + 1) / 10
        bar(f, around(a) * 15.0 - NEAR * 5.0, around(b) * 15.0 - NEAR * 5.0, NEAR, 6.0, 6.0, "cup")
    pts = [UP * (-15.0 - 9.5 * j) + RIGHT * 7.0 * math.sin(j * 0.62) * min(1.0, j / 4.0) - NEAR * (5.0 - 7.0 * math.cos(j * 0.62) * min(1.0, j / 4.0)) for j in range(17)]
    string(f, pts[::-1], [5.4] * 17, 0.95, "stem", root=True)
    for e in (-1.0, 1.0):
        for y, long, wide in ((-52.0, 64.0, 44.0), (-112.0, 54.0, 36.0)):
            b = pts[round((-15.0 - y) / 9.5)]
            d = W.unit(RIGHT * e + UP * 0.10)
            leaflet(f, b + d * 3.0, d, W.unit(NEAR + UP * 0.25), long, wide, 6)
    return f.finish(18.0, heart=ROOM)


def bee_orchid():
    """A bee orchid: three broad pale wings spread behind, and in front a fat round furry body with bands across it, as if a bee had already come; more flowers in bud up the stem."""
    f = Figure()
    c0 = UP * 8.0
    for a, long, wide in ((math.pi / 2, 66.0, 44.0), (math.pi / 2 + 1.80, 80.0, 50.0), (math.pi / 2 - 1.80, 80.0, 50.0)):
        d = around(a)
        rows = 7
        for i in range(rows):
            q = (i + 0.5) / rows
            w = wide * math.sin(math.pi * (0.16 + 0.76 * q)) ** 0.75
            m = 4 if w > 40.0 else 3 if w > 27.0 else 2
            for j in range(m):
                x = ((j + 0.5) / m - 0.5) * w
                f.plate(c0 + d * (17.0 + long * q) + np.cross(NEAR, d) * x - NEAR * (9.0 - 10.0 * q * q - 0.010 * x * x), W.unit(NEAR - np.cross(NEAR, d) * x * 0.018), d, (w / m * 0.93, 1.8, long / rows * 0.94), "sepal")
    for e in (-1.0, 1.0):          # two short arms beside the throat
        d = W.unit(RIGHT * e + UP * 0.75)
        string(f, [c0 + d * 14.0, c0 + d * 26.0 + NEAR * 5.0, c0 + d * 38.0 + NEAR * 6.0], [7.0, 7.0, 4.0], 0.5, "arm", step=8.0)
    string(f, [UP * 16.0 - NEAR * 2.0, UP * 25.0 + NEAR * 7.0, UP * 28.0 + NEAR * 18.0, UP * 22.0 + NEAR * 26.0], [11.0, 11.0, 9.0, 6.0], 0.8, "hood", step=7.0)
    mid, R = UP * -44.0 + NEAR * 6.0, (30.0, 34.0, 24.0)          # the bee
    for i, z in enumerate(np.linspace(0.90, -0.90, 8)):
        h = math.sqrt(1.0 - z * z)
        band = i in (2, 4)
        m = max(6, round(TAU * R[0] * h / 10.5))
        for j in range(m):
            t = TAU * (j + 0.5 * (i % 2)) / m
            o = RIGHT * math.cos(t) * h + NEAR * math.sin(t) * h + UP * z
            p = RIGHT * o[0] * 0.0 + mid + RIGHT * R[0] * h * math.cos(t) + NEAR * R[2] * h * math.sin(t) + UP * R[1] * z
            n = W.unit(o)
            if band:          # a band is smooth and bright, the rest is fur standing out
                f.plate(p + n * 2.0, n, flat(UP, n), (9.6, 2.4, 8.4), "band")
            else:
                f.plate(p, n, flat(UP, n), (9.4, 2.4, 8.2), "body")
                if abs(o[1]) < 0.95 and (abs(math.cos(t) * h) > 0.55 or z < -0.5):
                    f.plate(p + n * 7.0, W.unit(np.cross(n, UP) + n * 0.15), n, (2.4, 2.8, 9.0), "fur")
    for e in (-1.0, 1.0):          # its furry shoulders
        for k in range(5):
            d = W.unit(RIGHT * e + UP * (0.5 - 0.35 * k) + NEAR * 0.3)
            f.plate(UP * (-26.0 - 3.0 * k) + RIGHT * e * 26.0 + d * 8.0 + NEAR * 8.0, W.unit(np.cross(d, UP)), d, (2.4, 3.0, 13.0), "fur")
    string(f, [UP * -80.0 + NEAR * 6.0, UP * -88.0 + NEAR * 14.0], [7.0, 4.0], 0.8, "tail", step=7.0)
    stem = [UP * -168.0 - NEAR * 20.0, UP * -90.0 - NEAR * 25.0, UP * 0.0 - NEAR * 23.0, UP * 120.0 - NEAR * 20.0, UP * 164.0 - NEAR * 16.0]
    string(f, stem, [8.0, 7.4, 6.6, 5.0, 3.6], 0.9, "stem", root=True)
    string(f, [UP * 2.0 - NEAR * 20.0, UP * 8.0 - NEAR * 14.0 + RIGHT * 9.0], [8.0, 8.0], 0.9, "stem", step=6.0)
    for i, (y, e, size) in enumerate(((106.0, 1.0, 1.1), (126.0, -1.0, 0.95), (146.0, 1.0, 0.78), (162.0, -1.0, 0.6))):          # buds
        b = UP * y - NEAR * 18.0
        d = W.unit(RIGHT * e * 0.8 + UP + NEAR * 0.3)
        for j, w in enumerate((8.0, 12.0, 11.0, 6.0)):
            f.plate(b + d * size * (8.0 + 8.0 * j), NEAR, d, (w * size, w * size * 0.8, 7.6 * size), "bud")
    for i in range(6):          # leaves at the foot
        d = turned(i, 6, 0.3)
        g = W.unit(d + UP * 0.45)
        leaflet(f, stem[0] + d * 5.0 + UP * 3.0, g, flat(UP, g), 62.0, 22.0, 6)
    return f.finish(17.0, heart=ROOM)


def cornflower():
    """A cornflower: a scaled egg of a cup, a tuft of dark florets round the crystal, and a ruff of little trumpets leaning out all round, each cut into teeth at the mouth."""
    f = Figure()
    for i in range(11):          # the ruff
        d = turned(i, 11)
        g = W.unit(d + UP * (0.52 + 0.10 * (i % 2)))
        n = flat(UP, g)
        s = np.cross(n, g)
        b = d * 14.0 - UP * 9.0
        string(f, [b, b + g * 22.0, b + g * 42.0], [4.2, 5.0, 8.0], 0.8, "tube", step=9.0)
        for k in range(6):          # the mouth and its teeth
            t = (k - 2.5) * 0.30
            o = W.unit(g * math.cos(t) + s * math.sin(t))
            wide = 8.6
            f.plate(b + g * 38.0 + o * 17.0 + n * abs(t) * 5.0, W.unit(n - s * math.sin(t) * 0.7), o, (wide, 1.8, 14.0), "ray")
            f.plate(b + g * 38.0 + o * 31.0 + n * abs(t) * 7.0, W.unit(n - s * math.sin(t) * 0.7), o, (wide * 0.72, 1.8, 15.0), "ray")
    for i in range(22):          # the florets in the middle, a ring round the crystal
        d = turned(i, 22, 0.1)
        r = 15.0 + 6.0 * (i % 2)
        top = 30.0 + 7.0 * (i % 3)
        string(f, [d * r - UP * 4.0, d * (r + 2.0) + UP * 14.0, d * (r + 7.0) + UP * top], [2.8, 2.8, 3.4], 0.9, "floret", step=10.0)
    prof = ((-10.0, 15.0), (-22.0, 22.0), (-36.0, 23.0), (-50.0, 17.0), (-61.0, 9.0))          # the cup, in scales
    for j, (y, r) in enumerate(prof):
        m = max(6, round(TAU * r / 11.5))
        for i in range(m):
            d = turned(i + 0.5 * (j % 2), m)
            slope = (prof[max(0, j - 1)][1] - prof[min(4, j + 1)][1]) / 26.0
            u = W.unit(UP + d * slope)
            f.plate(UP * y + d * r, W.unit(d - UP * slope + u * 0.2), u, (TAU * r / m * 0.88, 3.0, 13.6), "scale")
    way = [UP * -186.0 + RIGHT * 10.0, UP * -140.0 + RIGHT * 5.0, UP * -100.0, UP * -68.0]
    string(f, way, [5.6, 5.2, 5.0, 6.0], 0.9, "stem", root=True)
    for i, (y, e, long) in enumerate(((-150.0, 1.0, 74.0), (-128.0, -1.0, 66.0), (-106.0, 1.0, 50.0))):          # narrow leaves
        b = UP * y + RIGHT * (5.0 if y < -120.0 else 1.0)
        o = W.unit(RIGHT * e + NEAR * 0.35 * (-1) ** i)
        string(f, [b, b + o * long * 0.35 + UP * long * 0.55, b + o * long * 0.62 + UP * long * 0.85, b + o * long * 0.95 + UP * long * 0.92], [4.0, 6.2, 5.0, 2.2], 0.3, "leaf", step=11.0)
    b = way[1] * 0.45 + way[2] * 0.55          # and one bud on a side shoot
    e = b - RIGHT * 44.0 + UP * 48.0 - NEAR * 8.0
    string(f, [b, b - RIGHT * 22.0 + UP * 14.0 - NEAR * 5.0, e], [4.0, 3.8, 4.0], 0.9, "stem")
    for j, (y, r) in enumerate(((5.0, 7.0), (16.0, 10.0), (27.0, 6.5))):
        for i in range(6):
            d = turned(i + 0.5 * (j % 2), 6)
            f.plate(e + UP * y + d * r, d, UP, (r * 0.95, 2.6, 11.0), "scale")
    return f.finish(19.0, heart=ROOM)


SPECIES = {
    "Honeysuckle": (honeysuckle, "a wheel of long thin trumpets, each split into a broad lip and a narrow tongue with threads hanging out, over leaves on a twining stem",
        "Nothing happens until dusk. Then you can smell it from the next cell. Each element is its own plant."),
    "BeeOrchid": (bee_orchid, "three broad pale wings behind a fat round furry body with bands across it, on a stem with buds above and leaves at the foot",
        "It would like you to think the seat is taken. Each element is its own plant."),
    "Cornflower": (cornflower, "a ruff of toothed trumpets leaning out round a tuft of florets, on a cup in scales like an egg",
        "It asks for nothing but somebody else's field. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
