#!/usr/bin/env python3
"""Lessons on a wall: four dinosaurs, why there is a summer, and a kitchen row from below."""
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


def four_dinosaurs():
    """Four dinosaurs, each known by what it carries: plates down the back and spikes on the tail, a frill and three horns, a tall sail over a crocodile's jaws, and a long hollow crest swept back from a duck's bill."""
    f = Figure()

    def beast(X, Y, side, part, hips, deep=9.0, holes=()):
        cut(f, [(X + x, Y + y) for x, y in side], part, deep, step=4.2, holes=[(lambda x, y, h=h: h(x - X, y - Y)) for h in holes])
        for pts, w, z in hips:
            for g in (-1.0, 1.0):
                string(f, [at(X + x + 3.0 * g, Y + y, (z + 0.6 * k) * g) for k, (x, y) in enumerate(pts)], w, 0.95, "leg", step=5.4)
    X, Y = -62.0, 60.0                                           # the plated one
    beast(X, Y, [(-58, -10), (-38, 2), (-20, 18), (-2, 22), (16, 15), (30, 2), (42, -7), (57, -10), (60, -17), (44, -21), (30, -17), (20, -19), (-20, -15), (-36, -11)], "plated",
          [([(-18, -10), (-14, -24), (-18, -40), (-12, -42)], [13.0, 9.0, 7.0, 7.0], 7.0), ([(18, -14), (20, -26), (18, -41)], [8.0, 6.4, 6.0], 6.0)], holes=[disc(50, -13, 2.6)])
    for k, (x, y, s, lean) in enumerate(((-46, -2, 7, -30), (-34, 7, 11, -24), (-21, 19, 15, -14), (-5, 25, 17, -3), (11, 20, 14, 12), (24, 9, 10, 26), (35, 0, 7, 32))):
        d = W.unit(UP + RIGHT * math.tan(math.radians(lean)))
        z = 5.0 if k % 2 else -5.0
        for q, w in ((0.16, 0.50), (0.48, 0.80), (0.80, 0.92), (1.12, 0.66), (1.44, 0.34)):
            f.plate(at(X + x, Y + y, z) + d * s * q, NEAR, d, (s * w, 3.0, s * 0.31), "plate")
    for x, y, g in ((-54, -4, 1.0), (-54, -4, -1.0), (-47, 0, 1.0), (-47, 0, -1.0)):
        string(f, [at(X + x, Y + y, 4.0 * g), at(X + x - 11.0, Y + y + 9.0, 15.0 * g)], [3.4, 1.6], 0.95, "spike", step=5.0)
    X, Y = 60.0, 60.0                                            # three horns
    beast(X, Y, [(-58, -14), (-42, 4), (-22, 15), (-4, 15), (8, 8), (10, -14), (-6, -20), (-30, -17), (-46, -13)], "horned",
          [([(-26, -12), (-21, -26), (-26, -41)], [13.0, 9.0, 7.6], 8.0), ([(0, -13), (2, -27), (0, -41)], [10.0, 8.0, 7.6], 8.0)], 12.0)
    for ring, r in enumerate((13.0, 20.0, 27.0)):                # its frill, a leaning dish
        n = (9, 14, 18)[ring]
        ax = W.unit(RIGHT * 0.66 + NEAR * 0.42 - UP * 0.30)
        e = W.unit(np.cross(ax, NEAR))
        for k in range(n):
            b = TAU * k / n
            u = e * math.cos(b) + NEAR * math.sin(b)
            if float(u @ UP) < -0.45:
                continue
            f.plate(at(X + 16.0, Y + 6.0) + u * r - ax * r * 0.28, W.unit(ax + u * 0.3), W.unit(np.cross(ax, u)), (6.6, 3.0, TAU * r / n * 0.92), "frill")
    cut(f, [(X + x, Y + y) for x, y in ((18, 12), (32, 9), (46, -2), (58, -14), (58, -26), (50, -22), (34, -18), (20, -12))], "face", 10.0, step=4.2, holes=[disc(X + 32, Y - 1, 3.4)])
    for g in (-1.0, 1.0):
        string(f, [at(X + 30.0, Y + 11.0, 8.0 * g), at(X + 40.0, Y + 25.0, 13.0 * g), at(X + 56.0, Y + 35.0, 16.0 * g)], [6.0, 4.4, 2.0], 0.95, "horn", step=5.6)
    string(f, [at(X + 50.0, Y - 1.0), at(X + 57.0, Y + 11.0)], [5.0, 2.4], 0.95, "horn", step=5.4)
    X, Y = -62.0, -54.0                                          # the sail
    beast(X, Y, [(-62, 2), (-40, 1), (-18, 3), (12, 2), (22, 10), (30, 20), (40, 22), (62, 13), (62, 9), (40, 11), (40, 7), (60, 4), (58, 0), (38, 1), (30, -4), (14, -15), (-8, -18), (-30, -9)], "sailed",
          [([(-12, -10), (-4, -24), (-13, -36), (-8, -45), (0, -46)], [13.0, 9.0, 5.4, 5.0, 5.0], 7.0), ([(16, -10), (20, -21), (28, -27)], [5.0, 3.6, 3.0], 7.0)], holes=[disc(36, 16, 2.8)])
    for k in range(11):
        x = -33.0 + 5.4 * k
        high = 42.0 * math.sin(math.pi * (k + 1.1) / 12.4) ** 0.7
        m = max(1, int(high / 7.0))
        for i in range(m):
            f.plate(at(X + x + 0.02 * x * i, Y + 5.0 + high * (i + 0.5) / m), NEAR, UP, (4.2, 2.6, high / m * 0.94), "sail")
    X, Y = 60.0, -56.0                                           # the crest
    beast(X, Y, [(-60, 2), (-34, 3), (-12, 12), (6, 14), (18, 22), (24, 33), (34, 37), (46, 28), (56, 26), (56, 20), (40, 19), (32, 14), (28, 2), (18, -10), (4, -17), (-14, -17), (-34, -8)], "crested",
          [([(-8, -8), (0, -22), (-9, -34), (-4, -43), (4, -44)], [14.0, 9.0, 6.0, 5.4, 5.4], 7.0), ([(18, -4), (22, -18), (20, -34)], [6.0, 4.4, 4.0], 7.0)], 10.0, holes=[disc(34, 29, 2.8)])
    string(f, [at(X + 38.0, Y + 37.0), at(X + 24.0, Y + 43.0), at(X + 8.0, Y + 48.0), at(X - 10.0, Y + 51.0)], [10.0, 10.0, 8.6, 6.0], 0.95, "crest", step=5.4)
    lit(f, clear=18.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def tilted_year():
    """Why there is a summer: a sun with short flames, and one small world drawn four times on its ring about it, always leaning the same way, its day side tiled and its night side only thin lines, a rod through its poles and arrows along the way."""
    f = Figure()
    for i in range(7):                                           # the sun
        t = math.pi * (i + 0.5) / 7
        n = max(5, int(TAU * 23.0 * math.sin(t) / 9.4))
        for k in range(n):
            b = TAU * (k + 0.5 * (i % 2)) / n
            u = (RIGHT * math.cos(b) + NEAR * math.sin(b)) * math.sin(t) + UP * math.cos(t)
            f.plate(u * 25.0, u, W.unit(np.cross(u, np.cross(UP, u))), (TAU * 25.0 * math.sin(t) / n * 0.88, 3.4, 9.4), "sun")
    for k in range(12):
        b = TAU * k / 12
        u = RIGHT * math.cos(b) + UP * math.sin(b)
        f.plate(u * (36.0 + 2.6 * (k % 2)), NEAR, u, (6.0, 3.4, 9.0), "flame")
        f.plate(u * (44.0 + 5.0 * (k % 2)), NEAR, u, (3.0, 3.0, 7.0), "flame")
    deep = W.unit(NEAR * 0.72 - UP * 0.69)
    A, B = 98.0, 92.0
    way = lambda a: RIGHT * A * math.cos(a) + deep * B * math.sin(a)
    axis = W.unit(UP * math.cos(math.radians(23.5)) + RIGHT * math.sin(math.radians(23.5)))
    e1 = W.unit(np.cross(axis, NEAR))
    e2 = np.cross(axis, e1)
    R = 21.0
    for n in range(4):
        c = way(TAU * n / 4)
        sun = W.unit(-c)
        for i in range(9):
            t = math.pi * (i + 0.5) / 9
            m = max(4, int(TAU * R * math.sin(t) / 6.8))
            for k in range(m):
                b = TAU * (k + 0.5 * (i % 2)) / m
                u = (e1 * math.cos(b) + e2 * math.sin(b)) * math.sin(t) + axis * math.cos(t)
                day = float(u @ sun) > -0.02
                w = TAU * R * math.sin(t) / m
                if day:
                    f.plate(c + u * R, u, W.unit(np.cross(axis, u)), (6.6, 3.2, w * 0.92), "day")
                else:
                    f.plate(c + u * R, u, W.unit(np.cross(axis, u)), (1.7, 1.7, w * 0.92), "night")
        for k in range(22):                                      # its middle line, just proud of the day
            b = TAU * k / 22
            u = e1 * math.cos(b) + e2 * math.sin(b)
            if float(u @ sun) > 0.0:
                f.plate(c + u * (R + 2.6), u, W.unit(np.cross(axis, u)), (2.6, 2.2, TAU * (R + 2.6) / 22 * 0.9), "middle")
        for g in (-1.0, 1.0):
            string(f, [c + axis * (R + 2.0) * g, c + axis * (R + 21.0) * g], [3.4, 2.8], 0.95, "rod", step=6.4)
        for k in range(11):                                      # the ring between two of them
            a = TAU / 4 * (n + 0.215 + 0.57 * (k + 0.5) / 11)
            p, q = way(a - 0.04), way(a + 0.04)
            d = W.unit(q - p)
            up = W.unit(np.cross(RIGHT, deep))
            if k < 9:
                f.plate((p + q) / 2, up, d, (4.0, 3.0, 7.4), "ring")
            else:
                s = W.unit(np.cross(up, d))
                if k == 9:
                    f.plate((p + q) / 2, up, d, (4.0, 3.0, 7.4), "ring")
                    continue
                for g in (-1.0, 1.0):                            # two barbs swept back from the tip
                    for j in range(2):
                        v = W.unit(s * g - d * 0.9)
                        f.plate(q + v * (4.6 + 6.6 * j), up, v, (4.4, 3.0, 6.2), "arrow")
    lit(f, clear=18.0, far=165.0)
    return f.finish(38.0, heart=8.0)


def under_the_row():
    """A kitchen row seen from the worm's side: a thin line of soil, the leaves over it, and hanging under it what each was hiding, a carrot's long taper, a round beetroot with a whip of a tail, a potato's lumps on strings, and an onion with a beard of roots."""
    f = Figure()
    G = 18.0
    for i in range(26):
        for k in range(4):
            x, z = 9.6 * (i - 12.5), 9.6 * (k - 1.5)
            f.plate(at(x, G + 2.4 * math.sin(x * 0.09 + k), z), W.unit(UP + RIGHT * 0.2 * math.sin(x * 0.11 + k)), RIGHT, (8.8, 4.6, 8.8), "soil")

    def turned(x, y0, line, part, thick=3.0):
        """A solid turned about the upright: line is (how far down, how wide)."""
        for (a, r), (b, s) in zip(line, line[1:]):
            q = (r + s) / 2
            n = max(5, int(TAU * q / 6.0))
            for k in range(n):
                t = TAU * (k + 0.5 * (int(a) % 2)) / n
                u = RIGHT * math.cos(t) + NEAR * math.sin(t)
                p, w = at(x, y0 - a) + u * r, at(x, y0 - b) + u * s
                d = W.unit(w - p)
                f.plate((p + w) / 2, W.unit(np.cross(d, np.cross(u, d))), d, (TAU * q / n * 0.9, thick, float(np.linalg.norm(w - p)) * 0.92), part)
    x = -98.0                                                    # the carrot
    turned(x, G - 5.0, [(0, 7.0), (6, 13.0), (14, 14.4), (23, 13.6), (32, 12.6), (41, 11.4), (50, 10.0), (59, 8.6), (68, 7.2), (77, 5.6), (86, 4.0), (95, 2.6)], "carrot")
    string(f, [at(x, G - 100.0), at(x + 3.0, G - 116.0)], [2.4, 1.6], 0.95, "carrot", step=6.0)
    for k, lean in enumerate((-0.42, -0.14, 0.14, 0.42)):
        z = (-8.0, 7.0, -7.0, 8.0)[k]
        d = W.unit(UP + RIGHT * lean + NEAR * z * 0.02)
        o = at(x, G + 5.0)
        string(f, [o, o + d * 78.0], [2.6, 1.8], 0.95, "stalk", step=6.4)
        for i in range(8):
            for g in (-1.0, 1.0):
                v = W.unit(W.unit(np.cross(d, NEAR)) * g + d * 0.8)
                L = 15.0 * math.sin(math.pi * (i + 1.6) / 10.4)
                f.plate(o + d * (22.0 + 7.2 * i) + v * (L * 0.5 + 1.8), NEAR, v, (2.8, 2.0, L), "feather")
    x = -34.0                                                    # the beetroot
    turned(x, G - 5.0, [(0, 6.0), (4, 14.0), (11, 20.0), (19, 22.6), (27, 21.6), (35, 17.0), (42, 9.6), (48, 4.4)], "beet")
    string(f, [at(x, G - 55.0), at(x + 2.0, G - 76.0), at(x - 3.0, G - 98.0), at(x + 1.0, G - 116.0)], [3.6, 2.4, 1.8, 1.4], 0.95, "beet", step=6.4)
    for k, lean in enumerate((-0.44, -0.12, 0.20, 0.48)):
        z = (6.0, -8.0, 8.0, -5.0)[k]
        d = W.unit(UP + RIGHT * lean + NEAR * z * 0.02)
        s = W.unit(np.cross(d, NEAR))
        o = at(x, G + 5.0)
        string(f, [o, o + d * 38.0], [4.4, 3.4], 0.95, "stalk", step=6.4)
        for i in range(6):
            w = (8.0, 13.0, 15.0, 14.0, 10.0, 5.0)[i]
            for g in (-1.0, 1.0):
                f.plate(o + d * (42.0 + 7.4 * i) + s * g * (w * 0.32 + 1.2) + NEAR * 1.6 * (i % 2), W.unit(NEAR + s * g * 0.4), d, (w * 0.62, 2.6, 6.8), "blade")
    x = 34.0                                                     # the potatoes
    lumps = ((12.0, -34.0, 6.0, 13.0, 9.6), (-15.0, -44.0, -2.0, 14.4, 10.4), (17.0, -68.0, -4.0, 14.0, 10.4), (-12.0, -82.0, 5.0, 12.6, 9.4))
    for px, py, z, a, b in lumps:
        shell(f, at(x + px, G + py, z), W.unit(RIGHT + UP * 0.02 * px), W.unit(UP - RIGHT * 0.02 * px), NEAR, a, b, b, 6, 11, "potato", thick=3.0)
        string(f, [at(x, G - 6.0), at(x + px * 0.2, G + py * 0.5, z * 0.5), at(x + px * 0.5, G + py + b + 1.0, z)], [2.6, 2.0, 1.8], 0.95, "runner", step=6.0)
    for k, (lean, L) in enumerate(((-0.30, 62.0), (0.04, 82.0), (0.36, 60.0))):
        d = W.unit(UP + RIGHT * lean + NEAR * 0.1 * (k - 1))
        s = W.unit(np.cross(d, NEAR))
        o = at(x, G + 5.0)
        string(f, [o, o + d * L], [4.0, 2.6], 0.95, "stalk", step=6.4)
        for i in range(int(L / 15)):
            for g in (-1.0, 1.0):
                v = W.unit(s * g + d * 0.5)
                for j, w in ((0, 6.0), (1, 9.0), (2, 5.4)):
                    f.plate(o + d * (16.0 + 14.0 * i) + v * (4.6 + 5.4 * j), W.unit(NEAR + s * g * 0.3), v, (w, 2.6, 5.0), "leaf")
    x = 98.0                                                     # the onion
    turned(x, G + 5.0, [(0, 5.0), (8, 6.0), (14, 11.0), (20, 18.0), (28, 23.4), (36, 24.4), (43, 21.0), (49, 13.6), (53, 6.0)], "onion")
    for k in range(9):
        b = TAU * k / 9
        u = RIGHT * math.cos(b) + NEAR * math.sin(b)
        string(f, [at(x, G - 49.0) + u * 5.0, at(x, G - 62.0) + u * 12.0, at(x, G - 80.0 - 5.0 * (k % 3)) + u * 14.0], [2.0, 1.7, 1.4], 0.9, "root", step=6.0)
    for k, lean in enumerate((-0.42, -0.14, 0.12, 0.40)):
        z = (5.0, -6.0, 6.0, -5.0)[k]
        d = W.unit(UP + RIGHT * lean + NEAR * z * 0.02)
        L = (62.0, 86.0, 80.0, 58.0)[k]
        hose(f, [at(x, G + 9.0) + d * 4.0, at(x, G + 9.0) + d * L * 0.6, at(x, G + 9.0) + d * L + RIGHT * 9.0 * (1 if lean > 0 else -1)], 4.0, 1.6, int(L / 7), "tube", around=6)
    lit(f, clear=20.0, far=175.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourDinosaurs": (four_dinosaurs, "Four dinosaurs told by what they carry: plates and tail spikes, a frill and three horns, a sail, a long crest", "Everybody dressed for the same party, nobody asked what kind. Each element is its own plant."),
    "TiltedYear": (tilted_year, "Why there is a summer: one world drawn four times about its sun, leaning the same way each time", "Nobody is nearer the fire in July. Somebody is only leaning toward it. Each element is its own plant."),
    "UnderTheRow": (under_the_row, "A kitchen row from below: a carrot, a beetroot, a potato and an onion hanging under a line of soil", "Four neighbours who were never once seen eating, and look at them. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
