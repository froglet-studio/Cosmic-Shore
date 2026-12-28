#!/usr/bin/env python3
"""Kinship: the same bones in four limbs, a beast going back to the sea in four steps, and four finches with four beaks."""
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


def same_bones():
    """The same bones four times over, side by side: an arm with its hand, a bat's wing, a whale's flipper and a horse's leg, each hung from one upper bone, then a pair, then a knot of small ones, then the fingers, long, webbed, short and many, or only one."""
    f = Figure()
    up, near = UP, NEAR

    def at(x, y, z=0.0):
        return RIGHT * x + up * y + near * z

    def limb(p, q, r, part):
        v = W.unit(q - p)
        L = float(np.linalg.norm(q - p))
        e = W.unit(np.cross(near, v))
        n = max(2, int(round(L / 6.4)))
        m = max(5, int(TAU * r / 5.4))
        for i in range(n):
            t = (i + 0.5) / n
            rr = r * (0.80 + 0.62 * abs(2.0 * t - 1.0) ** 3)
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = e * math.cos(a) + near * math.sin(a)
                f.plate(p + v * L * t + u * rr, u, v, (TAU * rr / m * 0.94, 2.6, L / n * 0.92), part)

    def knot(o, wide, rows, part):
        for i in range(rows):
            for k in range(3):
                shell(f, o + RIGHT * wide * (k - 1) * 0.5 - up * (4.0 + 7.4 * i), RIGHT, up, near, 4.4, 3.6, 4.0, 3, 6, part, thick=2.2)

    top = 122.0
    x = -92.0                                                    # an arm
    limb(at(x, top), at(x, top - 74.0), 7.0, "arm")
    for g in (-1.0, 1.0):
        limb(at(x + 6.4 * g, top - 84.0), at(x + 7.4 * g, top - 146.0), 4.4, "arm")
    knot(at(x, top - 150.0), 18.0, 2, "arm")
    for k, L in enumerate((17.0, 21.0, 22.0, 20.0, 16.0)):
        v = W.unit(-up + RIGHT * 0.24 * (k - 2) * (1.6 if k == 0 else 1.0))
        p = at(x + 5.4 * (k - 2), top - 168.0)
        for j in range(2 if k == 0 else 3):
            limb(p, p + v * L * (1.0 - 0.18 * j), 2.6 - 0.2 * j, "finger")
            p = p + v * (L * (1.0 - 0.18 * j) + 3.4)
    x = -36.0                                                    # a bat's wing
    limb(at(x, top), at(x - 5.0, top - 46.0), 4.4, "wing")
    limb(at(x - 4.0, top - 54.0), at(x + 2.0, top - 112.0), 3.6, "wing")
    limb(at(x + 5.0, top - 54.0), at(x + 6.0, top - 82.0), 2.4, "wing")
    knot(at(x + 3.0, top - 114.0), 11.0, 1, "wing")
    limb(at(x - 6.0, top - 118.0), at(x - 15.0, top - 131.0), 2.4, "finger")
    tips = []
    for k, (a, L) in enumerate(((-97.0, 128.0), (-80.0, 124.0), (-60.0, 110.0), (-38.0, 88.0))):
        v = RIGHT * math.cos(math.radians(a)) + up * math.sin(math.radians(a))
        p = at(x + 2.0 + 3.0 * k, top - 124.0)
        ps = [p + v * L * t for t in (0.0, 0.42, 0.74, 1.0)]
        for j in range(3):
            limb(ps[j], ps[j + 1] - v * 2.4, 2.4 - 0.3 * j, "finger")
        tips.append((p, v, L))
    for (p, v, L), (q, w, M) in zip(tips, tips[1:]):             # a thin skin between them
        for i in range(2, 9):
            t = i / 9.0
            a, b = p + v * L * t, q + w * M * t
            d = b - a
            wide = float(np.linalg.norm(d)) - 7.0
            if wide > 5.0:
                f.plate((a + b) / 2, near, W.unit(d), (4.4, 1.4, wide), "skin")
    x = 54.0                                                     # a whale's flipper
    limb(at(x, top), at(x, top - 34.0), 11.0, "flipper")
    for g in (-1.0, 1.0):
        limb(at(x + 9.0 * g, top - 44.0), at(x + 9.4 * g, top - 82.0), 7.0, "flipper")
    knot(at(x, top - 86.0), 26.0, 2, "flipper")
    for k, n in enumerate((3, 7, 8, 6, 4)):
        v = W.unit(-up + RIGHT * (0.045 * (k - 2) + 0.10))
        p = at(x + 8.2 * (k - 2), top - 104.0)
        for j in range(n):
            L = 13.4 - 0.7 * j
            limb(p, p + v * L, 3.6 - 0.28 * j, "finger")
            p = p + v * (L + 2.4)
    x = 112.0                                                    # a horse's leg
    limb(at(x, top), at(x - 6.0, top - 52.0), 9.4, "leg")
    limb(at(x - 4.0, top - 62.0), at(x - 4.0, top - 128.0), 7.4, "leg")
    limb(at(x + 9.0, top - 54.0), at(x + 7.0, top - 90.0), 3.0, "leg")
    knot(at(x - 4.0, top - 132.0), 15.0, 2, "leg")
    limb(at(x - 4.0, top - 150.0), at(x - 4.0, top - 198.0), 5.4, "finger")
    limb(at(x - 3.0, top - 204.0), at(x + 5.0, top - 222.0), 5.0, "finger")
    o = at(x + 9.0, top - 226.0)
    for i in range(4):                                           # one hoof
        r = 8.4 + 2.4 * i
        for k in range(11):
            a = TAU * k / 11
            u = RIGHT * math.cos(a) + near * math.sin(a)
            f.plate(o + RIGHT * 1.6 * i - up * 5.6 * i + u * r, W.unit(u + up * 0.4), up, (TAU * r / 11 * 0.95, 2.8, 5.4), "hoof")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def back_to_sea():
    """How a beast went back to the sea, in four steps down the page: a long-snouted runner on four legs, a low swimmer with great webbed feet, a sea serpent with a fluke and two tiny hind legs, and a whale with none, a bent arrow from each to the next."""
    f = Figure()

    def at(x, y, z=0.0):
        return RIGHT * x + UP * y + NEAR * z

    def eye(e0, r):
        return lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ UP)) < r

    def leg(ps, ws):
        for z in (-7.0, 7.0):
            string(f, [p + NEAR * z + RIGHT * (4.0 if z < 0 else 0.0) for p in ps], ws, 0.9, "leg", step=5.6)
    y = 104.0                                                    # the runner, looking right
    body(f, [at(-44.0, y), at(-28.0, y + 1.0), at(0.0, y), at(22.0, y + 4.0), at(38.0, y + 14.0)], [7.0, 11.0, 11.0, 11.0, 7.0], [6.0, 9.0, 9.0, 9.0, 6.0], 16, 13, "runner", thick=2.8)
    body(f, [at(36.0, y + 15.0), at(48.0, y + 19.0), at(60.0, y + 16.0), at(82.0, y + 10.0)], [7.0, 8.4, 6.0, 2.8], [6.0, 7.0, 5.0, 2.6], 9, 11, "runner", thick=2.6, skip=eye(at(53.0, y + 20.0), 3.2))
    string(f, [at(43.0, y + 26.0), at(39.0, y + 35.0)], [6.0, 3.4], 0.6, "ear", step=4.6)
    string(f, [at(-46.0, y + 1.0), at(-62.0, y - 6.0), at(-80.0, y - 18.0), at(-90.0, y - 32.0)], [6.0, 5.0, 3.8, 2.6], 0.95, "tail", step=6.0)
    leg([at(-34.0, y - 6.0), at(-27.0, y - 20.0), at(-38.0, y - 31.0), at(-34.0, y - 43.0), at(-28.0, y - 43.0)], [8.4, 6.0, 4.4, 4.0, 4.0])
    leg([at(24.0, y - 5.0), at(21.0, y - 20.0), at(26.0, y - 32.0), at(24.0, y - 43.0), at(30.0, y - 43.0)], [7.4, 5.4, 4.4, 4.0, 4.0])
    y = 38.0                                                     # the swimmer with feet
    body(f, [at(-52.0, y - 2.0), at(-30.0, y), at(0.0, y), at(28.0, y + 1.0), at(46.0, y + 3.0)], [6.0, 11.0, 13.4, 11.0, 8.0], [6.0, 11.0, 13.0, 11.0, 8.0], 18, 14, "swimmer", thick=2.8)
    body(f, [at(45.0, y + 4.0), at(57.0, y + 6.0), at(72.0, y + 2.0), at(98.0, y - 2.0)], [8.0, 9.0, 6.0, 3.0], [8.0, 8.0, 5.4, 3.0], 10, 12, "swimmer", thick=2.6, skip=eye(at(60.0, y + 8.0), 3.2))
    body(f, [at(-51.0, y - 2.0), at(-70.0, y - 3.0), at(-88.0, y - 1.0), at(-106.0, y + 4.0)], [6.4, 5.0, 3.8, 2.4], [6.0, 4.6, 3.4, 2.2], 10, 8, "tail", thick=2.4)
    for x, d in ((-32.0, -1.0), (26.0, 1.0)):                    # short legs, great feet
        for z in (-10.0, 10.0):
            r = at(x + (5.0 if z < 0 else 0.0), y - 9.0, z)
            q = r - UP * 9.0 + RIGHT * 5.0 * d
            string(f, [r, q], [7.0, 5.4], 0.9, "leg", step=5.0)
            for k in range(4):
                v = W.unit(-UP * (0.30 + 0.30 * k) + RIGHT * d * (1.0 - 0.30 * k))
                string(f, [q, q + v * (17.0 if d < 0 else 12.0)], [4.0, 3.0], 0.6, "foot", step=5.0)
    y = -24.0                                                    # the serpent
    way = [at(-104.0, y + 6.0), at(-78.0, y - 5.0), at(-50.0, y - 3.0), at(-20.0, y + 7.0), at(12.0, y + 6.0), at(42.0, y - 3.0), at(66.0, y + 1.0)]
    body(f, way, [3.4, 6.4, 9.4, 11.0, 11.4, 11.0, 8.0], [3.4, 6.0, 8.4, 10.0, 10.4, 10.0, 7.4], 31, 13, "serpent", thick=2.8)
    body(f, [at(66.0, y + 1.0), at(78.0, y + 4.0), at(92.0, y + 2.0), at(110.0, y)], [8.0, 8.4, 6.0, 3.0], [7.4, 7.0, 5.0, 3.0], 8, 12, "serpent", thick=2.6, skip=eye(at(82.0, y + 6.4), 3.2))
    for g in (-1.0, 1.0):
        string(f, [at(-103.0, y + 6.0), at(-113.0, y + 8.0 + 9.0 * g, 3.0 * g), at(-120.0, y + 8.0 + 17.0 * g, 5.0 * g)], [6.4, 7.0, 3.6], 0.5, "fluke", step=5.0)
    for z in (-9.0, 9.0):
        string(f, [at(48.0, y - 10.0, z), at(41.0, y - 19.0, z * 1.5), at(33.0, y - 25.0, z * 1.9)], [8.0, 7.0, 4.0], 0.6, "fin", step=5.0)
        string(f, [at(-52.0, y - 10.0, z * 0.7), at(-56.0, y - 15.0, z), at(-51.0, y - 20.0, z)], [3.4, 3.0, 2.4], 0.9, "leg", step=4.0)
    y = -96.0                                                    # the whale
    e1 = at(66.0, y - 4.0)
    mouth = lambda p: float((p - at(0, y, 0)) @ RIGHT) > 58.0 and abs(float((p - at(84.0, y - 7.0)) @ UP) - 0.10 * (float(p @ RIGHT) - 84.0)) < 2.2
    body(f, [at(-104.0, y + 14.0), at(-84.0, y + 7.0), at(-52.0, y + 1.0), at(-10.0, y), at(34.0, y), at(74.0, y - 1.0), at(106.0, y + 2.0)],
         [4.0, 8.0, 18.0, 28.0, 30.0, 25.0, 9.0], [4.0, 7.0, 16.0, 25.0, 27.0, 22.0, 9.0], 31, 22, "whale", thick=3.0, skip=lambda p: eye(e1 - RIGHT * 12.0, 3.4)(p) or mouth(p))
    for g in (-1.0, 1.0):
        string(f, [at(-104.0, y + 15.0), at(-113.0, y + 20.0 + 5.0 * g, 11.0 * g), at(-124.0, y + 24.0 + 8.0 * g, 24.0 * g)], [9.0, 10.0, 5.0], 0.5, "fluke", step=5.6)
        string(f, [at(40.0, y - 16.0, 22.0 * g), at(27.0, y - 30.0, 29.0 * g), at(9.0, y - 39.0, 33.0 * g)], [13.0, 11.0, 6.0], 0.5, "fin", step=5.6)
    string(f, [at(-44.0, y + 20.0), at(-52.0, y + 28.0)], [9.0, 5.0], 0.5, "fin", step=5.0)
    for y0, y1, x in ((84.0, 58.0, 108.0), (22.0, -6.0, 124.0), (-36.0, -62.0, 124.0)):      # the arrows
        n = 5
        for i in range(n):
            t = i / (n - 1)
            f.plate(at(x, y0 + (y1 + 13.0 - y0) * t), NEAR, UP, (10.0, 4.0, max(2.4, abs(y1 + 13.0 - y0) / 4 * 0.9)), "arrow")
        for k, wide in enumerate((30.0, 23.0, 16.0, 9.0)):
            f.plate(at(x, y1 + 5.0 - 7.4 * k), NEAR, UP, (wide, 4.0, 7.0), "arrow")
    lit(f, clear=20.0, far=165.0)
    return f.finish(38.0, heart=8.0)


