#!/usr/bin/env python3
"""A raspberry off its core, an apple eaten down to its core and a bitten slice of watermelon (FigureFlora).

    python3 Tools/Build/windfall_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from passing_figures import turned
from primer_figures import F, X, Y, ribbon, spot
from wild_figures import ROOM
import world as W

np = W.np


def off_the_cane():
    """A raspberry just pulled off its core: a deep cup of round beads packed in rows, each bead shifted half a step from the row before, closed at the tip and open and hollow at the wide end. The crystal is inside, where the core was."""
    f = Figure()
    out = W.unit(F * 0.66 + Y * 0.68 - X * 0.30)          # out of the mouth
    e1 = W.unit(np.cross(out, X * 0.9 + Y * 0.1))
    e2 = np.cross(out, e1)
    rows = ((22.0, 62.0, 12), (-4.0, 63.0, 12), (-29.0, 56.0, 11), (-51.0, 43.0, 8), (-68.0, 26.0, 5), (-79.0, 0.0, 1))
    lining = [(36.0, 60.0), (37.0, 51.0), (29.0, 47.5), (24.4, 47.5), (14.8, 46.0), (5.2, 45.0), (-4.4, 42.0), (-14.0, 38.0), (-23.6, 32.0), (-33.0, 24.0), (-40.0, 14.0), (-43.0, 5.0)]
    turned(f, lining, out, np.zeros(3), "hollow", thick=2.4, root=5)
    ball = 15.6
    middles = [(e1 * math.cos((i + 0.5 * (g % 2)) * TAU / n) + e2 * math.sin((i + 0.5 * (g % 2)) * TAU / n)) * wide + out * h for g, (h, wide, n) in enumerate(rows) for i in range(n)]
    covered = lambda p: min(float(np.linalg.norm(p - q)) for q in middles) < ball - 1.2
    for g, (h, wide, n) in enumerate(rows):
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            c = o * wide + out * h
            up = W.unit(o - out * (0.0 + 0.26 * g))          # each bead faces away from the hollow
            s1 = W.unit(np.cross(up, out))
            s2 = np.cross(up, s1)
            f.plate(c + up * ball, up, s1, (9.6, 3.0, 9.6), "bead")
            for ring, m in ((0.66, 6), (1.30, 9)):
                for j in range(m):
                    b = (j + 0.5 * (m == 9)) * TAU / m
                    t = s1 * math.cos(b) + s2 * math.sin(b)
                    d = t * math.sin(ring) + up * math.cos(ring)
                    if covered(c + d * ball):
                        continue
                    f.plate(c + d * ball, d, W.unit(t * math.cos(ring) - up * math.sin(ring)), (TAU * ball * math.sin(ring) / m * 0.95, 3.0, 9.4), "bead")
    return f.finish(13.0, heart=ROOM)


def down_to_the_core():
    """An apple eaten down to the core: the shoulders and the foot still in their skin, everything between them bitten away to a narrow waist with the marks of the teeth in it, a seed showing in its pocket, a bent stalk and one leaf. The crystal is in the waist, in the pocket."""
    f = Figure()
    axis = W.unit(Y * 0.97 + X * 0.16 + F * 0.10)
    zero = np.zeros(3)
    turned(f, [(61.0, 7.0), (70.0, 12.0), (76.0, 21.0), (77.0, 31.0), (73.0, 41.0), (66.0, 50.0), (56.0, 56.0), (46.0, 57.0)], axis, zero, "skin")
    turned(f, [(46.0, 57.0), (41.0, 48.0), (35.0, 39.0), (27.0, 31.0), (18.0, 25.5), (9.0, 22.5), (0.0, 21.5), (-9.0, 22.5), (-18.0, 25.5), (-27.0, 30.0), (-35.0, 36.0), (-42.0, 44.0), (-47.0, 51.0)], axis, zero, "bitten", thick=2.8, root=6)
    turned(f, [(-47.0, 51.0), (-56.0, 48.0), (-65.0, 42.0), (-73.0, 34.0), (-77.0, 25.0), (-76.0, 15.0), (-70.0, 7.0)], axis, zero, "skin")
    side = W.unit(X - axis * float(X @ axis))
    last = axis * 58.0
    for k in range(6):          # the stalk
        here = last + W.unit(axis + side * (0.10 + 0.13 * k)) * 10.4
        f.plate((last + here) / 2, F, W.unit(here - last), (5.6, 5.6, 10.2), "stalk")
        last = here
        if k == 3:
            leaf = here
    along = W.unit(side * 0.86 + axis * 0.36 + F * 0.2)
    flat = W.unit(axis * 0.7 + F * 0.8 - side * 0.3)
    flat = W.unit(flat - along * float(flat @ along))
    wide = np.cross(along, flat)
    for i in range(7):
        t = (i + 0.5) / 7
        half = 19.0 * math.sin(math.pi * min(1.0, t * 0.95 + 0.05)) ** 0.8 + 1.5
        for s in (-1.0, 1.0):
            f.plate(leaf + along * (6.0 + 64.0 * t) + wide * s * half * 0.5 + flat * (half * 0.35 - 10.0 * t * t), W.unit(flat - wide * s * 0.45), along, (half * 0.98, 2.6, 9.0), "leaf")
    return f.finish(13.0, heart=ROOM)


def end_of_summer():
    """A half-round slice of watermelon standing on its rind: two flat faces studded with pointed seeds, a thick rind round the bottom with a pale line inside it, and out of the straight top edge one great bite with the marks of the teeth. The crystal is in the bite."""
    f = Figure()
    big, top = 112.0, 26.0          # the rind's radius, and how far the straight edge is above the crystal
    jaw = lambda a: 30.0 + 11.0 * abs(math.sin(4.0 * a))
    bitten = lambda u, v: math.hypot(u, v - 4.0) < jaw(math.atan2(v - 4.0, u)) + 2.5
    seeds = [(-86.0, 4.0), (-66.0, -30.0), (-28.0, -58.0), (28.0, -58.0), (66.0, -30.0), (86.0, 4.0), (-54.0, 0.0), (54.0, 0.0)]
    deep = 21.0
    for z in (-1.0, 1.0):
        for u in np.arange(-105.0, 105.1, 7.5):
            for v in np.arange(top - 4.0, top - big, -7.5):
                r = math.hypot(u, v - top)
                if r > big - 11.0 or bitten(u, v):
                    continue
                f.plate(spot(u, v, z * deep), F * z, Y, (7.1, 3.0, 7.1), "flesh")
        for u, v in seeds:          # drops, their points toward the middle of the straight edge
            d = W.unit(Y * (top - v) - X * u)
            for s, wide, thick in ((-5.5, 12.5, 11.0), (5.0, 9.0, 9.0), (13.0, 4.5, 6.0)):
                f.plate(spot(u, v, z * (deep + 6.0)) + d * s, F * z, d, (wide, thick, 9.6), "seed")
    n = 34
    for i in range(n):          # the rind
        a = math.pi + (i + 0.5) * math.pi / n
        o = X * math.cos(a) + Y * math.sin(a)
        d = -X * math.sin(a) + Y * math.cos(a)
        for z in (-16.5, -5.5, 5.5, 16.5):
            f.plate(Y * top + o * big + F * z, o, d, (10.6, 5.0, math.pi * big / n * 0.96), "rind")
        for z in (-21.0, 21.0):
            f.plate(Y * top + o * (big - 7.0) + F * z, F * (1 if z > 0 else -1), d, (6.6, 3.0, math.pi * big / n * 0.9), "pale line")
    line = np.array([(jaw(a) * math.cos(a), 4.0 + jaw(a) * math.sin(a)) for a in np.linspace(-math.pi * 1.20, math.pi * 0.20, 300)])
    ribbon(f, line, (-15.6, -5.2, 5.2, 15.6), 10.0, 3.0, "bite", step=8.0, root=True)
    lip = float(line[-1][0])
    for s in (-1.0, 1.0):          # the straight edge
        m = round((big - lip - 4.0) / 9.6)
        for k in range(m):
            for z in (-15.6, -5.2, 5.2, 15.6):
                f.plate(spot(s * (lip + (big - lip - 4.0) * (k + 0.5) / m), top, z), Y, X, (9.8, 3.0, 9.2), "flesh")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "OffTheCane": (off_the_cane, "a deep cup of round beads in rows, closed at the tip, open and hollow at the wide end",
        "The middle stayed on the bush. That is how you know it is ripe. Each element is its own plant."),
    "DownToTheCore": (down_to_the_core, "an apple's shoulders and foot with a narrow bitten waist between them, a bent stalk and one leaf",
        "Somebody was hungry and stopped just in time. Each element is its own plant."),
    "EndOfSummer": (end_of_summer, "a half-round slice standing on its thick rind, flat faces studded with pointed seeds, one great toothed bite out of the straight top edge",
        "Lean forward when you bite it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
