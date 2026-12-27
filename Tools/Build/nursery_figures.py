#!/usr/bin/env python3
"""Nurseries: a polar bear's den, a hummingbird's nest, a turtle's nest on the night it hatches (FigureFlora).

    python3 Tools/Build/nursery_figures.py [Species ...] [--elements]    # draw them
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


def lit(f, clear=34.0, roots=3, far=84.0):
    """The limbs from the crystal: one to the nearest prism that stands clear of its room, and up to two more to others
    well round from it. A scene with one root dies whole when a vessel hits that one prism; with three it loses a part."""
    c = np.array(f.c)
    d = np.linalg.norm(c, axis=1)
    way = c / np.maximum(d, 1e-6)[:, None]
    d[d < clear] = 1e9
    for _ in range(roots):
        i = int(np.argmin(d))
        if d[i] > (far if any(f.first) else 1e8):
            return
        f.first[i] = True
        d[way @ way[i] > 0.42] = 1e9                              # the next one at least 65 degrees round


def tile_block(f, n, h, wide, y0, y1, dug, part, jitter=1.5, edge=4.0):
    """The front of a block of ground or snow, in courses, with the dug-out part (dug(x, y) < 0) left open."""
    j = 0
    y = y0 + h / 2
    while y < y1:
        m = int(wide / h) + 1
        for i in range(-m, m + 1):
            x = i * h + (h / 2 if j % 2 else 0.0)
            if abs(x) > wide + edge * math.sin(j * 1.9) or dug(x, y) < h * 0.42:
                continue
            f.plate(RIGHT * x + UP * y + n * (14.0 + jitter * math.sin(i * 2.1 + j)), n, UP, (h * 0.93, 5.0, h * 0.93), part)
        y += h
        j += 1


def rim(f, n, dug, box, part, step=7.0, deep=27.0):
    """The wall of the dug-out part, going back into the block."""
    x0, x1, y0, y1 = box
    for y in np.arange(y0, y1, step):
        for x in np.arange(x0, x1, step):
            d = dug(x, y)
            if -step < d <= 0.0:
                g = np.array((dug(x + 2.0, y) - dug(x - 2.0, y), dug(x, y + 2.0) - dug(x, y - 2.0)))
                m = float(np.linalg.norm(g))
                if m < 1.0:
                    continue
                g = g / m
                f.plate(RIGHT * (x - g[0] * d) + UP * (y - g[1] * d) + n * -7.0, RIGHT * g[0] + UP * g[1], n, (step + 0.4, 2.6, deep), part)


def snow_den():
    """A polar bear's den: a deep drift of snow cut open to show the round room in it and the tunnel out to the slope, the mother lying curled along the floor with her long head down, two small cubs against her, and stars of snow falling over the top."""
    f = Figure()
    n = W.unit(NEAR)
    P = lambda x, y, z=0.0: RIGHT * x + UP * y + n * z
    top = lambda x: 74.0 - 0.00115 * (x + 30.0) ** 2 + 5.0 * math.sin(x * 0.05)

    def dug(x, y):
        r = math.hypot((x + 14.0) / 88.0, (y + 12.0) / 49.0)
        d = (r - 1.0) * 60.0
        a, b = np.array((58.0, 4.0)), np.array((150.0, 40.0))
        q = np.array((x, y))
        t = min(1.0, max(0.0, float(np.dot(q - a, b - a) / np.dot(b - a, b - a))))
        d = min(d, float(np.linalg.norm(q - a - (b - a) * t)) - 19.0)
        return max(d, top(x) * 0 + d)
    tile_block(f, n, 12.0, 132.0, -106.0, 90.0, lambda x, y: dug(x, y) if y < top(x) else -99.0, "snow")
    rim(f, n, lambda x, y: dug(x, y), (-110.0, 128.0, -70.0, 66.0), "wall")
    for i in range(20):                                          # the smooth top of the drift
        x = -132.0 + 264.0 * (i + 0.5) / 20
        if dug(x, top(x)) < 4.0:
            continue
        s = (top(x + 2.0) - top(x - 2.0)) / 4.0
        f.plate(P(x, top(x) + 5.0, 3.0), W.unit(UP - RIGHT * s), W.unit(RIGHT + UP * s), (34.0, 5.0, 13.0), "crust")

    b = P(-34.0, -34.0, 6.0)                                         # the mother
    shell(f, b, RIGHT, UP, n, 42.0, 23.0, 19.0, 8, 15, "bear", thick=3.0)
    shell(f, b + P(-29.0, 4.0, 2.0), RIGHT, UP, n, 20.0, 23.0, 18.0, 7, 11, "bear", thick=3.0)
    k = b + P(40.0, -4.0, 5.0)
    string(f, [b + P(30.0, 4.0, 4.0), k], [23.0, 17.0], 1.0, "neck", step=8.0)
    h = k + P(14.0, -3.0, 3.0)
    shell(f, h, W.unit(RIGHT - UP * 0.14), W.unit(UP + RIGHT * 0.14), n, 15.0, 11.0, 11.0, 5, 9, "head", thick=2.8)
    string(f, [h + P(12.0, -3.0, 0.0), h + P(27.0, -6.0, 0.0)], [10.0, 7.0], 1.0, "snout", step=7.0)
    for x, z in ((-9.0, 7.0), (-1.0, -7.0)):
        f.plate(h + P(x, 13.0, z), n, UP, (8.6, 3.4, 8.6), "ear")
    string(f, [b + P(24.0, -15.0, 13.0), b + P(52.0, -21.0, 16.0)], [11.0, 9.0], 0.9, "paw", step=8.0)
    for x, y, k_ in ((-30.0, 0.0, 1.0), (22.0, -1.0, 0.9)):           # the cubs, sitting up
        c = P(x, y - 5.0, 15.0) if x < 0 else P(60.0, -31.0, 14.0)
        shell(f, c, RIGHT, UP, n, 11.0 * k_, 13.0 * k_, 10.0 * k_, 5, 9, "cub", thick=2.6)
        q = c + UP * 18.0 * k_
        shell(f, q, RIGHT, UP, n, 9.0 * k_, 8.0 * k_, 8.0 * k_, 4, 8, "cub", thick=2.6)
        for e in (-1.0, 1.0):
            f.plate(q + P(8.0 * e * k_, 10.0 * k_, 1.0), n, UP, (7.4 * k_, 3.0, 7.4 * k_), "ear")
            f.plate(c + P(9.0 * e * k_, 3.0, 9.0), n, W.unit(-UP + RIGHT * e * 0.5), (6.0, 4.0, 12.0 * k_), "paw")
        f.plate(q + n * 9.0 * k_ - UP * 2.0, UP, n, (5.0, 4.0, 5.0), "snout")
    lit(f)
    return f.finish(34.0, heart=ROOM)


