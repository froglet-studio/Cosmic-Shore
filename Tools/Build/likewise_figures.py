#!/usr/bin/env python3
"""Told apart: an ant and a spider, the quick and the slow, four fins."""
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


def six_or_eight():
    """An ant and a spider side by side, seen from above, heads up: the ant in three beads with a waist, six legs and two bent feelers, the spider in two parts with eight legs, two short palps, a cluster of eyes and spinnerets behind."""
    f = Figure()
    N, V = W.unit(NEAR + UP * 0.16), W.unit(UP - NEAR * 0.16)
    X = lambda x, y, z=0.0: RIGHT * x + V * y + N * z

    def bead(x, y, a, b, h, part, rows, m, holes=()):
        """An egg lying on the page, a long and b wide, h thick; the holes are cut in its back."""
        shell(f, X(x, y), V, RIGHT, N, a, b, h, rows, m, part, thick=2.8,
              skip=lambda p: any(math.hypot(float(p @ RIGHT) - x - u, float(p @ V) - y - v) < r and float(p @ N) > 0 for u, v, r in holes))

    def legs(roots, part="leg", w=(5.0, 4.4, 3.4, 2.6)):
        for pts in roots:
            for g in (-1.0, 1.0):
                string(f, [X(ox + g * x, y, z) for x, y, z in pts], list(w), 0.9, part, step=6.0)
    ox = -60.0                                                   # the ant
    bead(ox, 62.0, 17.0, 15.0, 11.0, "ant", 8, 17)
    bead(ox, 26.0, 19.0, 9.4, 8.4, "ant", 9, 13)
    bead(ox, 1.0, 5.0, 5.0, 5.0, "ant", 3, 8)
    bead(ox, -37.0, 31.0, 20.0, 15.0, "ant", 13, 21)
    legs([[(8.0, 36.0, 0.0), (26.0, 48.0, 9.0), (38.0, 70.0, 2.0), (46.0, 92.0, 0.0)],
          [(9.0, 25.0, 0.0), (28.0, 24.0, 9.0), (43.0, 10.0, 2.0), (52.0, -6.0, 0.0)],
          [(8.0, 14.0, 0.0), (25.0, -2.0, 9.0), (36.0, -32.0, 2.0), (45.0, -68.0, 0.0)]])
    legs([[(6.0, 74.0, 3.0), (17.0, 93.0, 5.0), (13.0, 108.0, 3.0), (17.0, 124.0, 1.0)]], "feeler", (3.0, 2.8, 3.0, 3.4))
    legs([[(6.0, 78.0, 0.0), (11.0, 87.0, 0.0), (3.6, 95.0, 0.0)]], "jaw", (5.0, 4.6, 2.6))
    for g in (-1.0, 1.0):
        shell(f, X(ox + 13.0 * g, 64.0, 5.0), N, V, RIGHT, 3.4, 4.4, 3.4, 3, 8, "eye", thick=2.6)
    ox = 65.0                                                    # the spider
    bead(ox, 32.0, 23.0, 19.0, 11.0, "spider", 10, 21)
    bead(ox, -36.0, 40.0, 30.0, 22.0, "spider", 15, 29, holes=((0.0, 14.0, 5.4), (0.0, -2.0, 6.4), (0.0, -18.0, 5.0), (-12.0, 6.0, 3.8), (12.0, 6.0, 3.8), (-13.0, -12.0, 3.8), (13.0, -12.0, 3.8)))
    legs([[(13.0, 46.0, 0.0), (28.0, 70.0, 16.0), (33.0, 100.0, 6.0), (24.0, 126.0, 0.0)],
          [(17.0, 38.0, 0.0), (40.0, 54.0, 16.0), (56.0, 76.0, 6.0), (62.0, 102.0, 0.0)],
          [(18.0, 28.0, 0.0), (40.0, 22.0, 16.0), (58.0, 6.0, 6.0), (66.0, -18.0, 0.0)],
          [(15.0, 18.0, 0.0), (38.0, -4.0, 16.0), (52.0, -44.0, 6.0), (50.0, -86.0, 0.0)]], "leg", (6.0, 5.4, 4.0, 2.8))
    legs([[(6.0, 54.0, 0.0), (11.0, 67.0, 4.0), (7.0, 80.0, 1.0)]], "palp", (4.4, 4.0, 4.6))
    legs([[(4.0, -76.0, 0.0), (6.0, -87.0, 0.0)]], "spinneret", (4.0, 2.6))
    for u, v in ((-7.0, 47.0), (7.0, 47.0), (-3.0, 51.0), (3.0, 51.0)):
        shell(f, X(ox + u, v, 8.0), N, V, RIGHT, 2.8, 2.4, 2.4, 2, 6, "eye", thick=2.4)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def fast_and_slow():
    """Who is quickest, in four lanes one over another, all running to the right: a cheetah stretched out at full gallop far in front, a hare behind it, a tortoise, and a snail last of all that has hardly left the post."""
    f = Figure()
    for lane, y in enumerate((52.0, 1.0, -53.0, -106.0)):
        for i in range(3):
            for k in range(24):
                f.plate(at(-118.0 + 10.2 * k, y, -10.0 + 10.0 * i), UP, RIGHT, (9.0, 3.4, 9.0), "lane")
        for k in range(4):                                       # the post they left
            f.plate(at(-118.0, y + 5.0 + 6.4 * k, -10.0), NEAR, UP, (3.4, 3.4, 5.8), "post")
    y = 54.0                                                     # the cheetah
    body(f, [at(10.0, y + 40.0), at(32.0, y + 38.0), at(58.0, y + 36.0), at(76.0, y + 40.0)], [9.0, 8.0, 13.0, 8.0], [7.4, 6.4, 9.0, 6.4], 17, 17, "cheetah", thick=2.6,
         skip=lambda p: math.sin(float(p @ RIGHT) * 0.52) * math.cos(float(p @ UP) * 0.62 + math.floor(float(p @ RIGHT) / 6.04) * 1.57) > 0.80)
    shell(f, at(91.0, y + 48.0), RIGHT, UP, NEAR, 8.4, 7.4, 7.0, 5, 12, "cheetah", thick=2.6)
    shell(f, at(101.0, y + 45.0), RIGHT, UP, NEAR, 6.0, 4.4, 4.4, 3, 9, "muzzle", thick=2.6)
    string(f, [at(7.0, y + 42.0), at(-10.0, y + 46.0), at(-32.0, y + 40.0), at(-50.0, y + 46.0)], [4.0, 3.6, 3.6, 4.6], 0.9, "tail", step=5.6)
    for g in (-1.0, 1.0):
        f.plate(at(86.0, y + 57.0, 5.4 * g), RIGHT, UP, (5.4, 3.0, 7.0), "ear")
        string(f, [at(12.0, y + 36.0, 6.0 * g), at(-4.0, y + 24.0, 7.0 * g), at(-20.0 - 5.0 * g, y + 16.0, 7.0 * g), at(-36.0 - 5.0 * g, y + 9.0, 7.0 * g)], [11.0, 7.4, 5.0, 5.0], 0.85, "leg", step=5.6)
        string(f, [at(74.0, y + 34.0, 6.0 * g), at(88.0, y + 24.0, 7.0 * g), at(103.0 + 5.0 * g, y + 21.0, 7.0 * g), at(117.0 + 5.0 * g, y + 15.0, 7.0 * g)], [8.4, 5.4, 4.6, 5.0], 0.85, "leg", step=5.6)
    y = 3.0                                                      # the hare
    body(f, [at(-26.0, y + 19.0), at(-10.0, y + 24.0), at(8.0, y + 20.0), at(18.0, y + 22.0)], [10.0, 11.0, 7.4, 6.0], [8.0, 8.4, 6.4, 5.4], 9, 12, "hare", thick=2.6)
    shell(f, at(28.0, y + 28.0), RIGHT, UP, NEAR, 9.0, 7.0, 6.0, 5, 10, "hare", thick=2.6)
    shell(f, at(-37.0, y + 24.0), UP, RIGHT, NEAR, 5.0, 5.0, 5.0, 3, 7, "scut", thick=2.4)
    for g in (-1.0, 1.0):
        string(f, [at(24.0, y + 33.0, 4.0 * g), at(18.0, y + 41.0, 5.0 * g), at(9.0, y + 47.0, 6.0 * g)], [4.0, 6.0, 3.4], 0.6, "ear", step=5.4)
        string(f, [at(-24.0, y + 15.0, 6.0 * g), at(-39.0, y + 11.0, 7.0 * g), at(-54.0 - 4.0 * g, y + 7.0, 7.0 * g)], [9.0, 5.4, 4.0], 0.85, "leg", step=5.4)
        string(f, [at(15.0, y + 17.0, 5.0 * g), at(28.0, y + 12.0, 6.0 * g), at(41.0 + 4.0 * g, y + 9.0, 6.0 * g)], [5.4, 4.0, 3.6], 0.85, "leg", step=5.4)
    y = -51.0                                                    # the tortoise
    o = at(-56.0, y + 11.0)
    for i in range(7):
        t = math.pi * 0.5 * (i + 0.4) / 7
        r, h = 27.0 * math.sin(t), 24.0 * math.cos(t)
        m = max(3, int(round(TAU * r / 8.4)))
        for k in range(m):
            b = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(b) + NEAR * math.sin(b) * 0.76
            f.plate(o + v * r + UP * h, W.unit(v * math.sin(t) + UP * math.cos(t)), W.unit(np.cross(v * math.sin(t) + UP * math.cos(t), RIGHT * -math.sin(b) + NEAR * math.cos(b))), (7.4, 3.4, 5.6), "shell")
    string(f, [o + at(24.0, 1.0), o + at(33.0, 6.0), o + at(42.0, 10.0)], [6.0, 5.4, 7.4], 0.95, "neck", step=5.4)
    shell(f, o + at(47.0, 11.0), RIGHT, UP, NEAR, 7.0, 5.4, 5.0, 4, 9, "head", thick=2.6)
    for g in (-1.0, 1.0):
        for x in (-16.0, 16.0):
            string(f, [o + at(x, 0.0, 13.0 * g), o + at(x + 3.0, -8.4, 15.0 * g)], [8.4, 8.4], 0.95, "leg", step=5.0)
    y = -104.0                                                   # the snail
    o = at(-92.0, y + 19.0)
    for k in range(34):
        a = 0.36 * k
        r = 2.6 + 1.22 * a
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        w = 3.0 + 0.62 * a
        for g in (-1.0, 0.0, 1.0):
            f.plate(o + v * r + NEAR * w * g, W.unit(v * (1.0 if g == 0.0 else 0.5) + NEAR * g), W.unit(np.cross(NEAR, v)), (w * 0.95 + 1.0, 2.6, max(2.4, r * 0.36 * 0.95)), "whorl")
    string(f, [at(-116.0, y + 4.0), at(-96.0, y + 4.0), at(-76.0, y + 5.0), at(-66.0, y + 12.0)], [5.0, 9.0, 8.4, 8.0], 0.6, "snail", step=5.4)
    for g in (-1.0, 1.0):
        string(f, [at(-64.0, y + 15.0, 3.0 * g), at(-59.0, y + 25.0, 5.0 * g)], [2.4, 3.4], 0.95, "horn", step=5.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_fins():
    """Four fins above four strips of water, each telling who is under it: a great white shark's, stiff and swept with a nick behind, a dolphin's hooked like a sickle, a killer whale's as tall and straight as a post, and a sunfish's leaning loosely over to one side."""
    f = Figure()

    def sea(x, y, wake):
        for i in range(5):
            for k in range(11):
                X = -50.0 + 10.0 * k
                z = -20.0 + 10.0 * i
                h = 2.4 * math.sin(0.9 * k + 1.1 * i) + wake * math.exp(-((X / 15.0) ** 2)) * (1.0 - abs(z) / 26.0)
                f.plate(at(x + X, y + 1.6 * h, z), W.unit(UP + RIGHT * 0.24 * math.cos(0.9 * k + 1.1 * i)), RIGHT, (9.0, 3.4, 9.0), "sea")

    def fin(o, side, lean=0.0):
        xs, ys = [p[0] for p in side], [p[1] for p in side]
        up = W.unit(UP + NEAR * lean + RIGHT * lean * 0.7)
        for i in range(int(min(xs) / 4.0) - 1, int(max(xs) / 4.0) + 2):
            for k in range(0, int(max(ys) / 4.0) + 2):
                x, y = 4.0 * (i + 0.5), 4.0 * (k + 0.5)
                if within(side, x, y):
                    for g in (-1.0, 1.0):
                        f.plate(o + RIGHT * x + up * y + NEAR * g * (2.0 + 4.0 * max(0.0, 1.0 - y / max(ys))), NEAR * g, up, (3.8, 2.8, 3.8), "fin")
    for x, y, side, lean in ((-62.0, 26.0, [(-34, 0), (-20, 26), (0, 50), (20, 66), (28, 68), (25, 54), (20, 34), (19, 18), (30, 9), (24, 0)], 0.0),
                             (62.0, 26.0, [(-30, 0), (-20, 20), (-2, 38), (20, 48), (40, 49), (25, 40), (16, 26), (14, 10), (18, 0)], 0.0),
                             (-62.0, -104.0, [(-19, 0), (-13, 34), (-4, 72), (4, 94), (11, 96), (14, 70), (17, 34), (21, 0)], 0.0),
                             (62.0, -104.0, [(-14, 0), (-15, 24), (-12, 48), (-3, 64), (7, 64), (12, 46), (15, 22), (16, 0)], 0.62)):
        sea(x, y, 5.0)
        fin(at(x, y + 3.0), side, lean)
    for i in range(5):                                           # the dolphin's back, just out of the water
        for k in range(7):
            b = math.pi * (k + 0.5) / 7
            r = 15.0 - 2.2 * abs(i - 2)
            f.plate(at(62.0 - 24.0 + 9.4 * i, 24.0 + r * 0.55 * math.sin(b), r * math.cos(b)), W.unit(UP * math.sin(b) + NEAR * math.cos(b)), RIGHT, (6.0, 2.8, 9.0), "back")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SixOrEight": (six_or_eight, "two of them side by side: three beads and six legs, two beads and eight",
        "Count before you call it an insect. Each element is its own plant."),
    "FastAndSlow": (fast_and_slow, "four roads with somebody on each: one stretched out, one with its ears back, one under a dome, one that has just begun",
        "They all get there; ask when. Each element is its own plant."),
    "FourFins": (four_fins, "four blades standing out of four pieces of sea: a swept one, a hooked one, a post, and one that has flopped over",
        "Only one of them is a reason to get out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
