#!/usr/bin/env python3
"""Things found on a walk: a whale's bones on the sea floor, a nest in the fork of a bough and a web with the dew on it (FigureFlora).

    python3 Tools/Build/found_figures.py [Species ...] [--elements]    # draw them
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
from wreck_figures import anemone, tufts
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def whale_bones():
    """A whale's bones where they came to rest: a long back of knuckled bones, great ribs curving down on both sides with the way through between them, a long jaw, and the sea floor's flowers growing on the lot."""
    f = Figure()

    def back(x):          # the line of the back; it sinks toward the tail
        return A * x + UP * (46.0 - 0.0042 * min(x + 20.0, 0.0) ** 2 * 1.9)
    first = True
    x = 58.0
    k = 0
    while x > -128.0:
        s = 1.0 if x > -40.0 else max(0.42, 1.0 - (-40.0 - x) / 130.0)
        c, d = back(x), W.unit(back(x - 2.0) - back(x))
        up = W.unit(UP - d * float(UP @ d))
        f.plate(c, up, d, (13.0 * s, 11.0 * s, 9.0 * s), "bone", root=first)
        first = False
        f.plate(c + up * 13.0 * s, B, W.unit(up + d * 0.35), (6.0 * s, 3.2, 15.0 * s), "bone")
        if x < -46.0:
            for e in (-1, 1):
                f.plate(c + B * e * 12.0 * s, up, W.unit(B * e + d * 0.2), (5.0 * s, 3.0, 12.0 * s), "bone")
        x -= 11.6 * s
        k += 1
    for i in range(8):          # the ribs
        x = 46.0 - i * 13.2
        big = 1.0 - 0.030 * (i - 2.5) ** 2 / 1.6
        for e in (-1, 1):
            way = []
            for q in range(15):
                th = 0.16 + q / 14 * (2.30 if i < 6 else 2.0)
                way.append(back(x) - UP * 46.0 * big * (1.0 - math.cos(th)) * 1.0 + B * e * 47.0 * big * math.sin(th) - A * 11.0 * (q / 14) ** 1.4)
            for q in range(14):
                p, r = way[q], way[q + 1]
                mid = (p + r) / 2 - (back(x) - UP * 46.0 * big)
                w = 6.6 - 2.4 * abs(q / 13 - 0.4)
                bar(f, p, r, W.unit(mid - A * float(mid @ A)), w, 4.2, "rib")
    # the skull: a round case behind, a long arched beak, and two bowed jaws below
    lathe(f, bent([back(62.0) - UP * 2.0, back(76.0) - UP * 6.0, back(90.0) - UP * 10.0], [11.0, 17.0, 14.0], 7.0)[0], bent([back(62.0) - UP * 2.0, back(76.0) - UP * 6.0, back(90.0) - UP * 10.0], [11.0, 17.0, 14.0], 7.0)[1], 11, 4.0, "bone")
    beak = [back(84.0) - UP * 8.0, back(108.0) - UP * 11.0, back(134.0) - UP * 19.0, back(162.0) - UP * 32.0]
    P, R = bent(beak, [13.0, 11.0, 7.5, 3.4], 8.0)
    for i in range(len(P) - 1):
        d = W.unit(P[i + 1] - P[i])
        for e in (-1, 0, 1):
            f.plate((P[i] + P[i + 1]) / 2 + B * e * R[i] * 0.95 - UP * 3.0 * abs(e), W.unit(np.cross(d, B) + B * e * 0.4), d, (R[i] * 0.9, 4.0, float(np.linalg.norm(P[i + 1] - P[i])) * 0.96), "bone")
    for e in (-1, 1):
        P, R = bent([back(74.0) - UP * 22.0 + B * e * 18.0, back(98.0) - UP * 36.0 + B * e * 33.0, back(134.0) - UP * 45.0 + B * e * 28.0, back(166.0) - UP * 45.0 + B * e * 3.0], [6.4, 6.6, 5.6, 4.4], 8.0)
        for i in range(len(P) - 1):
            bar(f, P[i], P[i + 1], W.unit(B * e + UP * 0.3), R[i] * 1.5, 5.0, "bone")
        bar(f, back(74.0) - UP * 14.0 + B * e * 13.0, P[0], A, 6.0, 4.0, "bone")
    for e in (-1, 1):          # the flippers: one arm bone, two after it, and four long fingers
        s = back(44.0) - UP * 26.0 + B * e * 46.0
        d = W.unit(-A * 0.5 - UP * 0.72 + B * e * 0.62)
        n = W.unit(np.cross(d, A))
        w = W.unit(np.cross(n, d))
        bar(f, s, s + d * 13.0, n, 9.0, 5.0, "bone")
        for g in (-1, 1):
            bar(f, s + d * 13.5 + w * g * 3.6, s + d * 26.0 + w * g * 4.6, n, 5.6, 4.4, "bone")
        for g in range(4):
            o = W.unit(d + w * (g - 1.5) * 0.24 - A * 0.10)
            q = s + d * 27.0 + w * (g - 1.5) * 4.4
            for b in range(5 if g in (1, 2) else 4):
                bar(f, q, q + o * 8.0, n, 3.8, 3.4, "bone")
                q = q + o * 8.6
    floor = -52.0
    for i in range(-15, 20):          # the sand it came down on
        for k in range(-6, 7):
            x, z = i * 9.0, k * 9.0
            if ((x - 18.0) / 150.0) ** 2 + (z / 57.0) ** 2 < 1.0 + 0.10 * math.sin(i * 1.3 + k):
                f.plate(A * x + B * z + UP * (floor + 2.4 * math.sin(x * 0.055 + z * 0.09)), W.unit(UP + turned(i * 3 + k) * 0.06), A, (8.5, 3.0, 8.5), "sand")
    for i, (x, z) in enumerate(((88.0, -38.0), (118.0, 34.0), (62.0, 46.0), (-62.0, 34.0), (-84.0, -26.0), (-30.0, -46.0))):
        anemone(f, A * x + B * z + UP * (floor + 3.0), UP, 26.0, i)
    for i, (x, z) in enumerate(((148.0, -8.0), (-100.0, 14.0), (28.0, -50.0))):
        tufts(f, A * x + B * z + UP * (floor + 3.0), UP, 5, 38.0, i)
    f.c = [c - A * 14.0 for c in f.c]
    return f.finish(13.0, heart=ROOM)


def nest_bough():
    """A nest in the fork of a bough: a deep round cup woven from sticks, three eggs in the bottom of it, and the bough's own leaves and blossom round the rim."""
    f = Figure()
    bowl = -UP * 8.0
    # the bough comes up from the left and divides under the nest
    fork = bowl - UP * 44.0
    limbs = [([fork - UP * 46.0 - A * 40.0, fork - UP * 20.0 - A * 18.0, fork], [11.0, 10.0, 9.0], True)]
    for a, h in ((0.35, 74.0), (2.35, 88.0), (4.35, 62.0)):
        o = A * math.cos(a) + B * math.sin(a)
        limbs.append(([fork, fork + o * 34.0 + UP * 12.0, fork + o * 57.0 + UP * 44.0, fork + o * 74.0 + UP * (h + 14.0)], [8.0, 6.6, 5.0, 2.6], False))
    for g, (pts, radii, root) in enumerate(limbs):
        P, R = bent(pts, radii, 9.0)
        lathe(f, P, R, 7 if g else 8, 3.4, "bark", root=root)
        if root:
            continue
        for i in range(3, len(P), 2):          # leaves up the limb
            for e in (-1, 1):
                o = turned(i * 2 + g + (5 if e > 0 else 0))
                d = W.unit(o + UP * 0.45)
                f.plate(P[i] + d * (R[i] + 8.5), W.unit(np.cross(d, turned(i + g)) + UP), d, (8.0, 1.8, 15.0), "leaf")
        flower(f, P[-1] + UP * 6.0, W.unit(UP + (P[-1] - P[-2]) * 0.05 + B * 0.4), 11.0, 5, turn=g)
        j = len(P) // 2 + 1
        o = W.unit(P[j] - UP * float(P[j] @ UP) + turned(g + 3) * 0.6)
        flower(f, P[j] + o * (R[j] + 6.0), W.unit(o + UP * 0.7), 9.0, 5, turn=g + 2)
    for g in range(9):          # the woven cup: rings of sticks, each laid over the last at its own slant
        v = g / 8
        r = 24.0 + 26.0 * math.sin(v * 1.45)
        y = -34.0 + 42.0 * v ** 1.15
        n = round(TAU * r / 13.0)
        for i in range(n):
            for lay in (0, 1):
                a = (i + 0.5 * lay + 0.31 * g) * TAU / n
                o = A * math.cos(a) + B * math.sin(a)
                t = B * math.cos(a) - A * math.sin(a)
                slant = (0.34 if lay else -0.30) + 0.16 * math.sin(i * 2.7 + g * 1.9)
                f.plate(bowl + UP * y + o * (r + 4.2 * lay), W.unit(o - UP * (0.9 - 0.9 * v)), W.unit(t + UP * slant), (3.0, 2.6, 19.0 + 4.0 * math.sin(i * 1.7 + g)), "twig")
    for i in range(16):          # loose ends round the rim
        a = i * TAU / 16
        o = A * math.cos(a) + B * math.sin(a)
        t = B * math.cos(a) - A * math.sin(a)
        f.plate(bowl + UP * 11.0 + o * 53.0, o, W.unit(t * (1 if i % 3 else -1) + UP * 0.7 + o * 0.4), (2.6, 2.4, 20.0), "twig")
    for i in range(14):          # the soft floor
        rr = 23.0 * math.sqrt((i + 0.5) / 14)
        a = i * W.GOLDEN
        f.plate(bowl - UP * 37.0 + (A * math.cos(a) + B * math.sin(a)) * rr, UP, turned(i), (10.0, 2.6, 10.0), "twig")
    for i in range(3):          # the eggs
        a = i * TAU / 3 + 0.5
        o = A * math.cos(a) + B * math.sin(a)
        d = W.unit(UP + o * 0.45)
        c = bowl - UP * 25.0 + o * 13.5
        P = [c + d * s for s in (-10.5, -7.0, -1.0, 5.5, 10.5, 13.5)]
        lathe(f, P, [3.0, 8.4, 11.0, 9.6, 5.6, 1.6], 9, 2.4, "egg")
    return f.finish(13.0, heart=ROOM)


