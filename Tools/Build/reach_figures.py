#!/usr/bin/env python3
"""Reaching for it: an elephant at a high bough, a puffin home with fish, and a toad under a toadstool."""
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


def elephant_reach():
    """A bull elephant stretching its trunk straight up to a leafy bough: domed head thrown back, one great ear spread, tusks, a sagging barrel on four pillars, and the tree it is robbing."""
    f = Figure()
    foot = -112.0
    body(f, [P(112.0, 0.0), P(104.0, 4.0), P(78.0, 8.0), P(46.0, 6.0), P(16.0, 14.0), P(0.0, 22.0)], [16.0, 33.0, 43.0, 45.0, 40.0, 26.0], [15.0, 30.0, 37.0, 38.0, 33.0, 22.0], 15, 23, "body", thick=4.6)
    h = P(-14.0, 40.0)
    shell(f, h, W.unit(P(-0.6, 0.8)), W.unit(P(0.8, 0.6)), NEAR, 33.0, 28.0, 25.0, 11, 18, "head", thick=3.8,
          skip=lambda p: math.hypot(float((p - h) @ RIGHT) + 12.0, float((p - h) @ UP) - 2.0) < 5.2)
    hose(f, [P(-32.0, 46.0), P(-50.0, 58.0), P(-56.0, 84.0), P(-50.0, 112.0), P(-58.0, 134.0)], 13.0, 5.4, 24, "trunk", around=9)
    for e in (-1.0, 1.0):                                        # the tusks
        string(f, [P(-32.0, 28.0, 13.0 * e), P(-52.0, 22.0, 17.0 * e), P(-70.0, 30.0, 17.0 * e), P(-80.0, 44.0, 14.0 * e)], [7.4, 6.6, 5.4, 3.6], 0.95, "tusk", step=8.0)
        c = P(6.0, 40.0, 41.0 * e)                                 # the ears, flaring back and out
        fl = W.unit(RIGHT * 0.93 + NEAR * 0.36 * e)
        n = W.unit(np.cross(fl, UP))
        for i in range(5):
            r = 8.0 + 11.4 * i
            m = 5 + 3 * i
            for k in range(m):
                a = -2.05 + 3.55 * (k + 0.5) / m
                q = fl * math.cos(a) * 0.94 + UP * math.sin(a) * (1.36 if a < 0 else 0.80)
                f.plate(c + q * r, n, W.unit(q), (3.55 * r / m * 0.92, 3.4, 10.4), "ear")
    for x, z in ((24.0, 22.0), (12.0, -22.0), (100.0, 20.0), (88.0, -20.0)):        # four pillars
        hose(f, [P(x, -14.0, z), P(x - 2.0, -58.0, z), P(x, foot + 8.0, z)], 19.0, 15.6, 11, "leg", around=10)
        for g in range(4):
            f.plate(P(x - 15.0, foot + 6.0, z + 7.4 * (g - 1.5)), W.unit(P(-1.0, 0.3)), UP, (6.2, 4.0, 7.0), "nail")
    string(f, [P(118.0, 14.0), P(126.0, -10.0), P(126.0, -44.0)], [5.4, 4.4, 4.0], 0.95, "tail", step=8.0)
    for g in range(3):
        f.plate(P(126.0 + 4.0 * (g - 1), -54.0), NEAR, W.unit(P(0.2 * (g - 1), -1.0)), (3.6, 3.4, 14.0), "tail")
    hose(f, [P(-118.0, foot), P(-112.0, -60.0), P(-116.0, 0.0), P(-108.0, 60.0), P(-112.0, 120.0)], 15.0, 9.0, 26, "tree", around=9)      # the tree
    for a, b in ((P(-108.0, 84.0), P(-60.0, 146.0)), (P(-110.0, 104.0), P(-90.0, 158.0)), (P(-112.0, 96.0), P(-150.0, 140.0))):
        string(f, [a, (a + b) * 0.5 + UP * 5.0, b], [8.0, 6.4, 5.0], 0.95, "bough", step=9.0)
    for c, r in ((P(-52.0, 150.0), 20.0), (P(-92.0, 166.0), 25.0), (P(-152.0, 146.0), 22.0), (P(-24.0, 158.0, -6.0), 15.0), (P(-122.0, 156.0, 14.0), 18.0)):      # leaves
        m = int(1.5 * r)
        for k in range(m):
            z = 1.0 - 2.0 * (k + 0.5) / m
            a = k * 2.39996
            v = W.unit(RIGHT * math.cos(a) * math.sqrt(1 - z * z) + NEAR * math.sin(a) * math.sqrt(1 - z * z) + UP * z)
            f.plate(c + (RIGHT * float(v @ RIGHT) * 1.25 + NEAR * float(v @ NEAR) + UP * float(v @ UP) * 0.62) * r, v, W.unit(np.cross(v, UP) + 0.01 * RIGHT), (7.0, 3.4, 11.0), "leaf")
    for i in range(5):                                           # the ground, in long tiles
        for k in range(10):
            f.plate(P(-122.0 + 27.0 * k + 13.0 * (i % 2), foot - 6.0, -44.0 + 22.0 * i), UP, RIGHT, (19.0, 5.0, 24.0), "ground")
    lit(f, clear=24.0, far=170.0)
    return f.finish(38.0, heart=ROOM)


