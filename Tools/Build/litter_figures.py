#!/usr/bin/env python3
"""From the forest floor: a leaf worn down to its veins (FigureFlora).

    python3 Tools/Build/litter_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import Figure
from holdfast_figures import NEAR, RIGHT
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def leaf_skeleton():
    """A leaf worn down to its veins: one stout midrib running on into the stalk, side veins curving to the edge in pairs, a fine net between them, three holes gone right through, the whole blade cupped like a hand."""
    f = Figure()
    long = 236.0

    def half(t):          # half the width at t from stalk to tip
        return 84.0 * math.sin(math.pi * min(1.0, t) ** 0.78) ** 0.80 * (1.0 - 0.16 * t)

    def at(t, s):          # t along, s -1..1 across: a cupped blade standing at a slant
        w = half(max(0.0, min(1.0, t))) * s
        bend = w / 78.0
        x = 78.0 * math.sin(bend)
        lift = 78.0 * (1.0 - math.cos(bend)) * 1.15 + 40.0 * (2.0 * t - 1.0) ** 2
        y = (t - 0.5) * long
        way = W.unit(RIGHT * 0.62 + UP * 0.78)
        side = W.unit(np.cross(way, NEAR))
        return way * y + side * x + NEAR * (lift - 34.0)

    def vein(ts, wide, thick, part, root=False):
        pts = [at(t, s) for t, s in ts]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            if float(np.linalg.norm(q - p)) < 1.5:
                continue
            t, s = ts[i]
            n = W.unit(np.cross(at(t + 0.01, s) - at(t, s), at(t, s + 0.02) - at(t, s)))
            w = wide[0] + (wide[1] - wide[0]) * i / max(1, len(pts) - 2)
            bar(f, p, q, n, w, w * thick, part, root=(root and i == 0))
    vein([(k / 28 * 1.0, 0.0) for k in range(29)], (8.6, 2.6), 0.9, "rib", True)
    vein([(-0.20 + 0.20 * k / 5, 0.0) for k in range(6)], (9.6, 8.6), 0.9, "rib")
    holes = ((0.36, 0.62, 0.080), (0.60, 0.40, 0.045), (0.80, -0.55, 0.035))
    gone = lambda t, s: any((t - a) ** 2 + (0.36 * (s - b)) ** 2 < c * c for a, b, c in holes)
    n = 10
    sides = {}
    for e in (-1.0, 1.0):
        for k in range(n):          # the side veins
            t0 = 0.03 + 0.85 * k / (n - 1) + (0.02 if e > 0 else 0.0)
            run = [(t0 + 0.13 * (j / 10) ** 1.5, e * j / 10) for j in range(11)]
            run = [(min(0.99, t), s) for t, s in run]
            sides[e, k] = run
            part = [run[0]]
            for p in run[1:]:
                if gone(*p):
                    if len(part) > 1:
                        vein(part, (5.4, 3.4), 0.8, "vein")
                    part = []
                else:
                    part.append(p)
            if len(part) > 1:
                vein(part, (5.4, 3.0), 0.8, "vein")
        for k in range(n - 1):          # the net between
            for j in range(1, 11):
                (a, s0), (b, s1) = sides[e, k][j], sides[e, k + 1][j]
                m = 4
                pts = [(a + (b - a) * g / m, s0 + (0.045 * e * (1 if g % 2 else -1) if 0 < g < m and j < 10 else 0.0)) for g in range(m + 1)]
                for p, q in zip(pts, pts[1:]):
                    if not gone(*p) and not gone(*q) and half(p[0]) * 0.1 > 1.6:
                        vein([p, q], (2.6, 2.6), 0.8, "net")
            for j in range(1, 10):          # and across it
                (a, s0), (b, s1) = sides[e, k][j], sides[e, k + 1][j]
                (c, s2), (d, s3) = sides[e, k][j + 1], sides[e, k + 1][j + 1]
                p, q = ((a + b) / 2, s0), ((c + d) / 2, s2)
                if not gone(*p) and not gone(*q) and half(p[0]) * 0.1 > 3.0:
                    vein([p, q], (2.6, 2.6), 0.8, "net")
        edge = [(t, e * 1.0) for t in (0.0, 0.004, 0.012, 0.022)] + [(k / 34, e * 1.0) for k in range(1, 33)] + [(t, e * 1.0) for t in (0.962, 0.980, 0.992, 1.0)]          # the edge
        for p, q in zip(edge, edge[1:]):
            if not gone(*p) and not gone(*q):
                vein([p, q], (3.8, 3.8), 0.8, "edge")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "LeafSkeleton": (leaf_skeleton, "a leaf worn down to its veins and cupped like a hand: a stout midrib, side veins in pairs, a fine net between them and three holes gone right through",
        "Everything soft has gone. What held it up is still holding. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
