#!/usr/bin/env python3
"""Two more flowers that pass for somebody, and one plant that lets go: a monkey orchid, a dove orchid and a squirting cucumber (FigureFlora).

    python3 Tools/Build/likeness_figures.py [Species ...] [--elements]    # draw them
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


def monkey_orchid():
    """A monkey-faced orchid, looking straight at you: three broad hairy sepals joined into one three-cornered cup, each drawn out into a long thin tail, and in the middle a small monkey's face: a brow, two round dark eyes, a muzzle round the crystal and a pleated beard."""
    f = Figure()
    n = W.unit(NEAR + UP * 0.10)
    up = W.unit(UP - n * float(np.dot(UP, n)))
    s = W.unit(np.cross(up, n)); s = s if float(np.dot(s, RIGHT)) > 0 else -s
    back = n * -13.0
    for a, L in ((math.pi / 2, 1.0), (math.pi * 7 / 6 + 0.06, 1.0), (math.pi * 11 / 6 - 0.06, 1.0)):
        o = s * math.cos(a) + up * math.sin(a)
        w = np.cross(n, o)
        p = back + o * 100.0 + n * 12.0
        side = w * (0.0 if abs(a - math.pi / 2) < 0.1 else (1.0 if math.cos(a) < 0 else -1.0))
        string(f, [p + o * 14.0, p + o * 30.0 + n * 8.0, p + o * 58.0 + side * 9.0 + n * 14.0, p + o * 86.0 + side * 24.0 + n * 14.0], [8.0, 6.0, 4.4, 2.8], 0.9, "tail")
    r = 70.0                                                     # one three-cornered cup, open in the middle, where the dark sets off the face
    ring = 0
    while r < 122.0:
        m = int(round(TAU * r / 13.5))
        for k in range(m):
            b = TAU * (k + 0.5 * (ring % 2)) / m
            c3 = max(math.cos(b - c) for c in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6))
            far = 78.0 + 46.0 * ((c3 - 0.5) / 0.5) ** 1.5
            if r > far:
                continue
            o = s * math.cos(b) + up * math.sin(b)
            f.plate(back + o * r + n * (16.0 - 0.16 * (r - 60.0)), W.unit(n - o * 0.35), o, (TAU * r / m * 0.93, 2.8, 10.6), "sepal")
            if r > far - 11.0 and k % 2 == 0:
                f.plate(back + o * (r + 11.0) + n * 10.0, n, W.unit(o + np.cross(n, o) * 0.4), (2.6, 2.4, 12.0), "hair")
        r += 11.0
        ring += 1
    for e in (-1.0, 1.0):                                        # the eyes: a dark ring with a light in it
        c = s * e * 20.0 + up * 31.0 + n * 10.0
        for k in range(10):
            b = TAU * (k + 0.5) / 10
            o = s * math.cos(b) + up * math.sin(b)
            f.plate(c + o * 13.0, W.unit(n + o * 0.35), o, (TAU * 13.0 / 10 * 0.9, 4.0, 5.4), "socket")
        f.plate(c + n * 3.0, n, up, (8.0, 6.0, 8.0), "eye")
    for k in range(9):                                           # the brow, and a tuft of hair on it
        x = -1.0 + 2.0 * k / 8
        f.plate(s * x * 34.0 + up * (52.0 - 9.0 * x * x) + n * (11.0 - 3.0 * x * x), W.unit(n + up * 0.4), W.unit(s - up * x * 0.5), (8.0, 5.0, 8.6), "brow")
        if k % 2 == 0:
            f.plate(s * x * 26.0 + up * (63.0 - 9.0 * x * x) + n * 9.0, n, W.unit(up + s * x * 0.5), (4.0, 3.0, 14.0), "hair")
    for k in range(14):                                          # the muzzle, a ring round the crystal
        b = TAU * k / 14
        o = s * math.cos(b) + up * math.sin(b) * 0.80
        if up.dot(o) > 0.55:
            continue
        f.plate(o * 32.0 - up * 5.0 + n * 11.0, W.unit(n * 0.8 + W.unit(o) * 0.6), W.unit(np.cross(n, o)), (11.0, 5.0, 14.0), "muzzle", root=(k in (0, 7)))
    for k in range(9):                                           # the beard, folded like a fan
        b = -math.pi / 2 + (k - 4) * 0.235
        o = s * math.cos(b) + up * math.sin(b)
        f.plate(-up * 6.0 + o * 50.0 + n * (13.0 + (2.4 if k % 2 else -1.4)), W.unit(n + np.cross(n, o) * (0.4 if k % 2 else -0.4)), o, (12.0, 3.0, 25.0), "beard")
    stem = [back - n * 4.0 - up * 44.0, back - n * 26.0 - up * 62.0, UP * -118.0 - NEAR * 34.0 + RIGHT * 10.0, UP * -168.0 - NEAR * 20.0 + RIGHT * 14.0]
    string(f, stem, [7.0, 6.0, 5.6, 6.0], 0.95, "stem")
    for x, L in ((-1.0, 92.0), (0.8, 84.0)):
        g0 = W.unit(RIGHT * x + UP * 0.8)
        for i in range(7):
            q = (i + 0.5) / 7
            g = W.unit(g0 - UP * 0.9 * q)
            f.plate(stem[-1] + g0 * L * q - UP * 26.0 * q * q, W.unit(np.cross(g, np.cross(UP, g))), g, (27.0 * math.sin(math.pi * (0.14 + 0.8 * q)) + 2.0, 2.6, L / 7), "leaf")
    return f.finish(32.0, heart=ROOM)