def puffin_home():
    """A puffin home on the cliff top with a bill full of sand eels: a stout upright bird, a dark eye with a line behind it, a tall three-sided bill in bands with fish laid crosswise in it, wings half open, and big webbed feet."""
    f = Figure()
    foot = -86.0
    body(f, [P(52.0, -62.0), P(42.0, -46.0), P(24.0, -18.0), P(8.0, 14.0), P(-2.0, 42.0), P(-6.0, 56.0)], [9.0, 26.0, 40.0, 38.0, 26.0, 20.0], [8.0, 24.0, 36.0, 34.0, 24.0, 19.0], 19, 21, "body", thick=3.6)
    h = P(-14.0, 76.0)

    def cheek(p):
        u, v = float((p - h) @ RIGHT), float((p - h) @ UP)
        return math.hypot(u + 9.0, v - 5.0) < 6.8 or (-9.0 < u < 13.0 and abs(v - 5.0 + 0.12 * (u + 9.0)) < 2.2)
    shell(f, h, RIGHT, UP, NEAR, 29.0, 27.0, 25.0, 12, 21, "head", thick=3.0, skip=cheek)
    for e in (-1.0, 1.0):                                        # the eye, in its pale cheek
        shell(f, h + P(-9.0, 5.0, 19.0 * e), RIGHT, UP, NEAR, 4.2, 4.2, 3.4, 3, 7, "eye", thick=2.2)
    for i in range(7):                                           # the bill: tall at the face, banded, closing to a hooked point
        q = (i + 0.5) / 7
        x = h + P(-31.0 - 46.0 * q, -3.0 - 9.0 * q * q)
        tall = 38.0 * (1.0 - q) ** 0.80 + 3.0
        n = max(1, int(tall / 9.0 + 0.5))
        for e in (-1.0, 1.0):
            for g in range(n):
                y = tall * ((g + 0.5) / n - 0.5)
                f.plate(x + UP * y + NEAR * e * (2.0 + 12.0 * (1.0 - q) * (1.0 - (2.0 * y / tall) ** 2 * 0.6)), W.unit(NEAR * e - RIGHT * 0.3), UP, (6.0, 3.6, tall / n * 0.90), "bill")
    for k in range(5):                                           # the catch: five whole fish laid crosswise, each clear of the next
        x = h + P(-37.0 - 8.4 * k, -12.0 + 0.6 * k)
        for e in (-1.0, 1.0):                                    # heads one side, tails the other
            way = [x + NEAR * 4.0 * e, x + NEAR * 17.0 * e + UP * (-3.0), x + NEAR * 28.0 * e + UP * (-14.0), x + NEAR * 33.0 * e + UP * (-29.0)]
            string(f, way, [5.0, 6.4, 5.0, 2.6], 0.95, "fish", step=7.0)
            for g in (-1.0, 1.0):
                f.plate(way[3] + P(2.0 * g, -5.6), NEAR, W.unit(P(0.42 * g, -1.0)), (3.0, 3.0, 8.0), "fish")
    for e in (-1.0, 1.0):                                        # the folded wings
        for i in range(7):                                       # half open, just landed
            for g in range(4):
                q = (i + 0.5) / 7
                out = W.unit(P(0.62, 0.42) + NEAR * 0.66 * e)
                back = W.unit(P(0.62, -0.78))
                f.plate(P(12.0, 22.0) + NEAR * e * 32.0 + out * 84.0 * q + back * ((10.5 - 3.0 * q) * (g - 1.0) + 14.0 * q * q), W.unit(np.cross(out, back)), back, (11.0, 3.6, 9.6 - 2.8 * q), "wing")
        string(f, [P(18.0, -50.0, 15.0 * e), P(4.0, foot + 5.0, 17.0 * e)], [8.4, 7.4], 0.95, "leg", step=8.0)
        for g in range(3):                                       # webbed feet
            v = W.unit(-RIGHT + NEAR * 0.45 * (g - 1))
            for i in range(3):
                f.plate(P(4.0, foot + 5.0, 19.0 * e) + v * (6.0 + 8.0 * i), UP, v, (6.0 + 4.4 * i, 4.4, 8.4), "foot")
    for k in range(64):                                          # turf, with the burrow left open
        a = k * 2.39996
        d = 13.4 * math.sqrt(k + 0.5)
        p = P(28.0, foot - 5.0) + RIGHT * math.cos(a) * d * 1.05 + NEAR * math.sin(a) * d * 0.74
        f.plate(p, W.unit(UP + P(0.12 * math.sin(k), 0.0, 0.12 * math.cos(k))), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (17.0, 6.0, 17.0), "turf")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def toad_shelter():
    """A fat toad sitting under a toadstool: a wide spotted cap on a ringed stem, and below its edge a squat warty body on bent legs, a broad shut mouth and a great round eye."""
    f = Figure()
    foot = -92.0
    c = P(26.0, 34.0)
    rows = 9
    for i in range(rows):                                        # the cap
        t = 0.10 + 1.42 * (i + 0.5) / rows
        r, y = 118.0 * math.sin(t), 62.0 * math.cos(t)
        m = max(5, int(TAU * r / 15.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a)
            p = c + v * r + UP * y
            spot = False
            for g in range(17):                                  # the spots, left dark
                b = g * 2.39996
                tt = 0.22 + 1.15 * math.sqrt((g + 0.5) / 17)
                s = c + (RIGHT * math.cos(b) + NEAR * math.sin(b)) * 118.0 * math.sin(tt) + UP * 62.0 * math.cos(tt)
                spot |= float(np.linalg.norm(p - s)) < 11.5
            if spot:
                continue
            nrm = W.unit(v * math.sin(t) * 0.62 + UP * math.cos(t) * 1.18)
            f.plate(p, nrm, W.unit(v * math.cos(t) * 118.0 - UP * math.sin(t) * 62.0), (TAU * r / m * 0.88, 4.4, 17.6), "cap")
    for k in range(34):                                          # the gills
        a = TAU * k / 34
        v = RIGHT * math.cos(a) + NEAR * math.sin(a)
        for g in range(3):
            f.plate(c + v * (38.0 + 28.0 * g) + UP * 2.0, W.unit(np.cross(v, UP)), v, (9.0, 3.0, 24.0), "gill")
    s0 = P(66.0, 0.0, -14.0)
    hose(f, [P(78.0, foot, -24.0), P(70.0, -40.0, -22.0), P(56.0, 32.0, -14.0)], 23.0, 17.0, 14, "stem", around=13)
    for k in range(15):                                          # its ring
        a = TAU * k / 15
        v = RIGHT * math.cos(a) + NEAR * math.sin(a)
        f.plate(P(62.0, 0.0, -18.0) + v * 27.0, W.unit(v + UP * 0.6), v, (9.6, 3.6, 15.0), "ring")
    ax = W.unit(P(-0.86, 0.34, 0.38))                              # it sits up and half turns to the viewer
    side = W.unit(np.cross(ax, UP))
    side = side if side @ NEAR > 0 else -side
    top = W.unit(np.cross(side, ax))
    top = top if top @ UP > 0 else -top
    b0 = P(-20.0, -52.0, 40.0)
    h = b0 + ax * 40.0 + top * 5.0
    shell(f, b0, ax, top, side, 42.0, 31.0, 40.0, 13, 23, "toad", thick=3.8, skip=lambda p: float((p - h) @ ax) > -4.0)

    def face(p):
        u, v = float((p - h) @ ax), float((p - h) @ top)
        return abs(v + 5.0) < 2.7 and u > 2.0
    shell(f, h, ax, top, side, 30.0, 23.0, 34.0, 12, 24, "head", thick=3.4, skip=face)
    for e in (-1.0, 1.0):
        c1 = h + top * 21.0 + side * 21.0 * e + ax * 5.0
        look = W.unit(ax * 0.55 + side * 0.80 * e + top * 0.25)
        s1 = W.unit(np.cross(look, top))
        s2 = np.cross(s1, look)
        for i, (rr, dd) in enumerate(((13.0, -3.0), (10.0, 5.0))):    # lids round a dark eye with a light in it
            m = 11 - i
            for k in range(m):
                a = TAU * (k + 0.5 * i) / m
                v = s1 * math.cos(a) + s2 * math.sin(a)
                f.plate(c1 + v * rr + look * dd, W.unit(v + look * 0.7 * i), W.unit(np.cross(look, v)), (TAU * rr / m * 0.72, 3.6, 7.0), "eye")
        shell(f, c1 + look * 3.0, s1, s2, look, 5.4, 3.0, 3.4, 3, 7, "eye", thick=2.4)
        for a, b, d, w in ((b0 + ax * 26.0 - top * 10.0 + side * 34.0 * e, b0 + ax * 30.0 - top * 22.0 + side * 52.0 * e, None, 11.0),
                           (b0 - ax * 18.0 - top * 4.0 + side * 38.0 * e, b0 + ax * 6.0 - top * 12.0 + side * 56.0 * e, None, 16.0)):
            d = b + ax * (10.0 if w < 12.0 else -14.0)
            d = d + UP * (foot + 6.0 - float(d @ UP))
            hose(f, [a, b, d], w, w * 0.62, 7, "leg", around=8)
            for g in range(4):
                v = W.unit(W.unit(P(-0.9, 0.0, 0.42)) + W.unit(P(0.42, 0.0, 0.9)) * 0.42 * (g - 1.5))
                f.plate(d + v * 12.0 - UP * 3.0, UP, v, (4.4, 4.0, 16.0), "toe")
    for k in range(26):                                          # warts
        a = k * 2.39996
        u = 0.30 - 1.05 * (k + 0.5) / 26
        w = math.sqrt(1.0 - u * u)
        b = 1.25 * math.sin(a)
        v = ax * u + (top * math.cos(b) + side * math.sin(b)) * w
        p = b0 + ax * 45.0 * u + (top * 35.0 * math.cos(b) + side * 44.0 * math.sin(b)) * w
        if float((p - h) @ ax) > -14.0:
            continue
        f.plate(p, v, W.unit(np.cross(v, side)), (6.0, 6.0, 6.0), "wart")
    for k in range(60):                                          # leaf litter
        a = k * 2.39996
        d = 14.6 * math.sqrt(k + 0.5)
        f.plate(P(12.0, foot - 5.0) + RIGHT * math.cos(a) * d * 1.05 + NEAR * math.sin(a) * d * 0.80, W.unit(UP + P(0.25 * math.sin(k), 0.0, 0.25 * math.cos(k * 1.3))), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (13.0, 4.0, 20.0), "litter")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "ElephantReach": (elephant_reach, "a tree with a leafy bough, and under it a huge grey animal on four pillars with its trunk straight up among the leaves",
        "The lower ones are finished. Each element is its own plant."),
    "PuffinHome": (puffin_home, "cliff-top turf, and on it a stout upright bird with a banded bill full of small fish",
        "Ten at a time, all facing alternate ways. Each element is its own plant."),
    "ToadShelter": (toad_shelter, "a wide spotted cap on a ringed stem, and a fat warty sitter with a great round eye keeping dry beneath it",
        "It is not a stool. It is a roof. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
