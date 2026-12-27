#!/usr/bin/env python3
"""Errands: a scarab rolling its ball, a toucan with a fig, and a meerkat on watch."""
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


def scarab_ball():
    """A dung beetle at its work: a ball far bigger than itself on a little rise of sand, and the scarab head down against it, back legs up on the ball, front legs on the ground, pushing it along."""
    f = Figure()

    def P(x, y, z=0.0):
        return RIGHT * x + UP * y + NEAR * z

    def ground(x):
        return -92.0 - 0.10 * x
    for i in range(13):                                          # the sand
        x = -126.0 + 21.0 * i
        for j in range(5):
            z = -42.0 + 21.0 * j
            f.plate(P(x + 10.0 * (j % 2), ground(x) - 0.004 * z * z, z), W.unit(UP + RIGHT * 0.10), RIGHT, (19.0, 5.0, 19.0), "sand")
    c = P(-48.0, -22.0)                                           # the ball
    shell(f, c, RIGHT, UP, NEAR, 66.0, 66.0, 60.0, 13, 28, "ball", thick=5.0)
    x = W.unit(RIGHT * 0.80 - UP * 0.60)                            # the beetle, tail up to the ball and head to the ground
    y = W.unit(UP * 0.80 + RIGHT * 0.60)
    z = NEAR
    b = P(64.0, -34.0)
    for i in range(9):                                           # the wing cases, closed over the back
        q = (i + 0.5) / 9
        hh = 31.0 * math.sin(math.pi * (0.14 + 0.62 * q)) ** 0.7
        m = 15
        for k in range(m):
            a = TAU * (k + 0.5) / m
            s = y * math.cos(a) * (0.95 if math.cos(a) > 0 else 0.62) + z * math.sin(a)
            f.plate(b + x * (-38.0 + 62.0 * q) + s * hh, W.unit(s), x, (TAU * hh * 0.9 / m * 0.94, 4.0, 62.0 / 9 * 0.94), "case")
    t = b + x * 33.0
    for i in range(3):                                           # the shield behind the head, set off by a gap
        q = (i + 0.5) / 3
        hh = 29.0 - 6.0 * q
        m = 14
        for k in range(m):
            a = TAU * (k + 0.5) / m
            s = y * math.cos(a) * (0.95 if math.cos(a) > 0 else 0.62) + z * math.sin(a)
            f.plate(t + x * (-3.0 + 20.0 * q) + s * hh, W.unit(s + x * 0.3), x, (TAU * hh * 0.9 / m * 0.92, 4.0, 6.0), "shield")
    h = t + x * 27.0 - y * 4.0
    shell(f, h, z, x, y, 17.0, 10.0, 10.0, 5, 11, "head", thick=3.0)
    for k in range(6):                                           # the toothed rake on its brow
        a = (k - 2.5) * 0.36
        v = W.unit(x * math.cos(a) + z * math.sin(a))
        f.plate(h + z * math.sin(a) * 13.0 + x * math.cos(a) * 9.0 + v * 7.0, y, v, (5.4, 3.4, 9.0), "rake")
    for e in (-1.0, 1.0):
        string(f, [b - x * 22.0 + z * e * 22.0 - y * 8.0, b - x * 38.0 + z * e * 40.0 + y * 24.0, c + W.unit(P(0.78, 0.62, 0.42 * e)) * 71.0], [9.0, 8.0, 5.0], 0.95, "leg", step=8.0)
        string(f, [b - x * 2.0 + z * e * 24.0 - y * 12.0, b - x * 14.0 + z * e * 46.0 - y * 16.0, c + W.unit(P(0.90, -0.10, 0.60 * e)) * 70.0], [8.0, 7.0, 4.6], 0.95, "leg", step=8.0)
        string(f, [t + x * 8.0 + z * e * 20.0 - y * 14.0, t + x * 22.0 + z * e * 42.0 - y * 10.0, P(122.0, ground(122.0) + 7.0, 34.0 * e)], [9.0, 8.0, 6.0], 0.95, "leg", step=8.0)
    lit(f)
    return f.finish(38.0, heart=ROOM)


