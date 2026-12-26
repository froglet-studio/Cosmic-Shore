#!/usr/bin/env python3
"""Small shelters: a hatched eggshell in the grass, a corner of a dripstone cave, a heart of two vines and the room behind a waterfall (FigureFlora).

    python3 Tools/Build/shelter_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from arbor_figures import flower
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def hatched_egg():
    """An egg something has hatched from: the big end still standing in the grass, its broken rim all points, the cap lying beside it, small ferns round the foot."""
    f = Figure()
    tilt = W.unit(UP * 0.96 + A * 0.12 + B * 0.22)
    p0 = W.unit(np.cross(tilt, B))
    q0 = np.cross(tilt, p0)

    def egg(y):          # half width at height y, -1 at the foot, 1 at the tip
        return math.sqrt(max(0.0, 1.0 - y * y)) * (1.0 - 0.20 * y)
    R, H = 62.0, 80.0

    def rim(a):          # zigzag, sharp points of different heights
        w = (a / TAU * 7.0) % 1.0
        o = p0 * math.cos(a) + q0 * math.sin(a)
        return -0.12 - 0.20 * float(o @ NEAR) + (1.0 - abs(2 * w - 1.0)) * (0.80 + 0.10 * math.sin(a * 2.0 + 1.0))
    rows = 22
    for g in range(rows):
        th = -math.pi / 2 + (g + 0.5) * math.pi / rows * 0.90
        y = math.sin(th)
        r = R * egg(y)
        n = max(6, round(TAU * r / 7.6))
        d2 = math.sin(th + 0.05), math.sin(th - 0.05)
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            if y > rim(a):
                continue
            o = p0 * math.cos(a) + q0 * math.sin(a)
            along = W.unit(o * R * (egg(d2[0]) - egg(d2[1])) + tilt * H * (d2[0] - d2[1]))
            f.plate(o * r + tilt * y * H, np.cross(along, np.cross(o, along)), along, (TAU * r / n * 0.94, 2.6, 9.6), "shell", root=(g == 0 and i == 0))
    # the cap, tipped over beside it
    c = A * 108.0 - UP * 66.0 + B * 14.0
    ax = W.unit(-A * 0.42 - UP * 0.86 - B * 0.28)
    s0 = W.unit(np.cross(ax, UP))
    t0 = np.cross(ax, s0)
    for g in range(10):
        th = (g + 0.5) * 0.17
        r = 48.0 * math.sin(th)
        n = max(5, round(TAU * r / 8.8))
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            if g >= 6 and abs((a / TAU * 7.0) % 1.0 - 0.5) > 0.5 - 0.13 * (g - 5):
                continue
            o = s0 * math.cos(a) + t0 * math.sin(a)
            along = W.unit(o * math.cos(th) + ax * math.sin(th) * 1.2)
            f.plate(c + o * r - ax * 40.0 * math.cos(th), np.cross(along, np.cross(o, along)), along, (TAU * r / n * 0.93, 2.6, 8.4), "shell")
    ground = -H - 1.0
    for i in range(-11, 19):          # the ground
        for k in range(-8, 9):
            x, z = i * 9.0, k * 9.0
            if ((x - 32.0) / 128.0) ** 2 + (z / 70.0) ** 2 < 1.0:
                p = A * x + B * z + UP * (ground - 2.0 + 2.4 * math.sin(x * 0.06) * math.cos(z * 0.08))
                f.plate(p, W.unit(UP + turned(i * 3 + k) * 0.08), A, (8.4, 3.4, 8.4), "turf")
                if (i * 5 + k * 3) % 5 == 0:
                    for e in range(3):
                        o = W.unit(UP + turned(e, 3, i + k) * 0.45)
                        f.plate(p + o * 9.0, W.unit(np.cross(o, turned(i))), o, (3.6, 1.5, 15.0), "grass")
    for q in range(5):          # small ferns outside, in the lee of it
        b = A * (-58.0 + 9.0 * (q % 2)) + B * (-30.0 + 15.0 * q) + UP * (ground + 1.0)
        for e in range(5):
            o = turned(e, 5, q)
            string(f, [b, b + UP * 15.0 + o * 6.0, b + UP * 21.0 + o * 17.0, b + UP * 13.0 + o * 27.0], [4.0, 6.0, 5.0, 2.4], 0.3, "fern", step=8.0)
    return f.finish(13.0, heart=ROOM)


def dripstone():
    """A corner of a dripstone cave: long stone points hanging from the roof and blunt ones rising to meet them, two that met and became pillars, a rippled curtain at the back and small ferns where the drips land."""
    f = Figure()
    top, low = 88.0, -88.0

    def slab(y, e):
        for i in range(-9, 10):
            for k in range(-6, 7):
                if (i / 9.5) ** 2 + (k / 6.4) ** 2 < 1.0 + 0.07 * math.sin(i * 1.7 + k * 2.1):
                    bump = 4.0 * math.sin(i * 0.7 + k * 0.5) * math.cos(k * 0.8)
                    f.plate(A * i * 11.6 + B * k * 11.4 + UP * (y + bump), W.unit(UP + turned(i * 5 + k) * 0.14), A, (10.8, 4.6, 10.8), "rock", root=(e > 0 and i == -9 and k == 0))
    slab(top, 1)
    slab(low, -1)

    def cone(x, z, y0, y1, r0, r1):
        m = max(2, round(abs(y1 - y0) / 9.6))
        pts, rad = [], []
        for i in range(m + 1):
            v = i / m
            pts.append(A * (x + 1.2 * math.sin(v * 5.0 + x)) + B * z + UP * (y0 + (y1 - y0) * v))
            rad.append((r0 + (r1 - r0) * v ** 0.72) * (1.0 + (0.10 if i % 2 else -0.04)))
        lathe(f, pts, rad, max(5, round(r0 * 0.60)), 3.0, "stone")
    for x, z, h, r in ((-70, 22, 92, 13), (-44, -30, 118, 14), (-22, 34, 66, 11), (6, -40, 80, 12), (34, 30, 88, 13), (60, -22, 62, 11), (74, 24, 104, 13), (-60, -8, 48, 9), (16, 46, 44, 8), (48, 52, 50, 8), (-38, 52, 52, 8), (-86, -24, 60, 10), (24, -14, 40, 9), (90, -4, 46, 9)):
        cone(x, z, top - 4.0, top - 4.0 - h, r, 1.6)
        if h > 60 and h < 118:          # what the drip has built below it
            cone(x, z, low + 4.0, low + 4.0 + (150.0 - h) * 0.62, r * 1.15, 3.2)
    for x, z in ((-92.0, 8.0), (92.0, 34.0)):          # two that met
        pts, rad = [], []
        for i in range(19):
            v = i / 18
            pts.append(A * x + B * z + UP * (low + 4.0 + (top - low - 8.0) * v))
            rad.append(6.2 + 11.0 * abs(2 * v - 0.92) ** 2.2 + 0.7 * (-1) ** i)
        lathe(f, pts, rad, 7, 3.0, "stone")
    for i in range(16):          # the curtain at the back
        x = -52.0 + i * 7.0
        z = -57.0 + 6.0 * math.sin(i * 0.9)
        dz = 6.0 * 0.9 / 7.0 * math.cos(i * 0.9)
        long = 78.0 + 24.0 * math.sin(i * 0.37 + 0.5)
        for s in range(round(long / 9.0)):
            f.plate(A * x + B * z + UP * (top - 8.0 - 9.0 * s), W.unit(B - A * dz), UP, (7.0, 2.4, 8.5), "curtain")
    for i, (x, z) in enumerate(((-12.0, 52.0), (54.0, 6.0), (-34.0, 8.0), (18.0, 38.0), (-66.0, 44.0))):
        b = A * x + B * z + UP * (low + 4.0)
        for e in range(6):
            o = turned(e, 6, i)
            string(f, [b, b + UP * 13.0 + o * 7.0, b + UP * 17.0 + o * 18.0, b + UP * 10.0 + o * 27.0], [4.0, 6.0, 5.0, 2.4], 0.3, "fern", step=8.0)
    return f.finish(13.0, heart=ROOM)


def vine_heart():
    """Two climbing vines that grew up apart, leaned together and closed a heart between them: stems twisted in pairs, broad leaves all along the outside, and blossom where they meet."""
    f = Figure()

    def heart(v):          # from the foot, v = 0, round to the notch, v = 1
        a = math.pi * (1.0 - v)
        return 16.0 * math.sin(a) ** 3 * 5.6, (13.0 * math.cos(a) - 5.0 * math.cos(2 * a) - 2.0 * math.cos(3 * a) - math.cos(4 * a)) * 5.6
    for e in (-1, 1):
        line = [A * e * x + UP * (y + 14.0) for x, y in (heart(0.02 + 0.96 * i / 44) for i in range(45))]
        foot = line[0]
        line = [foot - UP * 62.0 + A * e * 16.0, foot - UP * 40.0 + A * e * 3.0, foot - UP * 20.0 - A * e * 5.0] + line
        P, _ = bent(line, [1.0] * len(line), 8.4)
        m = len(P)
        for q in (0, 1):          # two stems twisted round each other
            run = []
            for i in range(m):
                d = W.unit(P[min(i + 1, m - 1)] - P[max(i - 1, 0)])
                n = W.unit(np.cross(B, d))
                a = i * 0.62 + q * math.pi
                run.append(P[i] + (n * math.cos(a) + B * math.sin(a)) * 5.2)
            for i in range(m - 1):
                w = 6.6 - 2.4 * i / m
                bar(f, run[i], run[i + 1], W.unit(run[i] - P[i]), w, w * 0.8, "stem", root=(e < 0 and q == 0 and i == 0))
        for i in range(5, m - 1):          # leaves, all on the outside
            d = W.unit(P[min(i + 1, m - 1)] - P[i - 1])
            n = W.unit(np.cross(B, d))
            n = n if float(n @ (P[i] - UP * 20.0)) > 0 else -n
            for z in ((-1, 1) if i % 2 else (0,)):
                o = W.unit(n + B * z * 0.85 + d * 0.35 * math.sin(i * 1.3))
                w = np.cross(o, W.unit(np.cross(o, d) + B * 0.01))
                c = P[i] + o * 8.0
                for g in (-1, 1):          # a leaf with two lobes and a point
                    f.plate(c + o * 6.0 + w * g * 3.6, W.unit(np.cross(o, w)), W.unit(o + w * g * 0.35), (6.6, 1.6, 11.0), "leaf")
                f.plate(c + o * 15.5, W.unit(np.cross(o, w)), o, (5.6, 1.6, 8.0), "leaf")
    top = UP * (heart(1.0)[1] + 14.0)
    for i in range(7):          # blossom at the notch and down the inside of it
        a = (i - 3) * 0.55
        c = top + A * 30.0 * math.sin(a) * 0.9 + UP * (6.0 + 9.0 * math.cos(a * 1.2)) + B * (9.0 if i % 2 else 4.0)
        flower(f, c, W.unit(B + UP * 0.3 + A * 0.3 * a), 12.0, 6, turn=i)
    for i in range(-5, 6):          # the turf they stand in
        for k in range(-3, 4):
            if (i / 5.4) ** 2 + (k / 3.4) ** 2 < 1.0:
                f.plate(A * i * 9.0 + B * k * 9.0 + UP * (heart(0.02)[1] + 14.0 - 64.0 + math.sin(i + k)), W.unit(UP + turned(i * 3 + k) * 0.08), A, (8.4, 3.2, 8.4), "turf")
    return f.finish(13.0, heart=ROOM)


def waterfall():
    """A ledge the water comes over: a stream along the top, sheets of water falling clear of the rock with a dry place behind them, boulders and rings where it lands, and ferns on the wet stone."""
    f = Figure()
    high, low = 66.0, -84.0
    first = True
    for i in range(-10, 11):          # the cliff behind, in courses, leaning out to a lip
        for s in range(19):
            v = s / 18
            x = i * 9.8 + (4.9 if s % 2 else 0.0)
            y = low + (high - low) * v
            z = -46.0 - 12.0 * math.sin(v * math.pi) + 26.0 * max(0.0, v - 0.5) / 0.5 + 6.0 * math.sin(i * 0.9 + s * 0.35) + 0.0020 * x * x
            f.plate(A * x + UP * y + B * z, W.unit(B - A * 0.0068 * x * 0.8 + UP * 0.18 * math.sin(i * 2.1 + s * 1.7) + A * 0.16 * math.sin(i * 1.3 + s)), UP, (9.8, 5.0, 8.4), "rock", root=first)
            first = False
    for i in range(-10, 11):          # the top, with the stream down the middle
        for k in range(8):
            x, z = i * 9.8, -92.0 + k * 9.8
            wet = abs(x - 5.0 * math.sin(k * 0.8)) < 38.0
            f.plate(A * x + B * z + UP * (high + (3.0 if wet else 9.0 + 3.0 * math.sin(i * 1.9 + k * 1.3))), W.unit(UP + (B * 0.12 if wet else turned(i * 3 + k) * 0.2)), A, (9.0, 2.0 if wet else 6.0, 9.0), "water" if wet else "rock")
            if not wet and (i + k) % 3 == 0:
                for e in range(3):
                    o = W.unit(UP + turned(e, 3, i + k) * 0.5)
                    f.plate(A * x + B * z + UP * (high + 18.0 + 3.0 * math.sin(i * 1.9 + k * 1.3)), W.unit(np.cross(o, turned(k))), o, (4.0, 1.6, 16.0), "grass")
    for i in range(-7, 8):          # the water: strands that bend over the lip and fall
        x = i * 5.6
        broken = 0.5 + 0.5 * math.sin(i * 2.3)
        run = []
        for s in range(20):
            v = s / 19
            out = -14.0 + 34.0 * (1.0 - (1.0 - min(1.0, v * 3.2)) ** 2) + 5.0 * v
            run.append(A * (x * (1.0 + 0.16 * v) + 1.4 * math.sin(s * 0.7 + i)) + B * (out + 3.0 * math.sin(i * 1.9)) + UP * (high + 4.0 - (high + 4.0 - low - 5.0) * v ** 1.55))
        P, _ = bent(run, [1.0] * len(run), 8.6)
        for s in range(len(P) - 1):
            if abs(i) < 2 and 5 < s < 14:          # the parting you go in by
                continue
            if s > 6 and (s * 3 + i * 5) % 7 == 0 and broken > 0.4:
                continue
            bar(f, P[s], P[s + 1], W.unit(B + UP * 0.2), 4.6, 1.8, "water")
    for q in range(6):          # rings where it lands
        r = 16.0 + q * 10.0
        n = round(TAU * r / 9.4)
        for i in range(n):
            a = (i + 0.5 * (q % 2)) * TAU / n
            o = A * math.cos(a) * 1.35 + B * math.sin(a)
            p = o * r + B * 26.0 + UP * (low + 2.0 * (q % 2))
            if float(p @ B) > -44.0:
                f.plate(p, W.unit(UP + o * (0.26 if q % 2 else -0.26)), W.unit(B * math.cos(a) - A * math.sin(a) * 1.35), (8.6, 1.8, 9.0), "water")
    for i in range(22):          # spray
        a = i * W.GOLDEN
        f.plate(A * 44.0 * math.cos(a) * math.sqrt((i + 1) / 22) + B * (26.0 + 12.0 * math.sin(a)) + UP * (low + 7.0 + 9.0 * ((i * 7) % 5) / 5), W.unit(UP + turned(i)), turned(i + 2), (4.4, 4.4, 4.4), "spray")
    for q, (x, z, s) in enumerate(((-88.0, 34.0, 20.0), (-62.0, 72.0, 15.0), (92.0, 26.0, 22.0), (66.0, 70.0, 16.0), (-100.0, -8.0, 18.0), (104.0, -14.0, 17.0))):          # boulders
        c = A * x + B * z + UP * (low + s * 0.35)
        n = round(4 * math.pi * s * s * 0.7 / 80.0)
        for i in range(n):
            z1 = 1.0 - 1.6 * (i + 0.5) / n
            g = UP * z1 + (A * math.cos(i * W.GOLDEN) + B * math.sin(i * W.GOLDEN)) * math.sqrt(1.0 - z1 * z1)
            f.plate(c + g * s, g, W.unit(np.cross(g, UP + A * 0.01)), (9.8, 4.6, 9.8), "rock")
    for i, (x, y) in enumerate(((-72.0, -30.0), (70.0, -44.0), (-88.0, 22.0), (84.0, 12.0), (-56.0, 40.0), (60.0, 44.0))):          # ferns on the wet rock
        b = A * x + UP * y + B * (-46.0 + 0.0020 * x * x)
        for e in range(5):
            o = W.unit(B + UP * 0.6 * math.cos(e * 1.25) + A * 0.9 * math.sin(e * 1.25))
            string(f, [b, b + o * 14.0 + UP * 3.0, b + o * 25.0 - UP * 3.0, b + o * 31.0 - UP * 14.0], [4.0, 6.0, 5.0, 2.4], 0.3, "fern", step=8.0)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "VineHeart": (vine_heart, "two twisted vines that lean together and close a heart between them, broad leaves all along the outside and blossom at the notch",
        "Neither of them planned it. Each element is its own plant."),
    "Waterfall": (waterfall, "a stream over the lip of a cliff, falling in strands clear of the rock with a dry place behind them, rings and spray where it lands and ferns on the wet stone",
        "There is always a room behind it. Go and look. Each element is its own plant."),
    "HatchedEgg": (hatched_egg, "the big end of an eggshell standing in the grass with a broken zigzag rim, its cap lying beside it and small ferns round the foot",
        "Something left in a hurry and did not shut the door. Each element is its own plant."),
    "Dripstone": (dripstone, "a slab of cave roof and a slab of floor, long stone points hanging down and blunt ones rising to meet them, two joined into pillars",
        "It grows by one drop at a time, from both ends, and has never missed. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
