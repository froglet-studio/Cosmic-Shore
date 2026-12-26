#!/usr/bin/env python3
"""Plants too small to see: a ball of chalk wheels, a notched green star and a net that makes nets (FigureFlora).

    python3 Tools/Build/drifter_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All three drift, so they need no ground. Written into the game by author_figure_flora_assets.py. The crystal is at the
origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from curious_figures import square_to
from flora_figure import TAU, Figure, polar
from garden_figures import frame
from openwork_figures import bar
from showy_figures import ring
from wild_figures import ROOM, UP
import world as W

GOLD = 2.39996


def coccolith():
    """A coccolith ball, the plant that white cliffs are made of: a globe plated all over with overlapping chalk wheels."""
    f = Figure()
    n, spokes = 14, 18
    for i in range(n):
        h = 1.0 - 2.0 * (i + 0.5) / n
        d = W.unit(polar(math.sqrt(1.0 - h * h), i * GOLD) + UP * h)
        if i == 6:                      # one wheel has come away: the door
            continue
        x, z = frame(d)
        R = 32.0 + 2.6 * (i % 2)                                 # neighbours lie over and under one another
        big = 15.4 if i % 3 else 14.2
        for q in range(spokes):
            a = q * TAU / spokes
            e, e2 = ring(d, x, z, a), ring(d, x, z, a + TAU / spokes / 2)
            p, o = d * (R + 2.0) + e * 5.6, d * (R - 2.2) + e * (big - 1.8)
            bar(f, p, o, d, 1.7, 1.3, "spoke", q == 0 and i % 4 == 0)
            side = W.unit(W.np.cross(d, e))                      # a hammer head at the end of every spoke, with a slit beside it
            out = W.unit(e - d * 0.35)
            f.plate(d * (R - 3.3) + e * big, W.unit(square_to(d, side)), side, (3.4, 1.6, TAU * big / spokes * 0.80), "rim")
            if q % 2 == 0:                                       # the inner collar, standing up round the eye of the wheel
                s2 = W.unit(W.np.cross(d, e2))
                f.plate(d * (R + 3.4) + e2 * 5.2, W.unit(square_to(e2, s2)), s2, (3.4, 1.3, 3.2), "collar")
    return f.finish(12.0, heart=ROOM)


def micrasterias():
    """A Micrasterias: one flat green cell shaped like two halves of a cut-paper star, every point split and split again."""
    f = Figure()
    face = W.np.array([0.0, 0.0, 1.0])

    def at(r, a, half):
        return W.np.array([math.sin(a) * r, half * math.cos(a) * r, 0.0])

    def limb(p, a, long, wide, half, depth, thick):
        """One arm from p outward at angle a, then two smaller ones from its end, until it is teeth."""
        q = p + at(long, a, half)
        k = max(1, round(long / 3.8))
        side = at(1.0, a + math.pi / 2, half)
        n = 3 if wide > 7 else 2 if wide > 3.4 else 1
        for m in range(k):
            w = wide * (1.0 + 0.16 * (m + 0.5) / k)
            for c in range(n):                                   # strips side by side, the middle one standing proud
                o = side * (w * ((c + 0.5) / n - 0.5))
                tall = thick * (1.25 if n == 3 and c == 1 else 1.0)
                bar(f, p + (q - p) * (m / k) + o, p + (q - p) * ((m + 1) / k) + o, face, w / n * 0.94, tall, "arm" if depth else "tooth", fill=0.92)
            if depth and m % 2 == 0:
                for s in (1, -1):                                # beads down both faces
                    f.plate(p + (q - p) * ((m + 0.5) / k) + face * s * (thick * 0.68 + 0.9), UP, face * s, (1.5, 1.5, 1.7), "bead")
        if not depth:                                            # two small spines on every last point
            for s in (1, -1):
                g = W.unit(at(1.0, a + 0.42 * s, half))
                f.plate(q + g * 2.0 + side * (0.7 * s), face, g, (0.8, 1.0, 3.2), "spine")
        if depth:
            across = at(wide * 0.36, a + math.pi / 2, half)
            for s in (-1, 1):
                limb(q + across * s, a + s * (0.30 if depth == 2 else 0.24), long * 0.66, wide * (0.50 if depth == 2 else 0.42), half, depth - 1, thick * 0.80)
    for half in (1, -1):
        for r0, r1, cnt in ((14.0, 20.0, 8), (20.0, 25.0, 10)):  # the solid heart of each half
            for q in range(cnt):
                a = -1.36 + 2.72 * (q + 0.5) / cnt
                bar(f, at(r0, a, half), at(r1, a, half), face, 2.72 * (r0 + r1) / 2 / cnt * 0.94, 5.6 if r0 < 16 else 5.0, "body", r0 < 16 and q % 3 == 1)
        limb(at(25.6, 0.0, half), 0.0, 11.0, 6.4, half, 1, 4.4)  # the pole: narrow, with two horns
        for m in (1, -1):
            limb(at(25.6, m * 0.62, half), m * 0.56, 11.0, 9.4, half, 2, 4.4)
            limb(at(25.6, m * 1.19, half), m * 1.20, 10.0, 8.4, half, 2, 4.4)
        for q in range(6):                                       # a ring of round stores standing on each face
            a = -1.0 + 2.0 * q / 5
            for s in (1, -1):
                f.plate(at(20.0, a, half) + face * (4.6 * s), UP, face * s, (3.0, 3.0, 2.6), "store")
    for m in (1, -1):                                            # the bridge that holds the halves together, round the crystal
        for y0, y1 in ((-5.4, 0.0), (0.0, 5.4)):
            bar(f, W.np.array([m * 15.4, y0, 0.0]), W.np.array([m * 15.4, y1, 0.0]), face, 5.0, 5.0, "bridge")
    return f.finish(12.0, heart=ROOM)


def water_net():
    """A water net: a long green bag of six-sided meshes, every string one cell, with a small new net growing inside it."""
    f = Figure()

    def bag(centre, axis, R, H, around, rows, thick, part):
        axis = W.unit(axis)
        x, z = frame(axis)

        def at(u, v):                                            # u round the bag, v from 0 to 1 along it
            fat = max(0.16, math.sin(math.pi * (0.07 + 0.80 * v)) ** 0.62)
            sway = 0.10 * R * math.sin(3.1 * v + 0.6)
            r = R * fat * (1.0 + 0.05 * math.sin(3 * u + 5 * v))
            return centre + axis * (H * (v - 0.5)) + ring(axis, x, z, u) * r + x * sway
        step = TAU / around
        made = 0
        for j in range(rows):
            v0 = j / rows
            for i in range(around):                              # a brick wall whose bricks are six-sided
                u = (i + 0.5 * (j % 2)) * step
                a, b = at(u, v0), at(u, v0 + 0.52 / rows)
                l, r = at(u - step / 2, v0 + 1.0 / rows), at(u + step / 2, v0 + 1.0 / rows)
                for p, q in ((a, b), (b, l), (b, r)):
                    mid = (p + q) / 2 - centre
                    out = W.unit(mid - axis * float(W.np.dot(mid, axis)))
                    bar(f, p, q, out, thick, thick * 0.8, part, made % 40 == 0, fill=0.86)
                    made += 1
    bag(UP * 6.0, UP + polar(0.10, 1.0), 27.0, 108.0, 13, 11, 2.3, "string")
    bag(UP * 38.0 + polar(2.0, 0.4), UP + polar(0.5, 2.2), 9.0, 30.0, 7, 5, 1.2, "young")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Coccolith": (coccolith, "a globe plated all over with overlapping chalk wheels, one of them missing",
        "One of these is nothing. Enough of them is a white cliff. Each element is its own plant."),
    "Micrasterias": (micrasterias, "a flat star in two mirrored halves, every point split and split again",
        "One cell, folded once and cut very carefully with scissors. Each element is its own plant."),
    "WaterNet": (water_net, "a long bag of six-sided meshes with a small new net growing inside it",
        "It catches nothing. It is a net made of net, and what it makes is more net. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
