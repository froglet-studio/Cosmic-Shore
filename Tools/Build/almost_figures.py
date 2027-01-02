#!/usr/bin/env python3
"""Lessons on a wall: a dandelion's life, the eight worlds in order, four toadstools."""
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


def dandelion_ages():
    """The ages of a dandelion in a ring: a flat star of toothed leaves with a bud, the open flower on its hollow stem, the same head shut again with a tuft at its top, the round clock of parachutes, and one seed away on the wind, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    c.ring((69.0, -3.0, -75.0, -147.0, 141.0), 28.0, R=84.0)
    X, Y, N = c.at, c.V, c.N
    spot = lambda a, r=104.0: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    x, y = spot(162.0)                                           # the leaves
    for k in range(7):
        a = math.radians(14.0 + 360.0 / 7 * k)
        v = RIGHT * math.cos(a) + Y * math.sin(a)
        e = W.unit(np.cross(N, v))
        for i in range(6):                                       # a blade cut into teeth that point back
            w = (4.4, 7.0, 5.0, 9.6, 6.4, 7.0)[i]
            for g in (-1.0, 1.0):
                f.plate(X(x, y, 1.0 + 0.10 * (i - 2) ** 2 * 6) + v * (10.0 + 5.8 * i) + e * g * w * 0.5, W.unit(N + e * 0.2 * g), W.unit(v), (w * 0.92, 3.0, 5.6 if i < 5 else 7.0), "leaf")
    shell(f, X(x, y, 10.0), N, RIGHT, Y, 9.0, 7.4, 7.4, 4, 9, "bud", thick=2.8)

    def stem(px, py, foot, bend=0.0):
        hose(f, [X(px, py - 5.0), X(px + bend, py - 0.5 * foot), X(px + bend * 0.4, py - foot)], 3.4, 3.4, max(4, int(foot / 6.4)), "stem", around=6)
    x, y = spot(90.0)                                            # the flower
    face = W.unit(N * 0.94 + Y * 0.34)
    e = W.unit(np.cross(face, RIGHT))
    for ring, (r, L, m, lift) in enumerate(((24.0, 17.0, 26, 0.0), (17.0, 14.0, 20, 4.0), (10.6, 10.0, 13, 8.0), (5.0, 7.0, 7, 11.0))):
        for k in range(m):
            b = TAU * (k + 0.5 * (ring % 2)) / m
            u = RIGHT * math.cos(b) + e * math.sin(b)
            f.plate(X(x, y) + u * r + face * lift, W.unit(face - u * 0.25), W.unit(u + face * 0.25), (TAU * r / m * 0.80, 2.6, L), "petal")
    stem(x, y - 3.0, 38.0, 4.0)
    x, y = spot(18.0)                                            # shut again
    for i in range(6):
        q = (i + 0.5) / 6
        r = (8.0, 11.0, 11.4, 10.0, 7.4, 5.4)[i]
        m = max(6, int(TAU * r / 6.6))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(b) + N * math.sin(b)
            f.plate(X(x, y + 34.0 * q) + u * r, u, Y, (TAU * r / m * 0.86, 3.0, 5.6), "sheath")
    for k in range(9):
        b = TAU * k / 9
        u = RIGHT * math.cos(b) + N * math.sin(b)
        f.plate(X(x, y + 42.0) + u * 4.0, u, W.unit(Y + u * 0.35), (2.4, 2.2, 13.0), "tuft")
        string(f, [X(x, y + 3.0) + u * 9.0, X(x, y - 5.0) + u * 15.0, X(x, y - 14.0) + u * 15.0], [4.0, 3.4, 2.4], 0.8, "bract", step=5.4)
    stem(x, y, 44.0, 5.0)
    x, y = spot(-54.0)                                           # the clock
    m = 74
    for k in range(m):
        h = 1.0 - 2.0 * (k + 0.5) / m
        b = k * math.pi * (3.0 - math.sqrt(5.0))
        u = (RIGHT * math.cos(b) + N * math.sin(b)) * math.sqrt(1.0 - h * h) + Y * h
        if h < -0.93:
            continue
        s = W.unit(np.cross(u, RIGHT + N * 0.3))
        w = np.cross(u, s)
        f.plate(X(x, y) + u * 17.5, s, u, (1.6, 1.6, 15.0), "thread")
        for v in (s, w):
            f.plate(X(x, y) + u * (26.4 + (0.0 if v is s else 1.6)), u, v, (1.7, 1.5, 8.4), "down")
    shell(f, X(x, y), Y, RIGHT, N, 5.0, 5.0, 5.0, 3, 7, "heart", thick=2.4)
    stem(x, y - 4.0, 42.0, -4.0)
    x, y = spot(-126.0)                                          # one of them, big and gone
    d = W.unit(Y + RIGHT * -0.42)
    e = W.unit(np.cross(d, N))
    o = X(x + 12.0, y - 26.0)
    shell(f, o, d, e, N, 10.0, 4.4, 4.4, 5, 7, "seed", thick=2.6)
    string(f, [o + d * 11.0, o + d * 34.0], [2.4, 2.2], 0.95, "thread", step=6.0)
    for k in range(15):
        b = TAU * k / 15
        u = e * math.cos(b) + N * math.sin(b)
        string(f, [o + d * 35.0 + u * 2.4, o + d * 43.0 + u * 13.0, o + d * 47.0 + u * 26.0], [2.4, 2.2, 1.8], 0.8, "down", step=6.4)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def eight_worlds():
    """The eight worlds in their order from the sun, whose bright edge is a wall on the left: four small ones, the giant with its belts and its one great storm, the one with the wide tipped ring, and two plain middling ones."""
    f = Figure()
    for i in range(-9, 10):                                      # the sun's edge
        a = math.radians(5.6 * i)
        for j in range(4):
            b = math.radians(-24.0 + 16.0 * j)
            u = RIGHT * math.cos(a) * math.cos(b) + UP * math.sin(a) + NEAR * math.cos(a) * math.sin(b)
            f.plate(at(-222.0, 0.0) + u * 104.0, u, W.unit(UP - u * float(u @ UP)), (24.0 * math.cos(a) + 2.0, 3.6, 9.4), "sun")
        if i % 3 == 0:
            u = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(-222.0, 0.0) + u * 111.0, NEAR, u, (4.4, 3.0, 8.0), "flame")

    def world(x, r, part, bands=None, tile=5.4, hole=None, lean=0.0):
        ax = W.unit(UP + RIGHT * math.tan(math.radians(lean)))
        e = W.unit(np.cross(ax, NEAR))
        n = max(4, int(math.pi * r / tile))
        for i in range(n):
            t = math.pi * (i + 0.5) / n
            q = r * (bands[i % len(bands)] if bands else 1.0)
            m = max(4, int(TAU * q * math.sin(t) / (tile * 1.25)))
            for k in range(m):
                b = TAU * (k + 0.5 * (i % 2)) / m
                u = (e * math.cos(b) + NEAR * math.sin(b)) * math.sin(t) + ax * math.cos(t)
                if hole and hole(u):
                    continue
                f.plate(at(x, 0.0) + u * q, u, W.unit(np.cross(u, np.cross(ax, u))), (TAU * q * math.sin(t) / m * 0.9, 2.8, math.pi * r / n * 0.9), part)
        return ax, e
    world(-95.0, 5.4, "first", tile=4.4)
    world(-78.0, 8.0, "second", tile=4.8)
    ax, e = world(-57.0, 9.0, "third", tile=4.8, lean=-23.0)
    shell(f, at(-64.0, 16.5, 4.0), RIGHT, UP, NEAR, 3.2, 3.2, 3.2, 3, 6, "moon", thick=2.0)
    world(-38.0, 6.6, "fourth", tile=4.4)
    storm = W.unit(NEAR * 0.86 + RIGHT * 0.36 - UP * 0.36)
    side = W.unit(np.cross(UP, storm))
    ring = lambda u: ((float(u @ side) / 0.30) ** 2 + (float((u - storm) @ UP) / 0.17) ** 2 < 1.0) and float(u @ storm) > 0.5
    world(0.0, 27.0, "giant", bands=(1.0, 1.0, 1.09), tile=5.6, hole=ring)
    for k in range(12):
        b = TAU * k / 12
        up = np.cross(storm, side)
        p = W.unit(storm + side * 0.30 * math.cos(b) + up * 0.18 * math.sin(b))
        f.plate(p * 30.0, p, W.unit(-side * 0.30 * math.sin(b) + up * 0.18 * math.cos(b)), (2.8, 3.0, 4.2), "storm")
    ax, e = world(68.0, 18.0, "ringed", bands=(1.0, 1.0, 1.06), tile=5.4, lean=-22.0)
    n2 = W.unit(ax * 0.92 + NEAR * 0.40)
    e2 = W.unit(np.cross(n2, NEAR))
    e3 = np.cross(n2, e2)
    for r, wide in ((25.0, 5.4), (32.0, 5.4), (39.0, 3.4)):
        m = int(TAU * r / 7.4)
        for k in range(m):
            b = TAU * k / m
            u = e2 * math.cos(b) + e3 * math.sin(b)
            f.plate(at(68.0, 0.0) + u * r, n2, W.unit(np.cross(n2, u)), (wide, 2.4, TAU * r / m * 0.93), "ring")
    world(121.0, 12.4, "seventh", tile=5.4, lean=80.0)
    world(151.0, 12.0, "eighth", tile=5.4)
    lit(f, clear=20.0, far=175.0)
    return f.finish(38.0, heart=ROOM)


def four_mushrooms():
    """Four toadstools and no two alike: a spotted umbrella with a skirt round its stem, a morel all pits and walls, a chanterelle like a trumpet with ribs running down it, and an earthstar, a ball sat in the middle of its own peeled-back skin."""
    f = Figure()

    def turned(x, y0, line, part, thick=3.0, tile=6.4, skip=None):
        """A solid turned about the upright: line is (how high, how wide)."""
        for i, ((a, r), (b, s)) in enumerate(zip(line, line[1:])):
            q = (r + s) / 2
            n = max(5, int(TAU * q / tile))
            for k in range(n):
                if skip and skip(i, k):
                    continue
                t = TAU * (k + 0.5 * (i % 2)) / n
                u = RIGHT * math.cos(t) + NEAR * math.sin(t)
                p, w = at(x, y0 + a) + u * r, at(x, y0 + b) + u * s
                d = W.unit(w - p)
                f.plate((p + w) / 2, W.unit(np.cross(d, np.cross(u, d))), d, (TAU * q / n * 0.9, thick, float(np.linalg.norm(w - p)) * 0.92), part)

    def turf(x, y):
        for i in range(-3, 4):
            for k in range(-2, 3):
                if (i / 3.6) ** 2 + (k / 2.6) ** 2 < 1.0:
                    f.plate(at(x + 9.4 * i, y - 1.2 * (i * i * 0.4 + k * k), 9.4 * k), W.unit(UP + RIGHT * 0.06 * i + NEAR * 0.06 * k), RIGHT, (8.8, 3.6, 8.8), "ground")
    X, Y = -62.0, 10.0                                           # the spotted one
    turf(X, Y)
    turned(X, Y, [(3, 11.0), (10, 10.6), (17, 8.0), (27, 7.0), (37, 6.6), (47, 6.6), (57, 6.6)], "stem")
    turned(X, Y, [(47, 7.0), (43, 13.0), (37, 17.0)], "skirt", tile=5.4)
    cap = [(54, 45.0), (61, 45.6), (70, 41.0), (79, 33.0), (86, 23.0), (90, 12.0), (92, 2.6)]
    turned(X, Y, cap, "cap", tile=7.0)
    for k in range(26):                                          # gills
        b = TAU * k / 26
        u = RIGHT * math.cos(b) + NEAR * math.sin(b)
        for i in range(3):
            f.plate(at(X, Y + 55.0) + u * (14.0 + 10.6 * i), np.cross(UP, u), u, (6.0, 1.8, 9.8), "gill")
    for i, (q, m) in enumerate(((0.9, 9), (2.1, 8), (3.3, 6), (4.6, 3))):
        h, r = (float(np.interp(q, range(7), [p[j] for p in cap])) for j in (0, 1))
        h2, r2 = (float(np.interp(q + 0.2, range(7), [p[j] for p in cap])) for j in (0, 1))
        for k in range(m):
            b = TAU * (k + 0.37 * i) / m
            u = RIGHT * math.cos(b) + NEAR * math.sin(b)
            m2 = W.unit(u * (h2 - h) + UP * (r - r2))
            f.plate(at(X, Y + h) + u * r + m2 * 4.0, m2, np.cross(UP, u), (7.6, 4.4, 7.6), "spot")
    X, Y = 62.0, 10.0                                            # the morel
    turf(X, Y)
    turned(X, Y, [(3, 14.0), (11, 13.0), (20, 12.4), (29, 12.4), (37, 13.4)], "stem")
    egg = lambda q: 27.0 * math.sin(math.pi * (0.13 + 0.85 * q) ** 0.78) + 1.0
    rows, high = 7, 74.0
    for i in range(rows + 1):                                    # walls round its pits
        q = i / rows
        r = egg(q)
        m = max(5, int(TAU * r / 6.4))
        for k in range(m):
            b = TAU * k / m
            u = RIGHT * math.cos(b) + NEAR * math.sin(b)
            f.plate(at(X, Y + 36.0 + high * q) + u * r, UP, np.cross(UP, u), (8.0, 2.8, TAU * r / m * 0.92), "wall")
    for i in range(rows):
        q = (i + 0.5) / rows
        r = egg(q)
        m = max(4, int(TAU * r / 14.0))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(b) + NEAR * math.sin(b)
            f.plate(at(X, Y + 36.0 + high * q) + u * r, np.cross(UP, u), W.unit(UP + u * (egg(q + 0.05) - egg(q - 0.05)) / (0.1 * high)), (8.0, 2.8, high / rows * 0.80), "wall")
    X, Y = -62.0, -100.0                                         # the trumpet
    turf(X, Y)
    horn = lambda q, b: 6.4 + 5.0 * q + 36.0 * max(0.0, q - 0.30) ** 1.7 * (1.0 + 0.16 * math.sin(5 * b)) * 1.6
    for k in range(22):
        b = TAU * k / 22
        u = RIGHT * math.cos(b) + NEAR * math.sin(b)
        way = [at(X, Y + 3.0 + 80.0 * q - 13.0 * max(0.0, q - 0.80) * 5 * (0.6 + 0.5 * math.sin(5 * b)) * q) + u * horn(q, b) for q in (0.0, 0.14, 0.28, 0.42, 0.56, 0.70, 0.84, 0.97)]
        for i, (p, w) in enumerate(zip(way, way[1:])):
            if i < 3 and k % 2:
                continue
            d = W.unit(w - p)
            rad = W.unit(np.cross(d, np.cross(u, d)))
            r = horn((i + 0.5) / 7, b)
            f.plate((p + w) / 2 + rad * (2.4 if k % 2 == 0 else 0.0), rad, d, (TAU * r / 22 * (0.9 if i >= 3 else 1.7), 3.4 if k % 2 == 0 else 2.4, float(np.linalg.norm(w - p)) * 0.94), "trumpet")
    X, Y = 62.0, -84.0                                           # the star
    turf(X, Y - 8.0)
    for k in range(7):
        b = TAU * (k + 0.25) / 7
        u = RIGHT * math.cos(b) + NEAR * math.sin(b)
        s = np.cross(UP, u)
        way = [at(X, Y + 14.0) + u * 13.0, at(X, Y + 15.0) + u * 25.0, at(X, Y + 9.0) + u * 38.0, at(X, Y - 3.0) + u * 48.0]
        for i, (p, w) in enumerate(zip(way, way[1:])):
            d = W.unit(w - p)
            wide = (12.0, 11.0, 6.0)[i]
            for g in (-1.0, 1.0):
                f.plate((p + w) / 2 + s * g * wide * 0.5, W.unit(np.cross(s, d) + s * g * 0.12), d, (wide * 0.9, 3.4, float(np.linalg.norm(w - p)) * 0.92), "arm")
    shell(f, at(X, Y + 34.0), UP, RIGHT, NEAR, 22.0, 23.0, 23.0, 8, 19, "ball", thick=3.0)
    for k in range(7):
        b = TAU * k / 7
        u = RIGHT * math.cos(b) + NEAR * math.sin(b)
        f.plate(at(X, Y + 60.0) + u * 3.6, u, W.unit(UP - u * 0.3), (3.0, 2.6, 9.0), "beak")
    lit(f, clear=18.0, far=175.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DandelionAges": (dandelion_ages, "The ages of a dandelion in a ring: leaves and a bud, the flower, the head shut again, the clock, and a seed away on the wind", "Pulled up, mown down, wished upon and blown away, and here it is again by Thursday. Each element is its own plant."),
    "EightWorlds": (eight_worlds, "The eight worlds in their order from the edge of the sun, the fifth with its storm, the sixth with its ring", "Eight in a line, for once, and not one of them will hold still for it. Each element is its own plant."),
    "FourMushrooms": (four_mushrooms, "Four toadstools: a spotted umbrella, a morel, a chanterelle and an earthstar", "One for the rain, one for the pan, one for the band and one that fell. Do ask which. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
