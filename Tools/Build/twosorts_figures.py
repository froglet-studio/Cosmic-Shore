#!/usr/bin/env python3
"""Lessons on a wall: a net of veins or lines, packed, loose or free."""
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


def net_or_lines():
    """Two leaves worn down to their veins: left, a broad leaf with one stout rib, side ribs leaving it in pairs and a net of small veins between them, right, a long blade whose veins all run side by side from the foot to the tip."""
    f = Figure()

    def bow(x, y, k):
        return at(x, y, 7.0 * math.cos(1.5 * y / 90.0) - k * abs(x) ** 1.5 * 0.05)

    def put(x0, pts, w, part, step=6.0, k=1.0, thick=2.6):
        way = [bow(x, y, k) + at(x0, 0.0) for x, y in pts]
        string(f, way, w, thick, part, step=step)
    # a net
    x0 = -56.0

    def wide(y):
        q = min(1.0, max(0.0, (y + 62.0) / 146.0))
        return 45.0 * math.sin(math.pi * q ** 0.80) ** 0.85 + 0.5
    put(x0, [(0.0, -98.0), (1.0, -62.0), (0.0, 0.0), (0.0, 50.0), (0.0, 84.0)], [6.6, 6.2, 5.0, 3.6, 2.2], "rib")
    for s in (-1.0, 1.0):
        put(x0, [(s * wide(y), y) for y in np.linspace(-61.0, 84.0, 17)], [2.8] * 17, "edge", step=5.4)
        sides = []
        for j in range(8):
            y = -54.0 + 15.6 * j
            r = 0.0
            while r < 60.0 and r * 0.80 < wide(y + 0.62 * r):
                r += 1.0
            sides.append((y, r))
            put(x0, [(s * 3.6, y), (s * 0.40 * r, y + 0.26 * r), (s * 0.79 * r, y + 0.61 * r)], [3.4, 3.0, 2.2], "side", step=5.2)
        for j in range(7):                                       # the net
            (y, r), (y1, r1) = sides[j], sides[j + 1]
            for x in np.arange(9.0, 0.76 * min(r, r1 + 4.0), 8.4):
                a, b = y + 0.70 * x + 0.0016 * x * x, y1 + 0.68 * x + 0.0016 * x * x
                m = (a + b) / 2.0 + 1.6 * math.sin(2.1 * x + j)
                f.plate(bow(s * (x + 0.8), (a + m) / 2.0, 1.0) + at(x0, 0.0), NEAR, W.unit(at(0.3 * s, 1.0)), (1.9, 1.7, (m - a) * 0.86), "net")
                f.plate(bow(s * (x + 2.6), (b + m) / 2.0, 1.0) + at(x0, 0.0), NEAR, W.unit(at(-0.3 * s, 1.0)), (1.9, 1.7, (b - m) * 0.86), "net")
    # lines
    way = [np.array(q) for q in ((30.0, -98.0), (30.0, -60.0), (33.0, -18.0), (39.0, 24.0), (53.0, 60.0), (74.0, 82.0), (97.0, 84.0), (113.0, 68.0))]
    pts = []
    for i in range(len(way) - 1):                                # one smooth arch
        a, b, c, d = way[max(0, i - 1)], way[i], way[i + 1], way[min(len(way) - 1, i + 2)]
        for q in np.linspace(0.0, 1.0, 6, endpoint=False):
            pts.append(0.5 * (2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q ** 3))
    pts.append(way[-1])
    N = len(pts)
    for j in range(-3, 4):
        run = []
        for i in range(N if j == 0 else N - 2 - (abs(j) % 2) * 3):
            q = i / (N - 1)
            t = pts[min(N - 1, i + 1)] - pts[max(0, i - 1)]
            n = np.array((t[1], -t[0])) / np.linalg.norm(t)
            p = pts[i] + n * (12.0 + 24.0 * q) * (1.0 - q ** 2.6) * 0.92 * j / 3.0
            run.append(at(p[0], p[1], 5.0 - 0.9 * abs(j)))
        string(f, run, [3.8 if j == 0 else 3.0 if abs(j) == 3 else 2.2] * len(run), 2.4, "line", step=6.4)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NetOrLines": (net_or_lines, "Two leaves worn to their veins: a broad leaf with a net between its ribs, a long blade with veins side by side", "One leaf is a town and the other is a railway. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
