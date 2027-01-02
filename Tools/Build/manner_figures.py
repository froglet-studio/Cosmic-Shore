#!/usr/bin/env python3
"""Manner of going: four birds' feet, four ways for a seed to travel, and how the horse grew up."""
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


def four_feet():
    """Four birds' feet side by side, legs only: a duck's with skin between the toes, an eagle's with great hooked claws, a heron's with long thin wading toes, and a woodpecker's clamped on bark with two toes before and two behind."""
    f = Figure()

    def leg(o, h, r, part):
        """A scaled shank from h above o down to o."""
        n = max(4, int(h / 6.4))
        m = max(6, int(TAU * r / 5.0))
        for i in range(n):
            t = (i + 0.5) / n
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(o + UP * h * (1.0 - t) + u * r * (1.0 + 0.5 * max(0.0, 0.16 - t) / 0.16), u, UP, (TAU * r / m * 0.94, 2.8, h / n * 0.9), part)

    def feathers(o, r):
        """A trouser of feathers at the top."""
        for i in range(3):
            for k in range(11):
                a = TAU * (k + 0.5 * (i % 2)) / 11
                u = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(o + UP * (6.0 + 8.0 * i) + u * (r + 2.4 * i), W.unit(u - UP * 0.3), W.unit(UP + u * 0.4), (6.4, 2.6, 11.0), "trouser")

    def claw(p, v, down, L, w):
        """A hook at the end of a toe."""
        string(f, [p, p + v * L * 0.5 + down * L * 0.14, p + v * L * 0.72 + down * L * 0.62], [w, w * 0.8, w * 0.42], 0.9, "claw", step=4.4)
    o = at(-92.0, 0.0)                                          # the duck: seen from above the web is flat to us
    leg(o + UP * 4.0, 62.0, 6.0, "shank")
    feathers(o + UP * 66.0, 8.0)
    lean = W.unit(-UP * 0.94 + NEAR * 0.34)
    face = W.unit(NEAR * 0.94 + UP * 0.34)
    dirs = [W.unit(lean + RIGHT * 0.68 * s) for s in (-1.0, 0.0, 1.0)]
    for v in dirs:
        string(f, [o, o + v * 30.0, o + v * 60.0], [6.0, 5.4, 4.6], 0.9, "toe", step=5.6)
        claw(o + v * 60.0, v, -face, 10.0, 4.4)
    for a, b in zip(dirs, dirs[1:]):
        for i in range(1, 11):
            q = 6.4 * i
            p0, p1 = o + a * q, o + b * q
            d = p1 - p0
            L = float(np.linalg.norm(d)) - 8.6
            if L < 3.0:
                continue
            m = max(1, int(round(L / 9.0)))
            for k in range(m):
                t = (k + 0.5) / m
                f.plate(p0 + d * t - lean * 4.4 * math.sin(math.pi * t) * i / 10.0, face, W.unit(d), (6.0, 2.0, L / m * 0.94), "web")
    string(f, [o + UP * 5.0 - NEAR * 5.0, o - NEAR * 14.0 + UP * 1.0], [5.0, 3.0], 0.9, "toe", step=5.0)
    o = at(-22.0, 0.0)                                           # the eagle
    leg(o + UP * 6.0, 54.0, 9.0, "shank")
    feathers(o + UP * 60.0, 12.0)
    for a, L in ((-1.0, 34.0), (0.0, 38.0), (1.0, 34.0)):
        v = W.unit(RIGHT * 0.86 * a + NEAR * 0.5 - UP * 0.56)
        p = [o, o + v * L * 0.5 + UP * 5.0, o + v * L]
        string(f, p, [12.0, 11.0, 9.0], 0.95, "toe", step=5.4)
        string(f, [p[2], p[2] + v * 11.0 - UP * 5.0, p[2] + v * 14.0 - UP * 18.0, p[2] + v * 6.0 - UP * 29.0], [9.0, 7.4, 5.4, 2.6], 0.95, "claw", step=5.0)
    string(f, [o - NEAR * 6.0, o - NEAR * 20.0 - UP * 7.0 + RIGHT * 3.0, o - NEAR * 20.0 - UP * 24.0 + RIGHT * 3.0], [9.0, 7.4, 3.0], 0.95, "claw", step=5.0)
    o = at(44.0, -40.0)                                        # the heron: long and thin
    leg(o, 92.0, 3.6, "shank")
    shell(f, o + UP * 48.0, UP, RIGHT, NEAR, 6.4, 6.0, 6.0, 4, 9, "shank", thick=2.4)
    for v, L in ((RIGHT * 0.80 + NEAR * 0.3 - UP * 0.42, 40.0), (RIGHT * 0.28 + NEAR * 0.5 - UP * 0.8, 50.0), (-RIGHT * 0.36 + NEAR * 0.5 - UP * 0.8, 50.0), (-RIGHT * 0.90 + NEAR * 0.1 - UP * 0.10, 38.0)):
        v = W.unit(v)
        for j in range(4):
            shell(f, o + v * L * (j + 0.5) / 4, v, W.unit(np.cross(v, UP)), W.unit(np.cross(v, np.cross(v, UP))), L / 8.0 * 0.98, 3.4 - 0.4 * j, 3.2 - 0.4 * j, 4, 6, "toe", thick=2.0)
        claw(o + v * L, v, -UP, 9.0, 3.0)
    o = at(108.0, 6.0)                                          # the woodpecker on its bark
    for i in range(12):
        for k in range(9):
            x = 5.6 * (k - 4) + 2.6 * (i % 2)
            f.plate(at(108.0 + x, 52.0 - 8.4 * i, -12.0 - 0.05 * x * x + (2.4 if (i * 5 + k * 3) % 7 == 0 else 0.0)), W.unit(NEAR + RIGHT * 0.045 * x), UP, (5.2, 4.0, 7.8), "bark")
    string(f, [o + UP * 66.0 + NEAR * 34.0, o + UP * 36.0 + NEAR * 26.0, o + UP * 14.0 + NEAR * 12.0, o], [8.0, 7.0, 7.0, 8.0], 0.95, "shank", step=5.2)
    for x, y, L in ((-0.44, 1.0, 31.0), (0.34, 1.0, 34.0), (-0.50, -1.0, 29.0), (0.62, -0.9, 27.0)):
        v = W.unit(RIGHT * x + UP * y)
        string(f, [o, o + v * L * 0.5 + NEAR * 3.0, o + v * L], [7.4, 6.6, 5.4], 0.9, "toe", step=5.0)
        claw(o + v * L, v, -NEAR, 13.0, 4.4)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def how_seeds_go():
    """Four ways for a seed to travel: a dandelion's on its own parachute, a maple's pair of wings coming down turning, a burr caught in a fox's tail, and a coconut afloat with a green shoot already out of it."""
    f = Figure()
    o = at(-58.0, 60.0)                                          # the parachute
    shell(f, o - UP * 36.0, UP, RIGHT, NEAR, 11.0, 4.6, 4.6, 6, 8, "seed", thick=2.4)
    string(f, [o - UP * 25.0, o - UP * 2.0], [2.8, 2.8], 0.9, "stalk", step=5.0)
    for k in range(20):
        a = TAU * k / 20
        for tilt, L in (((0.50, 42.0),) if k % 2 else ((0.16, 44.0),)):
            v = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a) + UP * tilt)
            string(f, [o, o + v * L], [2.6, 1.8], 0.6, "hair", step=8.0)
            tip = o + v * L
            for s in (-1.0, 1.0):
                string(f, [tip - v * 5.0, tip + v * 3.0 + W.unit(np.cross(v, UP)) * 5.0 * s], [1.8, 1.4], 0.5, "hair", step=5.0)
    o = at(62.0, 66.0)                                           # the wings
    string(f, [o, o + UP * 22.0 + RIGHT * 2.0, o + UP * 36.0 - RIGHT * 2.0], [3.4, 3.0, 2.6], 0.9, "stalk", step=5.0)
    for s in (-1.0, 1.0):
        n0 = o + RIGHT * 9.0 * s - UP * 3.0
        shell(f, n0, RIGHT, UP, NEAR, 9.4, 7.4, 6.0, 7, 11, "seed", thick=2.6)
        d = W.unit(RIGHT * s * 0.86 - UP * 0.50)                 # a stout front edge and a thin blade behind it
        e = W.unit(-UP * 0.86 - RIGHT * s * 0.50)
        r0 = n0 + d * 10.0 + UP * 2.0
        for i in range(9):
            q = (i + 0.5) / 9
            f.plate(r0 + d * 58.0 * q, NEAR, d, (5.4, 4.4, 6.2), "wing")
            deep = 24.0 * math.sin(math.pi * (0.10 + 0.80 * q)) ** 0.8
            for k in range(3):
                f.plate(r0 + d * 58.0 * q + e * (3.6 + deep * (k + 0.5) / 3) + NEAR * 1.4 * (k + 1), NEAR, W.unit(e + d * 0.35), (5.6, 2.0, deep / 3 * 0.92), "wing")
    o = at(-58.0, -62.0)                                         # the burr in the tail
    way = [at(-126.0, -20.0), at(-102.0, -30.0), at(-78.0, -46.0), at(-52.0, -66.0), at(-26.0, -80.0), at(-4.0, -82.0)]
    for i in range(23):
        q = (i + 0.3) / 23 * 5
        j = min(int(q), 4)
        p, v = way[j] * (1 - q + j) + way[j + 1] * (q - j), W.unit(way[j + 1] - way[j])
        rr = float(np.interp(i / 22.0, [0, 0.2, 0.55, 0.85, 1.0], [6.0, 11.0, 17.0, 13.0, 4.0]))
        e = W.unit(np.cross(NEAR, v))
        m = max(6, int(TAU * rr / 7.4))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            u = e * math.cos(a) + NEAR * math.sin(a)
            f.plate(p + u * rr, W.unit(u - v * 0.5), W.unit(v + u * 0.42), (4.8, 2.4, 10.0), "fur")
    b = at(-46.0, -30.0, 4.0)
    shell(f, b, UP, RIGHT, NEAR, 14.0, 14.0, 14.0, 10, 17, "burr", thick=2.6)
    for i in range(34):
        yy = 1.0 - 2.0 * (i + 0.5) / 34
        a = i * 2.39996
        u = RIGHT * math.sqrt(1 - yy * yy) * math.cos(a) + NEAR * math.sqrt(1 - yy * yy) * math.sin(a) + UP * yy
        e = W.unit(np.cross(u, UP + RIGHT * 0.1))
        string(f, [b + u * 14.0, b + u * 23.0, b + u * 24.0 + e * 5.0], [2.6, 2.2, 1.8], 0.7, "hook", step=4.4)
    o = at(62.0, -72.0)                                          # the coconut
    shell(f, o, RIGHT, UP, NEAR, 31.0, 24.0, 24.0, 15, 22, "husk", thick=3.0)
    for k in range(3):
        a = math.radians(66.0 + 24.0 * k)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        r = o + RIGHT * 9.0 + UP * 22.0
        for i in range(6):
            q = (i + 0.5) / 6
            for g in (-1.0, 1.0):
                e = W.unit(np.cross(NEAR, v))
                f.plate(r + v * 44.0 * q + e * 3.4 * g * math.sin(math.pi * (0.15 + 0.85 * q)), W.unit(NEAR + e * 0.4 * g), v, (6.0 * math.sin(math.pi * (0.15 + 0.8 * q)) + 1.4, 2.4, 6.8), "shoot")
    for row in range(3):
        for k in range(14):
            x = 6.0 + 8.6 * k
            z = 34.0 - 34.0 * row
            if row == 1 and 28.0 < x < 96.0:
                continue
            f.plate(at(x, -80.0 + 4.0 * math.sin(k * 0.95 + row), z), W.unit(UP - RIGHT * 0.36 * math.cos(k * 0.95 + row)), RIGHT, (12.0, 3.0, 8.2), "water")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def three_horses():
    """How the horse grew up, in three steps down the page: a beast no bigger than a fox with an arched back and paws of four toes, a leggy one with three toes and a short mane, and a horse, long in the neck, with a mane, a hanging tail and one hoof to each leg, an arrow from each to the next."""
    f = Figure()

    def beast(x, y, s, arch, neck, muzzle, toes, mane):
        """x, y the middle of its back, s its size, arch how the back bends, neck its two far points, muzzle where the nose is."""
        q = lambda a, b, z=0.0: at(x + a * s, y + b * s, z * s)
        body(f, [q(-42, -3), q(-32, 0), q(-8, arch), q(16, 1), q(30, 4)], [k * s for k in (8.0, 15.0, 14.0, 15.4, 11.0)], [k * s for k in (6.0, 11.0, 12.0, 11.0, 8.0)], max(9, int(72 * s / 6.0)), max(11, int(86 * s / 6.4)), "beast", thick=2.8)
        a, b = neck
        body(f, [q(24, 8), q((24 + a) / 2 + 1, (8 + b) / 2 + 1), q(a, b)], [k * s for k in (13.0, 9.0, 7.0)], [k * s for k in (8.0, 6.0, 5.0)], max(4, int(math.hypot(a - 24, b - 8) * s / 6.0)), max(9, int(50 * s / 6.0)), "beast", thick=2.6)
        c, d = muzzle
        e0 = q(a + (c - a) * 0.30, b + (d - b) * 0.30 + 2.6)
        body(f, [q(a - 4, b + 3), q(a + (c - a) * 0.35, b + (d - b) * 0.35), q(a + (c - a) * 0.8, b + (d - b) * 0.8), q(c, d)], [k * s for k in (6.0, 8.0, 5.4, 4.0)], [k * s for k in (4.4, 5.4, 4.0, 3.4)], max(5, int(math.hypot(c - a, d - b) * s / 5.0)), max(9, int(44 * s / 6.0)), "head", thick=2.6,
             skip=lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ UP)) < 3.0)
        for z in (-3.0, 3.0):
            string(f, [q(a - 2, b + 8, z), q(a - 3, b + 17, z)], [max(3.4, 5.0 * s), 2.4], 0.6, "ear", step=4.6)
        for z, sh in ((8.0, 0.0), (-8.0, 7.0)):                  # legs
            for back in (True, False):
                ps = [q(-30 + sh, -8, z), q(-24 + sh, -25, z), q(-36 + sh, -40, z), q(-33 + sh, -58, z)] if back else [q(20 + sh, -9, z), q(19 + sh, -31, z), q(21 + sh, -45, z), q(20 + sh, -58, z)]
                string(f, ps, [max(4.0, k * s) for k in ((15.0, 9.0, 5.4, 5.0) if back else (11.0, 7.0, 5.4, 5.0))], 0.95, "leg", step=5.4)
                foot = ps[-1]
                if toes == 1:
                    for i in range(2):
                        rr = (4.4 + 1.8 * i) * s
                        for k in range(7):
                            u = RIGHT * math.cos(TAU * k / 7) + NEAR * math.sin(TAU * k / 7)
                            f.plate(foot - UP * (3.0 + 4.6 * i) * s + RIGHT * 1.4 * i + u * rr, W.unit(u + UP * 0.4), UP, (TAU * rr / 7 * 0.95, 2.4, 4.4 * s), "hoof")
                else:
                    for k in range(toes):
                        g = k - (toes - 1) / 2.0
                        v = W.unit(-UP * 0.8 + RIGHT * (0.35 + 0.62 * g))
                        L = 9.0 if toes == 4 or k == 1 else 6.0
                        f.plate(foot + v * L * 0.6, NEAR, v, (3.0 if L < 9.0 or toes == 4 else 4.4, 3.0, L), "toe")
        if mane:
            for k in range(9):
                t0 = k / 8.0
                o = q(a - 6 - (a - 24) * 0.96 * t0, b + 8 - (b - 13) * 0.62 * t0)
                f.plate(o, NEAR, W.unit(UP * 0.8 - RIGHT * 0.7), (6.0, 2.4, (9.0 if mane > 1 else 5.0) * s), "mane")
        if mane > 1:
            for z in (-4.0, 0.0, 4.0):
                string(f, [q(-42, 5, z * 0.4), q(-53, 0, z), q(-57, -20, z), q(-54, -42, z * 1.4)], [5.0, 6.4, 6.4, 3.0], 0.7, "tail", step=6.0)
        else:
            string(f, [q(-42, 2), q(-54, -4), q(-61, -17)], [4.6, 3.8, 2.6], 0.9, "tail", step=5.0)
    beast(-6.0, 106.0, 0.62, 9.0, (42.0, 20.0), (66.0, 12.0), 4, 0)
    beast(-4.0, 38.0, 0.86, 3.0, (47.0, 32.0), (73.0, 18.0), 3, 1)
    beast(-4.0, -62.0, 1.16, -2.0, (51.0, 41.0), (77.0, 21.0), 1, 2)
    for x, y0, y1 in ((84.0, 98.0, 72.0), (108.0, 20.0, -14.0)):
        for i in range(4):
            f.plate(at(x, y0 + (y1 + 13.0 - y0) * i / 3), NEAR, UP, (10.0, 4.0, max(3.0, abs(y1 + 13.0 - y0) / 3 * 0.92)), "arrow")
        for k, wide in enumerate((30.0, 23.0, 16.0, 9.0)):
            f.plate(at(x, y1 + 5.0 - 7.4 * k), NEAR, UP, (wide, 4.0, 7.0), "arrow")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourFeet": (four_feet, "four legs with no birds on them: one with skin between its toes, one with four hooks, one long and thin, one clamped to bark",
        "You need not see the bird to know its errand. Each element is its own plant."),
    "HowSeedsGo": (how_seeds_go, "a parachute, a pair of wings, a ball of hooks in a brush, and a boat with a green mast",
        "Not one of them has legs, and all of them have left home. Each element is its own plant."),
    "ThreeHorses": (three_horses, "a small arched thing on many toes, a leggy one on three and a tall one with a mane on one, one under the other",
        "It gave up its fingers one by one for the sake of the road. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
