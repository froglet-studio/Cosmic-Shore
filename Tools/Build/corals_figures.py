#!/usr/bin/env python3
"""Four corals by the shape they build: a brain, a stag's horns, a table and a fan."""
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


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def four_ways_to_be_a_coral(seed=0):
    """Four corals by the shape they build, two above two: a brain coral, a dome of winding walls; a staghorn, all forked
    branches with round tips; a table coral, one flat top on a short thick foot; and a sea fan, a flat net of twigs in
    the outline of a leaf."""
    f = Figure()

    def floor(ox, y, w):
        bar(f, at(ox - w, y), at(ox + w, y), 5.0, 14.0, "sea floor", 6.4)
    # brain
    ox, oy = -58.0, 22.0
    floor(ox, oy - 6, 46)
    n = 22
    rim(f, [(ox + 46 * math.cos(math.pi * i / n), oy + 46 * math.sin(math.pi * i / n)) for i in range(n + 1)], "outer wall", 5.4, 14.0, step=5.6, closed=False)
    # its walls, a small maze: every # is one block
    maze = ("......#####......",
            "....###...###....",
            "...#....#...#....",
            "..##.####.#.###..",
            "..#..#....#...#..",
            ".##.##.####.#.##.",
            ".#..#..#....#..#.",
            ".#.##.##.######..",
            ".#.#..#..#.....#.")
    for r, line in enumerate(maze):
        for c, ch in enumerate(line):
            if ch == "#":
                f.plate(at(ox + (c - 8) * 4.6, oy + 40 - r * 4.6, 4), NEAR, UP, (4.4, 9.0, 4.4), "winding wall")
    # staghorn
    ox, oy = 58.0, 16.0
    floor(ox, oy, 40)

    def grow(p, d, L, w, k):
        e = p + at(math.cos(d), math.sin(d)) * L
        bar(f, p, e, w, w, "branch", 5.6)
        if k == 0:
            f.plate(e + at(math.cos(d), math.sin(d)) * 2, NEAR, at(math.cos(d), math.sin(d)), (w * 1.35, w * 1.35, 5.0), "round tip")
            return
        for s in ((-1.0, 1.0)):
            grow(e, d + s * (0.36 + 0.05 * k), L * 0.84, w * 0.86, k - 1)
    for x, d, L in ((-14, 2.25, 25), (0, 1.57, 29), (14, 0.89, 25)):
        grow(at(ox + x, oy + 5), d, L, 6.4, 2)
    # table
    ox, oy = -58.0, -104.0
    floor(ox, oy, 34)
    for x0, x1 in ((-8, -20), (-3, -7), (3, 7), (8, 20)):
        bar(f, at(ox + x0, oy + 5), at(ox + x1, oy + 42), 6.0, 6.0, "short thick foot", 5.6)
    for z in (-24, -12, 0, 12, 24):
        w = 52 * math.sqrt(1 - (z / 34.0) ** 2)
        bar(f, at(ox - w, oy + 47 - 0.32 * z, z), at(ox + w, oy + 47 - 0.32 * z, z), 5.0, 11.0, "flat top", 6.4)
    for i in range(15):
        x = -49 + 7 * i
        bar(f, at(ox + x, oy + 53), at(ox + x, oy + 60), 3.4, 3.4, "short twig on top", 4.4)
    # fan
    ox, oy = 58.0, -104.0
    floor(ox, oy, 26)
    bar(f, at(ox, oy + 5), at(ox, oy + 18), 6.0, 6.0, "stem", 5.6)
    ribs = []
    for k in range(9):
        d = 0.28 + (math.pi - 0.56) * k / 8
        L = 58 + 16 * math.sin(d) ** 2
        pts = []
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            q = d + 0.12 * t * (math.pi / 2 - d)
            pts.append((ox + L * t * math.cos(q), oy + 18 + L * t * math.sin(q), 0))
        ribs.append(pts)
        chain(f, pts, 3.4, 2.4, "twig", 3.4, step=5.0)
    for g in (0.42, 0.56, 0.7, 0.84, 0.97):
        arc = []
        for k in range(9):
            d = 0.28 + (math.pi - 0.56) * k / 8
            r = (58 + 16 * math.sin(d) ** 2) * g
            q = d + 0.12 * g * (math.pi / 2 - d)
            arc.append((ox + r * math.cos(q), oy + 18 + r * math.sin(q), 0))
        chain(f, arc, 1.9, 1.9, "mesh of the net", 2.4, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysToBeACoral": (four_ways_to_be_a_coral, "Four corals by the shape they build: a brain, a stag's horns, a table and a fan.", "Same small animal, four architects. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
