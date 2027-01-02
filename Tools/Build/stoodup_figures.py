#!/usr/bin/env python3
"""A bear standing up, an elephant drinking, an owl turning its head."""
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
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


def bigger_than_it_looked():
    """How a bear stands up, in three pictures from left to right: walking on all fours with its head low, sat back on its haunches with its front paws off the ground, and upright on its hind legs, twice as tall, with its arms hanging."""
    f = Figure()
    B = -72.0

    def head(x, y, tip, k):
        """A bear's head from the side: round ear, a dished brow and a square muzzle, nodded by tip."""
        side = ((-11, -9), (-13, 0), (-11, 7), (-11, 13), (-5, 14.5), (-2, 10.5), (4, 9), (8, 4), (15.5, 3), (17.5, -2), (15.5, -7), (8, -8.8), (0, -12))
        c, s = math.cos(tip), math.sin(tip)
        shape(f, [(c * a - s * b, s * a + c * b) for a, b in side], x, y, k, "head", deep=6.5, step=4.9)

    def leg(a, mid, foot, w, part="leg", toe=True):
        bar(f, a, mid, w, w * 0.9, part, 6.0)
        bar(f, mid, foot, w * 0.82, w * 0.8, part, 6.0)
        if toe:
            f.plate(foot + at(4.0, -1.0), UP, RIGHT, (w * 0.95, 4.0, w * 1.25), "paw")

    def coat(pts, a, b):
        body(f, [at(*p) for p in pts], a, b, 8, 11, "body", thick=3.0)
    k = 0.95
    X = -72.0                                                            # on all fours, a hump over the shoulders
    for g in (-1.0, 1.0):
        leg(at(X - 14.0, B + 25.0, 8.0 * g), at(X - 18.0 + 2.0 * g, B + 14.0, 8.0 * g), at(X - 17.0 + 4.0 * g, B + 5.0, 8.0 * g), 9.0)
        leg(at(X + 14.0, B + 24.0, 8.0 * g), at(X + 15.0 - 3.0 * g, B + 13.0, 8.0 * g), at(X + 14.0 - 5.0 * g, B + 5.0, 8.0 * g), 8.6)
    head(X + 33.0, B + 28.0, -0.30, 1.0)
    coat(((X - 24.0, B + 27.0), (X - 17.0, B + 30.0), (X - 5.0, B + 31.0), (X + 8.0, B + 33.0), (X + 17.0, B + 32.0), (X + 24.0, B + 29.0)), [7.0, 12.5, 14.0, 15.0, 12.0, 8.0], [6.0, 11.0, 12.5, 12.5, 10.5, 7.0])
    X = 4.0                                                             # sat back
    for g in (-1.0, 1.0):
        leg(at(X - 2.0, B + 13.0, 11.0 * g), at(X + 9.0, B + 14.0, 12.0 * g), at(X + 13.0, B + 5.0, 12.0 * g), 9.6)
        leg(at(X + 8.0, B + 42.0, 10.0 * g), at(X + 16.0, B + 32.0, 11.0 * g), at(X + 21.0 + 2.0 * g, B + 25.0, 11.0 * g), 7.8, toe=False)
    head(X + 15.0, B + 65.0, 0.05, 1.05)
    coat(((X - 11.0, B + 7.0), (X - 8.0, B + 15.0), (X - 4.0, B + 26.0), (X + 1.0, B + 37.0), (X + 5.0, B + 46.0), (X + 9.0, B + 53.0)), [10.0, 16.5, 17.0, 15.4, 13.0, 9.0], [8.0, 13.0, 13.5, 12.5, 10.0, 7.0])
    X = 67.0                                                             # all of it
    for g in (-1.0, 1.0):
        leg(at(X - 2.0 + 3.0 * g, B + 32.0, 8.0 * g), at(X + 3.0 + 6.0 * g, B + 18.0, 8.5 * g), at(X - 1.0 + 8.0 * g, B + 5.0, 8.5 * g), 10.4)
        leg(at(X + 8.0, B + 80.0, 13.0 * g), at(X + 14.0 + 3.0 * g, B + 66.0, 14.0 * g), at(X + 21.0 + 3.0 * g, B + 54.0, 14.0 * g), 8.4, toe=False)
        for j in range(3):
            f.plate(at(X + 25.0 + 3.0 * g, B + 50.0, 14.0 * g + 3.0 * (j - 1)), NEAR, W.unit(at(0.6, -1.0)), (1.9, 1.8, 6.4), "claw")
    head(X + 7.0, B + 109.0, 0.0, 1.15)
    coat(((X - 4.0, B + 31.0), (X - 4.0, B + 40.0), (X - 3.0, B + 53.0), (X - 1.0, B + 67.0), (X + 1.0, B + 80.0), (X + 3.0, B + 91.0), (X + 4.0, B + 97.0)), [10.0, 16.6, 19.0, 18.4, 17.0, 13.6, 9.0], [8.0, 13.0, 14.0, 14.4, 13.4, 10.0, 7.0])
    ground(f, -98.0, 98.0, B, rows=4, deep=26.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def twice_for_a_drink():
    """How an elephant drinks, in two pictures side by side: the trunk hanging straight down into a pool and filling, and the same trunk curled back under with its end in the open mouth, the last drops falling."""
    f = Figure()
    B = -58.0

    def elephant(cx, k, trunk, drops=False):
        P = lambda a, b, z=0.0: at(cx + a * k, B + 40.0 * k + b * k, z)
        side = ((-27, -4), (-26, 6), (-19, 13), (-7, 16), (6, 14), (13, 17), (21, 20), (28, 16), (31, 8), (29, 0), (22, -5), (12, -9), (-8, -11), (-21, -11))
        for g in (-1.0, 1.0):                                            # the ear stands off the shoulder
            for i, (m, x0) in enumerate(((2, 14.0), (4, 18.0), (4, 18.4), (3, 15.6), (2, 12.4))):   # wide above, hanging to a point
                for j in range(m):
                    a, b = x0 - 5.0 * j, 14.0 - 5.6 * i
                    f.plate(P(a, b, (14.0 + 1.9 * j) * g), W.unit(NEAR * g + RIGHT * 0.38), UP, (4.8 * k, 2.8, 5.3 * k), "ear")
            f.plate(P(23.5, 9.0, 12.0 * g), NEAR * g, UP, (3.4, 2.4, 3.0), "eye")
            for x, fx in ((-19.0, -20.0 + 3.0 * g), (7.0, 7.0 - 3.0 * g)):   # four pillars
                for i in range(4):
                    q = (i + 0.5) / 4
                    y0, y1 = -10.0, -38.0
                    for z in (0.0, 6.6):
                        f.plate(P(x + (fx - x) * q, y0 + (y1 - y0) * q, (5.4 + z) * g), NEAR * g, UP, ((10.6 - 1.4 * q) * k, 5.4, 28.0 / 4 * k * 0.92), "leg")
            tusk = [P(25.0, -2.0, 9.0 * g), P(30.0, -7.6, 11.0 * g), P(36.0, -10.4, 12.0 * g), P(43.0, -9.6, 12.0 * g)]
            for a, b in zip(tusk, tusk[1:]):
                f.plate((a + b) / 2, NEAR, W.unit(b - a), (3.2, 3.2, float(np.linalg.norm(b - a)) * 0.93), "tusk")
        pts = [P(*q) for q in trunk]
        n = len(pts) - 1
        for i in range(n):                                               # the trunk, ringed, thinning
            d = pts[i + 1] - pts[i]
            w = (10.6 - 6.0 * (i + 0.5) / n) * k
            f.plate((pts[i] + pts[i + 1]) / 2, NEAR, W.unit(d), (w, max(4.4, w * 0.9), float(np.linalg.norm(d)) * 0.90), "trunk")
        shape(f, [(a, b) for a, b in side], cx, B + 40.0 * k, k, "body", deep=9.0, step=5.6)
        bar(f, P(-28.0, 3.0), P(-32.0, -16.0), 2.4, 2.4, "tail", 5.6)
        f.plate(P(-32.6, -20.0), NEAR, UP, (4.4, 3.4, 6.6), "tail")
        if drops:
            for a, b in ((34.0, -23.0), (30.0, -28.0), (36.0, -30.0), (32.6, -34.6)):
                f.plate(P(a, b), W.unit(NEAR + RIGHT * 0.4), UP, (3.2, 3.2, 4.6), "drop")
    k = 1.12
    elephant(-57.0, k, ((31.0, 10.0), (35.5, 5.0), (38.5, -1.5), (40.0, -8.5), (40.6, -15.5), (40.8, -22.0), (41.0, -28.0), (41.2, -33.0), (41.4, -37.0)))
    elephant(42.0, k, ((31.0, 10.0), (36.0, 6.0), (40.0, 0.5), (42.0, -6.0), (41.6, -12.6), (38.0, -17.6), (32.6, -18.6), (28.6, -15.0), (27.4, -9.4)), True)
    for x in (-10.8,):                                                   # the pool, in rings
        for r in (6.0, 13.0, 20.0):
            m = round(TAU * r * 0.8 / 6.4)
            for i in range(m):
                a = TAU * i / m
                f.plate(at(x + 0.72 * r * math.cos(a), B - 1.0, r * math.sin(a)), UP, W.unit(at(-0.72 * math.sin(a), 0.0, math.cos(a))), (4.2, 2.6, 5.4), "pool")
    n = 27
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        for g in range(4):
            z = 21.0 - 14.0 * g
            if math.hypot((x + 10.8) / 0.72, z) < 25.0:
                continue
            f.plate(at(x, B - 1.6 + 0.8 * math.sin(1.3 * i + 0.8 * g), z), UP, RIGHT, (12.6, 4.0, 194.0 / n * 0.93), "ground")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def all_the_way_round():
    """How an owl looks behind it, in four pictures along one bough: its face to you, turned to the side, turned right round so that you see only the back of its head, and past that, looking at you over the wrong shoulder. The body never moves."""
    f = Figure()
    B = -46.0

    def owl(x, turn):
        k = 1.0
        body(f, [at(x, B + 5.0), at(x, B + 12.0), at(x, B + 22.0), at(x, B + 33.0), at(x, B + 41.0)], [8.0, 14.0, 16.6, 15.0, 10.0], [7.0, 11.0, 13.0, 12.0, 8.0], 6, 11, "body", thick=2.8)
        for g in (-1.0, 1.0):
            for j in range(3):
                f.plate(at(x + 5.6 * g + 2.6 * (j - 1), B + 3.6, 9.0), W.unit(NEAR + UP * 0.4), UP, (2.2, 3.0, 6.0), "claw")
            for i in range(4):                                           # the wings down its sides
                f.plate(at(x + (20.4 - 0.9 * i) * g, B + 33.0 - 7.6 * i, 2.0), W.unit(RIGHT * g + NEAR * 0.5), W.unit(at(-0.12 * g, -1.0)), (8.6 - 1.0 * i, 2.8, 7.2), "wing")
        c = at(x, B + 55.0)
        look = W.unit(NEAR * math.cos(turn) + RIGHT * math.sin(turn))
        s = W.unit(np.cross(UP, look))
        for g in (-1.0, 1.0):                                            # two round discs, two eyes, two tufts
            e = c + look * 13.6 + s * 8.6 * g + UP * 1.0
            f.plate(e + look * 1.0, look, UP, (6.0, 3.6, 6.0), "eye")
            for i in range(9):
                a = TAU * i / 9 if g > 0 else math.pi - TAU * i / 9
                o = s * math.cos(a) + UP * math.sin(a)
                f.plate(e + o * 8.8 - look * 0.10 * 6.9 * max(0.0, float(o @ s) * g) * 4.0, look, W.unit(np.cross(look, o)), (3.0, 2.8, 5.6), "disc")
            t = W.unit(UP + s * 0.55 * g)
            for i in range(2):
                f.plate(c + UP * 14.0 + s * 9.0 * g + look * 2.0 + t * (0.5 + 4.6 * i), look, t, (8.6 - 4.4 * i, 3.0, 4.4), "tuft")
        f.plate(c + look * 17.4 - UP * 5.0, look, UP, (4.4, 5.4, 8.0), "beak")
        shell(f, c, UP, s, look, 14.0, 15.6, 13.0, 6, 13, "head", thick=2.8, skip=lambda q: any(np.linalg.norm(q - (c + look * 11.0 + s * 8.6 * g + UP)) < 9.6 for g in (-1.0, 1.0)))
    for x, turn in ((-67.0, 0.0), (-23.0, 0.5 * math.pi), (23.0, math.pi), (67.0, -0.42 * math.pi)):
        owl(x, turn)
    n = 27                                                               # the bough
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        r = 6.4 + 0.8 * math.sin(1.7 * i)
        for j in range(7):
            a = TAU * (j + 0.5 * (i % 2)) / 7
            o = UP * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(x, B - 5.6 + 1.6 * math.sin(0.35 * i)) + o * r, o, RIGHT, (5.4, 2.8, 194.0 / n * 0.92), "bough")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BiggerThanItLooked": (bigger_than_it_looked, "A bear standing up in three pictures: walking on all fours, sat back on its haunches, and upright with its arms hanging.", "It only wants a better look at you. Each element is its own plant."),
    "TwiceForADrink": (twice_for_a_drink, "An elephant drinking in two pictures: the trunk hanging down into a pool, and the same trunk curled back into its open mouth.", "Every mouthful is carried upstairs. Each element is its own plant."),
    "AllTheWayRound": (all_the_way_round, "An owl turning its head in four pictures along one bough: facing you, side on, quite backwards, and over the other shoulder.", "You may walk behind it if you like. It will not make any difference. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
