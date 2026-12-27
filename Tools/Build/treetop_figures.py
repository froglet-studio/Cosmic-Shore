#!/usr/bin/env python3
"""Homes off the ground: a stork's nest, a bat roost, a harvest mouse's nest (FigureFlora).

    python3 Tools/Build/treetop_figures.py [Species ...] [--elements]    # draw them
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


def lit(f):
    """The limb from the crystal goes to the nearest prism that stands clear of its room."""
    d = np.linalg.norm(np.array(f.c), axis=1)
    d[d < 24.0] = 1e9
    f.first[int(np.argmin(d))] = True


def stork_nest():
    """A stork's nest: a bare dead tree with its top broken off, a huge flat heap of sticks laid on it, one stork standing in it on one leg with its long bill laid on its breast, and a second one sitting low beside it, neck up."""
    f = Figure()
    base = -34.0
    trunk = string(f, [UP * -196.0, UP * -140.0 + RIGHT * 6.0, UP * -84.0 - RIGHT * 4.0, UP * (base - 12.0)], [24.0, 18.0, 16.0, 17.0], 0.95, "trunk", step=11.0)
    for a, y0, L in ((0.3, -90.0, 74.0), (2.9, -112.0, 70.0), (1.5, -78.0, 58.0), (4.6, -86.0, 62.0)):
        o = turn(a)
        s = UP * y0
        string(f, [s, s + o * L * 0.6 + UP * 12.0, s + o * L * 0.92 + UP * 44.0], [11.0, 9.0, 6.0], 0.95, "limb")
    o = turn(2.6)
    string(f, [UP * -136.0, UP * -126.0 + o * 44.0, UP * -98.0 + o * 80.0, UP * -72.0 + o * 88.0], [9.0, 7.0, 5.0, 3.0], 0.95, "limb")
    for j in range(5):                                           # the heap, wider toward the top
        r0 = 58.0 + 12.0 * j - 3.0 * max(0, j - 3) * 4
        m = 24 + 3 * j
        for k in range(m):
            a = TAU * (k + 0.5 * (j % 2)) / m + 0.3 * math.sin(k * 2.3)
            o = turn(a)
            v = W.unit(np.cross(UP, o) + o * 0.8 * math.sin(k * 1.9 + j) + UP * 0.30 * math.sin(k * 2.7 + j * 2.0))
            f.plate(o * (r0 + 4.0 * math.sin(k * 3.1)) + UP * (base + 9.0 * j), W.unit(UP * 0.6 + o - v * float(np.dot(UP * 0.6 + o, v))), v, (5.2, 5.0, 30.0 + 9.0 * math.sin(k * 1.3 + j)), "stick", root=(j == 4 and k == 8))
    for k in range(34):                                          # the floor of it
        a = k * W.GOLDEN
        r = 56.0 * math.sqrt((k + 0.5) / 34)
        o = turn(a)
        v = turn(k * 1.7)
        f.plate(o * r + UP * (base + 4.0), UP, v, (6.0, 4.0, 24.0), "stick")

    def stork(at, e, legs, up):                                    # facing e along RIGHT; `at` its body
        d = W.unit(RIGHT * e * 0.94 + UP * 0.34)
        u = W.unit(UP - d * float(np.dot(UP, d)))
        shell(f, at, u, d, NEAR, 17.0, 32.0, 15.0, 7, 10, "stork", thick=3.0)
        for k in range(5):                                       # the dark ends of the folded wings, long past the tail
            f.plate(at - d * (27.0 + 5.0 * k) - u * (3.0 + 1.5 * k) + NEAR * 5.0, NEAR, W.unit(-d - u * 0.2), (13.0 - 2.0 * k, 3.0, 9.0), "wing")
        n0 = at + d * 26.0 + u * 6.0
        neck = string(f, [n0, n0 + UP * 20.0 + RIGHT * e * 11.0, n0 + UP * (44.0 if up else 38.0) + RIGHT * e * 5.0, n0 + UP * (62.0 if up else 52.0) + RIGHT * e * 8.0], [12.0, 9.0, 8.0, 8.0], 1.0, "neck", step=7.0)
        h = neck[-1] + UP * 5.0 + RIGHT * e * 3.0
        shell(f, h, RIGHT, UP, NEAR, 9.6, 8.0, 8.0, 4, 8, "head", thick=2.6)
        b = W.unit(RIGHT * e + UP * (-0.10 if up else -1.05))
        string(f, [h + b * 9.0, h + b * 48.0], [6.6, 2.6], 0.95, "bill", step=8.0)
        if legs:
            hip = at - UP * 13.0 - RIGHT * e * 2.0
            foot = np.array((hip[0], base + 6.0, hip[2]))
            string(f, [hip, foot], [4.6, 4.0], 1.0, "leg", step=8.0)
            string(f, [hip + RIGHT * e * 7.0, hip + RIGHT * e * 24.0 - UP * 16.0, hip + RIGHT * e * 6.0 - UP * 28.0], [4.4, 4.0, 3.6], 1.0, "leg", step=8.0)
    stork(UP * 88.0 - RIGHT * 14.0, -1.0, True, False)
    stork(UP * 20.0 + RIGHT * 48.0 + NEAR * 6.0, 1.0, False, True)
    lit(f)
    return f.finish(34.0, heart=ROOM)


