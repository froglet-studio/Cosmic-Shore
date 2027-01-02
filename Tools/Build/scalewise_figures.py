#!/usr/bin/env python3
"""Lessons on a wall: four bills, four cactuses, and who is the biggest of all."""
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


def look(f, x, y, z, r):
    """An eye standing in its dark ring, on both sides of a head."""
    for g in (-1.0, 1.0):
        shell(f, at(x, y, z * g), NEAR * g, UP, RIGHT, r, r, r, 3, 8, "eye", thick=2.4)


def four_bills():
    """Four bills and what each is for, heads only: a pelican's with a fish showing dark in its hanging bag, a toucan's as big as the bird and banded, a flamingo's bent in the middle on a neck like an S, and a hummingbird's needle in a trumpet of a flower."""
    f = Figure()
    cut(f, [(-126, 6), (-94, 6), (-101, 26), (-104, 46), (-98, 66), (-84, 80), (-40, 73), (-4, 68), (-3, 78), (-40, 84), (-68, 91), (-78, 103), (-90, 111), (-106, 110), (-120, 98), (-124, 76), (-122, 50), (-125, 28)], "pelican", 9.0, step=4.3, holes=[disc(-95, 95, 9.4)])
    look(f, -95.0, 95.0, 9.0, 3.4)
    cut(f, [(-88, 72), (-40, 66), (-5, 61), (-13, 44), (-28, 28), (-48, 20), (-68, 26), (-82, 46)], "bag", 9.0, step=4.3,
        holes=[disc(-52, 45, 17.0, 9.0), lambda x, y: -40.0 < x < -21.0 and abs(y - 45.0) < 2.4 + max(0.0, x + 36.0) * 0.7])
    cut(f, [(2, 6), (48, 6), (53, 24), (49, 44), (43, 58), (45, 94), (34, 107), (17, 105), (7, 90), (9, 62), (3, 40)], "toucan", 10.0, step=4.4, holes=[disc(27, 87, 12.4), lambda x, y: x > 18.0 and abs(y - 30.0 - (x - 18.0) * 0.25) < 2.4])
    look(f, 27.0, 87.0, 10.0, 5.0)
    hose(f, [at(50.0, 90.0), at(70.0, 94.0), at(90.0, 89.0), at(107.0, 74.0), at(117.0, 52.0)], 11.0, 4.0, 13, "bill", around=12)
    hose(f, [at(50.0, 67.0), at(70.0, 68.0), at(88.0, 62.0), at(102.0, 50.0)], 6.4, 3.0, 10, "bill", around=9)
    hose(f, [at(-104.0, -122.0), at(-74.0, -112.0), at(-62.0, -92.0), at(-78.0, -72.0), at(-104.0, -58.0), at(-112.0, -36.0), at(-98.0, -16.0), at(-78.0, -12.0)], 10.0, 7.6, 34, "neck", around=11)
    cut(f, [(-86, -24), (-84, -8), (-70, 0), (-54, -1), (-40, -9), (-24, -15), (-12, -24), (-14, -36), (-30, -34), (-44, -30), (-60, -30), (-74, -30)], "flamingo", 8.0, step=4.2, holes=[disc(-64, -14, 7.6)])
    look(f, -64.0, -14.0, 8.0, 2.8)
    cut(f, [(-10, -26), (-2, -38), (-2, -58), (-9, -76), (-17, -66), (-20, -50), (-17, -40)], "tip", 6.0, step=4.2)
    cut(f, [(4, -124), (48, -124), (50, -100), (44, -82), (50, -66), (46, -50), (34, -41), (20, -42), (10, -54), (9, -76), (12, -96)], "hummer", 11.0, step=4.2, holes=[disc(34, -57, 8.0), lambda x, y: -92.0 < y < -86.0 and x > 18.0])
    look(f, 34.0, -57.0, 11.0, 3.0)
    string(f, [at(50.0, -58.0), at(76.0, -52.0), at(100.0, -44.0)], [5.0, 3.6, 2.8], 0.95, "needle", step=6.4)
    d = W.unit(at(1.0, 0.24))
    e = W.unit(np.cross(d, NEAR))
    for i in range(6):                                           # the flower
        r = (25.0, 17.0, 12.0, 9.4, 7.4, 5.8)[i]
        n = (15, 13, 10, 8, 7, 6)[i]
        for k in range(n):
            b = TAU * (k + 0.5 * (i % 2)) / n
            u = e * math.cos(b) + NEAR * math.sin(b)
            f.plate(at(88.0, -47.0) + d * (3.0 + 7.4 * i) + u * r, W.unit(u - d * (0.9 if i == 0 else 0.5)), W.unit(d + u * (-1.0 if i == 0 else -0.6)), (TAU * r / n * 0.9, 2.6, 8.4), "flower")
    hose(f, [at(125.0, -38.0), at(126.0, -70.0), at(116.0, -122.0)], 3.4, 3.4, 13, "stalk", around=6)
    lit(f, clear=20.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def four_cacti():
    """Four cactuses standing in a row on a strip of desert: a tall ribbed one with its arms up, a fat ball all pleats and spines with a ring of flowers, one built of flat oval pads standing on each other's rims, and a clump of organ pipes."""
    f = Figure()

    def column(way, r, ribs, part):
        """A pleated stem along way: every other rib stands out, thorns on those."""
        way = [np.asarray(p, float) for p in way]
        leg = [float(np.linalg.norm(b - a)) for a, b in zip(way, way[1:])]
        L = sum(leg)
        n = max(3, int(L / 8.6))
        for i in range(n + 1):
            s, j = L * i / n, 0
            while j < len(leg) - 1 and s > leg[j]:
                s -= leg[j]
                j += 1
            c, d = way[j] + (way[j + 1] - way[j]) * s / leg[j], W.unit(way[j + 1] - way[j])
            e = W.unit(np.cross(d, NEAR))
            q = r * (0.62 if i == n else 0.9 if i == n - 1 else 1.0)
            for k in range(2 * ribs):
                b = TAU * k / (2 * ribs)
                u = e * math.cos(b) + NEAR * math.sin(b)
                f.plate(c + u * q * (1.10 if k % 2 else 0.86), W.unit(u + d * (0.7 if i == n else 0.0)), d, (TAU * q / (2 * ribs) * 0.86, 3.0, L / n * 0.93), part)
                if k % 4 == 1 and i % 2 and i < n:
                    f.plate(c + u * (q * 1.1 + 5.0), NEAR if abs(float(u @ NEAR)) < 0.7 else RIGHT, u, (1.6, 1.6, 7.0), "thorn")
        f.plate(way[-1] + W.unit(way[-1] - way[-2]) * r * 0.45, W.unit(way[-1] - way[-2]), RIGHT, (r * 0.7, 3.0, r * 0.7), part)
    G = -74.0
    for i in range(25):                                          # the ground
        for k in range(5):
            x, z = 10.0 * (i - 12), 10.4 * (k - 2)
            f.plate(at(x, G - 4.0 + 2.6 * math.sin(x * 0.05 + z * 0.1), z), W.unit(UP + RIGHT * 0.12 * math.sin(x * 0.07)), RIGHT, (9.6, 4.0, 9.4), "sand")
    column([at(-88.0, G), at(-88.0, 98.0)], 12.0, 7, "saguaro")
    column([at(-100.0, -10.0), at(-116.0, -6.0), at(-119.0, 12.0), at(-119.0, 50.0)], 7.4, 5, "saguaro")
    column([at(-76.0, 14.0), at(-60.0, 18.0), at(-56.0, 34.0), at(-56.0, 70.0)], 7.4, 5, "saguaro")
    X, R = -26.0, 25.0                                           # the barrel
    for k in range(26):
        b = TAU * k / 26
        u = RIGHT * math.cos(b) + NEAR * math.sin(b)
        for i in range(7):
            t = math.radians(-62.0 + 142.0 * (i + 0.5) / 7)
            q = R * (1.08 if k % 2 else 0.90)
            m = u * math.cos(t) + UP * math.sin(t)
            f.plate(at(X, G + 24.0) + u * q * math.cos(t) + UP * q * 1.12 * math.sin(t), m, W.unit(np.cross(m, np.cross(UP, m))), (max(1.8, TAU * q * math.cos(t) / 26 * 0.86), 3.0, 9.0), "barrel")
            if k % 2 and i < 6 and (i + k // 2) % 2:
                f.plate(at(X, G + 24.0) + u * (q + 5.0) * math.cos(t) + UP * (q * 1.12 + 5.0) * math.sin(t), NEAR if abs(float(m @ NEAR)) < 0.7 else RIGHT, m, (1.7, 1.7, 8.0), "thorn")
    for k in range(9):
        b = TAU * k / 9
        u = RIGHT * math.cos(b) + NEAR * math.sin(b)
        string(f, [at(X, G + 51.0) + u * 8.0, at(X, G + 62.0) + u * 13.0], [4.4, 6.0], 0.7, "flower", step=5.0)

    def pad(x, y, lean, a, b, z=0.0):
        """One flat oval pad, its foot at x, y, leaning by lean degrees; gives back points on its rim."""
        t = math.radians(lean)
        d, s = RIGHT * math.sin(t) + UP * math.cos(t), RIGHT * math.cos(t) - UP * math.sin(t)
        c = at(x, y, z) + d * b
        for i in range(-4, 5):
            for k in range(-5, 6):
                u, v = 5.0 * i, 5.0 * k
                q = (u / a) ** 2 + (v / b) ** 2
                if q > 0.90:
                    continue
                for g in (-1.0, 1.0):
                    f.plate(c + s * u + d * v + NEAR * g * (2.4 + 3.0 * (1.0 - q)), W.unit(NEAR * g + s * u / a * 0.3 + d * v / b * 0.3), d, (4.6, 2.4, 4.6), "pad")
                    if i % 2 == 0 and k % 2 == 0 and q < 0.7:
                        f.plate(c + s * u + d * v + NEAR * g * (9.0 - 2.0 * q), RIGHT, NEAR, (1.6, 1.6, 6.0), "thorn")
        return lambda w: c + (s * math.sin(math.radians(w)) * a + d * math.cos(math.radians(w)) * b) * 0.89
    foot = pad(36.0, G, 0.0, 19.0, 25.0)
    left, right = foot(-38.0), foot(40.0)
    xy = lambda p: (float(p @ RIGHT), float(p @ UP))
    one = pad(*xy(left), -32.0, 15.0, 20.0)
    two = pad(*xy(right), 34.0, 15.0, 20.0)
    three = pad(*xy(one(8.0)), 4.0, 13.0, 17.0)
    four = pad(*xy(two(-14.0)), 2.0, 13.0, 17.0)
    for rim, w in ((three, -30.0), (three, 2.0), (three, 34.0), (four, -30.0), (four, 2.0), (four, 34.0), (two, 62.0), (one, -62.0)):
        p = rim(w)
        shell(f, p + UP * 3.4, UP, RIGHT, NEAR, 5.4, 4.0, 4.0, 3, 7, "fruit", thick=2.4)
    for k, (x, z, high) in enumerate(((84.0, 6.0, 30.0), (97.0, -10.0, 74.0), (99.0, 14.0, 52.0), (112.0, 2.0, 18.0), (74.0, -8.0, 0.0), (121.0, -10.0, 44.0))):
        column([at(98.0 + (x - 98.0) * 0.55, G, z * 0.8), at(x, G + 26.0, z), at(x, high, z)], 6.6, 5, "pipe")
    lit(f, clear=20.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def who_is_biggest():
    """Who is the biggest of all, everyone drawn to one scale over a ruler: a blue whale filling the top, a long-necked dinosaur nearly as long under it, and on the bottom line a great hunting dinosaur, an elephant and a giraffe, all of whom would fit inside the whale."""
    f = Figure()
    cut(f, [(-100, 82), (-62, 79), (-52, 88), (-46, 82), (-14, 96), (36, 103), (78, 101), (104, 91), (108, 80), (98, 68), (66, 58), (30, 57), (-8, 63), (-58, 72), (-98, 76)], "whale", 13.0, step=4.4,
        holes=[disc(82, 79, 4.0), lambda x, y: 30.0 < x < 92.0 and (62.0 < y < 65.5 or 70.5 < y < 74.5), lambda x, y: x > 90.0 and abs(y - 85.0) < 2.3])
    for g in (-1.0, 1.0):
        string(f, [at(-98.0, 79.0, 2.0 * g), at(-108.0, 82.0, 13.0 * g), at(-119.0, 88.0 + 3.0 * g, 24.0 * g)], [9.0, 11.0, 5.0], 0.5, "fluke", step=5.4)
        string(f, [at(38.0, 62.0, 10.0 * g), at(28.0, 46.0, 20.0 * g), at(14.0, 34.0, 25.0 * g)], [10.0, 9.0, 4.0], 0.5, "flipper", step=5.4)
    cut(f, [(-24, -2), (-10, 5), (8, 5), (22, 1), (30, -4), (24, -16), (4, -20), (-14, -18), (-26, -12)], "longneck", 9.0, step=3.8)
    string(f, [at(-24.0, -6.0), at(-48.0, -8.0), at(-74.0, -2.0), at(-104.0, 6.0)], [9.0, 6.4, 4.0, 2.4], 0.95, "tail", step=6.0)
    string(f, [at(27.0, -5.0), at(46.0, 6.0), at(66.0, 18.0), at(84.0, 25.0)], [9.4, 7.0, 5.6, 5.0], 0.95, "neck", step=6.0)
    string(f, [at(84.0, 27.0), at(94.0, 25.0), at(99.0, 22.0)], [7.0, 6.4, 4.4], 0.9, "head", step=4.8)
    for x in (-20.0, 16.0):
        for g in (-1.0, 1.0):
            string(f, [at(x + 3.0 * g, -14.0, 7.0 * g), at(x + 5.0 * g, -33.0, 7.0 * g)], [8.0, 6.6], 0.95, "leg", step=5.6)
    cut(f, [(-116, -58), (-94, -64), (-78, -62), (-62, -56), (-54, -47), (-48, -39), (-36, -35), (-20, -37), (-10, -42), (-10, -47), (-36, -47), (-36, -53), (-14, -56), (-17, -61), (-38, -61), (-46, -66), (-52, -76), (-64, -80), (-78, -76), (-94, -72)], "hunter", 7.0, step=3.4, holes=[disc(-37, -42, 2.6)])
    for g in (-1.0, 1.0):
        string(f, [at(-66.0, -72.0, 5.0 * g), at(-58.0 + 6.0 * g, -84.0, 6.0 * g), at(-66.0 + 6.0 * g, -94.0, 6.0 * g), at(-60.0 + 6.0 * g, -103.0, 6.0 * g), at(-52.0 + 6.0 * g, -104.0, 6.0 * g)], [11.0, 8.0, 4.4, 4.0, 4.0], 0.9, "leg", step=4.8)
        string(f, [at(-49.0, -66.0, 5.0 * g), at(-44.0, -71.0, 6.0 * g)], [2.6, 2.0], 0.9, "arm", step=4.0)
    cut(f, [(2, -78), (6, -68), (18, -64), (30, -66), (38, -62), (48, -64), (53, -72), (52, -82), (44, -86), (36, -87), (8, -87), (2, -86)], "elephant", 8.0, step=3.4, holes=[disc(46, -70, 2.2)])
    string(f, [at(52.0, -76.0), at(59.0, -87.0), at(61.0, -98.0), at(67.0, -99.0)], [6.0, 5.0, 3.8, 3.0], 0.95, "trunk", step=4.6)
    for g in (-1.0, 1.0):
        string(f, [at(50.0, -83.0, 4.0 * g), at(62.0, -84.0, 7.0 * g), at(67.0, -78.0, 7.0 * g)], [2.6, 2.4, 1.8], 0.95, "tusk", step=4.6)
        string(f, [at(38.0, -66.0, 9.0 * g), at(33.0, -76.0, 12.0 * g), at(35.0, -84.0, 11.0 * g)], [11.0, 12.0, 5.0], 0.3, "ear", step=4.6)
        for x in (8.0, 36.0):
            string(f, [at(x + 2.4 * g, -84.0, 5.0 * g), at(x + 2.4 * g, -104.0, 5.0 * g)], [7.0, 6.4], 0.95, "leg", step=4.8)
    cut(f, [(80, -82), (84, -75), (96, -72), (100, -76), (98, -85), (84, -86)], "giraffe", 5.0, step=3.2)
    string(f, [at(97.0, -77.0), at(104.0, -62.0), at(108.0, -50.0)], [6.4, 4.6, 4.0], 0.95, "neck", step=4.4)
    string(f, [at(107.0, -48.0), at(117.0, -51.0)], [5.4, 3.6], 0.9, "head", step=4.0)
    for g in (-1.0, 1.0):
        string(f, [at(106.0, -45.0, 2.4 * g), at(105.0, -39.0, 2.6 * g)], [1.8, 1.8], 0.9, "horn", step=4.0)
        for x in (84.0, 97.0):
            string(f, [at(x + 1.6 * g, -84.0, 3.4 * g), at(x + 1.6 * g, -104.0, 3.4 * g)], [3.6, 2.8], 0.95, "leg", step=4.8)
    for i in range(31):                                          # the ruler, a stroke to every step and a long one at every fifth
        x = 7.8 * (i - 15)
        f.plate(at(x, -110.0), UP, RIGHT, (12.0, 4.0, 7.4), "ruler")
        f.plate(at(x, -115.0 - (4.0 if i % 5 == 0 else 1.0), 5.0), NEAR, UP, (2.2, 2.2, 14.0 if i % 5 == 0 else 7.0), "ruler")
    lit(f, clear=16.0, far=175.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourBills": (four_bills, "Four bills and their work: a pelican's bag with a fish in it, a toucan's banded one, a flamingo's bent one, a hummingbird's needle in a flower", "A net, a pair of tongs, a sieve and a straw, and nobody here owns a drawer. Each element is its own plant."),
    "FourCacti": (four_cacti, "Four cactuses on a strip of desert: a saguaro, a barrel, a prickly pear and an organ pipe", "It rained here once. Everyone standing in this row is still talking about it. Each element is its own plant."),
    "WhoIsBiggest": (who_is_biggest, "A blue whale, a long-necked dinosaur, a tyrannosaur, an elephant and a giraffe, all to one scale over a ruler", "The largest there has ever been is alive today, and has never once stepped on anybody. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
