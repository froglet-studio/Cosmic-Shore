#!/usr/bin/env python3
"""Lessons on a wall: four whales, a collector's case, and the shapes of germs."""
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


def cut(f, side, part, deep=8.0, step=4.7, holes=(), thin=2.8):
    """A shape filled with square tiles on both faces, fatter in the middle, open wherever one of holes(x, y) says so."""
    def within(x, y):
        c, j = False, len(side) - 1
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                c = not c
            j = i
        return c
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = (max(xs) - min(xs)) / 2 + step, (max(ys) - min(ys)) / 2 + step
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (k + 0.5)
            if not within(x, y) or any(h(x, y) for h in holes):
                continue
            z = thin + deep * max(0.0, 1.0 - ((x - mx) / rx) ** 2) * max(0.0, 1.0 - ((y - my) / ry) ** 2)
            for g in (-1.0, 1.0):
                f.plate(at(x, y, z * g), W.unit(NEAR * g + RIGHT * (x - mx) * 0.006 + UP * (y - my) * 0.006), UP, (step * 0.94, 2.6, step * 0.94), part)


def disc(a, b, p, q=None):
    return lambda x, y: math.hypot((x - a) / p, (y - b) / (q or p)) < 1.0


def four_whales():
    """Four whales one over another, all heading right: a sperm whale with a box of a head and a thin jaw slung under it, a killer whale with its tall fin and the patch behind its eye, a humpback with one enormous knobbled flipper to a side, and a narwhal with its tusk."""
    f = Figure()

    def flukes(x, y, s=1.0):
        for g in (-1.0, 1.0):
            string(f, [at(x + 4.0, y, 2.0 * g), at(x - 7.0 * s, y + 1.0, 13.0 * s * g), at(x - 17.0 * s, y + 3.0, 26.0 * s * g)], [10.0 * s, 11.0 * s, 4.4], 0.5, "fluke", step=5.6)

    def whale(X, Y, side, part, deep, holes=(), step=4.5):
        cut(f, [(X + x, Y + y) for x, y in side], part, deep, step=step, holes=[(lambda x, y, h=h: h(x - X, y - Y)) for h in holes])
    Y = 96.0                                                     # the sperm whale
    whale(0.0, Y, [(-92, 3), (-64, 5), (-34, 13), (-22, 18), (-10, 16), (30, 21), (84, 22), (97, 17), (99, 6), (95, -3), (36, -5), (24, -20), (-8, -19), (-40, -12), (-92, -4)], "sperm", 13.0,
          holes=[disc(33, 1, 3.2)])
    cut(f, [(28.0, Y - 10.0), (80.0, Y - 10.6), (86.0, Y - 13.0), (80.0, Y - 17.0), (30.0, Y - 20.0)], "jaw", 3.0, step=4.0)
    flukes(-94.0, Y)
    Y = 28.0                                                     # the killer whale
    whale(0.0, Y, [(-88, 3), (-54, 8), (-24, 16), (10, 20), (48, 17), (76, 9), (88, 1), (84, -6), (52, -16), (10, -18), (-38, -10), (-88, -4)], "killer", 12.0,
          holes=[lambda x, y: ((x - 58.0 + (y - 5.0) * 0.6) / 10.4) ** 2 + ((y - 5.0) / 4.4) ** 2 < 1.0, lambda x, y: ((x + 26.0) / 11.0) ** 2 + ((y - 5.0) / 3.4) ** 2 < 1.0, lambda x, y: x > 62.0 and abs(y + 6.0) < 2.2])
    for i in range(7):                                           # its fin
        q = (i + 0.5) / 7
        f.plate(at(-1.0 - 9.0 * q, Y + 18.0 + 27.0 * q), NEAR, W.unit(UP - RIGHT * 0.26), (18.0 * (1.0 - q) ** 0.8 + 3.0, 3.4, 3.7), "fin")
    flukes(-90.0, Y, 0.9)
    for g in (-1.0, 1.0):
        string(f, [at(40.0, Y - 9.0, 11.0 * g), at(31.0, Y - 20.0, 20.0 * g), at(22.0, Y - 27.0, 24.0 * g)], [11.0, 13.0, 8.0], 0.4, "flipper", step=5.6)
    Y = -36.0                                                    # the humpback
    whale(0.0, Y, [(-92, 3), (-58, 7), (-34, 14), (-26, 21), (-16, 18), (20, 19), (60, 15), (90, 5), (97, -2), (88, -9), (60, -19), (20, -20), (-20, -13), (-58, -5), (-92, -4)], "hump", 12.0,
          holes=[disc(66, 0, 3.0), lambda x, y: x > 22.0 and y < -4.0 and int((y + 300.0) / 4.5) % 2 == 0])
    flukes(-94.0, Y, 1.05)
    for g in (-1.0, 1.0):
        way = [at(44.0, Y - 8.0, 11.0 * g), at(34.0, Y - 14.0, 27.0 * g), at(18.0, Y - 17.0, 42.0 * g), at(0.0, Y - 16.0, 52.0 * g)]
        string(f, way, [12.0, 12.0, 10.0, 5.0], 0.4, "long arm", step=5.6)
        for k in range(5):
            q = (k + 0.5) / 5
            i = min(2, int(q * 3))
            f.plate(way[i] + (way[i + 1] - way[i]) * (q * 3 - i) + RIGHT * (8.4 - 3.0 * q) + NEAR * 3.0 * g, UP, RIGHT, (3.6, 3.4, 3.6), "knob")
    for k in range(5):
        f.plate(at(62.0 + 6.4 * k, Y + 17.0 - 2.7 * k, 2.0), W.unit(UP + RIGHT * 0.3), RIGHT, (3.4, 3.0, 3.4), "knob")
    Y = -97.0                                                    # the narwhal
    whale(-14.0, Y, [(-78, 3), (-50, 8), (-10, 14), (36, 14), (60, 9), (68, 0), (62, -8), (36, -14), (-10, -14), (-50, -8), (-78, -4)], "narwhal", 10.0,
          holes=[disc(52, 1, 3.0)] + [disc(-46 + 17 * k, (6, -3, 8, -6, 5)[k], 3.0) for k in range(5)])
    string(f, [at(50.0, Y + 1.0), at(86.0, Y + 9.0), at(122.0, Y + 17.0)], [4.6, 3.6, 2.0], 0.95, "tusk", step=6.0)
    flukes(-94.0, Y, 0.8)
    for g in (-1.0, 1.0):
        string(f, [at(22.0, Y - 9.0, 9.0 * g), at(12.0, Y - 18.0, 16.0 * g)], [8.0, 5.0], 0.5, "flipper", step=5.4)
    lit(f, clear=16.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def fill(f, line, part, z=0.0, step=4.4, holes=(), lift=None):
    """One sheet of square tiles inside a closed line."""
    xs, ys = [p[0] for p in line], [p[1] for p in line]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (k + 0.5)
            c, j = False, len(line) - 1
            for n in range(len(line)):
                (x0, y0), (x1, y1) = line[n], line[j]
                if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                    c = not c
                j = n
            if c and not any(h(x, y) for h in holes):
                f.plate(at(x, y, z + (lift(x, y) if lift else 0.0)), NEAR, UP, (step * 0.93, 2.6, step * 0.93), part)


def insect_case():
    """A collector's case, open: a deep frame, and in it six insects set out in two rows as if in flight, a butterfly, a stag beetle and a dragonfly over a stick insect, a ladybird and a bee."""
    f = Figure()
    for x, y, long, up in ((0.0, 96.0, 246.0, False), (0.0, -96.0, 246.0, False), (-119.0, 0.0, 184.0, True), (119.0, 0.0, 184.0, True)):
        n = int(long / 10.0)
        for k in range(n):
            s = long * ((k + 0.5) / n - 0.5)
            c = at(x, y + s) if up else at(x + s, y)
            d = UP if up else RIGHT
            out = W.unit(at(x, 0.0)) if up else W.unit(at(0.0, y))
            f.plate(c + NEAR * 2.0, NEAR, d, (9.0, 4.0, 9.4), "frame")
            f.plate(c - out * 6.0 - NEAR * 6.0, out, d, (11.0, 3.0, 9.4), "frame")

    def legs(X, Y, w, L, ys, part="leg", size=2.4):
        for g in (-1.0, 1.0):
            for k, y in enumerate(ys):
                t = (0.7, 0.0, -0.8)[k % 3]
                string(f, [at(X + w * g, Y + y), at(X + (w + L * 0.55) * g, Y + y + L * 0.45 * t + 3.0, 5.0), at(X + (w + L) * g, Y + y + L * t, 0.0)], [size, size * 0.85, size * 0.6], 0.9, part, step=5.2)
    X, Y = -70.0, 44.0                                           # the butterfly
    for g in (-1.0, 1.0):
        fore = [(3, 4), (13, 24), (28, 36), (34, 32), (32, 14), (24, 0), (8, -3)]
        hind = [(4, -5), (22, -6), (29, -18), (24, -32), (15, -38), (8, -28)]
        fill(f, [(X + g * x, Y + y) for x, y in fore], "wing", 2.0, holes=[lambda x, y: math.hypot(abs(x - X) - 25.0, y - Y - 20.0) < 3.4], lift=lambda x, y: 0.14 * abs(x - X))
        fill(f, [(X + g * x, Y + y) for x, y in hind], "wing", 2.0, holes=[lambda x, y: math.hypot(abs(x - X) - 20.0, y - Y + 18.0) < 3.4], lift=lambda x, y: 0.14 * abs(x - X))
        string(f, [at(X + 1.6 * g, Y + 14.0, 3.0), at(X + 7.0 * g, Y + 26.0, 4.0), at(X + 13.0 * g, Y + 37.0, 4.0)], [1.7, 1.6, 3.0], 0.9, "feeler", step=5.0)
    shell(f, at(X, Y - 4.0, 4.0), UP, RIGHT, NEAR, 19.0, 3.4, 3.4, 8, 6, "body", thick=2.4)
    X, Y = 0.0, 46.0                                             # the stag beetle
    shell(f, at(X, Y - 15.0, 2.0), UP, RIGHT, NEAR, 22.0, 15.0, 9.0, 8, 15, "beetle", thick=2.8, skip=lambda p: abs(float((p - at(X, Y)) @ RIGHT)) < 1.4 and float(p @ NEAR) > 0)
    shell(f, at(X, Y + 12.0, 2.0), UP, RIGHT, NEAR, 7.0, 14.0, 8.0, 3, 14, "beetle", thick=2.8)
    shell(f, at(X, Y + 23.0, 2.0), UP, RIGHT, NEAR, 5.4, 9.0, 6.0, 3, 10, "beetle", thick=2.8)
    for g in (-1.0, 1.0):
        string(f, [at(X + 5.0 * g, Y + 27.0, 2.0), at(X + 13.0 * g, Y + 34.0, 2.0), at(X + 11.0 * g, Y + 43.0, 2.0), at(X + 4.0 * g, Y + 46.0, 2.0)], [4.4, 4.4, 3.6, 2.4], 0.9, "jaw", step=5.0)
        string(f, [at(X + 11.0 * g, Y + 38.0, 2.0), at(X + 5.0 * g, Y + 37.0, 2.0)], [3.0, 2.0], 0.9, "jaw", step=5.0)
    legs(X, Y, 13.0, 18.0, (12.0, 0.0, -14.0), size=3.0)
    X, Y = 76.0, 46.0                                            # the dragonfly
    for g in (-1.0, 1.0):
        for y0, tilt, L, w in ((14.0, 9.0, 36.0, 8.0), (5.0, -8.0, 34.0, 10.0)):
            fill(f, [(X + g * 3, Y + y0 + 2), (X + g * L * 0.5, Y + y0 + tilt * 0.5 + w * 0.5), (X + g * L, Y + y0 + tilt + w * 0.35), (X + g * (L + 2), Y + y0 + tilt - w * 0.3), (X + g * L * 0.6, Y + y0 + tilt * 0.6 - w * 0.55), (X + g * 3, Y + y0 - 3)], "wing", 2.0, step=3.8)
        shell(f, at(X + 4.0 * g, Y + 25.0, 3.0), UP, RIGHT, NEAR, 4.4, 4.0, 4.4, 3, 8, "eye", thick=2.4)
    shell(f, at(X, Y + 11.0, 3.0), UP, RIGHT, NEAR, 10.0, 5.4, 5.4, 4, 9, "body", thick=2.6)
    string(f, [at(X, Y, 3.0), at(X, Y - 20.0, 3.0), at(X, Y - 42.0, 2.0)], [4.4, 3.6, 4.6], 0.95, "body", step=5.4)
    X, Y = -76.0, -46.0                                          # the stick insect
    string(f, [at(X - 2.0, Y - 38.0, 2.0), at(X, Y, 3.0), at(X + 1.0, Y + 30.0, 3.0)], [3.0, 4.4, 4.4], 0.95, "stick", step=6.0)
    for g in (-1.0, 1.0):
        string(f, [at(X + 1.6 * g, Y + 31.0, 3.0), at(X + 6.0 * g, Y + 44.0, 3.0)], [1.6, 1.4], 0.9, "feeler", step=5.4)
        for y, ex, ey in ((24.0, 26.0, 38.0), (6.0, 31.0, -3.0), (-6.0, 26.0, -36.0)):
            string(f, [at(X + 2.0 * g, Y + y, 3.0), at(X + ex * 0.62 * g, Y + (y * 0.5 + ey * 0.5) + 4.0, 6.0), at(X + ex * g, Y + ey, 1.0)], [2.2, 2.0, 1.6], 0.9, "leg", step=6.0)
    X, Y = 0.0, -46.0                                            # the ladybird
    spots = ((-11.0, 6.0), (11.0, 6.0), (-13.0, -10.0), (13.0, -10.0), (-6.0, -20.0), (6.0, -20.0), (0.0, 13.0))
    shell(f, at(X, Y - 5.0), NEAR, UP, RIGHT, 14.0, 26.0, 24.0, 9, 28, "dome", thick=2.8,
          skip=lambda p: float(p @ NEAR) < 1.0 or abs(float(p @ RIGHT) - X) < 1.3 or any(math.hypot(float(p @ RIGHT) - X - a, float(p @ UP) - Y + 5.0 - b) < 4.4 for a, b in spots))
    shell(f, at(X, Y + 24.0, 2.0), UP, RIGHT, NEAR, 7.0, 12.0, 6.0, 3, 12, "head", thick=2.8)
    for g in (-1.0, 1.0):
        string(f, [at(X + 4.0 * g, Y + 31.0, 3.0), at(X + 10.0 * g, Y + 39.0, 3.0)], [2.0, 2.4], 0.9, "feeler", step=5.0)
    legs(X, Y, 22.0, 10.0, (10.0, -4.0, -18.0))
    X, Y = 76.0, -46.0                                           # the bee
    for k in range(5):
        r = (10.0, 12.0, 11.4, 8.6, 4.6)[k]
        n = int(TAU * r / 5.4)
        for i in range(n):
            b = TAU * i / n
            u = RIGHT * math.cos(b) + NEAR * math.sin(b) * 0.8
            f.plate(at(X, Y - 6.0 - 7.4 * k, 2.0) + u * r, W.unit(u), UP, (TAU * r / n * 0.9, 2.8, 4.2), "stripe")
    shell(f, at(X, Y + 8.0, 2.0), UP, RIGHT, NEAR, 9.4, 10.4, 9.0, 4, 13, "bee", thick=2.8)
    shell(f, at(X, Y + 23.0, 2.0), UP, RIGHT, NEAR, 5.4, 8.0, 6.0, 3, 10, "bee", thick=2.6)
    for g in (-1.0, 1.0):
        fill(f, [(X + g * 8, Y + 12), (X + g * 22, Y + 24), (X + g * 35, Y + 24), (X + g * 35, Y + 14), (X + g * 22, Y + 6), (X + g * 9, Y + 5)], "wing", 5.0, step=3.8)
        fill(f, [(X + g * 10, Y + 2), (X + g * 24, Y + 2), (X + g * 28, Y - 7), (X + g * 20, Y - 11), (X + g * 11, Y - 4)], "wing", 5.0, step=3.8)
        string(f, [at(X + 3.0 * g, Y + 28.0, 3.0), at(X + 9.0 * g, Y + 38.0, 3.0)], [2.0, 1.8], 0.9, "feeler", step=5.0)
    legs(X, Y, 10.0, 13.0, (6.0, -14.0, -24.0))
    lit(f, clear=16.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def four_germs():
    """The shapes of bacteria, as on the wall of a laboratory: rods, one with whips behind it, balls in a chain, balls in a bunch like grapes, and a corkscrew."""
    f = Figure()

    def ball(c, r, part, tile=6.0):
        n = max(4, int(math.pi * r / tile))
        for i in range(n):
            t = math.pi * (i + 0.5) / n
            m = max(4, int(TAU * r * math.sin(t) / tile))
            for k in range(m):
                b = TAU * (k + 0.5 * (i % 2)) / m
                u = (RIGHT * math.cos(b) + NEAR * math.sin(b)) * math.sin(t) + UP * math.cos(t)
                f.plate(c + u * r, u, W.unit(np.cross(u, np.cross(UP, u))), (TAU * r * math.sin(t) / m * 0.9, 3.0, math.pi * r / n * 0.9), part)

    def rod(a, b, r, part):
        d = W.unit(b - a)
        e = W.unit(np.cross(d, NEAR))
        L = float(np.linalg.norm(b - a))
        n = max(2, int(L / 6.6))
        rings = [(a + d * L * (i + 0.5) / n, r, 0.0, L / n) for i in range(n)]
        for q in (0.32, 0.86):
            rings += [(b + d * r * math.sin(q * 1.25), r * math.cos(q * 1.25), q * 1.25, r * 0.62), (a - d * r * math.sin(q * 1.25), r * math.cos(q * 1.25), -q * 1.25, r * 0.62)]
        for i, (c, s, lean, high) in enumerate(rings):
            m = max(5, int(TAU * s / 6.0))
            for k in range(m):
                t = TAU * (k + 0.5 * (i % 2)) / m
                u = e * math.cos(t) + NEAR * math.sin(t)
                f.plate(c + u * s, W.unit(u * math.cos(lean) + d * math.sin(lean)), W.unit(d * math.cos(lean) - u * math.sin(lean)), (TAU * s / m * 0.9, 3.0, high * 0.9), part)
    a, b = at(-60.0, 50.0), at(-26.0, 82.0)                      # the swimming rod
    rod(a, b, 15.0, "rod")
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    for k in range(4):
        s = (k - 1.5) * 6.0
        way = [a - d * (15.0 + 8.0 * i) + e * (s * (1.0 + 0.22 * i) + 5.0 * math.sin(1.25 * i + k * 0.5)) + NEAR * 5.0 * math.cos(1.25 * i + k) for i in range(8)]
        string(f, way, [2.6] * 7 + [1.6], 0.9, "whip", step=6.4)
    for k in range(18):
        t = 2.4 * k
        u = e * math.cos(t) + NEAR * math.sin(t)
        f.plate(a + (b - a) * ((k + 0.5) / 18) + u * 21.0, np.cross(u, d), u, (1.7, 1.7, 9.0), "hair")
    rod(at(-116.0, 100.0), at(-90.0, 108.0), 10.0, "rod")
    rod(at(-10.0, 34.0), at(-22.0, 14.0), 10.0, "rod")
    for k in range(7):                                           # the chain
        q = k / 6
        ball(at(24.0 + 88.0 * q, 40.0 + 52.0 * math.sin(math.pi * q * 0.95) + 10.0 * q, 8.0 * math.sin(3.0 * q)), 11.6, "chain")
    for k, (x, y, z) in enumerate(((0, 0, 0), (21, 4, 2), (-20, 5, 0), (10, 21, 3), (-11, 22, -3), (11, -18, 2), (-10, -18, -2), (31, -15, -4), (-31, -13, 3), (0, 6, 21), (0, -36, 3), (30, 24, -4))):      # the bunch
        ball(at(-68.0 + x, -62.0 + y, z), 11.0, "bunch")
    way = []                                                     # the corkscrew
    d, o = W.unit(at(1.0, 0.78)), at(-6.0, -96.0)
    e = W.unit(np.cross(d, NEAR))
    for i in range(46):
        q = i / 45
        way.append(o + d * 118.0 * q + (e * math.cos(TAU * 3.5 * q) + NEAR * math.sin(TAU * 3.5 * q)) * 16.0 * min(1.0, 0.35 + 5 * q, 0.35 + 5 * (1 - q)))
    hose(f, way, 5.0, 5.0, 60, "screw", around=8)
    lit(f, clear=18.0, far=175.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWhales": (four_whales, "Four whales one over another: a sperm whale, a killer whale, a humpback and a narwhal", "One dives, one hunts, one sings, and one has never explained the tooth. Each element is its own plant."),
    "InsectCase": (insect_case, "A collector's case with six insects in it: a butterfly, a stag beetle, a dragonfly, a stick insect, a ladybird and a bee", "Six who hold perfectly still for you, on the understanding that you will leave the lid off. Each element is its own plant."),
    "FourGerms": (four_germs, "The four shapes bacteria come in: rods, a chain of balls, a bunch of balls and a corkscrew", "You have met. They were here first, and were too polite to mention it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
