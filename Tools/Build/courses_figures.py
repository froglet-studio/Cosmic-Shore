#!/usr/bin/env python3
"""Lessons on a wall: a month of the moon, four skulls, four clouds."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def within(line, x, y):
    c, j = False, len(line) - 1
    for i in range(len(line)):
        (x0, y0), (x1, y1) = line[i], line[j]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
        j = i
    return c


def moon_month():
    """A month of the moon in a ring: eight moons, a dark one that is only an edge, a thin crescent, a half, a fat one, the full moon with its craters, and back again on the other side; the light is on the right as it grows and on the left as it goes."""
    f = Figure()
    craters = ((-0.35, 0.40, 0.17), (0.30, 0.52, 0.13), (0.42, -0.10, 0.18), (-0.20, -0.30, 0.20), (0.18, -0.62, 0.13), (-0.62, 0.02, 0.12))
    for n in range(8):
        a = math.radians(90.0 - 45.0 * n)
        big = 25.0
        cx, cy = 92.0 * math.cos(a), 92.0 * math.sin(a)
        step = 4.7
        for i in range(-6, 7):
            for k in range(-6, 7):
                u, v = i * step / big, k * step / big
                if u * u + v * v > 0.84:
                    continue
                edge = (1.0, 0.56, 0.0, -0.50, -1.0, -0.50, 0.0, 0.56)[n] * math.sqrt(1.0 - v * v)
                bright = n and (u > edge if n <= 4 else -u > edge)
                if not bright or (n in (3, 4, 5) and any(math.hypot(u - x, v - y) < r * 0.8 for x, y, r in craters)):
                    continue
                m = W.unit(NEAR + RIGHT * u * 0.6 + UP * v * 0.6)
                f.plate(at(cx + u * big, cy + v * big, big * 0.6 * math.sqrt(1.0 - u * u - v * v)), m, W.unit(UP - m * float(m @ UP)), (step * 0.93, 3.0, step * 0.93), "moon")
        for k in range(26):
            b = TAU * k / 26
            u = RIGHT * math.cos(b) + UP * math.sin(b)
            on = n and (math.cos(b) > -0.05 if n < 4 else math.cos(b) < 0.05) or n == 4
            f.plate(at(cx, cy) + u * big, W.unit(NEAR + u), W.unit(np.cross(NEAR, u)), (4.4 if on else 1.8, 3.4 if on else 1.8, 5.6), "edge")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_skulls():
    """Four skulls, each with its jaw and the hole its eye looked out of: a horse's long one with a gap in its teeth, a man's round one that looks at you, a raven's all beak and eye, and a crocodile's flat one full of pegs."""
    f = Figure()

    def bone(o, side, holes, fat, step=4.7, part="bone"):
        xs, ys = [p[0] for p in side], [p[1] for p in side]
        mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        rx, ry = (max(xs) - min(xs)) / 2 + 4.0, (max(ys) - min(ys)) / 2 + 4.0
        for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
            for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
                x, y = (i + 0.5) * step, k * step
                if not within(side, x, y) or any(math.hypot((x - a) / p, (y - b) / q) < 1.0 for a, b, p, q in holes):
                    continue
                z = 3.6 + fat * max(0.0, 1.0 - ((x - mx) / rx) ** 2) * max(0.0, 1.0 - ((y - my) / ry) ** 2)
                for g in (-1.0, 1.0):
                    f.plate(at(o[0] + x, o[1] + y, z * g), W.unit(NEAR * g + RIGHT * (x - mx) * 0.010 + UP * (y - my) * 0.014), UP, (step * 0.94, 3.0, step * 0.94), part)
        for a, b, p, q in holes[:1]:                             # a rim round the eye
            n = max(9, int(TAU * (p + q) / 2 / 4.6))
            for k in range(n):
                c = TAU * k / n
                for g in (-1.0, 1.0):
                    f.plate(at(o[0] + a + p * math.cos(c), o[1] + b + q * math.sin(c), (5.0 + fat * 0.85) * g), NEAR, W.unit(at(-p * math.sin(c), q * math.cos(c))), (2.6, 3.4, TAU * (p + q) / 2 / n * 0.9), "rim")

    def teeth(o, xs, y, L, up=False, w=3.6, z=5.0):
        for x in xs:
            for g in (-1.0, 1.0):
                f.plate(at(o[0] + x, o[1] + y + (0.5 if up else -0.5) * L, z * g), NEAR, UP, (w, 3.0, L), "tooth")
    o = (-62.0, 68.0)                                            # the horse
    bone(o, [(52, 32), (22, 42), (-20, 30), (-58, 9), (-64, -4), (-54, -10), (20, -11), (36, -4), (56, 8)], [(18, 20, 9.0, 8.0), (-46, 4, 8.0, 3.6)], 9.0)
    bone(o, [(-62, -22), (-30, -24), (14, -24), (32, -16), (42, 0), (56, -2), (52, -34), (34, -46), (-6, -36), (-58, -31)], [], 7.0)
    teeth(o, [-14.0 + 5.0 * k for k in range(8)], -11.0, 5.6)
    teeth(o, [-14.0 + 5.0 * k for k in range(8)], -23.0, 5.0, up=True)
    teeth(o, [-60.0, -55.0], -8.0, 7.0)
    teeth(o, [-60.0, -55.0], -23.0, 6.0, up=True)
    X, Y, s = 62.0, 66.0, 4.5                                    # the man, looking at you
    half = [(0, 56), (22, 53), (38, 38), (42, 18), (37, 2), (33, -8), (28, -18), (20, -22), (0, -22)]
    top = half + [(-x, y) for x, y in reversed(half) if x]
    half = [(0, -33), (20, -33), (27, -24), (31, -30), (25, -48), (13, -58), (0, -58)]
    jaw = half + [(-x, y) for x, y in reversed(half) if x]
    for i in range(-11, 12):
        for k in range(-14, 14):
            x, y = i * s, k * s
            sock = min(math.hypot((x - 17.0 * g) / 11.4, (y - 8.0) / 10.0) for g in (-1.0, 1.0)) < 1.0
            nose = -13.0 < y < 1.0 and abs(x) < 1.6 + 0.40 * (1.0 - y)
            if (within(top, x, y) and not sock and not nose) or within(jaw, x, y):
                q = min(1.0, (x / 46.0) ** 2 + ((y - 14.0) / 74.0) ** 2)
                m = W.unit(NEAR + RIGHT * x * 0.020 + UP * (y - 6.0) * 0.008)
                f.plate(at(X + x, Y + y, 26.0 * math.sqrt(1.0 - q)), m, W.unit(UP - m * float(m @ UP)), (s * 0.95, 3.4, s * 0.95), "bone")
    for k in range(8):
        x = 5.0 * (k - 3.5)
        for y in (-24.6, -30.4):
            f.plate(at(X + x, Y + y, 21.0 - 0.012 * x * x), NEAR, UP, (4.0, 3.4, 4.6), "tooth")
    o = (-58.0, -66.0)                                           # the raven, looking left
    bone(o, [(-6, 19), (8, 32), (30, 35), (48, 24), (55, 4), (46, -12), (26, -15), (4, -8), (-12, 1), (-40, 0), (-60, -4), (-70, -13), (-68, -2), (-56, 10), (-34, 16)], [(16, 11, 12.4, 12.4), (-16, 9, 6.0, 2.8)], 12.0, step=4.0)
    bone(o, [(-62, -14), (-34, -9), (-8, -10), (10, -18), (32, -23), (44, -20), (42, -28), (24, -31), (2, -25), (-14, -17), (-38, -16), (-60, -19)], [], 2.0, step=4.0)
    o = (70.0, -70.0)                                            # the crocodile, looking right
    bone(o, [(-62, 18), (-44, 28), (-24, 27), (-10, 17), (20, 10), (46, 12), (60, 12), (66, 5), (64, -1), (30, -1), (-10, -4), (-40, -6), (-60, 2)], [(-27, 17, 8.4, 7.0), (-46, 15, 5.0, 4.4)], 8.0)
    bone(o, [(66, -17), (30, -16), (-10, -18), (-38, -20), (-56, -6), (-68, -8), (-64, -22), (-40, -36), (0, -29), (62, -25)], [], 6.0)
    teeth(o, [-14.0 + 10.4 * k for k in range(8)], -2.0, 9.0, w=3.2, z=6.0)
    teeth(o, [-9.0 + 10.4 * k for k in range(8)], -17.0, 8.0, up=True, w=3.2, z=6.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_clouds():
    """The four clouds, each at its own height over a strip of hills: thin feathers combed out at the top, a storm's tower with a flat anvil and rain and a bolt under it, two white heaps with flat feet, and a level sheet with a ragged edge lying low."""
    f = Figure()

    def heap(lumps, part, flat):
        for ix, (x, y, z, s) in enumerate(lumps):
            n = max(4, int(math.pi * s / 7.6))
            for i in range(n):
                t = math.pi * (i + 0.5) / n
                m = max(3, int(TAU * s * math.sin(t) / 8.0))
                for k in range(m):
                    c = TAU * (k + 0.5 * (i % 2)) / m
                    v = RIGHT * math.cos(c) * math.sin(t) + NEAR * math.sin(c) * math.sin(t) + UP * math.cos(t)
                    p = at(x, y, z) + v * s
                    if float(p @ UP) < flat or any(np.linalg.norm(p - at(*q[:3])) < q[3] * 0.97 for j, q in enumerate(lumps) if j != ix):
                        continue
                    f.plate(p, v, W.unit(np.cross(v, RIGHT * 0.4 + UP * 0.1 + NEAR)), (7.2, 3.0, 7.2), part)
    for j, (x, y, L) in enumerate(((-112.0, 96.0, 96.0), (-92.0, 116.0, 84.0), (-104.0, 76.0, 74.0))):      # feathers
        for s in range(4):
            pts = [at(x + 7.0 * s + q * L, y + 3.0 * s + 9.0 * math.sin(2.2 * q + 0.5 * s) + (15.0 + 5.0 * s) * max(0.0, q - 0.62) * 2.6, 7.0 * (s - 1.5)) for q in (0.0, 0.25, 0.5, 0.75, 1.0)]
            string(f, pts, [1.8, 3.4, 4.4, 3.4, 1.8], 0.7, "feather", step=7.0)
    tower = [(38.0, 4.0, 0.0, 18.0), (62.0, 6.0, 5.0, 22.0), (88.0, 3.0, 0.0, 20.0), (104.0, 0.0, 0.0, 13.0), (52.0, 27.0, 0.0, 19.0), (80.0, 28.0, 3.0, 21.0), (60.0, 48.0, 2.0, 18.0), (80.0, 53.0, -3.0, 17.0), (66.0, 70.0, 0.0, 19.0)]
    heap(tower, "tower", -10.0)
    for i in range(4):                                           # the anvil
        r = [30.0, 44.0, 56.0, 62.0][i]
        for k in range(int(TAU * r / 9.4)):
            c = TAU * k / int(TAU * r / 9.4)
            for deep in (0.78, 1.0) if i else (0.45, 0.72, 1.0):
                f.plate(at(68.0 + r * deep * math.cos(c), 86.0 + 6.4 * i, r * 0.52 * deep * math.sin(c)), UP, RIGHT * math.cos(c) + NEAR * math.sin(c), (8.0, 3.6, 7.6), "anvil")
    for k in range(9):
        x = 36.0 + 8.4 * k
        if k in (4,):
            continue
        for i in range(4):
            f.plate(at(x - 2.4 * i, -20.0 - 13.0 * i - 3.0 * (k % 2), 9.0 * math.sin(k * 2.1)), NEAR, W.unit(UP + RIGHT * 0.18), (1.9, 1.9, 9.0), "rain")
    string(f, [at(68.0, -12.0), at(60.0, -34.0), at(71.0, -37.0), at(61.0, -66.0)], [5.4, 4.6, 4.6, 2.2], 0.9, "bolt", step=5.4)
    heap([(-92.0, 20.0, 0.0, 19.0), (-70.0, 29.0, 2.0, 22.0), (-48.0, 20.0, 0.0, 18.0)], "heap", 14.0)
    heap([(-20.0, 54.0, 0.0, 12.0), (-6.0, 60.0, 2.0, 14.0), (9.0, 54.0, 0.0, 11.0)], "heap", 49.0)
    for i in range(6):                                           # the sheet
        for k in range(13):
            x, z = -118.0 + 9.4 * k + 3.0 * (i % 2), 8.6 * (i - 2.5)
            if (k in (0, 12) and i % 2) or (k == 11 and i in (0, 3)):
                continue
            for layer in (0, 1):
                f.plate(at(x, -30.0 + 2.6 * math.sin(k * 0.9 + i * 0.7) - 8.0 * layer, z), UP, RIGHT, (7.8, 4.4, 8.8), "sheet")
    for i in range(3):                                           # the hills
        for k in range(24):
            x = -118.0 + 10.2 * k
            y = -96.0 + 9.0 * math.sin(k * 0.55 + 0.6 * i) + 6.0 * math.sin(k * 0.23)
            s = 0.6 * math.cos(k * 0.55 + 0.6 * i) + 0.13
            f.plate(at(x, y, -13.0 + 13.0 * i), W.unit(UP - RIGHT * s), W.unit(RIGHT + UP * s), (12.0, 4.0, 10.6), "hill")
    for x, s in ((-104.0, 1.0), (-91.0, 0.7), (-20.0, 1.1), (-6.0, 0.8), (112.0, 0.9)):      # with firs on them
        k = (x + 118.0) / 10.2
        y = -94.0 + 9.0 * math.sin(k * 0.55 + 0.6) + 6.0 * math.sin(k * 0.23)
        f.plate(at(x, y + 3.0 * s), NEAR, UP, (3.0, 3.0, 5.0 * s), "fir")
        for i in range(4):
            r = (8.0 - 1.8 * i) * s
            for j in range(5):
                c = TAU * (j + 0.5 * i) / 5
                v = RIGHT * math.cos(c) + NEAR * math.sin(c)
                f.plate(at(x, y + (8.0 + 5.4 * i) * s) + v * r * 0.6, W.unit(v + UP * 0.8), W.unit(UP - v * 0.8), (r * 0.95 + 1.4, 2.4, 6.0 * s), "fir")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MoonMonth": (moon_month, "eight rounds in a ring, one of them only an edge, one of them whole, and the light walking across the rest",
        "Come back in twenty-nine days and it will be here again. Each element is its own plant."),
    "FourSkulls": (four_skulls, "four empty houses with a window each: a long one, a round one, one that is mostly door, one that is mostly teeth",
        "Look at the teeth, and you know what was for dinner. Each element is its own plant."),
    "FourClouds": (four_clouds, "feathers at the top, a tower with an anvil on it and fire under it, two white heaps, and a sheet pulled up to the chin",
        "All of it is water, holding on. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