def bat_roost():
    """Bats asleep under a cave roof: a rough ledge of rock with short stone icicles, and hanging by their feet from it, heads down, seven bats wrapped in their folded wings, ears pointing at the floor, and one with its wings spread to go."""
    f = Figure()
    top = 96.0
    for j in range(4):
        for i in range(10):
            x = -126.0 + 28.0 * i + (14.0 if j % 2 else 0.0)
            if j in (0, 3) and i in (0, 9):
                continue
            f.plate(RIGHT * x + UP * (top + 8.0 * math.sin(i * 1.9 + j)) + NEAR * (-42.0 + 28.0 * j), W.unit(UP + RIGHT * 0.2 * math.sin(i * 2.0) + NEAR * 0.2 * math.cos(j + i)), RIGHT, (26.0, 12.0, 26.4), "roof")
    for x, z, L in ((-112.0, 20.0, 46.0), (-40.0, -34.0, 34.0), (22.0, 34.0, 26.0), (118.0, 10.0, 52.0), (60.0, -30.0, 38.0)):
        string(f, [RIGHT * x + NEAR * z + UP * (top - 6.0), RIGHT * x + NEAR * z + UP * (top - 6.0 - L)], [14.0, 3.6], 1.0, "stone", step=8.0)

    def bat(x, z, k, tilt):
        p = RIGHT * x + NEAR * z + UP * (top - 10.0)
        d = W.unit(-UP + RIGHT * tilt)
        s = W.unit(RIGHT - d * float(np.dot(RIGHT, d))); n = np.cross(s, d); n = n if float(np.dot(n, NEAR)) > 0 else -n
        for e in (-1.0, 1.0):
            string(f, [p + s * e * 5.0 * k, p + s * e * 6.0 * k + d * 15.0 * k], [4.0, 4.0], 1.0, "foot", step=7.0)
        for i in range(8):                                       # the folded wings, two halves with a dark seam down the front
            q = (i + 0.5) / 8
            r = (5.0 + 15.0 * math.sin(math.pi * (0.16 + 0.66 * q))) * k
            m = 9
            for j in range(m):
                a = TAU * (j + 0.5) / m - math.pi / 2
                o = s * math.cos(a) + n * math.sin(a) * 0.8
                if abs(math.cos(a)) < 0.16 and math.sin(a) > 0:
                    continue
                f.plate(p + d * (18.0 + 52.0 * q) * k + o * r, W.unit(o), d, (TAU * r / m * 0.86, 3.0, 6.3 * k), "bat")
        h = p + d * 80.0 * k
        shell(f, h, s, d, n, 9.6 * k, 9.4 * k, 9.0 * k, 4, 8, "head", thick=2.6)
        for e in (-1.0, 1.0):                                     # the ears
            o = W.unit(d + s * e * 0.55)
            f.plate(h + o * 13.0 * k, n, o, (7.0 * k, 3.0, 9.0 * k), "ear")
            f.plate(h + o * 21.0 * k, n, o, (3.6 * k, 3.0, 7.0 * k), "ear")
    for x, z, k, t in ((-88.0, 4.0, 1.05, 0.03), (-58.0, 30.0, 0.95, -0.03), (-94.0, 38.0, 0.8, 0.05), (62.0, 6.0, 1.05, -0.03), (92.0, 32.0, 0.95, 0.03), (94.0, -18.0, 0.85, 0.0)):
        bat(x, z, k, t)
    c = UP * -72.0 + NEAR * 10.0                                    # the one that is off
    shell(f, c, RIGHT, UP, NEAR, 10.0, 17.0, 10.0, 5, 8, "bat", thick=2.8)
    h = c + UP * 23.0
    shell(f, h, RIGHT, UP, NEAR, 9.0, 8.0, 8.0, 4, 8, "head", thick=2.6)
    for e in (-1.0, 1.0):
        o = W.unit(UP + RIGHT * e * 0.5)
        f.plate(h + o * 12.0, NEAR, o, (6.6, 3.0, 9.0), "ear")
        f.plate(h + o * 19.0, NEAR, o, (3.4, 3.0, 6.6), "ear")
        wrist = c + RIGHT * e * 42.0 + UP * 34.0
        string(f, [c + RIGHT * e * 9.0 + UP * 10.0, c + RIGHT * e * 24.0 + UP * 12.0, wrist], [5.0, 4.6, 4.4], 0.95, "arm", step=8.0)
        tips = [c + RIGHT * e * 112.0 + UP * 20.0, c + RIGHT * e * 92.0 - UP * 22.0, c + RIGHT * e * 58.0 - UP * 34.0, c + RIGHT * e * 26.0 - UP * 30.0, c + RIGHT * e * 6.0 - UP * 20.0]
        for t in tips[:4]:
            string(f, [wrist, (wrist + t) * 0.5 + UP * 4.0, t], [4.0, 3.4, 2.6], 0.95, "finger", step=9.0)
        for t0, t1 in zip(tips, tips[1:]):                         # skin between the fingers, scooped along the edge
            for i in range(1, 7):
                q = i / 7.0 + 0.05
                p0 = wrist * (1 - q) + t0 * q; p1 = wrist * (1 - q) + t1 * q
                w = float(np.linalg.norm(p1 - p0))
                if i == 6 and w > 24.0:
                    continue
                f.plate((p0 + p1) * 0.5, NEAR, W.unit((p0 + p1) * 0.5 - wrist), (max(2.6, w - 3.6), 2.2, float(np.linalg.norm((t0 + t1) * 0.5 - wrist)) / 7.0 * 0.96), "skin")
    lit(f)
    return f.finish(36.0, heart=ROOM)


