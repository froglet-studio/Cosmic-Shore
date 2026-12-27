#!/usr/bin/env python3
"""Escorts: a rhinoceros with birds on its back, a narwhal at a hole in the ice, and a bowerbird at its bower."""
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


def rhino_birds():
    """A rhinoceros grazing with two oxpeckers on its back: a tank of a body in folded plates, head low, a long horn and a short one behind it, trumpet ears, pillar legs with three toes, and grass."""
    f = Figure()

    def fold(p):                                                 # the seams between its plates, open right round
        x = float(p @ RIGHT)
        return min(abs(x - 2.0 - 0.10 * float(p @ UP)), abs(x - 66.0 + 0.14 * float(p @ UP))) < 2.6
    way = [P(112.0, -30.0), P(96.0, -20.0), P(66.0, -16.0), P(30.0, -20.0), P(0.0, -14.0), P(-24.0, -22.0), P(-42.0, -36.0)]
    body(f, way, [12.0, 33.0, 40.0, 42.0, 41.0, 31.0, 23.0], [11.0, 28.0, 36.0, 38.0, 35.0, 25.0, 19.0], 23, 21, "body", thick=5.0, skip=fold)
    h = P(-50.0, -44.0)
    d = W.unit(P(-0.86, -0.51))
    o = W.unit(P(-0.51, 0.86))
    body(f, [h - d * 6.0, h + d * 14.0, h + d * 34.0, h + d * 50.0, h + d * 60.0], [21.0, 21.0, 16.0, 17.0, 11.0], [18.0, 17.0, 14.0, 15.0, 11.0], 12, 14, "head", thick=3.4,
         skip=lambda p: math.hypot(float((p - h) @ d) - 17.0, float((p - h) @ o) - 7.0) < 4.6)
    for at, L, w, n in ((51.0, 66.0, 17.0, 8), (30.0, 28.0, 13.0, 4)):       # the horns, curved back a little
        p = h + d * at + o * 17.0
        for i in range(n):
            q = (i + 0.5) / n
            v = W.unit(o * 0.92 + d * (0.55 - 0.85 * q))
            for z in (-1.0, 1.0):
                f.plate(p + v * L / n * 0.5 + NEAR * z * w * 0.24 * (1.05 - q), W.unit(NEAR * z), v, (w * (1.08 - q), w * 0.46 * (1.05 - q) + 1.4, L / n * 0.94), "horn")
            p = p + v * L / n
    for e in (-1.0, 1.0):
        v = W.unit(P(0.30, 0.9, 0.35 * e))
        for g in range(3):
            f.plate(h + P(4.0, 17.0, 12.0 * e) + v * (6.0 + 7.4 * g), W.unit(NEAR * 0.6 - RIGHT), v, ((7.0, 10.0, 6.0)[g], 3.6, 7.0), "ear")
        for x0, x1 in ((0.0, -4.0 - 10.0 * e), (92.0, 94.0 + 9.0 * e)):
            hose(f, [P(x0, -44.0, 19.0 * e), P(x1, -70.0, 21.0 * e), P(x1, -96.0, 21.0 * e)], 18.0, 14.0, 7, "leg", around=9)
            for g in (-1.0, 0.0, 1.0):
                f.plate(P(x1 - 15.0, -98.0, 21.0 * e + 8.0 * g), W.unit(-RIGHT + UP * 0.4), UP, (7.0, 4.0, 9.0), "leg")
    string(f, [P(122.0, -22.0), P(134.0, -40.0), P(132.0, -64.0)], [6.0, 5.0, 4.0], 0.95, "tail", step=8.0)
    f.plate(P(132.0, -72.0), NEAR, UP, (8.0, 6.0, 11.0), "tail")
    for x, y, z, e in ((24.0, 37.0, 4.0, -1.0), (74.0, 38.0, -4.0, 1.0)):        # the birds
        b = P(x, y, z)
        u = W.unit(P(-0.55 * e * -1.0, 0.83))
        shell(f, b, RIGHT * e, UP, NEAR, 13.0, 9.6, 8.6, 6, 11, "bird", thick=2.6)
        shell(f, b + P(10.0 * e, 13.0), RIGHT, UP, NEAR, 7.4, 7.0, 6.6, 5, 9, "bird", thick=2.4)
        f.plate(b + P(21.0 * e, 12.0), UP, RIGHT, (4.4, 4.0, 8.0), "bird")
        for g in range(3):
            f.plate(b + P(-(15.0 + 7.0 * g) * e, -1.0 - 3.0 * g), W.unit(UP + RIGHT * 0.3 * e), W.unit(P(-e, -0.4)), (8.0, 3.0, 7.0), "bird")
        for s in (-1.0, 1.0):
            f.plate(b + P(1.0, -13.0, 3.6 * s), NEAR, UP, (3.0, 3.0, 9.0), "bird")
    for i in range(12):                                          # the ground, and grass
        for j in range(4):
            f.plate(P(-124.0 + 23.0 * i + 11.0 * (j % 2), -108.0, -40.0 + 26.0 * j), UP, RIGHT, (21.4, 5.0, 23.0), "ground")
    for x, z in ((-112.0, 14.0), (-122.0, -16.0), (-88.0, 36.0), (-50.0, 42.0), (46.0, 44.0), (70.0, -42.0), (126.0, 34.0)):
        for k in range(4):
            v = W.unit(UP + P(0.55 * math.cos(1.6 * k + x), 0.0, 0.4 * math.sin(1.6 * k + x)))
            for g in range(2):
                f.plate(P(x, -104.0, z) + v * (7.0 + 9.6 * g), W.unit(np.cross(v, NEAR)), v, (4.4 - 1.4 * g, 3.0, 9.4), "grass")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def narwhal_hole():
    """A narwhal coming up through a hole in the sea ice, seen side on with the near half of the ice taken away: a plump mottled body slanting up out of the deep, blunt head, a short flipper, the fluke below, and one long screw of a tusk clear above the ice."""
    f = Figure()
    way = [P(118.0, -112.0), P(98.0, -98.0), P(66.0, -76.0), P(34.0, -52.0), P(8.0, -28.0), P(-12.0, -4.0), P(-21.0, 9.0)]
    head, brow = P(-9.0, 0.0), P(-1.0, 4.0)
    lean = W.unit(P(-0.52, 0.85))
    body(f, way, [5.0, 11.0, 23.0, 31.0, 30.0, 24.0, 13.0], [5.0, 10.0, 21.0, 28.0, 27.0, 22.0, 12.0], 27, 19, "body",
         skip=lambda p: math.hypot(float((p - head) @ RIGHT), float((p - head) @ UP)) < 4.6 or (p[1] < -26.0 and (int(p[0] // 7.0) * 5 + int(p[1] // 7.0) * 3) % 13 == 0))
    tip = P(-27.0, 17.0)
    m = 36
    for i in range(m):                                           # the tusk, wound like a rope
        q = i / m
        r = 7.4 * (1.0 - 0.66 * q)
        for g in range(2):
            a = i * 0.72 + math.pi * g
            v = W.unit(np.cross(lean, NEAR)) * math.cos(a) + NEAR * math.sin(a)
            f.plate(tip + lean * (2.0 + 124.0 * q) + v * r * 0.70, v, W.unit(lean + np.cross(lean, v) * 0.7), (r * 1.30, 3.4, 6.2), "tusk")
    for e in (-1.0, 1.0):                                        # the fluke, spread and tipped to be seen
        s = W.unit(P(0.42, 0.62, 0.0) * e + NEAR * 0.55 * e)
        back = W.unit(P(0.86, -0.50))
        for i in range(5):
            q = (i + 0.5) / 5
            for g in range(2):
                f.plate(way[0] + back * (6.0 + 9.0 * g * (1.0 - 0.4 * q) + 9.0 * q) + s * (5.0 + 36.0 * q), W.unit(np.cross(s, back)), s, (9.4 - 3.0 * q, 4.0, 7.0), "fluke")
        root = P(-2.0, -34.0, 25.0 * e)                            # the flippers
        v = W.unit(P(-0.50, -0.80, 0.42 * e))
        w = W.unit(np.cross(NEAR, v))
        for i in range(4):
            wide = 19.0 * math.sin(math.pi * (0.28 + 0.56 * (i + 0.5) / 4))
            for g in (-0.5, 0.5):
                f.plate(root + v * (6.0 + 8.0 * i) + w * g * wide * 1.02, W.unit(NEAR + w * 0.2 * g), v, (wide * 0.95, 4.0, 7.6), "flipper")
    c = P(4.0, -24.0)
    for i in range(5):                                           # the ice: its far half, thick and broken at the edge
        r = 46.0 + 17.0 * i
        m = int(math.pi * r * 0.9 / 17.0)
        for k in range(m + 1):
            a = math.pi * (1.0 + (k + 0.5 * (i % 2)) / m)
            if a > TAU + 0.05:
                continue
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.72
            f.plate(c + v * r, UP, v, (math.pi * r * 0.9 / m * 0.86, 9.0, 15.4), "ice")
            if k in (0, 1, m - 1, m) or i == 0:
                f.plate(c + v * r - UP * 15.0, W.unit(NEAR if i else v), UP, (14.0, 7.0, 17.0), "ice")
    for x, z, w in ((-70.0, -14.0, 24.0), (62.0, -22.0, 26.0), (92.0, -6.0, 18.0)):    # slabs thrown up
        f.plate(P(x, -8.0, z), W.unit(P(0.6 if x < 0 else -0.6, 0.7, 0.3)), W.unit(P(0.75 if x < 0 else -0.75, 0.6)), (w, 7.0, w * 1.3), "ice")
    for k in range(9):                                           # water thrown up round it
        a = math.pi * (0.92 + 1.16 * k / 8)
        v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.7
        f.plate(c + v * 39.0 + UP * (17.0 + 12.0 * (k % 3)), v, UP, (5.0, 5.0, 8.0), "drop")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def bower_bird():
    """A bowerbird at its bower: two curved walls of upright sticks that nearly meet overhead, an avenue between them, a dance floor laid with collected berries, shells and flowers, and the bird holding one out in its bill."""
    f = Figure()
    axis = W.unit(P(-0.20, 0.0, 0.98))                              # along the avenue, coming out towards the left front
    across = W.unit(np.cross(UP, axis))
    c = P(68.0, -100.0, -30.0)
    for e in (-1.0, 1.0):                                        # the walls
        for i in range(12):
            for lay in range(2):
                u = -44.0 + 8.0 * i + 4.0 * lay
                base = c + axis * u + across * e * (24.0 + 9.0 * lay)
                tall = (128.0 - 20.0 * lay) * (1.0 - 0.10 * abs(math.sin(i * 2.7 + lay)))
                q0 = None
                for g in range(8):
                    q = g / 7
                    p = base + UP * tall * q + across * e * (13.0 * math.sin(math.pi * q * 0.72) - 22.0 * q ** 2.6) + axis * 3.4 * math.sin(i * 1.9 + lay) * q
                    if q0 is not None:
                        f.plate((p + q0) / 2, across * e, p - q0, (5.6 - 2.4 * q, 4.4, float(np.linalg.norm(p - q0)) * 0.94), "stick")
                    q0 = p
    for k in range(40):                                          # the floor, a mat of twigs
        a = k * 2.39996
        d = 14.6 * math.sqrt(k + 0.5)
        v = RIGHT * math.cos(a) * 1.25 + NEAR * math.sin(a) * 0.8
        f.plate(P(-10.0, -106.0) + v * d, UP, W.unit(RIGHT * math.cos(a * 1.7) + NEAR * math.sin(a * 1.7)), (13.0, 5.0, 18.0), "floor")
    for k, (x, z) in enumerate(((-60.0, 40.0), (-84.0, 26.0), (-104.0, 6.0), (-34.0, 50.0), (-8.0, 50.0), (-116.0, -20.0), (-70.0, 58.0), (-94.0, 46.0))):        # its treasures
        p = P(x, -97.0, z)
        if k % 2 == 0:
            shell(f, p + UP * 2.0, RIGHT, UP, NEAR, 8.4, 8.4, 8.4, 4, 9, "berry", thick=2.8)
        else:
            for g in range(5):
                v = RIGHT * math.cos(TAU * g / 5 + k) + NEAR * math.sin(TAU * g / 5 + k)
                f.plate(p + v * 8.4, W.unit(UP - v * 0.4), v, (8.0, 3.0, 10.0), "flower")
    b = P(-70.0, -52.0, 12.0)                                          # the bird, looking back at the bower
    body(f, [b + P(-40.0, -13.0), b + P(-24.0, -6.0), b, b + P(20.0, 13.0), b + P(30.0, 25.0)], [7.0, 17.0, 23.0, 19.0, 13.0], [7.0, 15.0, 20.0, 17.0, 12.0], 14, 15, "bird")
    h = b + P(36.0, 38.0)
    shell(f, h, RIGHT, UP, NEAR, 17.0, 15.0, 14.0, 8, 14, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ RIGHT) - 4.0, float((p - h) @ UP) - 3.0) < 4.2)
    for g in (-1.0, 1.0):
        for i in range(3):
            f.plate(h + P(19.0 + 6.4 * i, g * (3.6 - 0.8 * i) - 1.0), W.unit(UP * g), RIGHT, (8.0 - 2.0 * i, 3.4, 6.2), "bill")
    shell(f, h + P(42.0, -2.0), RIGHT, UP, NEAR, 8.4, 8.4, 8.4, 4, 9, "berry", thick=2.8)
    for i in range(5):                                           # tail and wing
        for g in (-1.0, 0.0, 1.0):
            v = W.unit(P(-0.95, -0.32, 0.16 * g))
            f.plate(b + P(-42.0, -13.0, 4.0 * g) + v * (6.0 + 8.6 * i), W.unit(UP - RIGHT * 0.3), v, (8.0, 3.4, 8.2), "tail")
    for i in range(7):
        q = (i + 0.5) / 7
        w = 26.0 * math.sin(math.pi * (0.2 + 0.72 * q)) ** 0.8
        v = W.unit(P(-0.93, -0.36))
        s = np.cross(NEAR, v)
        for e in (-1.0, 1.0):
            for g in (-0.5, 0.5):
                f.plate(b + P(14.0, 11.0) + v * 62.0 * q + s * g * w + NEAR * e * (23.0 - 6.0 * q), W.unit(NEAR * e + s * 0.4 * g), v, (w * 0.46, 3.4, 8.4), "wing")
    for e in (-1.0, 1.0):
        string(f, [b + P(2.0, -20.0, 8.0 * e), b + P(6.0, -44.0, 9.0 * e)], [6.4, 5.0], 0.95, "leg", step=7.4)
        for g in (-1.0, 0.0, 1.0):
            v = W.unit(RIGHT + NEAR * 0.5 * g)
            f.plate(b + P(8.0, -46.0, 9.0 * e) + v * 7.0, UP, v, (3.4, 3.4, 11.0), "leg")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "RhinoBirds": (rhino_birds, "a tank of an animal in folded plates, head down in the grass behind its two horns, with a pair of small birds riding on its back",
        "They do the talking. Each element is its own plant."),
    "NarwhalHole": (narwhal_hole, "a broken shelf of ice, and slanting up past the edge of it a plump mottled swimmer with one long wound tusk",
        "It only came up to breathe. Each element is its own plant."),
    "BowerBird": (bower_bird, "two curved walls of upright sticks with a path between them, a floor set out with berries and flowers, and a bird offering one more",
        "Please take your time and look at everything. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