def hummingbird_nest():
    """A hummingbird's nest: a cup no bigger than a walnut saddled on a twig, felted with moss and lichen, two needle bills pointing up out of it, and the mother hanging in the air above on blurred wings, her long bill reaching down to them."""
    f = Figure()
    twig = [RIGHT * -146.0 - UP * 66.0, RIGHT * -60.0 - UP * 78.0, RIGHT * 40.0 - UP * 74.0, RIGHT * 142.0 - UP * 50.0]
    ln = string(f, twig, [15.0, 14.0, 12.0, 7.0], 0.95, "twig", step=10.4)
    for i, e, L in ((4, 1.0, 60.0), (len(ln) - 6, -1.0, 56.0), (len(ln) - 3, 1.0, 58.0)):
        o = W.unit(UP * 0.75 * e + RIGHT * (0.5 if i > 8 else -0.5) + NEAR * 0.2)
        nn = W.unit(NEAR - o * float(np.dot(NEAR, o)))
        w = np.cross(nn, o)
        for r in range(7):
            q = (r + 0.5) / 7
            half = 17.0 * math.sin(math.pi * (0.10 + 0.84 * q))
            for s in (-1.0, 1.0):
                f.plate(ln[i] + o * (9.0 + L * q) + w * s * half * 0.5 + nn * half * 0.1, W.unit(nn - w * s * 0.25), o, (half * 0.94, 2.6, L / 7 * 0.96), "leaf")
    c = UP * -30.0 - RIGHT * 6.0
    rows = 9
    for i in range(rows):                                        # the cup, over the twig
        q = (i + 0.5) / rows
        y = -40.0 + 66.0 * q
        r = 47.0 * math.sin(min(1.0, 0.36 + 0.80 * q) * math.pi / 2) - 5.0 * max(0.0, q - 0.8) * 5.0
        m = int(round(TAU * r / 12.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            o = turn(a)
            f.plate(c + o * (r + 1.6 * math.sin(k * 2.7 + i)) + UP * y, W.unit(o - UP * 0.35 * (1 - q) + UP * 0.2 * math.sin(k * 1.9)), W.unit(np.cross(UP, o) + UP * 0.5 * math.sin(k * 1.3 + i * 2.0)), (7.6, 4.6, 11.4), "moss")
            if (k * 5 + i * 3) % 13 == 0:
                f.plate(c + o * (r + 6.0) + UP * y, o, UP, (9.0, 2.6, 9.0), "lichen")
    for x, t in ((-19.0, -0.22), (13.0, 0.06)):                    # two bills over the rim
        h = c + RIGHT * x + UP * 34.0 + NEAR * 10.0
        shell(f, h, RIGHT, UP, NEAR, 11.0, 10.0, 10.0, 4, 8, "chick", thick=2.6)
        v = W.unit(UP + RIGHT * t)
        string(f, [h + v * 9.0, h + v * 34.0], [5.0, 2.8], 0.95, "bill", step=8.0)
    b = UP * 64.0 + RIGHT * 68.0 + NEAR * 6.0                         # the mother
    d = W.unit(UP * 0.74 - RIGHT * 0.67)
    s = np.cross(NEAR, d)
    shell(f, b, s, d, NEAR, 14.0, 28.0, 13.0, 6, 9, "bird", thick=2.8)
    h = b + d * 32.0
    shell(f, h, RIGHT, UP, NEAR, 11.5, 10.6, 10.6, 5, 9, "head", thick=2.6)
    v = W.unit(-RIGHT * 0.90 - UP * 0.52)
    string(f, [h + v * 11.0, h + v * 56.0], [4.8, 2.6], 0.95, "bill", step=9.0)
    for k in range(-2, 3):
        o = W.unit(-d + s * k * 0.20)
        for i in range(3):
            f.plate(b + o * (31.0 + 10.0 * i), NEAR, o, (6.0 + 1.0 * i, 2.6, 9.6), "tail")
    for e in (-1.0, 1.0):                                        # the wings, narrow swept blades
        root = b + d * 14.0 + NEAR * e * 9.0
        out = W.unit(RIGHT * 0.62 + UP * 0.78) if e > 0 else W.unit(RIGHT * 0.98 + UP * 0.10)
        side = W.unit(np.cross(out, NEAR))
        for k in range(6):
            o = W.unit(out + side * (0.62 - 0.13 * k) * -e)
            L = 72.0 - 8.0 * k
            for i in range(4):
                f.plate(root + o * (8.0 + L * (i + 0.5) / 4) + NEAR * e * (3.0 + 2.0 * i), W.unit(NEAR + side * 0.2), o, (4.4 + 1.8 * i if i < 3 else 6.0, 2.4, L / 4 * 0.96), "wing")
    lit(f)
    return f.finish(36.0, heart=ROOM)


def turtle_nest():
    """A turtle's nest on the night it hatches: a block of beach cut open, a flask-shaped hole in the sand with round eggs still in the bottom, hatchlings swimming up through it, more spilling out at the top and off across the sand on their flippers, and the first one at the edge of a small breaking wave."""
    f = Figure()
    n = W.unit(NEAR)
    P = lambda x, y, z=0.0: RIGHT * x + UP * y + n * z
    top = lambda x: 44.0 - 0.10 * x + 2.5 * math.sin(x * 0.06)
    cx = -38.0

    def dug(x, y):
        neck = 21.0 + 34.0 * min(1.0, max(0.0, (34.0 - y) / 62.0)) ** 1.6
        side = abs(x - cx) - neck
        low = -(y + 94.0) + 0.012 * (x - cx) ** 2
        return max(side, low)
    tile_block(f, n, 12.0, 130.0, -122.0, 80.0, lambda x, y: dug(x, y) if y < top(x) - 4.0 else -99.0, "sand")
    rim(f, n, dug, (-110.0, 40.0, -100.0, 44.0), "wall")
    for i in range(11):                                          # the sand on top, running back
        for j in range(3):
            x = -124.0 + 24.4 * i + (12.0 if j % 2 else 0.0)
            if abs(x - cx) < 34.0 and j < 2:
                continue
            f.plate(P(x, top(x) + 3.0 + 2.0 * math.sin(i * 2.0 + j), 6.0 - 24.0 * j), W.unit(UP + RIGHT * 0.1), RIGHT, (22.0, 5.0, 23.0), "beach")
    for k, (x, y) in enumerate(((-28.0, -82.0), (-4.0, -84.0), (22.0, -80.0), (-16.0, -62.0), (9.0, -63.0), (-36.0, -60.0), (33.0, -60.0))):
        shell(f, P(cx + x, y, 4.0 + 6.0 * (k % 2)), RIGHT, UP, n, 11.4, 11.4, 11.0, 4, 8, "egg", thick=2.6)

    def baby(c, d, k):                                            # seen from above: a plated oval shell, a head, two long front flippers and two short
        d = W.unit(d)
        s = np.cross(n, d)
        for i in range(6):
            q = (i + 0.5) / 6 * 2.0 - 1.0
            half = 13.0 * math.sqrt(1.0 - q * q * 0.92) * (1.0 - 0.10 * q * -1.0) * k
            m = 3 if abs(q) < 0.7 else 2
            for a in range(m):
                x = ((a + 0.5) / m * 2.0 - 1.0) * half
                f.plate(c + d * q * 17.0 * k + s * x + n * (8.0 - 5.0 * (x / half) ** 2 - 3.0 * q * q) * k, W.unit(n + s * 0.5 * x / half + d * 0.3 * q), d, (2 * half / m * 0.92, 3.4, 5.4 * k), "shell")
        shell(f, c + d * 23.0 * k + n * 2.0, s, d, n, 5.6 * k, 6.6 * k, 5.0 * k, 4, 7, "head", thick=2.6)
        for e in (-1.0, 1.0):
            for i in range(4):
                q = (i + 0.5) / 4
                v = W.unit(s * e * (1.0 - 0.45 * q) + d * (0.30 - 1.25 * q))
                f.plate(c + d * (11.0 + 2.5 * q - 14.0 * q * q) * k + s * e * (11.0 + 21.0 * q) * k + n * 2.0, n, v, ((8.0, 10.6, 9.0, 5.0)[i] * k, 3.0, 6.6 * k), "flipper")
            for i in range(2):
                v = W.unit(s * e * 0.8 - d)
                f.plate(c - d * (14.0 + 5.0 * i) * k + s * e * (9.0 + 4.6 * i) * k, n, v, ((6.0, 4.6)[i] * k, 3.0, 6.2 * k), "flipper")
    baby(P(cx - 3.0, -14.0, 10.0), UP + RIGHT * 0.22, 1.35)
    baby(P(cx + 6.0, top(cx) + 26.0, 14.0), UP + RIGHT * 0.75, 1.5)
    baby(P(44.0, top(44.0) + 44.0, 8.0), RIGHT + UP * 0.12, 1.5)
    for q in range(9):                                           # the track it left
        f.plate(P(-8.0 + 5.4 * q, top(-8.0 + 5.4 * q) + 7.0, 10.0 - 14.0 * (q % 2)), UP, W.unit(n + RIGHT * 0.6), (4.0, 3.0, 11.0), "track")
    for j in range(3):                                           # the wave
        for i in range(8):
            a = -0.5 + 2.7 * i / 7
            r = 25.0
            f.plate(P(120.0 + r * math.cos(a) * 0.9, top(120.0) + 16.0 + r * math.sin(a), 14.0 - 24.0 * j), RIGHT * math.cos(a) + UP * math.sin(a), RIGHT * -math.sin(a) + UP * math.cos(a), (22.0, 3.6, 9.4), "wave")
    lit(f)
    return f.finish(36.0, heart=ROOM)


SPECIES = {
    "SnowDen": (snow_den, "a drift of snow cut open on a round room, a bear curled along the floor of it with two cubs",
        "Let them sleep until March. Each element is its own plant."),
    "HummingbirdNest": (hummingbird_nest, "a mossy cup on a twig with two needle bills pointing up, and the mother hovering over it",
        "Fifty wingbeats to say hello. Each element is its own plant."),
    "TurtleNest": (turtle_nest, "a flask-shaped hole in the sand with eggs in it, and small turtles climbing out and away to a wave",
        "Follow the bright side of the sky. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