def dove_orchid():
    """A dove orchid: one round waxy flower like an open globe, five broad petals curving in to make a hood and a bowl, and standing in the bowl a small white dove, head bowed, both wings lifted, tail down."""
    f = Figure()
    n = W.unit(NEAR + UP * 0.08)
    up = W.unit(UP - n * float(np.dot(UP, n)))
    s = W.unit(np.cross(up, n)); s = s if float(np.dot(s, RIGHT)) > 0 else -s
    R = 92.0
    for j, (a, wide, reach) in enumerate(((math.pi / 2, 0.62, 1.95), (0.32, 0.62, 1.66), (math.pi - 0.32, 0.62, 1.66), (-0.98, 0.64, 1.72), (math.pi + 0.98, 0.64, 1.72))):
        rows = 6
        for i in range(rows):
            q = (i + 0.5) / rows
            t = 1.02 + (reach - 1.02) * q                          # from well behind to the lip; the back is left open and dark
            w = wide * min(1.0, 0.55 + 1.6 * q) * (1.0 if q < 0.34 else math.sqrt(max(0.05, 1.0 - ((q - 0.34) / 0.72) ** 2)))
            r = R * (1.0 + 0.025 * (j % 2)) * (1.0 + 0.16 * max(0.0, q - 0.8) * 5.0 * 0.6)
            m = max(1, int(round(2 * w * math.sin(min(t, math.pi / 2)) * R / 15.0)))
            for k in range(m):
                b = a + w * ((k + 0.5) / m * 2.0 - 1.0)
                d = (s * math.cos(b) + up * math.sin(b)) * math.sin(t) - n * math.cos(t)
                g = (s * math.cos(b) + up * math.sin(b)) * math.cos(t) + n * math.sin(t)
                f.plate(d * r + n * 8.0, d, g, (2 * w * math.sin(t) * R / m * 0.94, 3.4, R * (reach - 1.02) / rows * 0.95), "petal")
    c = n * 6.0 - up * 4.0
    shell(f, c, s, up, n, 23.0, 33.0, 24.0, 6, 11, "body", thick=3.4)
    h = c + up * 45.0 + n * 11.0
    shell(f, h, s, up, n, 13.0, 14.0, 14.0, 4, 8, "head", thick=3.0)
    f.plate(h + n * 17.0 - up * 7.0, s, W.unit(n - up * 0.8), (6.0, 6.0, 13.0), "bill")
    for e in (-1.0, 1.0):                                        # the wings, lifted
        root = c + s * e * 24.0 + up * 16.0 - n * 2.0
        for k in range(6):
            b = 1.20 - 0.21 * k
            o = s * e * math.cos(b) + up * math.sin(b)
            L = 60.0 - 5.0 * k
            for i in range(4):
                q = (i + 0.5) / 4
                f.plate(root + o * (6.0 + L * q) + n * (6.0 * q - k * 1.4), W.unit(n - s * e * 0.25), o, (4.0 + 8.0 * q if i < 3 else 8.0, 2.8, L / 4 * 0.97), "wing")
    for k in range(5):                                           # the tail
        b = -math.pi / 2 + (k - 2) * 0.20
        o = s * math.cos(b) + up * math.sin(b)
        for i in range(2):
            f.plate(c + o * (42.0 + 15.0 * i) + n * (6.0 + 5.0 * i), n, o, (7.0 + 2.4 * i, 2.8, 14.4), "tail")
    foot = UP * -172.0 - NEAR * 34.0
    string(f, [foot, foot * 0.72 - NEAR * 12.0, foot * 0.62 - NEAR * 16.0, -up * (R - 2.0) - n * 6.0], [10.0, 9.0, 8.0, 8.0], 0.95, "stem", root=True)
    bud = UP * 128.0 - NEAR * 62.0
    string(f, [up * (R + 6.0) - n * 26.0, UP * 106.0 - NEAR * 50.0, bud], [7.0, 6.0, 5.0], 0.95, "stem")
    shell(f, bud + UP * 17.0, RIGHT, UP, NEAR, 17.0, 20.0, 17.0, 5, 8, "bud")
    return f.finish(32.0, heart=ROOM)