def mouse_nest():
    """A harvest mouse's nest: ripe wheat, a round ball of woven grass slung between three straws with a round door in it, and the mouse sitting on the roof, big round ears up, its long tail hanging down over the side."""
    f = Figure()
    n = W.unit(NEAR + UP * 0.05)
    R = 56.0
    N = 300
    for k in range(N):                                           # the ball
        u = 1.0 - 2.0 * (k + 0.5) / N
        a = k * W.GOLDEN
        r = math.sqrt(1.0 - u * u)
        d = turn(a) * r + UP * u
        if float(np.dot(d, n)) > 0.86 or float(np.dot(d, n)) < -0.80:
            continue                                             # the door
        s = W.unit(np.cross(UP + RIGHT * 0.02, d)); g = np.cross(d, s)
        b = 0.7 * math.sin(k * 2.1) + (0.0 if k % 3 else 1.2)
        v = s * math.cos(b) + g * math.sin(b)
        f.plate(d * R * (1.0 + 0.04 * math.sin(k * 1.7)), d, v, (6.6, 4.0, 19.0), "weave", root=(k == N // 2))
    for k in range(11):                                          # the rim of the door
        a = TAU * k / 12
        o = RIGHT * math.cos(a) + W.unit(UP - n * float(np.dot(UP, n))) * math.sin(a)
        f.plate(n * R * 0.88 + o * R * 0.53, W.unit(n + o * 0.4), W.unit(np.cross(n, o)), (6.0, 5.0, 14.0), "weave")
    for k in range(9):                                           # loose ends
        d = turn(k * W.GOLDEN) * 0.9 - UP * 0.2 * (k % 3)
        d = W.unit(d)
        f.plate(d * (R + 7.0), W.unit(np.cross(d, UP)), W.unit(d + UP * 0.8 * math.sin(k * 2.0)), (2.8, 2.6, 19.0), "straw")

    def mouse(h, face, k):                                       # a face: snout, two round ears, whiskers
        s = W.unit(np.cross(UP, face)); u = np.cross(face, s)
        shell(f, h, s, u, face, 10.5 * k, 9.6 * k, 11.0 * k, 5, 9, "mouse", thick=2.6)
        for e in (-1.0, 1.0):
            c = h + s * e * 11.0 * k + u * 10.0 * k
            for i in range(7):
                o = s * math.cos(TAU * i / 7) + u * math.sin(TAU * i / 7)
                f.plate(c + o * 5.6 * k, face, np.cross(face, o), (4.0 * k, 2.6, 4.6 * k), "ear")
        f.plate(h + face * 12.0 * k - u * 2.0 * k, u, face, (5.4 * k, 5.0 * k, 7.0 * k), "snout")
    stems = [(-57.0, 6.0), (57.0, 10.0), (6.0, -57.0), (-80.0, -6.0), (79.0, -2.0), (-66.0, 34.0), (104.0, 18.0), (-22.0, -62.0)]
    for k, (x, z) in enumerate(stems):
        H = 108.0 + 22.0 * math.sin(k * 2.2 + 1.0)
        b = RIGHT * x + NEAR * z
        lean = RIGHT * 12.0 * math.sin(k * 1.7 + 0.6)
        ln = string(f, [b - UP * 118.0 - lean * 0.6, b - UP * 40.0, b + UP * 46.0 + lean * 0.3, b + UP * H + lean], [5.6, 5.4, 5.0, 4.0], 0.95, "straw", step=14.0)
        t = ln[-1]
        for i in range(7):                                       # the ear: plump grains in two rows, and the beard
            for e in (-1.0, 1.0):
                o = W.unit(UP + RIGHT * e * 0.45)
                f.plate(t + UP * (4.0 + 8.4 * i) + RIGHT * e * 5.4, NEAR, o, (6.4, 6.0, 10.0), "grain")
                if i % 2 == 0:
                    f.plate(t + UP * (17.0 + 8.4 * i) + RIGHT * e * 13.0, NEAR, W.unit(UP + RIGHT * e * 0.42), (2.2, 2.2, 17.0), "beard")
        f.plate(t + UP * 66.0, NEAR, UP, (6.0, 6.0, 10.0), "grain")
    m = UP * (R + 15.0) - RIGHT * 6.0 + NEAR * 6.0                   # the owner, sitting on the roof
    shell(f, m, W.unit(RIGHT + UP * 0.35), W.unit(UP - RIGHT * 0.35), NEAR, 23.0, 16.0, 15.0, 6, 11, "mouse", thick=2.8)
    mouse(m + RIGHT * 24.0 + UP * 17.0 + NEAR * 3.0, W.unit(RIGHT * 0.80 + NEAR * 0.60), 1.4)
    for i in range(16):                                          # its long tail, hanging down over the side
        q = i / 15.0
        p = m - RIGHT * (24.0 + 30.0 * math.sin(q * 1.9)) - UP * (8.0 + 66.0 * q * q) + NEAR * 14.0 * q
        v = W.unit(-RIGHT * 57.0 * math.cos(q * 1.9) - UP * 132.0 * q)
        f.plate(p, NEAR, v, (4.4 - 2.2 * q, 3.0, 7.4), "tail")
    lit(f)
    return f.finish(34.0, heart=ROOM)


SPECIES = {
    "StorkNest": (stork_nest, "a great flat heap of sticks on a broken tree, one stork standing on one leg and one sitting",
        "Clap back if they clap. Each element is its own plant."),
    "BatRoost": (bat_roost, "bats hanging heads down from a cave roof, wrapped in their wings, and one just off with its wings spread",
        "From in here, you are the one upside down. Each element is its own plant."),
    "MouseNest": (mouse_nest, "a ball of woven grass slung in ripe wheat, a round door in it and the mouse sitting on the roof",
        "Harvest is in eleven days. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
