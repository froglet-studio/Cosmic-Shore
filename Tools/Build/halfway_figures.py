#!/usr/bin/env python3
"""Things caught halfway: a sprouting coconut, a tree a beaver has nearly felled, weavers' nests and a pine that split a rock (FigureFlora).

    python3 Tools/Build/halfway_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def turn(a):
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def coconut_sprout():
    """A coconut that has started: the big husked nut lying half sunk on its side, a split at one end, thick white roots going down out of it, and out of the split one stout shoot with four broad pleated leaves, each forked at the tip like a fish's tail."""
    f = Figure()
    c = UP * -62.0 + RIGHT * -6.0
    ax = W.unit(RIGHT * 0.93 + UP * 0.30 + NEAR * 0.22)
    up = W.unit(UP - ax * float(np.dot(UP, ax))); sd = np.cross(ax, up)
    rows, m = 13, 15
    for i in range(rows):
        q = (i + 0.5) / rows
        x = -78.0 + 156.0 * q
        r = 58.0 * math.sin(math.pi * (0.06 + 0.88 * q)) ** 0.62 * (1.0 - 0.10 * q)
        r2 = 58.0 * math.sin(math.pi * (0.06 + 0.88 * min(1.0, q + 0.04))) ** 0.62 * (1.0 - 0.10 * (q + 0.04))
        for k in range(m):
            a = TAU * (k + 0.5) / m
            tri = 1.0 + 0.10 * math.cos(3.0 * a)                   # a husk has three soft corners
            o = up * math.cos(a) + sd * math.sin(a)
            if q > 0.74 and math.cos(a) > 0.45:
                continue                                         # the split
            g = W.unit(ax * 156.0 / rows + o * (r2 - r) * 25.0 / rows)
            f.plate(c + ax * x + o * r * tri, W.unit(o - ax * (r2 - r) / 7.0), g, (TAU * r / m * 0.93, 4.4, 156.0 / rows * 0.97), "husk", root=(i == rows // 2 and math.cos(a) < -0.9))
    door = c + ax * 54.0 + up * 34.0
    for k in range(6):                                           # torn fibres round the split
        a = -0.9 + 1.8 * k / 5
        o = up * math.cos(a) + sd * math.sin(a)
        f.plate(door + sd * math.sin(a) * 26.0 + ax * 12.0 * math.cos(a) + up * 3.0, W.unit(np.cross(o, ax)), W.unit(o + ax * 0.5), (4.6, 2.4, 16.0), "fibre")
    top = door + UP * 74.0 + RIGHT * 6.0
    line = string(f, [door - up * 18.0, door + UP * 16.0 + RIGHT * 7.0, top], [19.0, 17.0, 11.0], 0.95, "shoot")
    for (x, z, h, L) in ((-1.0, 0.25, 0.95, 136.0), (0.95, 0.30, 0.80, 122.0), (-0.30, -0.5, 1.9, 118.0), (0.55, -0.45, 1.7, 104.0)):
        o = W.unit(RIGHT * x + NEAR * z + UP * h)
        flat_n = W.unit(NEAR * 0.9 + UP * 0.35 - o * float(np.dot(NEAR * 0.9 + UP * 0.35, o)))
        s = np.cross(flat_n, o)
        base = line[-4 if abs(x) > 0.8 else -1]
        n = 12
        for i in range(n):
            q = (i + 0.5) / n
            w = 60.0 * min(1.0, 0.16 + 2.1 * q) * (1.0 - 0.25 * max(0.0, q - 0.6))
            sag = 34.0 * q * q
            split = max(0.0, q - 0.60) * 70.0                       # the fork
            for e in (-1.0, 1.0):
                for h2, frac in ((0, 0.25), (1, 0.75)):
                    if q > 0.88 and h2 == 0:
                        continue
                    off = e * (w * 0.5 * frac + split)
                    p = base + o * L * q - UP * sag + s * off
                    f.plate(p, W.unit(flat_n + s * (0.35 if h2 else -0.35)), W.unit(o - UP * 0.5 * q + s * e * (0.35 if q > 0.6 else 0.08)), (w * 0.25 * 0.94, 2.4, L / n * 0.97), "leaf")
    for k in range(7):                                           # roots
        x = 20.0 + 7.0 * k
        a = 2.4 + 1.5 * k / 6
        o = up * math.cos(a) + sd * math.sin(a)
        b = c + ax * x + o * 46.0
        string(f, [b, b + o * 14.0 - UP * 12.0, b + o * 16.0 + RIGHT * (k - 3) * 6.0 - UP * (34.0 + 9.0 * (k % 3))], [8.0, 6.0, 3.0], 0.9, "root")
    return f.finish(28.0, heart=ROOM)


def gnawed_tree():
    """A tree a beaver is halfway through: a stout trunk with its bark on, bitten all the way round near the ground till only a waist is left, like an hourglass, with tooth marks across the pale wood, a ring of big curled chips lying round the foot, and two bare boughs above."""
    f = Figure()
    low, high = -112.0, 214.0
    m = 16

    def bark(y0, y1, n, r0, r1, root):
        for i in range(n):
            q = (i + 0.5) / n
            r = r0 + (r1 - r0) * q
            for k in range(m):
                o = turn(TAU * (k + 0.5) / m)
                jag = 5.0 * math.sin(k * 2.6) if (i in (0, n - 1)) else 0.0
                f.plate(o * (r + (3.0 if k % 2 else 0.0)) + UP * (y0 + (y1 - y0) * q + jag * 0.4), o, UP, (TAU * r / m * (0.78 if k % 2 else 0.95), 5.0, (y1 - y0) / n * 0.96), "bark", root=(root and i == 0))
    bark(low, -66.0, 4, 62.0, 54.0, True)
    bark(66.0, high, 13, 51.0, 41.0, False)
    n = 13
    for i in range(n):                                           # the wood that is left: two cones, point to point
        y = -64.0 + 128.0 * (i + 0.5) / n
        r = 25.0 + 24.0 * (abs(y) / 64.0) ** 1.25
        slope = 24.0 * 1.25 * (abs(y) / 64.0) ** 0.25 / 64.0 * (1 if y > 0 else -1)
        for k in range(12):
            if abs(y) < 16.0 and k in (2, 3, 4):
                continue
            o = turn(TAU * (k + 0.5 * (i % 2)) / 12)
            g = W.unit(UP + o * slope)
            f.plate(o * r + UP * y, W.unit(o - UP * slope + UP * (0.28 if i % 2 else -0.28)), g, (TAU * r / 12 * 0.90, 3.0, 128.0 / n * 0.92), "wood")
    for k in range(38):                                          # chips
        a = k * W.GOLDEN
        o = turn(a)
        r = 82.0 + 44.0 * ((k * 0.29) % 1.0)
        p = o * r + UP * (low + 3.0 + 5.0 * ((k * 0.37) % 1.0))
        g = turn(k * 1.9)
        f.plate(p, W.unit(UP + g * 0.55), W.unit(g - UP * 0.4), (11.0, 2.8, 16.0), "chip")
        if k % 3 == 0:
            f.plate(p + g * 9.0 + UP * 5.0, W.unit(UP - g * 0.9), W.unit(g + UP * 0.8), (10.0, 2.6, 9.0), "chip")
    for a, y, L in ((0.25, 132.0, 78.0), (3.5, 168.0, 72.0)):
        o = turn(a)
        ln = string(f, [o * 40.0 + UP * y, o * (40.0 + L * 0.5) + UP * (y + L * 0.32), o * (40.0 + L) + UP * (y + L * 0.95)], [17.0, 13.0, 7.0], 0.95, "bough")
        k = len(ln) // 2
        string(f, [ln[k], ln[k] + o * 26.0 + UP * 4.0, ln[k] + o * 48.0 + UP * 20.0], [8.0, 6.0, 3.6], 0.95, "bough")
    return f.finish(30.0, heart=ROOM)


def weaver_nests():
    """Weaver birds' nests: a bare forked bough, and hung from its twigs by twisted threads five woven grass nests, each a round ball with a long spout of a doorway pointing straight down, one of them only a ring so far."""
    f = Figure()
    bough = string(f, [RIGHT * -150.0 + UP * 96.0 - NEAR * 6.0, RIGHT * -70.0 + UP * 118.0, RIGHT * 20.0 + UP * 116.0, RIGHT * 90.0 + UP * 134.0, RIGHT * 150.0 + UP * 128.0], [19.0, 16.0, 13.0, 9.0, 5.0], 0.95, "bough", root=True)
    twigs = []
    for i, o, L in ((6, RIGHT * 0.1 + NEAR * 0.9 + UP * 0.1, 30.0), (13, RIGHT * 0.5 - NEAR * 0.6 + UP * 0.5, 44.0), (19, RIGHT * 0.4 + NEAR * 0.8 + UP * 0.2, 48.0), (26, RIGHT * 0.5 + UP * 0.8, 40.0), (10, UP * 0.9 - RIGHT * 0.3, 46.0)):
        b = bough[min(i, len(bough) - 1)]
        twigs.append(string(f, [b, b + W.unit(o) * L * 0.5, b + W.unit(o) * L + UP * 4.0], [7.0, 5.6, 3.4], 0.95, "twig"))

    def nest(hang, drop, R, turned, done):
        c = hang - UP * (drop + R * 1.75)
        string(f, [hang, c + UP * R * 1.70], [4.4, 5.6], 0.95, "thread")
        if not done:                                             # only the ring so far
            for k in range(20):
                a = TAU * (k + 0.5) / 20
                o = turned * math.cos(a) + UP * math.sin(a)
                n = np.cross(turned, UP)
                for e in (-1.0, 1.0):
                    f.plate(c + o * R * 0.92 + n * e * 4.0, W.unit(n * e + o * 0.4), W.unit(np.cross(n, o)), (8.0, 4.0, TAU * R / 20 * 0.98), "ring")
            return
        rows, m = 9, max(10, int(R / 2.7))
        for i in range(rows):
            t = math.pi * (0.06 + 0.80 * (i + 0.5) / rows)
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                o = turned * math.cos(a) + np.cross(turned, UP) * math.sin(a)
                d = o * math.sin(t) + UP * math.cos(t)
                g = W.unit(o * math.cos(t) - UP * math.sin(t))
                g2 = W.unit(g + np.cross(d, g) * (0.45 if i % 2 else -0.45))       # woven
                s = math.sin(t)
                f.plate(c + turned * R * 0.10 * s + d * R + UP * R * 0.75 * max(0.0, math.cos(t)) ** 3 - o * R * 0.12 * max(0.0, math.cos(t)), d, g2, (TAU * R * s / m * 0.84, 3.0, R * 0.30), "nest")
        spout = c + turned * R * 0.34 - UP * R * 0.70
        for i in range(6):                                       # the long doorway
            y = R * 0.24 * i
            r = R * (0.36 - 0.01 * i)
            for k in range(9):
                a = TAU * (k + 0.5 * (i % 2)) / 9
                o = turned * math.cos(a) + np.cross(turned, UP) * math.sin(a)
                f.plate(spout - UP * y + o * r, o, UP, (TAU * r / 9 * 0.9, 2.6, R * 0.235), "door")
    nest(twigs[0][-1], 26.0, 30.0, W.unit(RIGHT * -0.9 + NEAR * 0.4), True)
    nest(bough[17], 40.0, 38.0, W.unit(RIGHT * 0.9 + NEAR * 0.4), True)
    nest(bough[24], 14.0, 27.0, W.unit(RIGHT * -0.8 + NEAR * 0.5), True)
    nest(bough[-2], 34.0, 30.0, W.unit(RIGHT * 0.9 + NEAR * 0.3), True)
    nest(bough[2], 46.0, 25.0, W.unit(RIGHT * 0.95 + NEAR * 0.1), False)
    for tw in twigs[1:4:2] + [twigs[4]]:
        for k in range(5):
            o = W.unit(turn(TAU * k / 5) + UP * 0.5)
            f.plate(tw[-1] + o * 8.0, W.unit(UP - o * 0.4), o, (6.0, 2.0, 15.0), "leaf")
    return f.finish(28.0, heart=ROOM)


def boulder_pine():
    """A pine that split a boulder: a great round rock cracked in two from top to bottom, and standing in the crack, where a seed once blew in, a small bent pine whose roots run down through the gap and out over the stone like fingers."""
    f = Figure()
    c = UP * -72.0
    rows, m = 11, 22
    for i in range(rows):
        t = math.pi * (0.03 + 0.80 * (i + 0.5) / rows)
        n = max(5, int(m * math.sin(t) ** 0.8))
        for k in range(n):
            a = TAU * (k + 0.5 * (i % 2)) / n
            d = turn(a) * math.sin(t) + UP * math.cos(t)
            r = 1.0 + 0.05 * math.sin(3 * a + 1.0) + 0.05 * math.cos(2 * a + 5 * t)
            x = float(np.dot(d, RIGHT))
            p = RIGHT * x * 122.0 * r + NEAR * float(np.dot(d, NEAR)) * 88.0 * r + UP * d[1] * 78.0 * r
            e = 1.0 if x > 0 else -1.0
            gap = 13.0 + 16.0 * max(0.0, d[1])                      # the crack, wider at the top
            if abs(x) * 122.0 < 7.0:
                continue
            o = W.unit(RIGHT * x / 122.0 + NEAR * float(np.dot(d, NEAR)) / 88.0 + UP * d[1] / 78.0)
            g = W.unit(np.cross(o, np.cross(UP + RIGHT * 0.01, o)))
            f.plate(c + p + RIGHT * e * gap, o, g, (TAU * 104.0 * math.sin(t) / n * 0.92, 7.0, math.pi * 0.80 * 84.0 / rows * 0.95), "stone", root=(i == rows - 1 and k == 0))
    for e in (-1.0, 1.0):                                        # the two faces of the crack
        for i in range(7):
            for j in range(-3, 4):
                y = -44.0 + 17.0 * i
                w = 88.0 * math.sqrt(max(0.0, 1.0 - (y / 82.0) ** 2))
                z = j * 23.0
                if abs(z) > w:
                    continue
                f.plate(c + RIGHT * e * (15.0 + 16.0 * max(0.0, y / 78.0)) + NEAR * z + UP * y, RIGHT * -e, UP, (21.0, 3.0, 15.6), "crack")
    trunk = [UP * -58.0, UP * -20.0 + RIGHT * 3.0, UP * 34.0 + RIGHT * -12.0, UP * 78.0 + RIGHT * 12.0, UP * 122.0 + RIGHT * 4.0, UP * 156.0 + RIGHT * 16.0]
    line = string(f, trunk, [17.0, 19.0, 15.0, 12.0, 8.0, 5.0], 0.95, "trunk", step=9.6, root=True)
    for a, q in ((0.25, 0), (2.9, 1), (1.35, 2), (1.95, 3), (4.5, 4), (-0.45, 5)):
        o = turn(a)
        top = UP * 8.0 + o * 20.0
        r1, r2 = 62.0, 104.0
        kx = 1.0 if abs(float(np.dot(o, RIGHT))) > 0.6 else 0.74
        string(f, [UP * -2.0 + o * 6.0, UP * 7.0 + o * 32.0 * kx, UP * -4.0 + o * 70.0 * kx + turn(a + 1.5) * 7.0, UP * -36.0 + o * 112.0 * kx, UP * -74.0 + o * 132.0 * kx], [11.0, 10.0, 8.0, 6.0, 3.6], 0.9, "root")
    for i, a, L in ((9, 0.1, 76.0), (12, 3.2, 82.0), (14, 1.5, 48.0), (16, 0.3, 58.0), (18, 3.0, 54.0), (19, 4.6, 40.0)):
        i = min(i, len(line) - 2)
        o = turn(a)
        tip = line[i] + o * L + UP * 9.0
        string(f, [line[i], line[i] + o * L * 0.5 - UP * 3.0, tip], [8.0, 6.4, 4.4], 0.92, "bough")
        cloud(f, tip - o * L * 0.16 + UP * 2.0, L * 0.46, 0.36, int(12 + L * 0.28), size=11.0)
    cloud(f, line[-1], 30.0, 0.5, 22, size=11.0)
    return f.finish(30.0, heart=ROOM)


SPECIES = {
    "CoconutSprout": (coconut_sprout, "a big husked nut with roots going down and a shoot of broad forked leaves going up",
        "It crossed a sea to do this. Each element is its own plant."),
    "WeaverNests": (weaver_nests, "a bare bough hung with woven nests, each with a long doorway pointing down",
        "She looks at every one. She has not said anything yet. Each element is its own plant."),
    "BoulderPine": (boulder_pine, "a great rock split in two with a bent pine standing in the crack",
        "The seed was the size of a tooth. Each element is its own plant."),
    "GnawedTree": (gnawed_tree, "a stout trunk bitten round to an hourglass waist, with a ring of chips at its foot",
        "Somebody will be back tonight to finish. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
