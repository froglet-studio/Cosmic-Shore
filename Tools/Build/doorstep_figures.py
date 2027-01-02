#!/usr/bin/env python3
"""Small neighbours: a bumblebee on a daisy, a snail on a leaf's edge, a chameleon taking a fly (FigureFlora).

    python3 Tools/Build/doorstep_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell, turn
from plains_figures import hose
from waterside_figures import P
from wild_figures import ROOM, UP
import world as W

np = W.np


def bee_daisy():
    """A bumblebee on a daisy: a flower on a bent stalk tipped to be looked at, long blunt petals round a domed eye, and on the eye a fat round bee in open bands, two pairs of clear wings up and its legs astride."""
    f = Figure()
    up = W.unit(UP + NEAR * 0.55)
    back = W.unit(np.cross(up, RIGHT))
    c = P(0.0, -58.0)
    for ring in range(6):                                        # the domed eye
        r = 7.0 + 9.4 * ring
        m = int(TAU * r / 11.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (ring % 2)) / m
            o = RIGHT * math.cos(a) + back * math.sin(a)
            f.plate(c + o * r + up * (15.0 - 0.0048 * r * r), W.unit(up + o * 0.0095 * r), o, (9.4, 6.0, 8.8), "eye")
    n = 19
    for k in range(n):                                           # the petals
        a = TAU * k / n
        o = RIGHT * math.cos(a) + back * math.sin(a)
        s = np.cross(up, o)
        L = 74.0 + 5.0 * math.sin(k * 2.7)
        for i in range(6):
            q = (i + 0.5) / 6
            w = (10.0, 15.0, 18.6, 20.0, 19.0, 13.0)[i]
            f.plate(c + o * (62.0 + L * q) + up * (4.0 + 8.0 * math.sin(q * 2.4) - 16.0 * q * q + 2.4 * (k % 2)), W.unit(up + o * 0.12 * (q - 0.3) + s * 0.10 * (k % 2 - 0.5)), o, (w, 3.0, L / 6 * 0.95), "petal")
    string(f, [c - up * 9.0, P(6.0, -112.0, -26.0), P(-8.0, -186.0, -22.0)], [13.0, 10.0, 9.0], 0.95, "stalk", step=10.0)
    x = W.unit(-RIGHT * 0.94 - UP * 0.10 + NEAR * 0.12)               # the bee, side on, facing left
    b = P(26.0, 20.0, 20.0)
    y = W.unit(UP - x * float(UP @ x))
    z = np.cross(x, y)
    rows = 13
    for i in range(rows):                                        # the tail end, banded: every third row is left open
        q = (i + 0.5) / rows
        if i in (4, 8):
            continue
        r = 33.0 * math.sin(math.pi * (0.08 + 0.80 * q)) ** 0.62
        m = 15
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            s = y * math.cos(a) + z * math.sin(a)
            f.plate(b + x * (-46.0 + 76.0 * q) + s * r, W.unit(s + x * 0.8 * (q - 0.5)), x, (TAU * r / m * 0.90, 3.4, 76.0 / rows * 0.95), "bee")
    t = b + x * 42.0 + y * 3.0
    shell(f, t, z, x, y, 27.0, 23.0, 27.0, 8, 15, "bee", thick=3.4)
    h = t + x * 30.0 - y * 5.0
    shell(f, h, z, x, y, 17.0, 14.0, 16.0, 6, 12, "head", thick=2.8)
    for e in (-1.0, 1.0):
        for i in range(3):
            f.plate(h + z * e * 15.0 + x * 3.0 + y * (5.0 - 5.0 * i), W.unit(z * e + x * 0.4), y, (9.0, 4.0, 4.6), "eye")
        string(f, [h + x * 10.0 + y * 10.0 + z * e * 5.0, h + x * 20.0 + y * 24.0 + z * e * 9.0, h + x * 34.0 + y * 22.0 + z * e * 12.0], [3.4, 3.0, 4.0], 0.95, "feeler", step=7.4)
        for L, lean, w0, root in ((80.0, 0.42, 20.0, t - x * 0.0), (54.0, 1.55, 14.0, t - x * 16.0)):     # a long wing and a short one
            v = W.unit(y - x * lean + z * e * 0.42)
            s = W.unit(np.cross(v, z * e))
            nn = W.unit(np.cross(v, s))
            for i in range(6):
                q = (i + 0.5) / 6
                w = w0 * math.sin(math.pi * (0.12 + 0.76 * q)) ** 0.8
                for g in (-1.0, 1.0):
                    f.plate(root + y * 23.0 + z * e * 9.0 + v * L * q + s * g * w * 0.52, nn, v, (w * 0.94, 2.4, L / 6 * 0.94), "wing")
        for g, (x0, x1) in enumerate(((16.0, 30.0), (0.0, -4.0), (-16.0, -40.0))):
            string(f, [t + x * x0 * 0.6 - y * 21.0 + z * e * 10.0, t + x * x1 - y * 28.0 + z * e * 32.0, t + x * x1 * 1.3 - y * 52.0 + z * e * 36.0], [6.0, 5.0, 3.6], 0.95, "leg", step=7.4)
    string(f, [h + x * 9.0 - y * 9.0, h + x * 13.0 - y * 30.0], [4.4, 3.0], 0.95, "tongue", step=7.0)
    lit(f)
    return f.finish(38.0, heart=ROOM)


def snail_leaf():
    """A snail going along a leaf: a broad leaf held level on its stalk, veined and with a scalloped edge, and a snail stretched out upon it, the shell a tall coil leaning back, two long horns with eyes at their ends and two short ones."""
    f = Figure()
    n = W.unit(UP + NEAR * 0.50)
    x = RIGHT
    s = W.unit(np.cross(n, x))
    s = s if s @ NEAR > 0 else -s
    c = P(0.0, -96.0, 6.0)
    for i in range(15):                                          # the leaf, long from left to right
        q = (i + 0.5) / 15
        half = 74.0 * math.sin(math.pi * (0.05 + 0.90 * q) ** 0.86) ** 0.8 + 2.0
        m = max(1, int(half / 16.0))
        for e in (-1.0, 1.0):
            for k in range(m):
                t = (k + 0.5) / m
                y = 5.0 + (half - 5.0) * t
                f.plate(c + x * (-150.0 + 290.0 * q - 16.0 * t) + s * e * y - n * (12.0 * t * t - 5.0), W.unit(n + s * e * 0.30 * t), W.unit(s * e - x * 0.42), (17.6, 3.0, (half - 5.0) / m * 0.95), "leaf")
    string(f, [c + x * 142.0 + n * 6.0, c + n * 9.0, c - x * 150.0 + n * 6.0, c - x * 186.0 - UP * 36.0], [4.0, 7.0, 9.0, 10.0], 0.9, "rib", step=11.0)
    way = [P(98.0, -84.0, 8.0), P(50.0, -74.0, 8.0), P(-8.0, -72.0, 8.0), P(-60.0, -66.0, 8.0), P(-92.0, -36.0, 8.0), P(-110.0, -18.0, 8.0)]    # its foot and its raised neck
    hose(f, way, 6.0, 13.0, 22, "body", around=9, bulge=8.0)
    shell(f, P(-113.0, -16.0, 8.0), RIGHT, UP, NEAR, 14.0, 13.0, 13.0, 5, 10, "head", thick=2.8)
    for e in (-1.0, 1.0):
        tip = P(-128.0 + 21.0 * e, 38.0 - 3.0 * e, 8.0 + 15.0 * e)
        string(f, [P(-114.0, -6.0, 8.0 + 6.0 * e), P(-120.0 + 9.0 * e, 14.0, 8.0 + 11.0 * e), tip], [5.4, 4.6, 4.0], 0.95, "horn", step=7.6)
        shell(f, tip + P(-3.0, 6.0), RIGHT, UP, NEAR, 6.0, 6.0, 6.0, 3, 6, "eye", thick=2.4)
        string(f, [P(-125.0, -20.0, 8.0 + 6.0 * e), P(-142.0, -26.0, 8.0 + 9.0 * e)], [4.4, 3.4], 0.95, "horn", step=7.0)
    k0 = P(28.0, -8.0, 8.0)                                         # the shell: one tube wound flat, two turns and a half, growing as it goes
    turns, m = 2.55, 47
    for i in range(m):
        q = (i + 0.5) / m
        a = -math.pi * 0.62 + TAU * turns * (1.0 - q) * 1.0
        R = 5.0 + 47.0 * q ** 1.12
        r = 2.5 + 18.5 * q ** 1.05
        o = RIGHT * math.cos(a) + UP * math.sin(a)
        d = W.unit(RIGHT * math.sin(a) - UP * math.cos(a))
        L = max(6.0, TAU * turns / m * R)
        g = max(5, int(TAU * r / 13.0))
        for k in range(g):
            b = TAU * (k + 0.5 * (i % 2)) / g
            v = o * math.cos(b) + NEAR * math.sin(b)
            f.plate(k0 + o * R + v * r + NEAR * 6.0 * (1 - q), W.unit(v), d, (TAU * r / g * 0.92, 3.2, L * 0.93), "shell")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def chameleon_fly():
    """A chameleon taking a fly: gripping a slanting branch with its mitten feet, its back in a crest, its tail wound up like a spring, a turret of an eye, and its tongue shot out straight as long as itself with a fly on the end."""
    f = Figure()

    def P(x, y, z=0.0):                                          # the whole of it stands under the crystal
        return RIGHT * (x + 12.0) + UP * (y - 52.0) + NEAR * z

    def O(x, y, z=0.0):
        return RIGHT * x + UP * y + NEAR * z
    string(f, [P(-30.0, -168.0), P(16.0, -96.0), P(74.0, -75.0), P(122.0, -66.0)], [24.0, 21.0, 18.0, 11.0], 0.95, "branch", step=10.6)
    string(f, [P(16.0, -96.0), P(-50.0, -82.0), P(-96.0, -92.0)], [16.0, 12.0, 7.0], 0.95, "branch", step=10.6)
    rows = 15
    for i in range(rows):                                        # the body, tall and narrow
        q = (i + 0.5) / rows
        p = P(118.0 - 132.0 * q, -24.0 + 9.0 * math.sin(q * 3.0))
        hh = 34.0 * math.sin(math.pi * (0.10 + 0.76 * q)) ** 0.9
        m = 14
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = UP * math.cos(a) * hh + NEAR * math.sin(a) * hh * 0.55
            f.plate(p + v, W.unit(UP * math.cos(a) * 0.55 + NEAR * math.sin(a)), RIGHT, (TAU * hh * 0.80 / m * 0.92, 3.0, 132.0 / rows * 0.94), "body")
        f.plate(p + UP * (hh + 5.0), NEAR, W.unit(UP + RIGHT * 0.4), (7.0, 3.0, 10.0), "crest")
    h = P(-34.0, -10.0)
    x = W.unit(-RIGHT + UP * 0.04)

    def eye(p):
        return math.hypot(float((p - h) @ RIGHT) + 4.0, float((p - h) @ UP) - 5.0) < 3.0
    shell(f, h, RIGHT, UP, NEAR, 28.0, 21.0, 15.0, 9, 17, "head", thick=2.8, skip=eye)
    for i in range(6):                                           # the casque, a helmet swept back
        q = (i + 0.5) / 6
        f.plate(h + O(-2.0 + 21.0 * q, 11.0 + 25.0 * q), NEAR, W.unit(RIGHT * 0.7 + UP), (33.0 - 25.0 * q, 9.0, 8.0), "casque")
    for z in (-1.0, 1.0):                                        # the turret eye, in rings
        for r, d_, m in ((11.0, 14.0, 10), (7.4, 19.0, 7)):
            for k in range(m):
                a = TAU * k / m
                o = RIGHT * math.cos(a) + UP * math.sin(a)
                f.plate(h + O(-4.0, 5.0) + o * r + NEAR * z * d_, W.unit(NEAR * z + o * 0.7), o, (TAU * r / m * 0.88, 3.0, 5.4), "eye")
    for v, w in ((W.unit(x + UP * 0.30), 15.0), (W.unit(x - UP * 0.42), 12.0)):   # an open mouth
        for i in range(3):
            f.plate(h + O(-20.0, 0.0) + v * (6.0 + 8.4 * i), W.unit(np.cross(NEAR, v)), v, (w - 3.0 * i, 5.0, 8.0), "jaw")
    string(f, [h + O(-26.0, 0.0), P(-128.0, 4.0)], [6.0, 6.0], 0.95, "tongue", step=8.4)
    shell(f, P(-131.0, 4.0), RIGHT, UP, NEAR, 8.0, 8.0, 8.0, 4, 8, "tongue", thick=2.6)
    b = P(-146.0, 9.0)                                            # the fly
    shell(f, b, RIGHT, UP, NEAR, 11.0, 8.6, 8.6, 4, 8, "fly", thick=2.4)
    for e in (-1.0, 1.0):
        for i in range(3):
            v = W.unit(UP + RIGHT * 0.75 * e - RIGHT * 0.2)
            f.plate(b + v * (10.0 + 7.6 * i), NEAR, v, ((6.0, 10.0, 7.0)[i], 2.4, 7.2), "fly")
        for i in range(2):
            f.plate(b + O(7.0 * e - 2.0, -10.0 - 5.0 * i), NEAR, W.unit(-UP + RIGHT * 0.4 * e), (2.6, 2.4, 6.6), "fly")
    for x0, x1, z in ((6.0, 0.0, 10.0), (18.0, 34.0, -10.0), (94.0, 88.0, 10.0), (104.0, 120.0, -10.0)):   # legs, elbows out, mittens closed on the branch
        foot = P(x1, -72.0 + 0.10 * x1 - 4.0, z * 0.9)
        string(f, [P(x0, -40.0, z), P((x0 + x1) / 2 + 16.0, -52.0, z * 1.9), foot], [10.0, 8.0, 8.0], 0.95, "leg", step=7.6)
        for t in (-0.55, 0.55):
            for i in range(2):
                f.plate(foot + W.unit(-UP + RIGHT * t) * (6.0 + 6.6 * i) + NEAR * z * 0.3, NEAR, W.unit(-UP + RIGHT * t), (6.0, 6.0, 6.6), "leg")
    pts = []
    for i in range(34):                                          # the tail, wound up under it
        q = i / 33
        a = math.pi * 0.52 - TAU * 1.85 * q
        r = 31.0 * (1.0 - q) + 5.0
        pts.append(P(136.0, -12.0 - 31.0 - 5.0) + RIGHT * math.cos(a) * r + UP * math.sin(a) * r)
    for i in range(33):
        d = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(d))
        r = 9.6 - 5.6 * i / 33
        o = np.cross(NEAR, d / L)
        for v in (o, NEAR, -o, -NEAR):
            f.plate((pts[i] + pts[i + 1]) / 2 + v * r * 0.72, v, d / L, (r * 1.3, 2.6, L * 0.94), "tail")
    for at, v in ((P(-92.0, -92.0), -RIGHT - UP * 0.2), (P(-66.0, -86.0), -UP - RIGHT * 0.3)):
        v = W.unit(v)
        s = np.cross(NEAR, v)
        for i in range(6):
            w = 14.0 * math.sin(math.pi * (0.10 + 0.80 * (i + 0.5) / 6))
            for e in (-1.0, 1.0):
                f.plate(at + v * (10.0 + 8.6 * i) + s * e * w * 0.52, W.unit(NEAR - s * e * 0.3), v, (w, 2.8, 8.0), "leaf")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "BeeDaisy": (bee_daisy, "a daisy tipped to the light, and a fat banded bee standing on its eye with its wings up",
        "Mind the customer. Each element is its own plant."),
    "SnailLeaf": (snail_leaf, "a broad leaf held level, and a snail stretched out along it under its coiled shell",
        "It is nearly halfway. Each element is its own plant."),
    "ChameleonFly": (chameleon_fly, "a lizard with a coiled tail gripping a branch, its tongue out straight to a fly",
        "Faster than you, once. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
