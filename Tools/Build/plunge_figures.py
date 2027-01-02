#!/usr/bin/env python3
"""Half in and half out: a whale's tail going down, a hippo with an egret on its head, a fox diving into snow (FigureFlora).

    python3 Tools/Build/plunge_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell
from plains_figures import hose
from waterside_figures import P
from wild_figures import ROOM, UP
import world as W

np = W.np


def whale_fluke():
    """A whale going down: the thick root of its tail standing out of the sea, the two broad flukes spread at the top with a notch between them, water streaming off their back edges, and rings of swell where it went in."""
    f = Figure()
    hose(f, [P(0.0, -128.0, -34.0), P(0.0, -84.0, -20.0), P(0.0, -40.0, -8.0), P(0.0, 34.0, 0.0)], 42.0, 9.0, 15, "stock", around=13, squash=0.78)
    base = P(0.0, 30.0)
    for e in (-1.0, 1.0):                                        # a fluke: from a narrow root out to a swept, drooping tip
        cols = 13
        for i in range(cols):
            q = (i + 0.5) / cols
            x = 142.0 * q
            front = -8.0 + 60.0 * q ** 1.5
            back = max(front + 5.0, 34.0 + 34.0 * math.sin(math.pi * 0.88 * q))
            droop = 30.0 * q ** 2
            m = max(1, int(round((back - front) / 12.0)))
            for k in range(m):
                y = front + (back - front) * (k + 0.5) / m
                for z in (-1.0, 1.0):
                    thick = 4.4 * (1.0 - q * 0.7)
                    f.plate(base + P(x * e, y - droop * 0.4, droop * 0.7 + z * thick), W.unit(NEAR * z + RIGHT * e * 0.20), W.unit(UP + RIGHT * e * 0.20 * (1 - q)), (142.0 / cols * 0.94, 3.0, (back - front) / m * 0.94), "fluke")
        for i in range(8):                                       # water off the back edge
            x = 18.0 + 15.5 * i
            for k in range(2 + (i * 3) % 4):
                f.plate(base + P(x * e, -26.0 + 60.0 * (x / 142.0) ** 1.5 - 15.0 * k, 10.0 + 3.0 * k), NEAR, UP, (3.4, 3.4, 10.0 - 1.2 * k), "drip")
    for r in range(5):                                           # the swell round it
        rr = 50.0 + 23.0 * r
        m = int(TAU * rr / 25.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (r % 2)) / m
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.80
            f.plate(P(0.0, -108.0 + 5.0 * math.cos(r * 2.1), -24.0) + o * rr, W.unit(UP + o * 0.34 * math.sin(r * 2.1)), W.unit(np.cross(UP, o)), (17.0, 4.0, 22.6), "swell")
    for k in range(15):                                          # white water where it stands
        a = TAU * k / 15
        o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.80
        f.plate(P(0.0, -96.0 + 5.0 * (k % 2), -22.0) + o * 40.0, W.unit(o + UP * 0.3), W.unit(UP + o * 0.4), (7.0, 3.4, 17.0), "foam")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def hippo_egret():
    """A hippo in its pool with its mouth wide open, blunt tusks in both jaws, small round ears and eyes on top of its head, its back an island behind, and a thin white egret standing on it."""
    f = Figure()
    c = P(56.0, -86.0, -6.0)
    shell(f, c, RIGHT, UP, NEAR, 82.0, 48.0, 44.0, 9, 25, "back", thick=3.4, hi=0.60)
    hose(f, [P(10.0, -80.0), P(-18.0, -68.0), P(-42.0, -58.0)], 40.0, 32.0, 6, "neck", around=13)
    h = P(-58.0, -46.0)
    shell(f, h, RIGHT, UP, NEAR, 30.0, 30.0, 30.0, 10, 18, "head", thick=3.0, skip=lambda p: float((p - h) @ RIGHT) < -15.0 and abs(float((p - h) @ UP) + 2.0) < 17.0)
    up, down = W.unit(-RIGHT * 0.62 + UP * 0.79), W.unit(-RIGHT * 0.97 - UP * 0.24)
    for v, root, L, out in ((up, h + P(-12.0, 16.0), 74.0, 1.0), (down, h + P(-14.0, -18.0), 70.0, -1.0)):
        o = np.cross(NEAR, v)
        o = o if o @ UP * out > 0 else -o                          # away from the mouth
        for i in range(8):
            q = (i + 0.5) / 8
            w = (25.0 + 12.0 * math.sin(math.pi * min(1.0, q * 0.95)) ** 2) * (1.0 if q < 0.9 else 0.85)
            d = 15.0 + 8.0 * math.sin(math.pi * q)
            m = 14
            for k in range(m):                                   # a blunt box of a jaw, flat on the mouth side
                a = TAU * (k + 0.5 * (i % 2)) / m
                s = NEAR * math.cos(a) * w + o * max(-0.35, math.sin(a)) * d
                f.plate(root + v * L * q + s, W.unit(NEAR * math.cos(a) * d + o * (math.sin(a) if math.sin(a) > -0.35 else -1.0) * w), v, (TAU * (w + d) / 2 / m * 0.92, 3.0, L / 8 * 0.95), "jaw")
        for k in range(7):                                       # the blunt end
            a = -1.2 + 2.4 * k / 6
            f.plate(root + v * (L + 3.0) + NEAR * 27.0 * math.sin(a) + o * 9.0 * math.cos(a), W.unit(v + NEAR * 0.5 * math.sin(a)), o, (9.0, 3.4, 19.0), "jaw")
        for z, x, s in ((-20.0, 0.80, 21.0), (20.0, 0.80, 21.0), (-8.0, 0.93, 14.0), (8.0, 0.93, 14.0)):
            string(f, [root + v * L * x + NEAR * z - o * 5.0, root + v * L * x + NEAR * z - o * (5.0 + s)], [9.0, 5.4], 0.95, "tusk", step=8.0)
    for z in (-1.0, 1.0):
        shell(f, h + P(4.0, 32.0, 17.0 * z), RIGHT, UP, NEAR, 8.4, 8.0, 7.4, 4, 8, "eye", thick=2.6)
        for i in range(2):
            f.plate(h + P(24.0, 31.0 + 8.0 * i, 21.0 * z), W.unit(NEAR * z - RIGHT * 0.5), UP, (10.0 - 2.0 * i, 3.4, 8.0), "ear")
    b = P(70.0, 28.0, 0.0)                                          # the egret
    shell(f, b, W.unit(RIGHT * 0.9 - UP * 0.42), W.unit(UP * 0.9 + RIGHT * 0.42), NEAR, 29.0, 13.0, 12.0, 6, 13, "egret", thick=2.6)
    for i in range(4):
        f.plate(b + W.unit(RIGHT * 0.9 - UP * 0.5) * (29.0 + 8.0 * i), NEAR, W.unit(RIGHT * 0.9 - UP * 0.5), (11.0 - 2.0 * i, 3.0, 8.0), "egret")
    hose(f, [b + P(-22.0, 9.0), b + P(-40.0, 22.0), b + P(-24.0, 44.0), b + P(-32.0, 66.0)], 6.4, 4.4, 11, "egret", around=5)
    k = b + P(-37.0, 71.0)
    shell(f, k, RIGHT, UP, NEAR, 9.6, 7.6, 7.0, 4, 8, "egret", thick=2.4)
    string(f, [k + P(-9.0, -1.0), k + P(-38.0, -7.0)], [5.6, 2.8], 0.9, "bill", step=8.0)
    for z in (-5.0, 6.0):
        string(f, [b + P(0.0, -12.0, z), b + P(4.0, -34.0, z), b + P(-2.0, -66.0, z)], [4.0, 3.4, 3.4], 0.95, "leg", step=8.0)
    for r in range(3):                                           # the pool
        for g in range(24 + 4 * r):
            a = TAU * g / (24 + 4 * r)
            o = P((118.0 + 22.0 * r) * math.cos(a), -92.0, (62.0 + 21.0 * r) * math.sin(a))
            f.plate(o + RIGHT * 10.0, UP, W.unit(P(-(118.0 + 22.0 * r) * math.sin(a), 0.0, (62.0 + 21.0 * r) * math.cos(a))), (6.0, 3.0, 20.0), "ripple")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def fox_dive():
    """A fox diving after a mouse under the snow: its whole body in an arch, nose down, legs off the ground, two great ears and the brush streaming up behind, over a deep drift cut open to show the tunnel and the mouse in it."""
    f = Figure()
    shell(f, P(-40.0, 62.0), W.unit(RIGHT + UP * 0.75), W.unit(UP - RIGHT * 0.75), NEAR, 27.0, 22.0, 17.0, 7, 13, "body", thick=2.8)   # the hips
    hose(f, [P(-40.0, 62.0), P(-4.0, 78.0), P(32.0, 66.0)], 20.0, 20.0, 8, "body", around=12, squash=0.85, bulge=-1.0)
    shell(f, P(38.0, 58.0), W.unit(RIGHT * 0.65 - UP), W.unit(UP * 0.65 + RIGHT), NEAR, 30.0, 21.0, 18.0, 8, 13, "body", thick=2.8)     # the chest
    hose(f, [P(-54.0, 70.0), P(-82.0, 78.0), P(-116.0, 104.0), P(-128.0, 150.0)], 6.0, 5.0, 11, "brush", around=9, bulge=15.0)
    for k in range(5):
        a = TAU * k / 5
        f.plate(P(-129.0, 160.0) + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 3.4, W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), W.unit(UP - RIGHT * 0.2), (5.4, 3.0, 15.0), "brush")
    d = W.unit(-UP + RIGHT * 0.10)
    o = W.unit(np.cross(NEAR, d))
    hose(f, [P(48.0, 44.0), P(57.0, 22.0)], 15.0, 13.0, 3, "neck", around=10)
    h = P(60.0, 0.0)
    shell(f, h, o, d, NEAR, 20.0, 18.0, 17.0, 9, 17, "head", thick=2.6, skip=lambda p: math.hypot(float((p - h) @ d) - 3.0, float((p - h) @ o)) < 4.4)
    hose(f, [h + d * 11.0, h + d * 40.0], 12.0, 5.0, 4, "muzzle", around=7)
    f.plate(h + d * 43.0, NEAR, d, (8.0, 6.0, 5.0), "nose")
    for e, z in ((-1.0, 9.0), (1.0, -9.0)):                       # two great pointed ears, one to each side of the neck
        v = W.unit(-d * 0.62 + o * e)
        for i in range(5):
            f.plate(h - d * 7.0 + o * e * 15.0 + NEAR * (z + 9.0) + v * (3.0 + 7.6 * i), W.unit(NEAR + o * e * 0.1), v, ((22.0, 18.0, 13.0, 8.0, 4.0)[i], 3.4, 7.4), "ear")
    for z, a in ((12.0, 0.0), (-12.0, 12.0)):
        string(f, [P(48.0, 52.0, z), P(92.0 + a, 48.0, z), P(116.0 + a, 18.0, z), P(116.0 + a, -14.0, z)], [15.0, 11.0, 8.0, 8.0], 0.95, "leg", step=8.4)
        f.plate(P(118.0 + a, -21.0, z), NEAR, W.unit(-UP + RIGHT * 0.3), (10.0, 7.0, 9.0), "leg")
        string(f, [P(-46.0, 54.0, z), P(-62.0 - a, 22.0, z), P(-100.0 - a, 6.0, z), P(-122.0 - a, -26.0, z)], [21.0, 15.0, 9.0, 8.0], 0.95, "leg", step=8.4)
        f.plate(P(-128.0 - a, -33.0, z), NEAR, W.unit(-UP - RIGHT * 0.5), (9.0, 7.0, 11.0), "leg")
    n = W.unit(NEAR)
    top = lambda x: -62.0 - 7.0 * math.sin(x * 0.024 + 0.8) + 0.0
    m = P(66.0, -126.0, 14.0)

    def dug(x, y):
        """Less than nothing inside the mouse's tunnel."""
        w = -124.0 + 9.0 * math.sin(x * 0.035)
        return abs(y - w) - 18.0 if -96.0 < x < 104.0 else 99.0
    j = 0
    y = -166.0
    while y < -58.0:                                             # the front of the drift
        for i in range(-13, 13):
            x = i * 12.6 + (6.3 if j % 2 else 0.0)
            if y + 5.0 > top(x) or dug(x, y) < 4.0 or abs(x) > 156.0:
                continue
            f.plate(P(x, y, 17.0 + 1.5 * math.sin(i * 2.1 + j)), n, UP, (11.8, 5.0, 11.4), "snow")
        y += 12.0
        j += 1
    for i in range(16):                                          # its surface, running back
        x = -152.0 + 20.2 * i
        for k in range(3):
            f.plate(P(x + 8.0 * (k % 2), top(x), 4.0 - 22.0 * k), W.unit(UP + RIGHT * 0.12), RIGHT, (21.0, 4.4, 19.4), "crust")
    for i in range(17):                                          # the tunnel's floor and roof
        x = -92.0 + 11.8 * i
        for e in (-1.0, 1.0):
            w = -124.0 + 9.0 * math.sin(x * 0.035) + 18.0 * e
            f.plate(P(x, w, -2.0), UP, RIGHT, (30.0, 2.8, 11.2), "tunnel")
    shell(f, m, RIGHT, UP, NEAR, 18.0, 12.0, 11.0, 6, 11, "mouse", thick=2.4)
    hose(f, [m + P(13.0, -1.0), m + P(27.0, -4.0)], 6.6, 2.6, 3, "mouse", around=6)
    for z in (-5.0, 6.0):
        f.plate(m + P(10.0, 11.0, z), NEAR, UP, (11.0, 2.8, 11.0), "mouse")
    string(f, [m + P(-16.0, -4.0), m + P(-36.0, -7.0), m + P(-56.0, -3.0)], [3.4, 2.8, 2.4], 0.9, "mouse", step=8.0)
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "WhaleFluke": (whale_fluke, "a whale's tail standing out of the sea as it goes down, water streaming off both flukes",
        "Count to three thousand. Each element is its own plant."),
    "HippoEgret": (hippo_egret, "a hippo in its pool with its mouth wide open, and a thin white bird standing on its back",
        "One of them is yawning. Each element is its own plant."),
    "FoxDive": (fox_dive, "a fox in an arch over a drift of snow, nose down, and a mouse in its tunnel underneath",
        "It heard you from thirty feet away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