def dew_web():
    """An orb web hung in the fork of a branch with the dew still on it: spokes from an open hub, round after round of thread that sags between them, and a bead of water at the crossings."""
    f = Figure()
    look = W.unit(NEAR + UP * 0.10 + RIGHT * 0.18)
    u = W.unit(RIGHT - look * float(RIGHT @ look))
    v = W.unit(np.cross(look, u)) * -1.0
    if float(v @ UP) < 0:
        v = -v

    def at(a, r):
        return u * math.cos(a) * r + v * math.sin(a) * r
    # the fork that holds it
    foot = -v * 118.0
    P, R = bent([foot - u * 6.0 - v * 22.0, foot + v * 8.0], [8.0, 8.0], 8.0)
    lathe(f, P, R, 8, 3.2, "bark", root=True)
    arms = []
    for e, top in ((-1, 104.0), (1, 86.0)):
        P, R = bent([foot + v * 8.0, foot + v * 26.0 + u * e * 36.0, u * e * 88.0 - v * 34.0, u * e * 98.0 + v * 20.0, u * e * 84.0 + v * 70.0, u * e * 60.0 + v * top], [7.0, 6.4, 5.4, 4.6, 3.6, 2.2], 8.6)
        lathe(f, P, R, 6, 2.8, "bark")
        arms.append(P)
        for i in range(5, len(P), 3):          # leaves on the outer side
            o = W.unit(P[i] + look * (14.0 if i % 2 else -14.0))
            d = W.unit(o + UP * 0.5)
            f.plate(P[i] + d * (R[i] + 9.0), W.unit(look + o * 0.2), d, (9.0, 1.8, 16.0), "leaf")
            f.plate(P[i] + d * (R[i] + 21.0), W.unit(look + o * 0.2), d, (5.0, 1.8, 10.0), "leaf")
    # a thread across the top
    top = [arms[0][-1], arms[1][-1]]
    n = 15
    line = [top[0] + (top[1] - top[0]) * i / n - v * 10.0 * math.sin(math.pi * i / n) for i in range(n + 1)]
    for i in range(n):
        bar(f, line[i], line[i + 1], look, 2.6, 2.2, "thread")
    edge = np.array([p for P in arms for p in P] + line)
    ang = np.arctan2(edge @ v, edge @ u)
    far = np.linalg.norm(edge - np.outer(edge @ look, look), axis=1)
    N = 16
    reach = []
    for i in range(N):          # the spokes run out to whatever is there
        a = (i + 0.25) * TAU / N
        gap = np.abs((ang - a + math.pi) % TAU - math.pi)
        reach.append(float(far[np.argsort(gap)[:3]].mean()))
    for i in range(N):
        a = (i + 0.25) * TAU / N
        r0, m = 17.0, max(3, round((reach[i] - 17.0) / 10.0))
        for s in range(m):
            bar(f, at(a, r0 + (reach[i] - r0) * s / m), at(a, r0 + (reach[i] - r0) * (s + 1) / m), look, 2.4, 2.2, "thread")
    for g in range(8):          # the rounds
        r = 17.0 + g * 8.6
        for i in range(N):
            a0, a1 = (i + 0.25) * TAU / N, (i + 1.25) * TAU / N
            q0, q1 = min(r, reach[i] - 5.0), min(r, reach[(i + 1) % N] - 5.0)
            m = max(1, math.ceil(r * TAU / N / 11.0))
            pts = [at(a0 + (a1 - a0) * s / m, (q0 + (q1 - q0) * s / m) * (1.0 - 0.13 * math.sin(math.pi * s / m))) for s in range(m + 1)]
            if m == 1:
                pts = [at(a0, q0), at(a1, q1)]
            for s in range(m):
                bar(f, pts[s] + look * 2.6, pts[s + 1] + look * 2.6, look, 2.2, 2.0, "thread")
            if (i * 5 + g * 3) % 4 == 0:
                f.plate(at(a0, q0) + look * 6.0, W.unit(look + v), W.unit(u + v * 0.6), (5.2, 5.2, 5.2), "dew")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "WhaleBones": (whale_bones, "a whale's bones on the sea floor, a knuckled back, great ribs curving down on both sides with a way through between them, finger bones in the flippers, a long level jaw and anemones round it",
        "It fed the sea for sixty years, and then for sixty more. Each element is its own plant."),
    "NestBough": (nest_bough, "a deep round nest woven from sticks in the fork of a leafy bough, three eggs in the bottom",
        "Three of them, and nobody home. Go quietly. Each element is its own plant."),
    "DewWeb": (dew_web, "an orb web hung in a forked branch, spokes and sagging rounds of thread with beads of water at the crossings",
        "Whoever made it is out. The door is in the middle. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
