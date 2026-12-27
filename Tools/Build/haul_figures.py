#!/usr/bin/env python3
"""Hauls: a pelican with a fish in its pouch, a hermit crab under its shell, and a beaver at a tree."""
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


def pelican_catch():
    """A pelican on a mooring rock with a fish in its bill: a heavy boat of a body, the neck in an S, a bill longer than its neck with the pouch hanging full under it, and the tail of a fish sticking out."""
    f = Figure()
    body(f, [P(92.0, -52.0), P(72.0, -40.0), P(44.0, -30.0), P(16.0, -26.0), P(-8.0, -20.0)], [7.0, 20.0, 30.0, 32.0, 20.0], [8.0, 19.0, 28.0, 28.0, 18.0], 17, 17, "body")
    neck = [P(-4.0, -12.0), P(-24.0, 6.0), P(-20.0, 32.0), P(2.0, 50.0), P(4.0, 74.0), P(-10.0, 88.0)]
    body(f, neck, [17.0, 13.0, 10.6, 10.0, 10.0, 11.0], [16.0, 12.0, 10.0, 9.4, 9.4, 10.0], 20, 9, "neck", thick=3.0)
    h = P(-18.0, 92.0)

    def eye(p):
        return math.hypot(float((p - h) @ RIGHT) + 3.0, float((p - h) @ UP) - 4.0) < 4.2
    shell(f, h, RIGHT, UP, NEAR, 18.0, 14.0, 12.0, 7, 13, "head", thick=2.8, skip=eye)
    for i in range(3):                                           # a tuft behind
        v = W.unit(RIGHT + UP * (0.45 - 0.35 * i))
        f.plate(h + RIGHT * 14.0 + UP * (7.0 - 6.0 * i) + v * 9.0, NEAR, v, (4.0, 3.0, 11.0), "head")
    d = W.unit(P(-0.90, -0.43))
    o = W.unit(P(-0.43, 0.90))
    base = h + d * 15.0
    for i in range(15):
        q = (i + 0.5) / 15
        w = 8.6 - 3.6 * q
        f.plate(base + d * 118.0 * q + o * 2.0, o, d, (2.1 * w, 3.6, 7.5), "bill")                      # the top of the bill
        dip = 40.0 * math.sin(math.pi * min(1.0, q * 1.06) ** 0.80) ** 0.8                              # the pouch under it
        rows = max(1, int(round(dip / 8.6)))
        for e in (-1.0, 1.0):
            for k in range(rows):
                u = (k + 0.5) / rows
                b = w + 6.0 * math.sin(math.pi * u * 0.9)
                f.plate(base + d * 118.0 * q - o * (2.6 + dip * u) + NEAR * e * b * (1.0 - 0.72 * u ** 3), W.unit(NEAR * e - o * u * 1.3), d, (dip / rows * 0.94, 3.0, 7.5), "pouch")
    f.plate(base + d * 121.0 - o * 4.0, d, o, (6.0, 4.0, 11.0), "bill")
    t = base + d * 62.0 + o * 7.0                                  # the tail of the fish, up out of the bill
    for i in range(3):
        f.plate(t + o * (1.0 + 7.6 * i), NEAR, o, (21.0 - 5.0 * i, 7.0, 7.2), "fish")
    for e in (-1.0, 1.0):
        v = W.unit(o + d * 0.75 * e)
        for i in range(3):
            f.plate(t + o * 20.0 + v * (6.0 + 7.4 * i), NEAR, v, ((10.0, 14.0, 9.0)[i], 5.0, 7.0), "fish")
    for i in range(10):                                          # the folded wing
        q = (i + 0.5) / 10
        w = 40.0 * math.sin(math.pi * (0.20 + 0.72 * q)) ** 0.8
        v = W.unit(P(98.0, -26.0))
        s = np.cross(NEAR, v)
        for e in (-1.0, 1.0):
            for k in range(3):
                f.plate(P(4.0 + 98.0 * q, -14.0 - 26.0 * q) + s * w * (k - 1.0) / 3 + NEAR * e * (34.0 - 14.0 * q ** 2 - 4.0 * abs(k - 1.0)), W.unit(NEAR * e + s * 0.3 * (k - 1.0)), v, (w / 3 * 0.92, 3.6, 9.4), "wing")
    for e in (-1.0, 1.0):
        string(f, [P(34.0, -58.0, 13.0 * e), P(30.0, -86.0, 14.0 * e)], [9.0, 7.0], 0.95, "leg", step=8.0)
        for k in range(3):
            v = W.unit(-RIGHT + NEAR * 0.42 * (k - 1.0))
            f.plate(P(26.0, -90.0, 14.0 * e) + v * 9.0, UP, v, (6.4, 3.4, 15.0), "leg")
    for i in range(4):                                           # the rock it stands on
        r = 40.0 + 9.0 * i
        m = 11
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.86
            f.plate(P(28.0, -102.0 - 15.0 * i) + v * r, W.unit(v + UP * 0.35), W.unit(np.cross(v, UP)), (14.0, 6.0, TAU * r / m * 0.90), "rock")
    for i in range(5):
        for j in range(5):
            x, z = 17.0 * (i - 2), 17.0 * (j - 2)
            if math.hypot(x, z) < 38.0:
                f.plate(P(28.0 + x, -96.0, z), UP, RIGHT, (15.6, 5.0, 15.6), "rock")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def hermit_shell():
    """A hermit crab on the move under a borrowed shell: the coiled, ribbed shell carried on its back, one big claw and one small, two eyes on stalks, long feelers, and jointed legs out in front on the sand."""
    f = Figure()
    for i in range(12):                                          # the sand
        for j in range(5):
            x, z = -118.0 + 21.0 * i + 10.0 * (j % 2), -44.0 + 22.0 * j
            f.plate(P(x, -98.0 + 2.5 * math.sin(x * 0.05 + j), z), UP, RIGHT, (19.4, 5.0, 19.4), "sand")
    k0 = P(42.0, -14.0)                                          # the shell: a tube wound flat, wide at the mouth
    turns, m = 2.4, 58
    for i in range(m):
        q = (i + 0.5) / m
        a = -math.pi * 0.74 + TAU * turns * (1.0 - q)
        R = 4.0 + 47.0 * q ** 1.2
        r = 3.0 + 25.0 * q ** 1.3
        o = RIGHT * math.cos(a) + UP * math.sin(a)
        d = W.unit(RIGHT * math.sin(a) - UP * math.cos(a))
        g = max(5, int(TAU * r / 13.0))
        for k in range(g):
            c = TAU * (k + 0.5 * (i % 2)) / g
            v = o * math.cos(c) + NEAR * math.sin(c)
            f.plate(k0 + o * R + v * r + NEAR * 9.0 * (1.0 - q), W.unit(v), d, (TAU * r / g * 0.92, 3.6, max(6.0, TAU * turns / m * R * (1.0 + 0.25 * q)) * 0.93), "shell")
    b = P(-36.0, -44.0)                                          # the crab, most of it still indoors
    shell(f, b, W.unit(P(-0.9, 0.1)), W.unit(P(0.1, 0.9)), NEAR, 17.0, 16.0, 18.0, 5, 11, "crab", thick=3.0)
    for e in (-1.0, 1.0):
        e0 = b + P(-9.0 + 6.0 * e, 15.0, 7.0 * e)
        e1 = b + P(-20.0 + 15.0 * e, 46.0, 11.0 * e)
        string(f, [e0, e1], [5.6, 5.0], 0.95, "stalk", step=7.0)
        shell(f, e1 + P(-1.0, 7.0), RIGHT, UP, NEAR, 8.0, 8.0, 8.0, 4, 8, "eye", thick=2.6)
        string(f, [b + P(-16.0, 8.0, 5.0 * e), b + P(-50.0, 44.0, 14.0 * e), b + P(-90.0, 50.0 + 8.0 * e, 24.0 * e)], [3.8, 3.2, 2.6], 0.95, "feeler", step=9.0)
        for g in range(3):                                       # three walking legs a side, knees up
            hip = b + P(-10.0 + 9.0 * g, -8.0, 15.0 * e)
            knee = b + P(-46.0 + 34.0 * g, 4.0 - 5.0 * g, (38.0 + 9.0 * g) * e)
            foot = P(-104.0 + 44.0 * g, -92.0, (50.0 + 8.0 * g) * e)
            string(f, [hip, knee], [8.0, 9.0], 0.95, "leg", step=8.4)
            string(f, [knee - UP * 5.0 - RIGHT * 3.0, foot], [8.6, 3.6], 0.95, "leg", step=8.4)
    for e, k, lift in ((1.0, 1.45, 14.0), (-1.0, 1.0, -8.0)):       # the big claw held up in front, the small one below
        elbow = b + P(-28.0, -4.0 + 0.4 * lift, 24.0 * e)
        string(f, [b + P(-14.0, -6.0, 13.0 * e), elbow], [11.0 * k, 11.0 * k], 0.95, "claw", step=8.0)
        d = W.unit(P(-0.92, 0.012 * lift))
        o = W.unit(np.cross(NEAR, d))
        o = o if o @ UP > 0 else -o
        c = elbow + d * 17.0 * k
        shell(f, c, d, o, NEAR, 16.0 * k, 12.6 * k, 9.0 * k, 6, 12, "claw", thick=3.0)
        for g in (1.0, -1.0):                                    # two curved fingers with open air between
            for i in range(5):
                q = i / 4
                at = c + d * (15.0 + 5.6 * i) * k + o * g * (8.0 + 5.0 * math.sin(q * math.pi) - 5.0 * q) * k
                v = W.unit(d + o * g * (0.55 - 1.3 * q))
                f.plate(at, NEAR, v, ((12.0 - 2.1 * i) * k, 7.4 * k, 5.6 * k), "claw")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def beaver_gnaw():
    """A beaver felling a tree: the trunk cut to an hourglass and beginning to lean, the beaver sitting up on its haunches with its paws on the wood, its flat scaled tail out behind it, and chips all about."""
    f = Figure()
    for i in range(9):                                           # the ground
        r = 14.0 + 14.0 * i
        m = int(TAU * r / 21.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.62
            f.plate(P(6.0, -102.0) + v * r, UP, v, (TAU * r / m * 0.80, 5.0, 12.0), "ground")
    up = W.unit(P(-0.10, 1.0))
    foot = P(-66.0, -100.0)
    side = W.unit(np.cross(up, NEAR))
    for i in range(29):                                          # the trunk, bitten to a waist
        y = 4.0 + 8.4 * i
        r = 25.0 - 19.0 * math.exp(-((y - 58.0) / 17.0) ** 2) - 9.0 * max(0.0, (y - 110.0) / 135.0)
        m = max(6, int(TAU * r / 11.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = side * math.cos(a) + NEAR * math.sin(a)
            f.plate(foot + up * y + v * r, W.unit(v), up, (TAU * r / m * 0.88, 4.0, 7.7), "trunk")
    for y0, v in ((150.0, P(0.9, 0.55)), (176.0, P(-0.85, 0.6)), (206.0, P(0.75, 0.75)), (238.0, P(-0.45, 0.9)), (240.0, P(0.35, 0.95))):    # boughs with a few leaves
        v = W.unit(v)
        tip = foot + up * y0 + v * 60.0
        string(f, [foot + up * y0 + v * 20.0, tip], [12.0, 7.0], 0.95, "bough", step=9.0)
        for g in (-1.0, 0.0, 1.0):
            d = W.unit(v + np.cross(NEAR, v) * 0.8 * g)
            for q in range(2):
                f.plate(tip + d * (8.0 + 10.0 * q) - v * 4.0 * abs(g), W.unit(NEAR + d * 0.2), d, (13.0 - 4.0 * q, 3.4, 9.6), "leaf")
    way = [P(52.0, -86.0), P(48.0, -64.0), P(36.0, -38.0), P(20.0, -14.0), P(8.0, 0.0)]       # the beaver
    body(f, way, [24.0, 34.0, 33.0, 24.0, 17.0], [22.0, 31.0, 30.0, 22.0, 16.0], 15, 17, "beaver")
    h = P(-4.0, 10.0)

    def eye(p):
        return math.hypot(float((p - h) @ RIGHT) + 5.0, float((p - h) @ UP) - 6.0) < 4.2
    shell(f, h, W.unit(P(-0.95, -0.30)), W.unit(P(-0.30, 0.95)), NEAR, 24.0, 18.0, 17.0, 8, 15, "head", thick=2.8, skip=eye)
    m0 = h + P(-23.0, -8.0)
    shell(f, m0, RIGHT, UP, NEAR, 10.0, 10.0, 12.0, 5, 10, "head", thick=2.6)
    for e in (-1.0, 1.0):
        f.plate(m0 + P(-8.0, -13.0, 3.2 * e), RIGHT, UP, (5.0, 3.0, 9.6), "tooth")
        f.plate(h + P(13.0, 16.0, 12.0 * e), W.unit(NEAR * e + UP * 0.4), UP, (8.0, 3.6, 7.0), "ear")
        string(f, [P(6.0, -18.0, 19.0 * e), P(-16.0, -30.0, 20.0 * e), P(-38.0, -26.0, 13.0 * e)], [10.0, 8.6, 7.0], 0.95, "paw", step=8.0)
        for k in range(4):
            f.plate(P(38.0 - 9.0 * k, -96.0, 24.0 * e), UP, RIGHT, (14.0, 5.0, 8.0), "foot")
    for i in range(9):                                           # the tail, a flat paddle in scales
        q = (i + 0.5) / 9
        w = 32.0 * math.sin(math.pi * (0.16 + 0.70 * q)) ** 0.7
        for k in range(3):
            f.plate(P(84.0 + 62.0 * q, -88.0 + 16.0 * q * q) + W.unit(NEAR * 0.35 + UP) * (k - 0.6) * w * 0.66, W.unit(NEAR - UP * 0.35), RIGHT, (w * 0.62, 4.6, 6.4), "tail")
    for x, z, a in ((-104.0, 20.0, 0.4), (-26.0, 40.0, 1.2), (-52.0, 52.0, 2.2), (-92.0, 44.0, 0.9), (2.0, 56.0, 0.2), (-112.0, -10.0, 1.8)):   # chips
        f.plate(P(x, -94.0, z), W.unit(UP + RIGHT * 0.3), W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), (7.0, 3.6, 13.0), "chip")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "PelicanCatch": (pelican_catch, "a heavy bird on a rock with a full pouch under its long bill, and a fish's tail sticking out",
        "More than it can carry. Each element is its own plant."),
    "HermitShell": (hermit_shell, "a ribbed coil of a shell on the back of a small armoured walker with one big claw, two stalked eyes and long feelers",
        "Between leases. Each element is its own plant."),
    "BeaverGnaw": (beaver_gnaw, "a trunk bitten to a waist and beginning to lean, and a round animal with a flat scaled tail sitting up against it",
        "One more bite. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
