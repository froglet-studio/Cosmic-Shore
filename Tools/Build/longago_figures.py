#!/usr/bin/env python3
"""Long work: how a fossil, a forest and an atoll are made."""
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


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def stone_memory():
    """How a fish becomes a stone, in three steps from left to right: it lies whole on the floor of the sea, then mud has settled over it bed upon bed and only the bones are left, then the sea has gone, the land has risen, and rain has cut a slope down to it."""
    f = Figure()

    def bones(cx, cy, k):
        """Head to the left: a skull with an eye, a backbone, ribs above and below, a forked tail."""
        bar(f, at(cx - 10.0 * k, cy), at(cx + 19.0 * k, cy), 2.8, 3.0, "bone", 4.6)
        for i in range(7):
            x = cx + (-7.5 + 3.9 * i) * k
            h = (9.4 - 0.95 * i) * k
            for s in (-1.0, 1.0):
                bar(f, at(x, cy + 2.2 * s), at(x + 2.6 * k, cy + s * h), 1.7, 2.4, "bone", 8.0)
        for s in (-1.0, 1.0):
            bar(f, at(cx + 20.0 * k, cy + 1.4 * s), at(cx + 27.0 * k, cy + 8.4 * s * k), 2.6, 2.6, "bone", 5.0)
        ring = [(-11.5, 6.0), (-18.0, 5.0), (-24.0, 0.0), (-18.0, -5.0), (-11.5, -6.0)]
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            bar(f, at(cx + x0 * k, cy + y0 * k), at(cx + x1 * k, cy + y1 * k), 2.6, 3.0, "bone", 7.0)

    def beds(x0, x1, y0, y1, top=None, hole=None):
        n = round((x1 - x0) / 7.4)
        m = round((y1 - y0) / 7.2)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            for j in range(m):
                y = y0 + (y1 - y0) * (j + 0.5) / m + 1.2 * math.sin(0.13 * x + 0.4 * j)
                if top is not None and y > top(x) - 2.0:
                    continue
                if hole is not None and math.hypot((x - hole[0]) / hole[2], (y - hole[1]) / hole[3]) < 1.0:
                    continue
                f.plate(at(x, y, 0.0), NEAR, RIGHT, ((y1 - y0) / m * 0.90, 5.0, (x1 - x0) / n * 0.93), "bed")
            y = y1 if top is None else min(y1, top(x))
            for k in (-1.0, 0.0, 1.0):                           # its top, going back from you
                f.plate(at(x, y + 1.4, -8.0 + 7.6 * k), UP, RIGHT, (7.0, 2.6, (x1 - x0) / n * 0.93), "bed")

    def waves(x0, x1, y):
        for r in range(2):
            n = 9
            for i in range(n):
                x = x0 + (x1 - x0) * (i + 0.5) / n
                f.plate(at(x, y + 9.0 * r + 2.6 * math.sin(1.9 * i + r)), NEAR, W.unit(at(1.0, 0.75 * math.cos(1.9 * i + r))), (2.4, 2.4, (x1 - x0) / n * 1.02), "sea")
    B = -62.0
    # whole, on the floor
    beds(-100.0, -40.0, B, -26.0)
    cx, cy = -70.0, 0.0
    body(f, [at(cx - 23.0, cy), at(cx - 18.0, cy), at(cx - 8.0, cy), at(cx + 4.0, cy), at(cx + 14.0, cy), at(cx + 20.0, cy)], [2.8, 8.0, 11.4, 9.0, 4.4, 2.2], [2.4, 4.6, 6.0, 5.0, 3.0, 1.8], 9, 12, "fish", thick=2.2)
    for s in (-1.0, 1.0):
        bar(f, at(cx + 20.0, cy + 1.6 * s), at(cx + 28.0, cy + 9.4 * s), 4.4, 2.4, "fish", 5.0)
    waves(-100.0, -40.0, 36.0)
    # bones, under the beds
    beds(-30.0, 30.0, B, 32.0, hole=(0.0, -13.0, 28.0, 14.5))
    bones(-1.0, -17.0, 0.96)
    waves(-30.0, 30.0, 46.0)
    # found
    def slope(x):
        return 8.0 + 34.0 * min(1.0, max(0.0, (x - 60.0) / 28.0))
    beds(40.0, 100.0, B, 44.0, top=slope, hole=(68.0, -24.0, 29.0, 12.6))
    bones(67.0, -24.0, 0.92)
    for k in range(9):                                           # the sun
        a = TAU * k / 9
        d = at(math.cos(a), math.sin(a))
        f.plate(at(66.0, 62.0) + d * 15.0, NEAR, d, (2.2, 2.2, 6.4), "sun")
    shell(f, at(66.0, 62.0), UP, RIGHT, NEAR, 8.0, 8.0, 7.0, 5, 10, "sun", thick=2.4)
    for x in (88.0, 95.0):
        for a in (-0.4, 0.0, 0.4):
            f.plate(at(x + 5.0 * a, slope(x) + 7.0), NEAR, at(math.sin(a), math.cos(a)), (1.8, 1.8, 6.4), "grass")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def rock_to_forest():
    """How bare stone turns into a wood, all in one strip from left to right: naked boulders, then cushions of moss, then grass with a flower or two, then bushes, then young firs, then great round-headed trees, and the soil under them deeper all the way."""
    f = Figure()
    G = -36.0

    def soil(x):
        return 3.0 + 30.0 * max(0.0, (x + 60.0) / 160.0)
    for i in range(26):                                          # ground: the top, and the cut face under it
        x = -98.0 + 8.2 * (i + 0.5)
        for k in range(5):
            f.plate(at(x, G + 1.2 * math.sin(0.8 * i + 1.3 * k), -18.0 + 8.6 * k), UP, RIGHT, (8.0, 3.0, 7.1), "ground")
        y = G - 5.0
        while y > G - soil(x) - 3.0:                             # fine crumbs of soil, two to a tile
            for g in (-0.25, 0.25):
                f.plate(at(x + 7.7 * g, y, 19.0), NEAR, RIGHT, (3.0, 3.0, 3.0), "soil")
            y -= 4.4
        while y > G - 46.0:                                      # and the rock below it
            f.plate(at(x, y - 1.6, 19.0), NEAR, RIGHT, (7.2, 4.4, 7.1), "rock")
            y -= 7.8
    for x, r, z in ((-91.0, 7.0, 4.0), (-78.0, 9.5, -4.0), (-83.0, 5.0, 13.0), (-66.0, 5.6, 8.0)):
        shell(f, at(x, G + r * 0.62, z), UP, RIGHT, NEAR, r * 0.8, r, r * 0.9, 4, 9, "stone", thick=2.8)
    for x, r, z in ((-57.0, 4.6, -3.0), (-51.0, 5.4, 9.0), (-45.0, 4.2, -8.0)):       # moss
        for k in range(9):
            a = 2.4 * k
            q = math.sqrt((k + 0.5) / 9)
            u = at(math.cos(a) * q, 0.0, math.sin(a) * q)
            f.plate(at(x, G + 4.6 - 2.0 * q * q, z) + u * r, UP, W.unit(at(1.0, 0.0, 0.0)), (2.8, 5.4 - 2.0 * q, 2.8), "moss")
    for k in range(16):                                          # grass
        x, z = -37.0 + 1.55 * k, 12.0 * math.sin(2.3 * k)
        a = 0.36 * math.sin(1.7 * k)
        L = 15.0 + 4.0 * math.sin(2.9 * k)
        c = at(x, G + 2.0, z)
        string(f, [c, c + at(0.35 * L * a, 0.6 * L), c + at(L * a * 1.3, L)], [2.4, 2.2, 1.6], 1.6, "grass", step=5.6)
    for k in range(7):
        a = TAU * k / 7
        d = at(math.cos(a), math.sin(a))
        f.plate(at(-27.0, G + 24.0, 6.0) + d * 3.8, NEAR, d, (2.4, 1.8, 4.2), "flower")
    bar(f, at(-27.0, G + 2.0, 6.0), at(-27.0, G + 20.0, 6.0), 1.8, 1.8, "flower", 6.0)

    def crown(x, y, z, a, b, d, part, m=13, rows=7):
        shell(f, at(x, y, z), UP, RIGHT, NEAR, a, b, d, rows, m, part, thick=3.4)
    for x, r, z in ((-5.0, 9.0, -6.0), (9.0, 11.0, 6.0)):        # bushes
        crown(x, G + 5.0 + r * 0.85, z, r * 0.9, r, r * 0.9, "bush", 11, 6)
        for s in (-1.0, 0.0, 1.0):
            bar(f, at(x, G + 1.0, z), at(x + 3.4 * s, G + 6.0, z), 1.8, 1.8, "wood", 6.0)
    for x, H, z in ((25.0, 48.0, -4.0), (44.0, 62.0, 5.0)):      # firs
        bar(f, at(x, G + 1.0, z), at(x, G + 11.0, z), 3.6, 3.6, "wood", 5.0)
        for i in range(6):
            q = i / 6.0
            R = (12.6 - 1.2 * (H < 50.0)) * (1.0 - q) + 1.4
            y = G + 12.0 + (H - 12.0) * q
            m = max(5, round(TAU * R / 6.0))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = at(math.cos(a), 0.0, math.sin(a))
                t = W.unit(u * 0.72 - UP * 0.70)
                f.plate(at(x, y + 2.0, z) + u * R * 0.62, W.unit(np.cross(at(-math.sin(a), 0.0, math.cos(a)), t)), t, (TAU * R * 0.72 / m, 2.6, (H - 12.0) / 6.0 * 1.18), "fir")
    for x, H, r, z in ((68.0, 64.0, 14.0, -6.0), (96.0, 82.0, 20.0, 4.0)):             # the wood
        body(f, [at(x, G + 1.0, z), at(x, G + 10.0, z), at(x + 1.0, G + H * 0.45, z), at(x, G + H - 0.86 * r, z)], [5.4, 3.8, 3.2, 3.0], [5.4, 3.8, 3.2, 3.0], 6, 8, "wood", thick=2.4)
        crown(x, G + H, z, r * 0.86, r, r * 0.9, "leaf", 17, 8)
        for s in (-1.0, 1.0):
            crown(x + s * r * 0.72, G + H - r * 0.62, z + 3.0 * s, r * 0.52, r * 0.60, r * 0.55, "leaf", 11, 5)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def island_sinks():
    """How a ring of coral comes to stand in an empty sea, in three steps from left to right: a volcano's cone out of the water with a narrow reef against its shore, the cone sunk to a small hill with water between it and the reef, and the cone gone, with only the ring left, a few palms on it, and its wall reaching down deep."""
    f = Figure()
    A = W.unit(UP + NEAR * 0.62)                                 # each leans toward you to show its ring
    N2 = W.unit(NEAR - UP * 0.62)
    N2 = W.unit(N2 - A * float(N2 @ A))

    def turn(cx, cy, r0, h0, r1, h1, part, rows, step=6.6, thick=3.0, skip=None):
        L = math.hypot(r1 - r0, h1 - h0)
        for i in range(rows):
            q = (i + 0.5) / rows
            R, h = r0 + (r1 - r0) * q, h0 + (h1 - h0) * q
            m = max(5, round(TAU * R / step))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                if skip and skip(a):
                    continue
                u = RIGHT * math.cos(a) + N2 * math.sin(a)
                v = -RIGHT * math.sin(a) + N2 * math.cos(a)
                t = W.unit(u * (r1 - r0) + A * (h1 - h0))
                f.plate(at(cx, cy) + u * R + A * h, W.unit(np.cross(v, t)), t, (TAU * R / m * 0.92, thick, L / rows * 0.93), part)
    R = 24.5
    for cx, peak, foot, deep, gap in ((-66.0, 40.0, 21.0, 9.0, 0.0), (0.0, 15.0, 11.0, 24.0, 1.0), (66.0, 0.0, 0.0, 42.0, 1.0)):
        cy = -24.0
        if peak:
            turn(cx, cy, foot, 0.0, 4.0, peak, "island", max(2, round(peak / 6.4)))
        for i in range(17):                                      # the reef: knobs in a ring
            a = TAU * i / 17
            if gap and i in (3,):                                # and the way in
                continue
            c = at(cx, cy) + (RIGHT * math.cos(a) + N2 * math.sin(a)) * R
            f.plate(c + A * 2.6, A, W.unit(-RIGHT * math.sin(a) + N2 * math.cos(a)), (8.4, 5.4, 8.6), "reef")
        turn(cx, cy, R + 3.4, -1.6, R + 7.0, -deep, "wall", max(1, round(deep / 7.0)), 7.4, 3.0, skip=lambda a: math.sin(a) < -0.15)
        for k in range(3):                                       # the sea round it
            for g in (-1.0, 1.0):
                x = cx + g * (R + 5.5)
        if not peak:
            for a, L in ((2.7, 17.0), (3.3, 14.0), (0.2, 16.0)):
                c = at(cx, cy) + (RIGHT * math.cos(a) + N2 * math.sin(a)) * R + A * 5.0
                bar(f, c, c + at(2.0, L), 2.0, 2.0, "palm", 5.6)
                for j in range(6):
                    b = TAU * j / 6 + 0.3
                    d = at(math.cos(b), 0.35 * math.sin(b) + 0.1, 0.6 * math.sin(b))
                    f.plate(c + at(2.0, L + 1.6) + W.unit(d) * 5.0, UP, W.unit(d), (2.8, 1.6, 7.0), "palm")
    for s, x in ((1.0, -33.0), (1.0, 33.0)):
        a, b = at(x - 9.0, 14.0), at(x + 9.0, 14.0)
        bar(f, a, b, 2.8, 2.8, "arrow", 6.0)
        for g in (-1.0, 1.0):
            bar(f, b + at(2.0, 1.0 * g), b + at(-4.0, 6.0 * g), 2.4, 2.4, "arrow", 8.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StoneMemory": (stone_memory, "How a fossil is made, in three steps: a fish on the sea floor, its bones under beds of mud, and a slope that cuts down to them", "The mud remembers what the sea forgot. Each element is its own plant."),
    "RockToForest": (rock_to_forest, "How bare rock becomes a wood, in one strip: stones, moss, grass, bushes, firs and great trees, with the soil deepening under them", "Moss is only a forest that has just begun. Each element is its own plant."),
    "IslandSinks": (island_sinks, "How an atoll is made, in three steps: a volcano with a reef at its shore, a sinking hill inside its reef, and a ring alone", "The mountain left and the garden round it stayed. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