def toucan_fig():
    """A toucan with a fig: a big black bird upright on a bough, its great curved bill as long as its body, a fig held in the very tip, a pale bib and a square tail hanging behind."""
    f = Figure()

    def P(x, y, z=0.0):
        return RIGHT * (x + 16.0) + UP * (y - 20.0) + NEAR * z
    string(f, [P(-112.0, -98.0), P(-30.0, -84.0), P(40.0, -88.0), P(108.0, -70.0)], [13.0, 17.0, 18.0, 13.0], 0.95, "bough", step=10.6)
    way = [P(58.0, -62.0), P(40.0, -30.0), P(18.0, 8.0), P(6.0, 38.0), P(4.0, 58.0)]   # the body, leaning back

    def bib(p):
        q = (p - P(-10.0, 28.0))
        return math.hypot(float(q @ RIGHT) / 13.0, float(q @ UP) / 17.0) < 1.0
    n = 22
    for i in range(n):
        q = (i + 0.5) / n
        j = min(3, int(q * 4))
        u = q * 4 - j
        a, b = way[j], way[j + 1]
        p = a + (b - a) * u
        d = W.unit((way[4] - way[0]) * 0.35 + (b - a))
        r = 13.0 + 24.0 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * q)) ** 0.8
        o = W.unit(np.cross(NEAR, d))
        m = 15
        for k in range(m):
            t = TAU * (k + 0.5 * (i % 2)) / m
            s = o * math.cos(t) + NEAR * math.sin(t) * 0.84
            at = p + s * r
            if bib(at) and abs(float(at @ NEAR)) > 8.0:
                continue
            f.plate(at, W.unit(s), d, (TAU * r / m * 0.86, 3.4, 6.0), "body")
    h = P(-2.0, 66.0)

    def eye(p):
        return math.hypot(float((p - h) @ RIGHT) + 4.0, float((p - h) @ UP) - 5.0) < 7.4
    shell(f, h, RIGHT, UP, NEAR, 26.0, 24.0, 21.0, 8, 16, "head", thick=3.0, skip=eye)
    for i in range(14):                                          # the bill: deep, with a hooked tip
        q = (i + 0.5) / 14
        p = P(-26.0 - 104.0 * q, 70.0 + 3.0 * math.sin(q * 3.0) - 15.0 * q ** 3.0)
        d = W.unit(P(-26.0 - 104.0 * (q + 0.05), 70.0 + 3.0 * math.sin((q + 0.05) * 3.0) - 15.0 * (q + 0.05) ** 3.0) - p)
        o = W.unit(np.cross(d, NEAR))
        o = o if o @ UP > 0 else -o
        hh = 22.0 * (1.0 - q ** 2.6 * 0.70)
        for e in (-1.0, 1.0):
            for g, share in ((1.0, 0.62), (-1.0, 0.38)):               # the upper half is the deeper, with a dark line between
                H = hh * 2 * share - 3.0
                f.plate(p + o * (g * (H / 2 + 1.6 - 0.9 * q) + hh * 0.24) + NEAR * e * (9.0 - 5.0 * q), W.unit(NEAR * e + o * g * 0.25), d, (H, 3.0, 104.0 / 14 * 0.94), "bill")
        f.plate(p + o * (hh * 1.24 + 1.0), o, d, (8.0 - 4.0 * q, 3.0, 104.0 / 14 * 0.94), "bill")
    shell(f, P(-142.0, 48.0), RIGHT, UP, NEAR, 12.0, 13.0, 12.0, 6, 11, "fig", thick=3.0)
    f.plate(P(-140.0, 65.0), NEAR, UP, (3.6, 3.6, 7.0), "fig")
    for i in range(8):                                           # the tail
        for k in (-1.0, 0.0, 1.0):
            v = W.unit(RIGHT * 0.36 - UP)
            f.plate(P(66.0, -74.0) + v * (4.0 + 9.4 * i) + NEAR * k * 11.0 + RIGHT * 14.0, RIGHT, v, (10.4, 4.0, 8.8), "tail")
    for i in range(9):                                           # the folded wing, lying proud of the side
        q = (i + 0.5) / 9
        p = P(16.0 + 50.0 * q, 18.0 - 92.0 * q)
        w = 34.0 * math.sin(math.pi * (0.16 + 0.76 * q)) ** 0.8
        d = W.unit(RIGHT * 50.0 - UP * 92.0)
        o = np.cross(NEAR, d)
        for e in (-1.0, 1.0):
            for k in range(3):
                f.plate(p + o * w * (k - 1.0) / 3.0 + NEAR * e * (39.0 - 9.0 * q - 3.0 * abs(k - 1.0)), W.unit(NEAR * e + o * 0.25 * (k - 1.0)), d, (w / 3 * 0.92, 3.4, 10.8), "wing")
    for z in (-1.0, 1.0):
        string(f, [P(34.0, -58.0, 13.0 * z), P(28.0, -76.0, 13.0 * z)], [9.0, 8.0], 0.95, "leg", step=7.0)
        for t in (-14.0, 0.0, 14.0):
            f.plate(P(24.0 + t, -74.0, 13.0 * z), W.unit(UP + NEAR * z * 0.4), RIGHT, (4.6, 4.0, 12.0), "leg")
    for at, v in ((P(-92.0, -94.0), -RIGHT * 0.6 + UP), (P(-66.0, -92.0), RIGHT * 0.25 - UP), (P(92.0, -76.0), RIGHT * 0.9 + UP * 0.6)):   # three broad leaves
        v = W.unit(v)
        s = np.cross(NEAR, v)
        for i in range(6):
            w = 19.0 * math.sin(math.pi * (0.10 + 0.80 * (i + 0.5) / 6))
            for e in (-1.0, 1.0):
                f.plate(at + v * (12.0 + 9.0 * i) + s * e * w * 0.52, W.unit(NEAR - s * e * 0.3), v, (w, 3.0, 8.4), "leaf")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def meerkat_watch():
    """A meerkat on watch: bolt upright on its back legs on a mound beside its burrow, arms folded down in front, dark round the eyes, tail out behind as a prop, and a pup with its head out of the hole."""
    f = Figure()

    def P(x, y, z=0.0):
        return RIGHT * x + UP * y + NEAR * z
    hole = P(-58.0, -84.0, 40.0)
    for i in range(9):                                           # the mound
        r = 14.0 + 13.6 * i
        m = int(TAU * r / 21.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.72
            y = -74.0 - 46.0 * (r / 125.0) ** 1.5
            p = P(4.0, y) + o * r
            if np.linalg.norm(p - hole) < 27.0:
                continue
            f.plate(p, W.unit(UP + o * 0.9 * (r / 125.0)), o, (TAU * r / m * 0.88, 5.0, 12.4), "sand")
    way = [P(44.0, -38.0), P(45.0, -18.0), P(36.0, 8.0), P(26.0, 34.0), P(24.0, 56.0)]
    n = 20
    for i in range(n):                                           # the body: a round belly on thin legs, a long slim chest and neck
        q = (i + 0.5) / n
        j = min(3, int(q * 4))
        p = way[j] + (way[j + 1] - way[j]) * (q * 4 - j)
        r = 13.0 + 13.0 * math.exp(-((q - 0.20) / 0.20) ** 2) + 3.0 * math.exp(-((q - 0.66) / 0.14) ** 2)
        m = 12
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            s = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.86
            f.plate(p + s * r, W.unit(s), UP, (TAU * r / m * 0.88, 3.4, 5.4), "body")

    def cat(h, k, part):
        """One head, side on and looking left: a dark patch cut right through for the eye, a long pointed snout, a low ear."""
        def eye(p):
            v = p - h
            return math.hypot(float(v @ RIGHT) + 5.0 * k, (float(v @ UP) - 4.0 * k) * 1.2) < 6.0 * k
        shell(f, h, RIGHT, UP, NEAR, 23.0 * k, 15.0 * k, 14.0 * k, 9, 17, part, thick=2.6, skip=eye)
        for i in range(4):
            r = (12.0 - 2.0 * i) * k
            for a in range(7):
                v = NEAR * math.cos(TAU * a / 7) + UP * math.sin(TAU * a / 7)
                f.plate(h - (3.0 + 0.9 * i) * UP * k - RIGHT * (19.0 + 4.6 * i) * k + v * r * 0.8, W.unit(v), RIGHT, (r * 0.74, 2.4, 4.3 * k), "snout")
        f.plate(h - UP * 5.4 * k - RIGHT * 37.6 * k, RIGHT, UP, (6.4 * k, 4.6, 6.0 * k), "snout")
        for e in (-1.0, 1.0):
            f.plate(h + NEAR * e * 15.0 * k + UP * 3.0 * k + RIGHT * 11.0 * k, NEAR, UP, (8.0 * k, 3.0, 9.0 * k), "ear")
    cat(P(20.0, 74.0), 1.22, "head")
    for e in (-1.0, 1.0):                                        # the arms hang, the legs stand
        string(f, [P(10.0, 26.0, 13.0 * e), P(6.0, 2.0, 15.0 * e), P(-12.0, 3.0 - 6.0 * e, 10.0 * e)], [8.6, 7.6, 6.0], 0.95, "arm", step=7.4)
        string(f, [P(36.0, -36.0, 13.0 * e), P(34.0 - 12.0 * e, -54.0, 17.0 * e), P(48.0 - 12.0 * e, -78.0, 17.0 * e)], [19.0, 14.0, 9.0], 0.95, "leg", step=7.4)
        for i in range(4):
            f.plate(P(46.0 - 12.0 * e - 7.4 * i, -84.0, 17.0 * e), UP, RIGHT, (10.0, 5.0, 6.4), "foot")
    string(f, [P(66.0, -32.0), P(96.0, -52.0), P(130.0, -92.0)], [11.0, 9.0, 5.0], 0.95, "tail", step=8.4)
    cat(hole + UP * 25.0 + RIGHT * 10.0, 0.86, "pup")
    string(f, [hole + UP * 12.0 + RIGHT * 14.0, hole - UP * 10.0 + RIGHT * 16.0], [17.0, 18.0], 0.95, "pup", step=7.6)
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "ScarabBall": (scarab_ball, "a great round ball on a rise of sand, and a beetle head down behind it with its back legs up on the ball",
        "Backwards, by starlight, and never lost. Each element is its own plant."),
    "ToucanFig": (toucan_fig, "a bird upright on a bough, its bill as long as its body, and a round fig held in the very tip",
        "Reach is everything. Each element is its own plant."),
    "MeerkatWatch": (meerkat_watch, "a slim animal bolt upright on a mound, looking out to one side, and one small head up out of the hole at its feet",
        "Somebody has to look up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
