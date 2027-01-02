#!/usr/bin/env python3
"""Things a garden has grown over: a wishing well under a climbing rose, a scarecrow going to seed and a garden in a glass jar (FigureFlora).

    python3 Tools/Build/yard_figures.py [Species ...] [--elements]    # draw them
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
A, B = W.unit(RIGHT * 0.90 + NEAR * 0.44), W.unit(NEAR * 0.90 - RIGHT * 0.44)


def hoop(f, c, r, n, high, thick, part, start=0.0, root=False):
    """A course of stones round an upright ring."""
    for i in range(n):
        o = turned(i, n, start)
        f.plate(c + o * r, o, UP, (TAU * r / n * 0.93, thick, high * 0.93), part, root and i == 0)


def rose_well():
    """A wishing well: a round stone wall with a clear shaft down the middle, two posts, a little pitched roof, a crank with a rope and a bucket, and a rose climbing up one post and along the ridge."""
    f = Figure()
    low = -94.0
    for j in range(7):
        hoop(f, UP * (low + 9.4 * j), 45.0, 26, 9.4, 9.0, "stone", start=0.12 * (j % 2), root=(j == 0))
    for i in range(24):          # the coping
        o = turned(i, 24)
        f.plate(o * 47.0 + UP * (low + 65.0), UP, o, (11.6, 5.0, 17.0), "coping")
    lip = low + 65.0
    for e in (-1.0, 1.0):          # the posts
        for g in (-3.0, 3.0):
            string(f, [A * e * 47.0 + B * g + UP * (lip - 2.0), A * e * 47.0 + B * g + UP * (lip + 88.0)], [6.4, 6.4], 1.2, "post")
    beam = lip + 46.0
    for i in range(12):          # the roller
        x = -46.0 + 92.0 * (i + 0.5) / 12
        for g in range(5):
            o = UP * math.cos(g * TAU / 5) + B * math.sin(g * TAU / 5)
            f.plate(A * x + UP * beam + o * 5.0, o, A, (5.8, 2.6, 7.4), "roller")
    string(f, [A * 48.0 + UP * beam, A * 64.0 + UP * beam, A * 65.0 + UP * (beam - 22.0), A * 82.0 + UP * (beam - 22.0)], [5.6] * 4, 1.0, "crank")
    for x in (-4.0, 0.0, 4.0):          # the rope and the bucket
        for g in range(6):
            o0, o1 = (UP * math.cos(a) + B * math.sin(a) for a in (g * TAU / 6, (g + 1) * TAU / 6))
            bar(f, A * x + UP * beam + o0 * 8.4, A * x + UP * beam + o1 * 8.4, W.unit(o0 + o1), 3.8, 2.4, "rope")
    pail = lip + 4.0
    string(f, [B * 8.4 + UP * beam, B * 8.4 + UP * (pail + 24.0)], [3.6, 3.6], 1.0, "rope", step=7.0)
    c = B * 8.4 + UP * pail
    for e in (-1.0, 1.0):
        string(f, [c + UP * 22.0, c + A * e * 8.0 + UP * 18.0, c + A * e * 14.0 + UP * 6.0], [3.0, 3.0, 3.0], 1.0, "pail", step=7.0)
    for j, r in enumerate((14.0, 13.0, 12.0)):
        hoop(f, c + UP * (2.0 - 8.0 * j), r, 11, 8.0, 2.6, "pail")
    for k in range(4):
        f.plate(c + turned(k, 4) * 6.0 - UP * 18.0, UP, A, (8.0, 2.6, 8.0), "pail")
    ridge = lip + 116.0
    for e in (-1.0, 1.0):          # the roof
        down = W.unit(B * e * 0.80 - UP * 0.60)
        nrm = W.unit(UP * 0.80 + B * e * 0.60)
        for j in range(7):
            for i in range(15):
                x = (i - 7.0 + 0.5 * (j % 2) - 0.25) * 8.6
                f.plate(UP * ridge + down * (3.0 + 9.0 * (j + 0.5)) + A * x, W.unit(nrm + down * 0.2), down, (8.0, 2.4, 10.2), "roof")
        for x in (-47.0, 47.0):
            string(f, [A * x + UP * (ridge - 6.0), A * x + B * e * 46.0 + UP * (ridge - 40.0)], [5.0, 5.0], 1.0, "post")
    for i in range(14):
        f.plate(A * (i - 6.5) * 9.2 + UP * (ridge + 1.0), UP, A, (7.0, 4.0, 8.8), "roof")
    vine = []          # the rose
    for k in range(40):
        t = k / 39
        a = t * TAU * 2.6
        vine.append(-A * 47.0 + (A * math.cos(a) + B * math.sin(a)) * (13.0 - 2.0 * t) + UP * (low + 4.0 + (lip + 96.0 - low) * t))
    vine = vine[14:]
    vine = [-A * 62.0 + B * 14.0 + UP * low, -A * 62.0 + B * 12.0 + UP * (low + 34.0)] + vine + [-A * 58.0 + B * 6.0 + UP * (ridge - 2.0), -A * 40.0 + UP * (ridge + 8.0), -A * 10.0 + B * 5.0 + UP * (ridge + 9.0), A * 24.0 - B * 3.0 + UP * (ridge + 8.0), A * 50.0 + B * 6.0 + UP * (ridge + 7.0)]
    way = string(f, vine, [6.0] * (len(vine) - 3) + [5.0, 4.2, 3.0], 0.9, "vine", step=8.6)
    for i in range(2, len(way)):
        o = turned(i)
        o = W.unit(o + W.unit(way[i] + A * 47.0 - UP * float(way[i][1])) * 0.6 + UP * 0.25)
        for e in (-1.0, 1.0):
            g = W.unit(o + W.unit(np.cross(o, UP)) * 0.8 * e)
            f.plate(way[i] + g * 8.0, W.unit(np.cross(g, np.cross(UP, g)) + g * 0.2), g, (6.6, 1.7, 11.0), "leaf")
        if i % 4 == 2:
            look = W.unit(o * 0.5 + B * 0.9 + UP * 0.3)
            string(f, [way[i], way[i] + look * 9.0], [3.0, 3.0], 0.9, "vine")
            flower(f, way[i] + look * 11.0, look, 11.0, 6, cup=0.9, turn=i)
            flower(f, way[i] + look * 14.0, look, 7.0, 5, cup=1.6, turn=i + 0.5)
    return f.finish(13.0, heart=ROOM)


def scarecrow():
    """A scarecrow left out so long it has taken root: a pole and a crossbar, a patched coat hanging open, straw bursting out of the cuffs and the collar, a sack head with stitched eyes under a wide hat, and poppies at its foot."""
    f = Figure()
    low = -132.0
    string(f, [UP * low, UP * (low + 110.0), UP * 40.0], [9.0, 8.0, 7.0], 1.0, "pole", root=True)
    arm = 18.0
    string(f, [-A * 112.0 + UP * (arm + 2.0), UP * arm, A * 112.0 + UP * (arm + 8.0)], [7.0, 7.0, 7.0], 1.0, "pole")
    P, r = bent([UP * (arm + 9.0), UP * (arm - 14.0), UP * (arm - 52.0), UP * (arm - 92.0)], [19.0, 27.0, 25.0, 36.0], 8.6)          # the coat
    for k in range(len(P) - 1):
        m = 20
        for i in range(m):
            a = (i + 0.5) * TAU / m
            o = A * math.cos(a) * 1.18 + B * math.sin(a) * 0.80
            if o @ B > 0.70 and k > 2:          # open down the front
                continue
            if k > len(P) - 4 and (i * 7 + k * 3) % 5 == 0:          # a ragged hem
                continue
            bar(f, P[k] + o * r[k], P[k + 1] + o * r[k + 1], W.unit(o), TAU * (r[k] + r[k + 1]) / 2 / m * 0.94, 2.8, "coat")
    for e in (-1.0, 1.0):          # the sleeves
        way = [A * e * 22.0 + UP * (arm + 1.0), A * e * 52.0 + UP * (arm + 0.0), A * e * 88.0 + UP * (arm - 1.0)]
        S, q = bent(way, [15.0, 14.0, 17.0], 8.6)
        lathe(f, S, q, 11, 2.8, "coat")
        for i in range(13):          # straw at the cuff
            o = UP * math.cos(i * TAU / 13) + B * math.sin(i * TAU / 13)
            c = S[-1] + o * (5.0 + 5.0 * (i % 2))
            string(f, [c - A * e * 4.0, c + A * e * 14.0 + o * 5.0 - UP * 3.0, c + A * e * (25.0 + 6.0 * math.sin(i * 2.0)) + o * 11.0 - UP * 10.0], [3.6, 3.2, 2.0], 0.8, "straw")
    head = UP * (arm + 42.0)
    n = 9
    for j in range(n):          # the sack
        z0, z1 = (-math.cos(math.pi * (0.10 + 0.80 * g / n)) for g in (j, j + 1))
        for i in range(15):
            a = (i + 0.5 * (j % 2)) * TAU / 15
            o = A * math.cos(a) + B * math.sin(a)
            r0, r1 = (math.sqrt(1.0 - z * z) for z in (z0, z1))
            bar(f, head + (o * r0 * 22.0 + UP * z0 * 25.0), head + (o * r1 * 22.0 + UP * z1 * 25.0), W.unit(o + UP * (z0 + z1) / 2), TAU * 22.0 * (r0 + r1) / 2 / 15 * 0.92, 2.8, "sack")
    for e in (-1.0, 1.0):          # crossed stitches for eyes
        c = head + A * e * 8.6 + B * 23.0 + UP * 3.0
        for s in (-1.0, 1.0):
            d = W.unit(A + UP * s)
            f.plate(c + B * (1.2 + 0.6 * s), B, d, (3.0, 3.0, 12.0), "stitch")
    mouth = [head + A * x + B * (24.0 - abs(x) * 0.22) + UP * (-11.0 + 0.030 * x * x) for x in (-13.0, -6.5, 0.0, 6.5, 13.0)]
    for p, q in zip(mouth, mouth[1:]):
        bar(f, p, q, B, 3.0, 3.0, "stitch")
    for i in range(16):          # straw at the collar
        o = A * math.cos(i * TAU / 16) + B * math.sin(i * TAU / 16)
        c = UP * (arm + 14.0) + o * 9.0
        string(f, [c, c + o * 11.0 + UP * 3.0, c + o * 22.0 - UP * (4.0 + 4.0 * (i % 3))], [3.8, 3.4, 2.0], 0.8, "straw")
    brim = head + UP * 16.0          # the hat
    for j in range(4):
        rr = 20.0 + 8.6 * j
        m = round(TAU * rr / 8.8)
        for i in range(m):
            a = (i + 0.5 * (j % 2)) * TAU / m
            o = A * math.cos(a) + B * math.sin(a)
            f.plate(brim + o * rr + UP * (-1.4 * j + 3.0 * math.sin(2.0 * a) * j / 3.0), W.unit(UP + o * 0.15), o, (TAU * rr / m * 0.93, 2.6, 8.2), "hat")
    C, q = bent([brim, brim + UP * 14.0, brim + UP * 30.0 + A * 3.0, brim + UP * 42.0 + A * 10.0], [20.0, 18.0, 12.0, 4.0], 8.0)
    lathe(f, C, q, 12, 2.6, "hat")
    for i in range(12):          # hair
        o = A * math.cos(i * TAU / 12) + B * math.sin(i * TAU / 12)
        if o @ B < 0.55:
            c = head + o * 21.0 + UP * 12.0
            string(f, [c, c + o * 6.0 - UP * 12.0, c + o * 11.0 - UP * 25.0], [3.8, 3.2, 2.2], 0.8, "straw")
    for k in range(9):          # poppies
        o = turned(k)
        c = UP * low + o * (8.0 + 9.5 * math.sqrt(k))
        tall = 40.0 + 14.0 * math.sin(k * 2.1)
        string(f, [UP * low + o * 4.0, c + UP * 8.0, c + o * 8.0 + UP * tall], [3.6, 3.2, 2.6], 0.9, "stem")
        flower(f, c + o * 8.0 + UP * (tall + 2.0), W.unit(UP + o * 0.5 + B * 0.3), 12.0, 5, cup=0.7, turn=k)
        for e in range(3):
            g = turned(e, 3, k * 1.3)
            f.plate(c + g * 6.0 + UP * 9.0, W.unit(UP - g * 0.5), W.unit(g + UP * 0.6), (5.0, 1.7, 14.0), "leaf")
    return f.finish(13.0, heart=ROOM)


def jar_garden():
    """A garden in a glass jar: thin staves and hoops for the glass so you see straight in, a cork in the neck, pebbles and earth in the bottom, and a fern, a little toadstool and moss living in there."""
    f = Figure()
    low = -104.0
    shape = [(0.0, 62.0), (10.0, 70.0), (40.0, 74.0), (90.0, 74.0), (128.0, 70.0), (150.0, 54.0), (162.0, 38.0), (182.0, 36.0)]
    staves = 14
    for i in range(staves):
        o = turned(i, staves)
        string(f, [o * r + UP * (low + h) for h, r in shape], [3.4] * len(shape), 0.8, "glass", step=9.6)
    for h, r, w in ((0.0, 62.0, 5.0), (40.0, 74.0, 3.0), (90.0, 74.0, 3.0), (128.0, 70.0, 3.0), (162.0, 38.0, 4.0), (182.0, 37.0, 7.0)):
        n = max(18, round(TAU * r / 9.0))
        for i in range(n):
            bar(f, turned(i, n) * r + UP * (low + h), turned(i + 1, n) * r + UP * (low + h), turned(i + 0.5, n), w, w * 0.8, "glass")
    for j in range(3):          # the cork
        hoop(f, UP * (low + 180.0 + 9.0 * j), 27.0 + 2.0 * j, 18, 9.0, 4.0, "cork", start=0.17 * j)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j < 13:
                f.plate(RIGHT * i * 8.6 + NEAR * j * 8.6 + UP * (low + 204.0), UP, RIGHT, (8.0, 4.0, 8.0), "cork")
    for lay, (h, rr) in enumerate(((3.0, 58.0), (13.0, 65.0), (23.0, 67.0))):          # pebbles, then earth
        k = 0
        x = -rr
        while x <= rr:
            y = -rr
            while y <= rr:
                if x * x + y * y < rr * rr:
                    d = turned(0, 1, k * 1.9)
                    f.plate(RIGHT * x + NEAR * y + UP * (low + h + (2.0 * math.sin(k * 1.7) if lay < 1 else 0.0)), W.unit(UP + d * (0.35 if lay < 1 else 0.05)), RIGHT, (8.8, 6.0 if lay < 1 else 4.0, 8.8), "pebble" if lay < 1 else "earth", root=(lay == 2 and k == 60))
                    k += 1
                y += 9.8
            x += 9.8
    soil = low + 25.0
    c = -RIGHT * 14.0 - NEAR * 8.0 + UP * soil
    for k in range(9):          # the fern
        o = turned(k, 9, 0.3)
        long = 62.0 + 10.0 * math.sin(k * 2.0)
        way = string(f, [c, c + o * 10.0 + UP * long * 0.72, c + o * 28.0 + UP * long * 1.12, c + o * 46.0 + UP * long * 0.92], [3.6, 3.2, 2.6, 1.8], 0.9, "frond", step=7.6)
        for i in range(2, len(way)):
            d = W.unit(way[i] - way[i - 1])
            s = W.unit(np.cross(d, UP + o * 0.01))
            w = 15.0 * math.sin(math.pi * min(1.0, 0.18 + 0.86 * (1.0 - i / len(way))))
            for e in (-1.0, 1.0):
                g = W.unit(s * e + d * 0.4)
                f.plate(way[i] + g * (w * 0.5 + 1.5), W.unit(np.cross(s, d)), g, (4.8, 1.6, max(4.0, w)), "leaf")
    for x, z, tall, r in ((34.0, 16.0, 40.0, 19.0), (20.0, 38.0, 24.0, 12.0)):          # the toadstools
        b = RIGHT * x + NEAR * z + UP * soil
        P, q = bent([b, b + UP * tall], [5.0, 4.0], 7.6)
        lathe(f, P, q, 6, 2.4, "stalk")
        for j in range(4):
            a0, a1 = (math.pi / 2 * (0.04 + 0.96 * g / 4) for g in (j, j + 1))
            m = max(5, round(TAU * r * math.sin((a0 + a1) / 2) / 7.4))
            for i in range(m):
                o = turned(i, m)
                p0, p1 = (b + UP * (tall + r * 0.72 * math.cos(a)) + o * r * math.sin(a) for a in (a0, a1))
                bar(f, p0, p1, W.unit(o * math.sin((a0 + a1) / 2) + UP * math.cos((a0 + a1) / 2)), max(3.0, TAU * r * math.sin((a0 + a1) / 2) / m * 0.93), 2.4, "cap")
    for x, z, r in ((-40.0, 34.0, 15.0), (44.0, -30.0, 14.0), (-4.0, 48.0, 10.0)):          # the moss
        b = RIGHT * x + NEAR * z + UP * (soil - 2.0)
        for i in range(26):
            h = 1.0 - (i + 0.5) / 26
            o = turned(i) * math.sqrt(1.0 - h * h) + UP * h
            f.plate(b + o * r, o, W.unit(np.cross(o, RIGHT + NEAR * 0.3)), (5.8, 2.4, 5.8), "moss")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "RoseWell": (rose_well, "a round stone well with a clear shaft, two posts and a pitched roof, a bucket on its rope and a climbing rose up one post and along the ridge",
        "Fly down it. Nobody has found the bottom. Each element is its own plant."),
    "Scarecrow": (scarecrow, "a pole and crossbar in an old coat, straw bursting out of the cuffs and collar, a sack head with stitched eyes under a wide hat, poppies at the foot",
        "It was left out so long that it took root. Each element is its own plant."),
    "JarGarden": (jar_garden, "a corked glass jar drawn in thin staves and hoops, with pebbles and earth in the bottom and a fern, toadstools and moss living inside",
        "It makes its own rain. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
