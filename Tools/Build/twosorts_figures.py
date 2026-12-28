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


def packed_loose_or_free():
    """The three states of matter, each a glass box with the same balls in it: below on the left they stand in rows, touching, below on the right they lie heaped anyhow at the bottom of the box, above there are only a few, far apart and flying, each with a streak behind it."""
    f = Figure()
    B = 33.0

    def box(cx, cy):
        for a in (-1.0, 1.0):
            for b in (-1.0, 1.0):
                for n, (o, d) in enumerate(((at(0.0, a * B, b * 20.0), RIGHT), (at(a * B, 0.0, b * 20.0), UP), (at(a * B, b * B, 0.0), NEAR))):
                    L = 20.0 if n == 2 else B
                    m = 4 if n == 2 else 7
                    for i in range(m):
                        f.plate(at(cx, cy) + o + d * (-L + 2.0 * L * (i + 0.5) / m), NEAR if n < 2 else UP, d, (2.4, 2.4, 2.0 * L / m * 0.84), "glass")

    def ball(c, r, part):
        for x in (-1, 0, 1):                                     # six faces and the twelve between them
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    g = abs(x) + abs(y) + abs(z)
                    if g not in (1, 2):
                        continue
                    n = W.unit(at(x, y, z))
                    d = W.unit(np.cross(n, UP)) if abs(y) != 1 else RIGHT if x == 0 else NEAR
                    f.plate(c + n * (r - 0.8), n, d, (0.80 * r if g == 1 else 0.58 * r, 1.6, 0.80 * r), part)
    cx, cy = -46.0, -46.0
    box(cx, cy)
    for i in range(4):
        for j in range(4):
            ball(at(cx + (i - 1.5) * 15.4, cy - B + 9.4 + 15.4 * j, 0.0), 6.0, "row")
    cx, cy = 46.0, -46.0
    box(cx, cy)
    for x, y, z in ((-23, 0, 6), (-8, 2, 9), (7, -1, 5), (22, 1, 9), (-16, -1, -10), (0, 1, -9), (15, 0, -10), (-20, 14, 2), (-5, 16, -3), (10, 14, 1), (24, 15, -5), (-13, 27, -4), (17, 27, 4), (2, 29, 7)):
        ball(at(cx + x, cy - B + 9.6 + y, z), 6.3, "heap")
    cx, cy = 0.0, 58.0
    box(cx, cy)
    for x, y, z, a in ((-20, 18, 6, 2.6), (14, 21, -8, 0.5), (22, -5, 6, -0.9), (-17, -14, -6, 3.8), (3, -2, 8, 1.5), (8, -22, -4, 5.2)):
        c, d = at(cx + x, cy + y, z), at(math.cos(a), math.sin(a))
        ball(c, 6.0, "free")
        for g in (-1.0, 0.0, 1.0):
            f.plate(c - d * (13.0 - 1.5 * abs(g)) + at(-d[0] * 0.0, 0.0) + W.unit(np.cross(NEAR, d)) * 4.0 * g, NEAR, d, (1.6, 1.6, 7.0), "streak")
    lit(f, clear=18.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NetOrLines": (net_or_lines, "Two leaves worn to their veins: a broad leaf with a net between its ribs, a long blade with veins side by side", "One leaf is a town and the other is a railway. Each element is its own plant."),
    "PackedLooseOrFree": (packed_loose_or_free, "Solid, liquid and gas: three glass boxes with the same balls, in rows, in a heap, and few and flying", "Nothing changed but how much they fidget. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
