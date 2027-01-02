#!/usr/bin/env python3
"""One odd part each: an aye-aye and its finger, a condor warming its wings, and a manatee with her calf."""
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


def aye_aye_tap():
    """An aye-aye tapping a branch: a shaggy crouched body along a bough, a round face with two great round eyes and huge bare ears like spoons, one hand reached forward with a middle finger as thin as a wire and twice as long as the rest, and a tail like a bottle brush hanging behind."""
    f = Figure()
    bough = [P(-150.0, -66.0, -6.0), P(-70.0, -56.0), P(20.0, -58.0), P(90.0, -44.0, 4.0), P(150.0, -20.0, 8.0)]
    hose(f, bough, 15.0, 10.0, 34, "bough", around=12)
    for x, y, a, L in ((-104.0, -48.0, 2.0, 42.0), (128.0, -18.0, 1.2, 40.0)):
        r, v = P(x, y), P(math.cos(a), math.sin(a))
        hose(f, [r, r + v * L], 5.4, 3.0, 5, "bough", around=6)
        for k in range(5):
            q = P(math.cos(a - 1.0 + 0.5 * k), math.sin(a - 1.0 + 0.5 * k))
            for t in (0.35, 0.75):
                f.plate(r + v * L + q * 26.0 * t, W.unit(NEAR + q * 0.2), q, (10.0, 3.0, 10.0), "leaf")
    way = [P(-86.0, -18.0), P(-70.0, 2.0), P(-34.0, 18.0), P(8.0, 14.0), P(30.0, 14.0)]
    body(f, way, [13.0, 30.0, 34.0, 27.0, 17.0], [12.0, 26.0, 29.0, 24.0, 15.0], 16, 19, "fur", thick=3.6)
    for k in range(90):                                          # a coat of loose guard hairs
        q = (k * 0.618034) % 1.0
        b = (k * 0.381966 * 2.0) % 1.0 * 3.4 - 0.1
        x = -84.0 + 100.0 * q
        cy = float(np.interp(x, [-86, -70, -34, 8], [-18, 2, 18, 14]))
        h0 = float(np.interp(x, [-86, -70, -34, 8], [13, 30, 34, 27]))
        u = UP * math.sin(b) + NEAR * math.cos(b)
        s0 = P(x, cy) + UP * h0 * math.sin(b) + NEAR * h0 * 0.86 * math.cos(b)
        string(f, [s0, s0 + u * 10.0 - RIGHT * 7.0, s0 + u * 14.0 - RIGHT * 19.0], [4.4, 3.8, 2.0], 0.4, "fur", step=9.0)
    h = P(56.0, 32.0, 16.0)
    d = W.unit(NEAR * 0.86 + RIGHT * 0.50)
    w = W.unit(np.cross(UP, d))
    o = W.unit(np.cross(d, w))
    o = o if float(o @ UP) > 0 else -o
    eyes = [W.unit(d * 0.80 + w * 0.52 * g + o * 0.22) for g in (-1.0, 1.0)]
    shell(f, h, d, w, o, 25.0, 25.0, 24.0, 17, 27, "head", thick=3.0, skip=lambda p: any(float(W.unit(p - h) @ e) > 0.875 for e in eyes) or float(W.unit(p - h) @ d) < -0.35)
    shell(f, h + d * 23.0 - o * 8.0, d, w, o, 12.0, 8.4, 7.4, 6, 12, "nose", thick=2.8)
    for e in eyes:                                               # each eye: a bright bead in a dark round
        w1 = W.unit(np.cross(o, e))
        shell(f, h + e * 21.0, e, w1, W.unit(np.cross(e, w1)), 4.4, 4.0, 4.0, 3, 7, "eye", thick=2.6)
    for g in (-1.0, 1.0):                                        # the ears: bare, cupped, bigger than the face
        r = h + w * 19.0 * g + o * 13.0
        v = W.unit(w * 0.80 * g + o * 0.62)
        s = W.unit(np.cross(d, v))
        for i in range(7):
            q = (i + 0.5) / 7
            wide = 40.0 * math.sin(math.pi * (0.16 + 0.70 * q))
            for k in range(5):
                z = -1.0 + 0.5 * k
                f.plate(r + v * (4.0 + 47.0 * q) + s * wide * 0.5 * z + d * (5.0 * z * z - 2.0), W.unit(d - s * 0.35 * z), v, (wide / 4.6 * 0.94, 2.6, 6.2), "ear")
    for g in (-1.0, 1.0):                                        # whiskers of the brow, and front teeth
        f.plate(h + d * 34.0 - o * 15.0 + w * 2.4 * g, d, o, (4.0, 3.4, 8.4), "tooth")
    sh = P(20.0, 6.0, 24.0)                                       # the hand that taps
    wr = P(92.0, -6.0, 38.0)
    hose(f, [sh, P(50.0, -20.0, 36.0), wr], 9.4, 5.4, 10, "arm", around=8)
    for k, (a, L) in enumerate(((-0.95, 24.0), (-0.45, 62.0), (-0.05, 27.0), (0.40, 24.0))):
        v = W.unit(RIGHT * math.cos(a) + UP * math.sin(a) + NEAR * 0.10)
        if k == 1:
            string(f, [wr, wr + v * 22.0 + UP * 13.0, wr + v * 46.0 + UP * 8.0, P(136.0, -13.0, 18.0)], [3.0, 2.6, 2.4, 2.0], 0.95, "finger", step=5.4)
        else:
            string(f, [wr, wr + v * L * 0.5 + UP * 4.0, wr + v * L], [5.4, 4.6, 3.0], 0.95, "finger", step=6.0)
    hose(f, [P(14.0, 2.0, -20.0), P(36.0, -24.0, -22.0), P(52.0, -42.0, -12.0)], 9.4, 6.0, 8, "arm", around=8)
    for g in (-1.0, 1.0):
        hose(f, [P(-62.0, -8.0, 20.0 * g), P(-38.0, -20.0, 30.0 * g), P(-54.0, -42.0, 18.0 * g)], 12.0, 6.4, 8, "leg", around=9)
        for k in range(4):
            v = W.unit(RIGHT * (0.9 - 0.3 * k) - UP * 0.35 - NEAR * 0.3 * g)
            string(f, [P(-52.0, -43.0, 18.0 * g), P(-52.0, -43.0, 18.0 * g) + v * 20.0], [4.6, 3.0], 0.95, "finger", step=6.0)
    tail = [P(-86.0, -14.0), P(-116.0, 4.0), P(-140.0, -26.0), P(-142.0, -84.0), P(-126.0, -132.0)]
    hose(f, tail, 5.0, 3.4, 20, "tail", around=6)
    for k in range(76):                                          # the brush
        q = (k + 0.5) / 76 * 4
        i = min(int(q), 3)
        p = tail[i] * (1 - q + i) + tail[i + 1] * (q - i)
        v = W.unit(tail[i + 1] - tail[i])
        a = k * 2.39996
        e1 = W.unit(np.cross(NEAR, v))
        u = e1 * math.cos(a) + NEAR * math.sin(a)
        L = 13.0 + 14.0 * math.sin(math.pi * min(1.0, 0.15 + 0.8 * k / 76))
        string(f, [p + u * 4.0, p + u * L * 0.7 + v * 7.0, p + u * L + v * 17.0], [4.6, 4.0, 2.2], 0.4, "tail", step=9.0)
    lit(f, clear=22.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def condor_warm():
    """An Andean condor warming its wings on a crag, seen from in front: very long broad wings held straight out with seven separate fingers at each tip, a ruff of white down like a collar, and above it a small bare head with a comb and a hooked beak turned to one side."""
    f = Figure()
    for i in range(14):                                          # the breast
        q = (i + 0.5) / 14
        y = -56.0 + 92.0 * q
        r = float(np.interp(q, [0, 0.25, 0.65, 1.0], [13.0, 27.0, 33.0, 20.0]))
        m = max(9, int(math.tau * r / 9.4))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.8
            f.plate(P(0.0, y) + u * r, W.unit(u + UP * (0.3 - 0.6 * q)), UP, (math.tau * r / m * 0.92, 3.4, 6.2), "breast")
    for g in (-1.0, 1.0):
        top = [P(22.0 * g, 24.0, -4.0), P(66.0 * g, 50.0, -8.0), P(116.0 * g, 48.0, -12.0)]
        n = 22
        for k in range(n):                                       # wing: a leading edge, coverts, then long flight feathers
            q = k / (n - 1)
            p = top[0] * (1 - 2 * q) + top[1] * 2 * q if q < 0.5 else top[1] * (2 - 2 * q) + top[2] * (2 * q - 1)
            a = math.radians(-92.0 + 62.0 * max(0.0, q - 0.55) / 0.45)
            v = W.unit(RIGHT * g * math.cos(a) + UP * math.sin(a))
            if k % 2 == 0:
                f.plate(p, W.unit(NEAR), W.unit((top[1] - top[0]) if q < 0.5 else (top[2] - top[1])), (12.0, 7.0, 10.0), "wing")
            f.plate(p + v * 14.0 + NEAR * 2.0, W.unit(NEAR + v * 0.2), v, (5.0, 3.0, 14.0), "wing")
            if q < 0.74:
                L = 40.0 + 16.0 * q
                for i in range(3):
                    f.plate(p + v * (28.0 + L * (i + 0.5) / 3), W.unit(NEAR + RIGHT * 0.12 * (k % 2)), v, (4.7, 2.6, L / 3 * 0.94), "feather")
        for k in range(7):                                       # the fingers
            a = math.radians(-66.0 + 19.0 * k)
            v = RIGHT * g * math.cos(a) + UP * math.sin(a)
            r = top[2] - UP * (16.0 - 2.8 * k) - RIGHT * g * (9.0 - 1.4 * k)
            L = 58.0 + 16.0 * math.sin(math.pi * (0.2 + 0.1 * k))
            string(f, [r, r + v * L * 0.5, r + v * L + UP * 5.0], [7.0, 7.4, 4.0], 0.2, "feather", step=9.0)
        hose(f, [P(12.0 * g, -50.0, 8.0), P(14.0 * g, -68.0, 12.0)], 9.0, 5.0, 4, "leg", around=8)
        for k in range(3):
            v = W.unit(NEAR * 0.9 + RIGHT * (0.6 * (k - 1)) - UP * 0.2)
            string(f, [P(14.0 * g, -69.0, 12.0), P(14.0 * g, -69.0, 12.0) + v * 20.0], [4.6, 3.0], 0.95, "leg", step=6.0)
    for k in range(9):                                           # tail
        a = math.radians(-90.0 + 8.0 * (k - 4))
        v = P(math.cos(a), math.sin(a))
        string(f, [P(0.0, -46.0, -20.0) + v * 6.0, P(0.0, -46.0, -20.0) + v * 44.0], [7.0, 7.4], 0.2, "feather", step=10.0)
    for i in range(3):                                           # the ruff
        for k in range(20):
            a = math.tau * (k + 0.5 * (i % 2)) / 20
            u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.85
            shell(f, P(0.0, 41.0 + 5.4 * i, 4.0) + u * (21.0 - 2.4 * i), u, UP, W.unit(np.cross(u, UP)), 4.6, 4.4, 4.4, 2, 4, "ruff", thick=2.6)
    hose(f, [P(0.0, 50.0, 6.0), P(3.0, 66.0, 10.0), P(9.0, 80.0, 12.0)], 9.0, 7.4, 6, "neck", around=9)
    h = P(14.0, 87.0, 13.0)
    d = W.unit(RIGHT * 0.93 + NEAR * 0.36 - UP * 0.08)
    o = W.unit(UP + d * 0.08)
    w = W.unit(np.cross(d, o))
    shell(f, h, d, o, w, 17.0, 11.0, 10.0, 9, 13, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 3.0, float((p - h) @ o) - 2.0) < 3.4)
    hose(f, [h + d * 14.0, h + d * 27.0 + o * 1.0, h + d * 33.0 - o * 4.0, h + d * 32.0 - o * 13.0], 6.4, 2.0, 9, "beak", around=7)
    for k in range(5):                                           # the comb
        f.plate(h + d * (-2.0 + 5.4 * k) + o * (14.0 + 3.4 * math.sin(math.pi * (k + 0.6) / 5)), w, d, (4.0 + 6.0 * math.sin(math.pi * (k + 0.8) / 5.6), 4.0, 5.0), "comb")
    for i in range(6):                                           # the crag: ledges, narrow at the top
        q = i / 5
        R = 27.0 + 34.0 * q
        y = -78.0 - 64.0 * q
        m = int(math.tau * R / 20.0)
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            rr = R * (1.0 + 0.16 * math.sin(3 * a + 1.3 * i))
            u = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.8
            f.plate(P(0.0, y) + u * rr, W.unit(u + UP * 0.25), UP, (18.0, 7.0, 12.0), "crag")
    for k in range(9):
        a = k * 2.39996
        r = 8.6 * math.sqrt(k + 0.5)
        f.plate(P(math.cos(a) * r, -76.0, math.sin(a) * r * 0.8), UP, RIGHT, (12.0, 5.0, 12.0), "crag")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def manatee_calf():
    """A manatee and her calf over sea grass: a great smooth barrel of a body with no neck, a blunt square bristly muzzle, small round flippers with nails, and a tail like a round paddle, and a small copy of her close by."""
    f = Figure()

    def one(c, s, tilt):
        ca, sa = math.cos(tilt), math.sin(tilt)
        d, o = P(ca, sa), P(-sa, ca)
        at = lambda x, y=0.0, z=0.0: c + (d * x + o * (y - 0.0014 * x * x) + NEAR * z) * s
        body(f, [at(-86.0), at(-60.0), at(-20.0, 4.0), at(26.0, 6.0), at(62.0, 2.0), at(80.0, -3.0)], [11.0 * s, 24.0 * s, 41.0 * s, 40.0 * s, 26.0 * s, 19.0 * s], [15.0 * s, 26.0 * s, 40.0 * s, 38.0 * s, 25.0 * s, 18.0 * s], max(12, int(26 * s)), max(12, int(24 * s)), "manatee", thick=3.4,
             skip=lambda p: math.hypot(float((p - at(68.0, 7.0)) @ d), float((p - at(68.0, 7.0)) @ o)) < 4.2 * max(s, 0.75))
        v = W.unit(d * 0.80 - o * 0.60)                            # the muzzle, square and turned down
        shell(f, at(90.0, -12.0), v, o, NEAR, 17.0 * s, 15.0 * s, 19.0 * s, max(4, int(8 * s)), max(9, int(16 * s)), "muzzle", thick=3.2)
        for i in range(max(4, int(7 * s))):                        # the paddle, seen a little from above
            n = max(4, int(7 * s))
            q = (i + 0.5) / n
            wide = 62.0 * s * math.sin(math.pi * (0.16 + 0.68 * q))
            m = max(3, int(wide / 8.4))
            for k in range(m):
                z = wide * ((k + 0.5) / m - 0.5)
                e = W.unit(NEAR * 0.80 + o * 0.60)
                f.plate(at(-88.0) - d * 58.0 * s * q + e * z - o * 3.0 * s, W.unit(np.cross(d, e)), d, (wide / m * 0.93, 3.6, 58.0 * s / n * 0.92), "paddle")
        for g in (-1.0, 1.0):
            r = at(44.0, -18.0, 28.0 * g)
            fl = [r, r + (-d * 6.0 - o * 22.0 + NEAR * 12.0 * g) * s, r + (-d * 20.0 - o * 42.0 + NEAR * 13.0 * g) * s]
            hose(f, fl, 9.4 * s, 10.0 * s, max(4, int(8 * s)), "flipper", around=8)
    one(P(6.0, 44.0), 1.12, math.radians(9.0))
    one(P(-16.0, -54.0, 52.0), 0.50, math.radians(12.0))
    foot = -126.0
    for k in range(80):
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.15, math.sin(a) * r * 0.72
        f.plate(P(x, foot + 3.0 * math.sin(x * 0.05), z), UP, RIGHT, (13.0, 4.0, 13.0), "sand")
    for k in range(46):                                          # sea grass
        a = k * 2.39996 + 0.7
        r = 19.0 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.05, math.sin(a) * r * 0.66
        L = 30.0 + 13.0 * math.sin(k * 1.9)
        if abs(x + 16.0) < 70.0 and z > -10.0:
            L *= 0.5                                             # short grass before the calf
        s0 = P(x, foot + 3.0, z)
        string(f, [s0, s0 + UP * L * 0.5 + RIGHT * 4.0, s0 + UP * L + RIGHT * 13.0], [5.0, 4.6, 2.4], 0.3, "grass", step=10.0)
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "AyeAyeTap": (aye_aye_tap, "a bough, and along it a shaggy crouched thing with spoon ears and round eyes, one finger far longer than the rest",
        "Knock, and listen for dinner. Each element is its own plant."),
    "CondorWarm": (condor_warm, "a crag, and on it a pair of very long wings held straight out, fingered at the tips, under a white collar and a small bare head",
        "It is waiting for the air to get up. Each element is its own plant."),
    "ManateeCalf": (manatee_calf, "sea grass, and drifting over it a great smooth barrel with a round paddle behind, and a small copy at its side",
        "Sailors had been a long time at sea. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
