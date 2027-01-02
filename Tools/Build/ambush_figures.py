#!/usr/bin/env python3
"""Ambush and ease: a kingfisher coming up with a fish, a mantis waiting on a stem, and a walrus hauled out."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def kingfisher_rise():
    """A kingfisher bursting up out of the water with a fish crosswise in its bill: wings thrown up and back, stub of a tail, dagger bill, and under it a crown of splash with drops flying and rings running out."""
    f = Figure()
    for i, r in enumerate((58.0, 84.0, 112.0)):                    # rings
        m = int(TAU * r / 21.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            f.plate(P(0.0, -118.0) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r * 0.62, UP, W.unit(-RIGHT * math.sin(a) + NEAR * 0.62 * math.cos(a)), (6.4, 3.4, 17.4), "water")
    n = 13
    for k in range(n):                                           # the crown of the splash, spikes of two heights and a bead on each
        a = TAU * k / n
        o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.72
        tall = 58.0 if k % 2 else 38.0
        for i in range(5):
            q = (i + 0.5) / 5
            v = W.unit(UP + o * (0.25 + 0.9 * q))
            f.plate(P(0.0, -118.0) + o * (31.0 + 27.0 * q * q) + UP * tall * q, W.unit(o - UP * 0.4 * q), v, (15.0 - 9.0 * q, 3.4, tall / 5 * 0.98), "splash")
        shell(f, P(0.0, -118.0) + o * 67.0 + UP * (tall + 11.0), RIGHT, UP, NEAR, 5.0, 5.0, 5.0, 3, 6, "drop", thick=2.4)
    way = [P(34.0, -56.0), P(26.0, -44.0), P(14.0, -20.0), P(2.0, 6.0), P(-6.0, 26.0)]          # the bird, going up to the left
    move = P(24.0, 8.0)
    way = [p + move for p in way]
    body(f, way, [9.0, 18.0, 25.0, 23.0, 17.0], [9.0, 17.0, 23.0, 21.0, 16.0], 14, 15, "bird")
    h = P(-10.0, 42.0) + move
    d = W.unit(P(-0.90, 0.44))
    o = W.unit(P(0.44, 0.90))
    shell(f, h, d, o, NEAR, 25.0, 20.0, 18.0, 9, 16, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 8.0, float((p - h) @ o) - 4.0) < 5.0)
    for i in range(5):                                           # a ragged crest
        v = W.unit(-d * (0.9 - 0.2 * i) + o * (0.1 + 0.25 * i))
        for g in range(2):
            f.plate(h + v * (24.0 + 8.0 * g), NEAR, v, (6.0 - 2.0 * g, 4.0, 7.6), "head")
    for i in range(9):                                           # the bill
        q = (i + 0.5) / 9
        for g in (-1.0, 1.0):
            f.plate(h + d * (26.0 + 52.0 * q) + o * g * (5.6 - 3.0 * q), W.unit(o * g), d, (14.0 - 10.0 * q, 6.4 - 2.6 * q, 5.5), "bill")
    fish = h + d * 66.0 + NEAR * 13.0                             # the fish, held across the bill, head up
    x = W.unit(P(0.42, 0.91))
    y = W.unit(np.cross(NEAR, x))
    top = fish + x * 34.0
    body(f, [top, fish + x * 24.0, fish + x * 6.0, fish - x * 14.0, fish - x * 30.0], [4.0, 10.0, 12.6, 9.0, 3.6], [3.0, 6.0, 7.0, 5.0, 2.6], 11, 11, "fish", thick=2.6,
         skip=lambda p: math.hypot(float((p - top) @ x) + 10.0, float((p - top) @ y)) < 3.6)
    for e in (-1.0, 1.0):
        v = W.unit(-x + y * 0.62 * e)
        for g in range(3):
            f.plate(fish - x * 30.0 + v * (6.0 + 6.4 * g), NEAR, v, (5.0 + 2.6 * g, 3.4, 6.0), "fish")
        for g in range(2):
            f.plate(fish + x * (6.0 - 7.0 * g) + y * e * (17.0 - 2.0 * g), NEAR, W.unit(y * e - x * 0.6), (6.0, 3.0, 7.0), "fish")
    for i in range(4):                                           # a stub of a tail
        v = W.unit(P(0.42, -0.90))
        for k in (-1.0, 0.0, 1.0):
            f.plate(way[0] + v * (8.0 + 8.4 * i) + NEAR * k * 8.0, W.unit(P(0.90, 0.42)), v, (7.6, 3.4, 8.0), "tail")
    for e in (-1.0, 1.0):                                        # the wings, up and back
        root = P(12.0, 14.0, 17.0 * e) + move
        s = W.unit(P(0.62, 0.70, 0.52 * e))
        back = W.unit(P(0.66, -0.72, 0.10 * e))
        n_ = W.unit(np.cross(s, back))
        for i in range(8):
            q = (i + 0.5) / 8
            L = 46.0 * (1.0 - 0.45 * q ** 2)
            v = W.unit(back + s * 0.95 * q)
            for g in range(4):
                f.plate(root + s * 92.0 * q + v * (L * (g + 0.5) / 4 - 9.0), n_, v, (10.8, 3.2, L / 4 * 0.93), "wing")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def mantis_stem():
    """A praying mantis on a flowering stem: a three-cornered head with an eye at each corner, a long thin upright neck, spined forelegs folded as if at prayer, wings laid along a leaf of a body, and thin stilt legs."""
    f = Figure()
    string(f, [P(60.0, -122.0), P(48.0, -88.0), P(16.0, -70.0), P(-34.0, -78.0), P(-86.0, -60.0), P(-112.0, -20.0)], [13.0, 12.0, 11.0, 10.0, 9.0, 7.0], 0.95, "stem", step=9.4)
    c = P(-116.0, 2.0)
    for k in range(9):                                           # a flower at the end of it
        a = TAU * k / 9
        v = W.unit(RIGHT * math.cos(a) + UP * (0.55 * math.sin(a) + 0.35) + NEAR * math.sin(a) * 0.8)
        for g in range(3):
            f.plate(c + v * (10.0 + 9.4 * g), W.unit(np.cross(v, np.cross(v, UP) + RIGHT * 0.01)), v, ((9.0, 14.0, 10.0)[g], 3.2, 8.8), "flower")
    shell(f, c + UP * 5.0, RIGHT, UP, NEAR, 8.0, 7.0, 8.0, 4, 8, "flower", thick=3.0)
    for at, v in ((P(52.0, -102.0), P(0.9, 0.35)), (P(-4.0, -76.0), P(-0.2, -1.0)), (P(38.0, -86.0), P(-0.7, -0.75))):
        v = W.unit(v)
        s = np.cross(NEAR, v)
        for i in range(7):
            w = 19.0 * math.sin(math.pi * (0.10 + 0.82 * (i + 0.5) / 7))
            for e in (-1.0, 1.0):
                f.plate(at + v * (11.0 + 9.4 * i) + s * e * w * 0.52, W.unit(NEAR - s * e * 0.3), v, (w, 3.0, 8.8), "leaf")
    tail, waist, neck = P(118.0, -24.0), P(26.0, 0.0), P(-20.0, 74.0)
    body(f, [tail, P(92.0, -18.0), P(58.0, -8.0), waist], [4.0, 14.0, 16.0, 9.0], [4.0, 12.0, 14.0, 8.0], 16, 11, "body", thick=3.0)
    d = W.unit(tail - waist)
    o = W.unit(P(0.25, 0.97))
    for i in range(13):                                          # the wings, a roof along the back
        q = (i + 0.5) / 13
        w = 20.0 * math.sin(math.pi * (0.14 + 0.78 * q)) ** 0.7
        for e in (-1.0, 1.0):
            f.plate(waist + (tail - waist) * 1.12 * q + o * (22.0 - 9.0 * q) + NEAR * e * w * 0.42, W.unit(o + NEAR * e * 0.9), d, (w, 3.0, 7.6), "wing")
    body(f, [waist + P(-2.0, 2.0), P(12.0, 24.0), P(-4.0, 50.0), neck], [8.0, 6.4, 6.4, 7.4], [7.6, 6.0, 7.0, 9.0], 15, 8, "neck", thick=2.8)
    h = neck + P(-9.0, 13.0)                                       # the head, a triangle with its point down
    x = W.unit(P(-0.62, 0.0, 0.78))
    face = W.unit(P(-0.78, 0.0, -0.62))
    for i in range(5):
        w = 21.0 - 4.6 * i
        m = max(1, int(round(w / 7.0)))
        for z in (-1.0, 1.0):
            for k in range(m):
                f.plate(h + UP * (8.0 - 6.6 * i) + x * (k - (m - 1) / 2) * w / m * 1.7 + face * z * 4.6, face, UP, (w / m * 1.55, 3.0, 6.0), "head")
    for e in (-1.0, 1.0):
        shell(f, h + x * e * 23.0 + UP * 9.0, x, UP, face, 9.4, 11.4, 9.0, 5, 9, "eye", thick=2.8)
        string(f, [h + x * e * 6.0 + UP * 13.0, h + x * e * 16.0 + UP * 38.0, h + x * e * 36.0 + UP * 62.0 - RIGHT * 8.0], [3.4, 3.0, 2.4], 0.95, "feeler", step=8.6)
        sh = P(-14.0, 56.0, 8.0 * e)                               # the arms: down, sharply up, and the hook folded back
        el = P(-42.0, 22.0, 13.0 * e)
        wr = P(-66.0, 62.0, 13.0 * e)
        string(f, [sh, el], [8.4, 9.0], 0.95, "arm", step=8.0)
        v = W.unit(wr - el)
        s = W.unit(np.cross(NEAR, v))
        s = s if s @ RIGHT > 0 else -s
        for i in range(5):
            f.plate(el + v * (6.0 + 9.4 * i), s, v, (8.0, 13.0 - 1.2 * i, 8.8), "arm")
            f.plate(el + v * (6.0 + 9.4 * i) + s * 11.0, NEAR, s, (3.4, 3.4, 8.0), "spine")
        string(f, [wr + v * 4.0 + s * 3.0, wr + s * 17.0 - v * 6.0, el + s * 20.0 + v * 14.0], [6.0, 5.0, 3.0], 0.95, "arm", step=7.4)
        for x0, kx, ky, fx, fy in ((34.0, 14.0, 34.0, -8.0, -64.0), (56.0, 84.0, 22.0, 50.0, -82.0)):    # stilts
            string(f, [P(x0, -8.0, 9.0 * e), P(kx, ky - 26.0, 40.0 * e), P(fx, fy, 9.0 * e)], [5.6, 4.6, 3.8], 0.95, "leg", step=8.4)
    lit(f)
    return f.finish(38.0, heart=ROOM)


def walrus_haul():
    """A walrus hauled out on a rock: a hill of a body, wrinkled in rolls, a small head thrown up with two long straight tusks and a cushion of bristles, and flippers folded under it."""
    f = Figure()
    for i in range(5):                                           # the rock
        for k in range(24):
            a = TAU * (k + 0.5 * (i % 2)) / 24
            r = 104.0 + 5.0 * i + 6.0 * math.sin(k * 2.3 + i)
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.62
            f.plate(P(14.0, -96.0 - 13.0 * i) + o * r, W.unit(o + UP * 0.3), W.unit(np.cross(o, UP)), (12.0, 7.0, TAU * r * 0.8 / 24 * 0.9), "rock")
            if i > 2:
                continue
    for i in range(6):
        r = 12.0 + 17.0 * i
        m = int(TAU * r * 0.82 / 19.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.62
            f.plate(P(14.0, -92.0) + o * r, UP, W.unit(np.cross(o, UP)), (11.0 + 3.0 * abs(math.cos(a)), 5.0, TAU * r * 0.8 / m * 0.86), "rock")
    way = [P(118.0, -76.0), P(94.0, -66.0), P(58.0, -50.0), P(20.0, -38.0), P(-14.0, -12.0), P(-34.0, 22.0), P(-40.0, 44.0)]
    high = [6.0, 19.0, 35.0, 46.0, 43.0, 30.0, 25.0]
    body(f, way, high, [8.0, 22.0, 38.0, 46.0, 40.0, 28.0, 24.0], 29, 21, "body", thick=4.4,
         skip=lambda p: abs((float(p @ RIGHT) * 0.8 - float(p @ UP) * 0.6) % 26.0 - 13.0) < 1.6 and float(p @ RIGHT) < 60.0)
    h = P(-50.0, 60.0)
    shell(f, h, RIGHT, UP, NEAR, 26.0, 21.0, 21.0, 9, 16, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ RIGHT) + 7.0, float((p - h) @ UP) - 7.0) < 4.8)
    m0 = h + P(-23.0, -6.0)
    for e in (-1.0, 1.0):                                        # the cushions of the lip, bristled
        shell(f, m0 + NEAR * e * 9.0, RIGHT, UP, NEAR, 12.0, 11.0, 9.0, 5, 10, "lip", thick=2.6)
        for k in range(7):
            v = W.unit(P(-0.8, -0.5 + 0.16 * k, 0.9 * e))
            f.plate(m0 + NEAR * e * 11.0 + v * 16.0, W.unit(np.cross(v, UP)), v, (2.8, 2.8, 10.0), "bristle")
        d = W.unit(P(-0.16, -1.0, 0.10 * e))
        for i in range(8):                                       # the tusks
            for g in (-1.0, 1.0):
                f.plate(m0 + P(-3.0, -12.0, 8.0 * e) + d * (5.0 + 8.6 * i) + RIGHT * (g * (3.4 - 0.2 * i) + 0.10 * i * i), W.unit(RIGHT * g), d, (8.0 - 0.6 * i, 3.4, 8.2), "tusk")
        hand = P(-40.0, -80.0, 46.0 * e)                           # the front flippers
        string(f, [P(-28.0, -34.0, 38.0 * e), P(-32.0, -62.0, 46.0 * e), hand], [19.0, 16.0, 14.0], 0.95, "flipper", step=8.4)
        for k in range(4):
            v = W.unit(-RIGHT + NEAR * (0.25 * (k - 1.5) + 0.3 * e))
            f.plate(hand + v * 13.0 - UP * 4.0, UP, v, (6.4, 4.6, 20.0), "flipper")
            v = W.unit(RIGHT + NEAR * (0.22 * (k - 1.5) + 0.35 * e) - UP * 0.12)
            f.plate(P(120.0, -80.0, 9.0 * e) + v * 12.0, UP, v, (6.0, 4.4, 18.0), "flipper")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "KingfisherRise": (kingfisher_rise, "a crown of splash and rings running out, and over it a bird going up with a fish crosswise in its bill",
        "In and out before the sound. Each element is its own plant."),
    "MantisStem": (mantis_stem, "a flowering stem, and on it a thin upright hunter with a three-cornered head and its spined arms folded",
        "It is not praying. Each element is its own plant."),
    "WalrusHaul": (walrus_haul, "a hill of a body in rolls upon a rock, its small bristled head thrown up over two long tusks",
        "This rock is taken. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