def squirting_cucumber():
    """A squirting cucumber letting go: a stout hooked stalk, and just come off the end of it a fat bristly fruit, and out of the hole where the stalk was a long jet of juice and flat seeds shooting away in an arc, with two lobed leaves and one fruit not yet ripe."""
    f = Figure()
    ax = W.unit(RIGHT * 0.80 + UP * -0.60)                          # from the hole down to the far end
    y = -ax
    x = W.unit(np.cross(y, NEAR)); z = np.cross(x, y)
    c = RIGHT * 6.0 + UP * -6.0

    def fruit(c, y, a, b, rows, m, hole):
        x = W.unit(np.cross(y, NEAR)); z = np.cross(x, y)
        shell(f, c, x, y, z, a, b, a, rows, m, "fruit", thick=3.4, lo=0.13 if hole else 0.0)
        n = int(rows * m * 0.42)
        for k in range(n):
            u = 0.86 - 1.72 * (k + 0.5) / n
            g = k * W.GOLDEN
            d = (x * math.cos(g) + z * math.sin(g)) * math.sqrt(1 - u * u) + y * u
            p = c + x * float(np.dot(d, x)) * a + z * float(np.dot(d, z)) * a + y * u * b
            f.plate(p + d * 6.0, W.unit(np.cross(d, x + z * 0.3)), d, (3.2, 3.2, 11.0), "bristle")
    fruit(c, y, 43.0, 68.0, 11, 16, True)
    mouth = c + y * 66.0
    way = y
    for k in range(120):                                         # the jet
        q = ((k + 0.5) / 120) ** 0.9
        d = 150.0 * q
        p = mouth + way * d + UP * (d * 0.10 - d * d / 560.0)
        r = 5.0 + 20.0 * q ** 1.3
        g = k * W.GOLDEN
        o = x * math.cos(g) + z * math.sin(g)
        dirn = W.unit(way - UP * d / 280.0 + o * 0.18)
        rr = r * (0.35 + 0.65 * ((k * 0.29) % 1.0))
        if k % 6 == 0:
            f.plate(p + o * rr, W.unit(o + z * 0.4), dirn, (8.0, 2.8, 12.0), "seed")
        else:
            f.plate(p + o * rr, o, dirn, (3.6 - 0.8 * q, 3.4 - 0.8 * q, 11.0 - 3.0 * q), "juice")
    base = UP * -138.0 + RIGHT * -36.0
    stalk = string(f, [base, UP * -70.0 + RIGHT * -72.0 - NEAR * 14.0, UP * -14.0 + RIGHT * -98.0 - NEAR * 18.0, UP * 14.0 + RIGHT * -112.0 - NEAR * 18.0, UP * 22.0 + RIGHT * -132.0 - NEAR * 16.0], [12.0, 10.0, 9.0, 8.0, 10.0], 0.95, "stalk", root=True)
    two = string(f, [stalk[4], UP * -80.0 + RIGHT * 34.0 - NEAR * 16.0, UP * -74.0 + RIGHT * 92.0 - NEAR * 10.0, UP * -66.0 + RIGHT * 124.0 - NEAR * 6.0, UP * -92.0 + RIGHT * 138.0], [9.0, 8.0, 7.0, 7.0, 7.0], 0.95, "stalk")
    fruit(two[-1] - UP * 26.0, W.unit(UP + RIGHT * 0.1), 17.0, 28.0, 6, 9, False)
    for i, a, L in ((7, 2.9, 74.0), (8, 0.0, 0.0)):
        if not L:
            continue
        b = stalk[i]
        o = W.unit(RIGHT * math.cos(a) + UP * 0.35 + NEAR * 0.2)
        nn = W.unit(NEAR * 0.7 + UP * 0.7 - o * float(np.dot(NEAR * 0.7 + UP * 0.7, o)))
        w = np.cross(nn, o)
        string(f, [b, b + o * 24.0], [5.0, 4.0], 0.9, "stalk")
        for r in range(6):
            q = (r + 0.5) / 6
            half = 44.0 * math.sin(math.pi * (0.24 + 0.68 * q)) * (1.0 if r % 2 == 0 else 0.84)
            m = max(1, int(round(2 * half / 13.0)))
            for k in range(m):
                X = (k + 0.5) / m * 2 - 1
                f.plate(b + o * (26.0 + L * 0.8 * q) + w * X * half - o * X * X * 14.0, W.unit(nn - w * X * 0.25), o, (2 * half / m * 0.95, 2.6, L * 0.8 / 6 * 0.97), "leaf")
    return f.finish(32.0, heart=ROOM)


SPECIES = {
    "MonkeyOrchid": (monkey_orchid, "three hairy sepals with long tails round a small monkey's face",
        "It was here before the monkey was. Each element is its own plant."),
    "DoveOrchid": (dove_orchid, "a round waxy flower like an open globe, with a white dove standing in it",
        "Speak quietly. Each element is its own plant."),
    "SquirtingCucumber": (squirting_cucumber, "a fat bristly fruit just off its stalk, with a jet of juice and seeds shooting out of the hole",
        "You only had to touch it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
