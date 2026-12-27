#!/usr/bin/env python3
"""Creatures in their own places: a giraffe at an acacia, two penguins over a chick, a sea otter over its kelp (FigureFlora).

    python3 Tools/Build/kinfolk_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell
from waterside_figures import P
from wild_figures import ROOM, UP
import world as W

np = W.np


def giraffe_acacia():
    """A giraffe at an acacia: a flat-topped thorn tree on a leaning trunk that forks twice, and a giraffe beside it on long legs, its back sloping down, its neck stretched up to the leaves."""
    f = Figure()
    b = P(-84.0, -44.0)
    x, y = W.unit(RIGHT + UP * 0.30), W.unit(UP - RIGHT * 0.30)
    shell(f, b, x, y, NEAR, 41.0, 25.0, 20.0, 9, 14, "body", thick=3.0)
    shell(f, b + P(24.0, 13.0), RIGHT, UP, NEAR, 22.0, 26.0, 18.0, 7, 12, "body", thick=3.0)
    for lx, z, dx in ((-32.0, 9.0, -9.0), (-24.0, -9.0, 5.0), (26.0, 9.0, 4.0), (34.0, -9.0, 16.0)):
        top = -22.0 if lx < 0 else -10.0
        string(f, [b + P(lx, top, z), b + P(lx + dx * 0.3, -66.0, z), b + P(lx + dx, -126.0, z)], [17.0, 9.6, 7.6], 0.95, "leg", step=9.6)
        f.plate(b + P(lx + dx + 2.0, -130.0, z), UP, RIGHT, (9.6, 6.0, 12.0), "hoof")
    string(f, [b + P(-40.0, 0.0), b + P(-52.0, -20.0), b + P(-50.0, -46.0)], [5.0, 4.0, 4.0], 0.95, "tail", step=8.0)
    f.plate(b + P(-49.0, -56.0), NEAR, UP, (8.0, 4.0, 14.0), "tail")
    nape = P(-14.0, 98.0)
    string(f, [b + P(32.0, 22.0), P(-34.0, 40.0), nape], [31.0, 21.0, 14.0], 0.95, "neck", step=8.4)
    for i in range(11):                                          # its short mane
        q = (i + 0.5) / 11
        p = P(-62.0, -4.0) * (1 - q) + P(-24.0, 100.0) * q
        f.plate(p, NEAR, W.unit(UP + RIGHT * 0.36), (4.4, 3.0, 9.0), "mane")
    h = nape + P(8.0, 9.0)
    shell(f, h, W.unit(RIGHT + UP * 0.2), UP, NEAR, 14.0, 10.6, 9.6, 6, 11, "head", thick=2.6)
    string(f, [h + P(5.0, -1.0), h + P(33.0, 5.0)], [15.0, 10.0], 0.9, "muzzle", step=7.6)
    for z in (-5.0, 5.0):                                        # two knobbed horns, two ears
        string(f, [h + P(-3.0, 9.0, z), h + P(-7.0, 24.0, z)], [4.0, 4.0], 0.95, "horn", step=7.0)
        f.plate(h + P(-7.6, 27.0, z), NEAR, UP, (6.6, 6.0, 6.0), "horn")
        f.plate(h + P(-15.0, 9.0, z * 2.0), NEAR, W.unit(RIGHT * -1.0 + UP * 0.35), (6.6, 3.0, 14.0), "ear")
    root = P(92.0, -174.0)                                       # the tree
    fork = P(76.0, -30.0)
    string(f, [root, P(88.0, -100.0), fork], [25.0, 19.0, 17.0], 0.95, "trunk", step=10.8)
    ends = []
    for m, tips in ((P(46.0, 40.0, 10.0), (P(30.0, 124.0, 18.0), P(62.0, 134.0, -16.0))), (P(112.0, 48.0, -8.0), (P(100.0, 134.0, 20.0), P(142.0, 126.0, -10.0)))):
        string(f, [fork, m], [13.0, 11.0], 0.95, "limb", step=10.0)
        for t in tips:
            string(f, [m, t], [9.0, 6.0], 0.95, "limb", step=10.0)
            ends.append(t)
    for c, rx, m in ((P(86.0, 132.0), 78.0, 24), (P(90.0, 148.0), 66.0, 20), (P(88.0, 163.0), 44.0, 13)):    # the flat top, three thin floors
        for ring in range(3):
            r = (ring + 0.55) / 3
            for k in range(max(4, int(m * r))):
                a = TAU * (k + 0.5 * (ring % 2)) / max(4, int(m * r))
                f.plate(c + RIGHT * math.cos(a) * rx * r + NEAR * math.sin(a) * rx * r * 0.72 + UP * 3.0 * math.sin(k * 2.3 + ring), W.unit(UP + (RIGHT * math.cos(k * 1.9) + NEAR * math.sin(k * 2.7)) * 0.35),
                        W.unit(RIGHT * math.sin(a) + NEAR * math.cos(a)), (16.6, 4.0, 19.0), "leaf")
    lit(f)
    return f.finish(36.0, heart=ROOM)


def penguin_chick():
    """Two emperor penguins over their chick: tall smooth birds face to face with their heads bowed until the bills almost meet, flippers at their sides, and between their feet one small downy chick looking up."""
    f = Figure()

    def grown(e):
        x = RIGHT * -e                                             # toward the other
        c = RIGHT * e * 70.0 - UP * 50.0
        up = W.unit(UP + x * 0.10)
        side = W.unit(np.cross(up, NEAR))
        rows = 17
        for i in range(rows):
            q = (i + 0.5) / rows
            half = 35.0 * math.sin(math.pi * (0.16 + 0.70 * q)) ** 0.8
            half *= 1.0 - 0.36 * max(0.0, q - 0.62) / 0.38
            m = 14
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                s = side * math.cos(a) + NEAR * math.sin(a) * 0.86
                f.plate(c + up * (-74.0 + 146.0 * q) + s * half, W.unit(s), up, (TAU * half / m * 0.90, 3.0, 146.0 / rows * 0.94), "coat")
        n0 = c + up * 70.0
        h = n0 + x * 24.0 + UP * 30.0
        for i in range(6):                                       # the neck, bending over
            q = (i + 0.5) / 6
            g = n0 * (1 - q) ** 2 + (n0 + UP * 24.0) * 2 * q * (1 - q) + h * q * q
            t = W.unit(UP * (1 - q) + (x + UP * 0.1) * q)
            u = W.unit(np.cross(t, NEAR))
            for k in range(9):
                a = TAU * (k + 0.5 * (i % 2)) / 9
                s = u * math.cos(a) + NEAR * math.sin(a) * 0.9
                f.plate(g + s * (17.0 - 4.0 * q), W.unit(s), t, (TAU * (17.0 - 4.0 * q) / 9 * 0.9, 3.0, 7.4), "neck")
        v = W.unit(x - UP * 0.62)
        shell(f, h + v * 4.0, v, W.unit(np.cross(NEAR, v)), NEAR, 18.0, 14.0, 13.0, 7, 12, "head", thick=2.6)
        string(f, [h + v * 20.0, h + v * 34.0 - UP * 1.0, h + v * 44.0 - UP * 5.0], [7.0, 5.0, 3.4], 0.95, "bill", step=7.0)
        for i in range(7):                                       # the near flipper, held a little off
            q = (i + 0.5) / 7
            f.plate(c + up * (44.0 - 78.0 * q) - x * (6.0 + 13.0 * q) + NEAR * (33.0 + 2.0 * q), W.unit(NEAR + x * -0.1), W.unit(-up - x * 0.17), (19.0 * math.sin(math.pi * (0.22 + 0.66 * q)), 3.6, 10.4), "flipper")
        for z in (-12.0, 12.0):
            for t in (-0.45, 0.0, 0.45):
                f.plate(c - up * 78.0 + x * 14.0 + NEAR * z + W.unit(x + NEAR * t) * 8.0, UP, W.unit(x + NEAR * t), (6.0, 4.0, 17.0), "foot")
        for i in range(3):
            f.plate(c - up * (62.0 + 7.0 * i) - x * (25.0 + 5.0 * i), W.unit(NEAR), W.unit(-up - x * 0.7), (12.0, 4.0, 9.0), "tail")
    grown(1.0)
    grown(-1.0)
    c = P(0.0, -92.0, 12.0)                                         # the chick
    shell(f, c, RIGHT, UP, NEAR, 23.0, 30.0, 21.0, 8, 13, "down", thick=3.0)
    h = c + P(0.0, 38.0, 3.0)
    shell(f, h, RIGHT, UP, NEAR, 19.0, 17.0, 16.0, 12, 22, "chick", thick=2.4,
          skip=lambda p: math.hypot(abs(float((p - h) @ RIGHT)) - 7.4, float((p - h) @ UP) - 2.0) < 4.9)
    f.plate(h + P(0.0, -3.0, 17.0), UP, NEAR, (5.0, 4.0, 9.0), "bill")
    for e in (-1.0, 1.0):
        for i in range(4):
            f.plate(c + P(e * (22.0 + 4.0 * i), 12.0 - 9.0 * i, 4.0), NEAR, W.unit(-UP + RIGHT * e * 0.45), (9.6 - i, 3.4, 9.6), "flipper")
        f.plate(c + P(9.0 * e, -32.0, 14.0), UP, NEAR, (8.0, 4.0, 14.0), "foot")
    for i in range(9):                                           # the ice they stand on
        for j in range(4):
            if (i, j) in ((0, 0), (8, 0), (0, 3), (8, 3)):
                continue
            f.plate(P(-120.0 + 30.0 * i + 6.0 * math.sin(j * 2.0), -134.0 + 1.6 * math.sin(i * 2.0 + j), -42.0 + 29.0 * j), UP, RIGHT, (27.0, 6.0, 28.0), "ice")
    lit(f)
    return f.finish(36.0, heart=ROOM)


def otter_kelp():
    """A sea otter afloat on its back over a kelp bed: head up at one end and looking round, two paws holding a shell on its chest, two webbed feet up at the other end, the swell about it, and long stalks of kelp rising from below with a float at every blade."""
    f = Figure()
    c = P(8.0, -70.0)
    rows = 15
    for i in range(rows):                                        # the body, a long barrel riding low
        q = (i + 0.5) / rows
        x = -72.0 + 150.0 * q
        h = 29.0 * math.sin(math.pi * (0.20 + 0.66 * q)) ** 0.7
        for k in range(13):
            a = TAU * (k + 0.5 * (i % 2)) / 13
            s = UP * math.cos(a) + NEAR * math.sin(a)
            f.plate(c + RIGHT * x + UP * 7.0 * (2 * q - 1) ** 2 + s * h, W.unit(s), RIGHT, (TAU * h / 13 * 0.90, 3.0, 150.0 / rows * 0.94), "fur")
    string(f, [c + P(-64.0, 6.0), c + P(-84.0, 24.0, 4.0)], [36.0, 32.0], 0.95, "neck", step=8.0)
    h = c + P(-94.0, 44.0, 10.0)

    def face(p):
        x, y = float((p - h) @ RIGHT) - 2.0, float((p - h) @ UP)
        return math.hypot(abs(x) - 12.0, y - 5.0) < 4.9 or (abs(x) < 8.0 and -8.0 < y < 0.0) or (abs(y + 14.0 - 0.03 * x * x) < 2.2 and abs(x) < 11.0)
    shell(f, h, RIGHT, UP, NEAR, 32.0, 27.0, 25.0, 15, 28, "head", thick=2.6, skip=face)
    f.plate(h + P(2.0, -4.0, 25.0), NEAR, UP, (12.0, 5.0, 7.0), "nose")
    for e in (-1.0, 1.0):
        f.plate(h + P(27.0 * e, 19.0), NEAR, W.unit(UP + RIGHT * e), (9.0, 4.0, 9.0), "ear")
        for k in range(3):                                       # whiskers
            v = W.unit(RIGHT * e - UP * (0.05 + 0.30 * k))
            for i in range(2):
                f.plate(h + P(18.0 * e, -9.0, 20.0) + v * (10.0 + 12.0 * i), NEAR, v, (2.6, 2.6, 11.0), "whisker")
    s = c + P(-26.0, 44.0, 8.0)                                     # the shell, and both paws to it
    for z in (-1.0, 1.0):
        string(f, [c + P(-54.0, 16.0, 17.0 * z + 4.0), c + P(-50.0, 42.0, 19.0 * z + 6.0), s + P(-6.0, 0.0, 9.0 * z)], [14.0, 12.0, 10.0], 0.95, "arm", step=8.0)
    shell(f, s + P(4.0, 4.0), W.unit(RIGHT + UP * 0.4), W.unit(UP - RIGHT * 0.4), NEAR, 15.0, 9.6, 14.0, 5, 11, "shell", thick=2.8)
    for z, lean in ((-10.0, 0.80), (12.0, -0.25)):                  # webbed feet, up out of the water
        a = c + P(74.0 + 14.0 * lean, 14.0, z)
        string(f, [a - P(8.0, 6.0), a + P(5.0, 14.0)], [15.0, 13.0], 0.95, "leg", step=8.0)
        for t in range(-2, 3):
            v = W.unit(UP + RIGHT * (lean + 0.24 * t))
            for i in range(4):
                f.plate(a + P(5.0, 14.0) + v * (6.0 + 9.4 * i), NEAR, v, (4.6 + 1.7 * i, 3.4, 9.0), "foot")
    for j in range(5):                                           # the swell, parted round the animal
        for i in range(13):
            x, z = -150.0 + 25.0 * i + 9.0 * (j % 2), -62.0 + 31.0 * j
            if abs(z) < 32.0 and -98.0 < x < 96.0:
                continue
            s = 0.34 * math.cos(x * 0.052 + j * 0.8)
            f.plate(P(x, -72.0 + 6.0 * math.sin(x * 0.052 + j * 0.8), z), W.unit(UP - RIGHT * s), W.unit(RIGHT + UP * s), (24.0, 3.0, 23.6), "water")
    for g, (x0, x1, z) in enumerate(((-122.0, -104.0, 18.0), (-52.0, -40.0, 2.0), (22.0, 36.0, 10.0), (98.0, 112.0, 0.0))):   # kelp
        ln = string(f, [P(x0, -206.0, z), P((x0 + x1) / 2 + 9.0, -150.0, z), P(x1 - 6.0, -128.0, z), P(x1, -102.0, z)], [6.6] * 4, 0.95, "stipe", step=9.0)
        for i in range(2, len(ln) - 2, 3):
            e = 1.0 if (i // 3 + g) % 2 else -1.0
            v = W.unit(RIGHT * e + UP * 0.55)
            f.plate(ln[i] + v * 8.0, NEAR, v, (8.6, 7.0, 9.0), "float")
            for m in range(4):
                q = (m + 0.5) / 4
                w = np.cross(NEAR, v)
                f.plate(ln[i] + v * (14.0 + 34.0 * q) - UP * 9.0 * q * q, W.unit(NEAR + w * 0.35 * math.sin(q * 7.0)), W.unit(v - UP * 0.5 * q), (15.0 * math.sin(math.pi * (0.22 + 0.70 * q)), 2.8, 8.0), "blade")
    lit(f)
    return f.finish(36.0, heart=ROOM)


SPECIES = {
    "GiraffeAcacia": (giraffe_acacia, "a flat-topped thorn tree with a giraffe beside it, neck stretched up to the lowest leaves",
        "The best leaves are always one neck away. Each element is its own plant."),
    "PenguinChick": (penguin_chick, "two tall penguins with their heads bowed together over one small downy chick at their feet",
        "Whose turn is it to go fishing? Each element is its own plant."),
    "OtterKelp": (otter_kelp, "a sea otter afloat on its back with a shell in its paws and its webbed feet up, over a bed of kelp",
        "Dinner is served on the chef. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