def four_beaks():
    """Four finches from four islands, heads only, two above two: one with a beak like a nutcracker and a nut before it, one with a stout cone and seeds, one with a thin straight needle and a grub, one with a long curved bill and a flower."""
    f = Figure()

    def at(x, y, z=0.0):
        return RIGHT * x + UP * y + NEAR * z

    def head(o, s, r, L, deep, bend, gape):
        """o the middle of the head, s the side it looks to, r its size; a beak L long, deep at its root, bent down by bend."""
        d = RIGHT * s
        e0 = o + d * r * 0.34 + UP * r * 0.22
        shell(f, o, UP, d, NEAR, r * 0.92, r * 1.16, r * 0.84, 12, 22, "head", thick=3.0, skip=lambda p: math.hypot(float((p - e0) @ d), float((p - e0) @ UP)) < max(5.4, r * 0.25))
        for z in (-1.0, 1.0):
            f.plate(e0 + NEAR * z * r * 0.72, NEAR * z, UP, (3.0, 3.0, 3.0), "eye")
        body(f, [o - UP * r * 0.72 - d * r * 0.16, o - UP * r * 1.15 - d * r * 0.24, o - UP * r * 1.7 - d * r * 0.26], [r * 0.80, r * 0.90, r * 1.0], [r * 0.70, r * 0.78, r * 0.88], 6, 18, "neck", thick=3.0)
        root = o + d * r * 0.90
        n = max(4, int(L / 5.0))
        for half in (1.0, -1.0):                                 # upper and lower, with a dark line between
            for i in range(n):
                t = (i + 0.5) / n
                h = deep * (0.56 if half > 0 else 0.40) * (1.0 - t ** 1.5)
                c = root + d * L * t * (1.0 if half > 0 else 0.92) - UP * bend * t * t + UP * half * (1.2 + gape * t)
                m = max(3, int(math.pi * h / 4.6))
                for k in range(m):
                    a = math.pi * (k + 0.5) / m
                    u = UP * half * math.sin(a) + NEAR * math.cos(a)
                    f.plate(c + UP * half * h * math.sin(a) + NEAR * h * 0.74 * math.cos(a), W.unit(u + d * 0.3), d, (max(3.0, math.pi * h / m * 0.96), 2.6, L / n * 0.95), "beak")
        return root + d * L - UP * bend
    a = head(at(-36.0, 74.0), -1.0, 30.0, 34.0, 46.0, 6.0, 0.0)   # the nutcracker, and a nut
    shell(f, a - RIGHT * 14.0 - UP * 3.0, UP, RIGHT, NEAR, 10.0, 11.0, 10.0, 7, 13, "nut", thick=2.8)
    b = head(at(36.0, -46.0), 1.0, 26.0, 27.0, 25.0, 3.0, 0.0)  # the seed eater
    for k in range(5):
        shell(f, b + RIGHT * (12.0 + 8.0 * (k % 3)) - UP * (2.0 + 9.0 * (k // 3)), RIGHT, UP, NEAR, 4.6, 3.0, 3.0, 3, 6, "seed", thick=2.0)
    c = head(at(36.0, 74.0), 1.0, 22.0, 32.0, 10.0, 0.0, 0.0)   # the needle, and a grub
    string(f, [c + RIGHT * 7.0 + UP * 14.0, c + RIGHT * 11.0 + UP * 4.0, c + RIGHT * 7.0 - UP * 6.0, c + RIGHT * 12.0 - UP * 15.0], [5.4, 6.0, 6.0, 4.6], 0.95, "grub", step=5.0)
    e = head(at(-36.0, -46.0), -1.0, 25.0, 44.0, 13.0, 15.0, 0.0)     # the curved one, and a flower
    o = e - RIGHT * 9.0 - UP * 7.0
    for k in range(8):
        a0 = TAU * k / 8
        v = RIGHT * math.cos(a0) + UP * math.sin(a0)
        f.plate(o + v * 8.4, W.unit(NEAR - v * 0.3), v, (6.4, 2.4, 9.0), "petal")
    string(f, [o - UP * 13.0, o - UP * 26.0 + RIGHT * 2.0, o - UP * 40.0], [3.4, 3.0, 2.8], 0.9, "stem", step=5.4)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SameBones": (same_bones, "four limbs hung side by side, one bone, two bones, a knot of little ones and then the fingers: five, five with skin between, five with too many joints, and one",
        "A glove for the dark, a glove for the deep, a glove for the road. Each element is its own plant."),
    "BackToSea": (back_to_sea, "a runner with a long snout, a wader with great feet, a serpent with two legs left over and a whale, one under the other",
        "It walked out once, looked round, and changed its mind. Each element is its own plant."),
    "FourBeaks": (four_beaks, "four small heads, two above two, with a nutcracker, a pair of pincers, a needle and a curved straw, and before each its dinner",
        "Four islands asked the same bird four questions. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
