#!/usr/bin/env python3
"""Four on a roll: a tumbleweed, a dung beetle with its ball, a pill bug shut tight and a spider that makes itself a wheel."""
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



def downhill_from_here(seed=0):
    """Four things that roll, each going down its own slope to the right: a tumbleweed, a loose ball of twigs; a dung beetle
    head down pushing its ball with its hind legs; a pill bug shut into a banded ball with its feelers out; and a
    wheel spider of the dunes, its eight legs bent round into a rim."""
    f = Figure()

    def slope(ox, y):
        chain(f, ((ox - 44, y + 10, 0), (ox, y, 0), (ox + 44, y - 10, 0)), 5.0, 5.0, "slope", 10.0, step=7.0)
        return lambda x: y - x * 10.0 / 44.0

    def speed(ox, oy, r):
        for i, a in enumerate((2.45, 2.8, 3.15)):
            x, y = ox + (r + 6) * math.cos(a), oy + (r + 6) * math.sin(a)
            chain(f, ((x, y, 0), (x - 13, y + 3.0, 0)), 2.4, 1.8, "streak of speed", 2.0, step=5.0)
    # tumbleweed
    ox = -58.0
    g = slope(ox, 26.0)
    cy = g(4) + 32
    rng = np.random.default_rng(3)
    for i in range(9):
        a = TAU * i / 9
        P = [(ox + 4 + r * math.cos(a + w), cy + r * math.sin(a + w), z) for r, w, z in ((3, 0, 0), (12, 0.35, 5), (20, 0.85, 6), (26, 1.45, 3), (27, 2.1, 0))]
        chain(f, P, 3.0, 2.0, "twig", 2.6, step=5.0)
        b = a + 0.6
        chain(f, ((ox + 4 + 13 * math.cos(b), cy + 13 * math.sin(b), 6), (ox + 4 + 25 * math.cos(b - 0.3), cy + 25 * math.sin(b - 0.3), 4)), 2.2, 1.6, "small twig", 2.2, step=5.0)
    speed(ox + 4, cy, 27)
    # dung beetle
    ox = 56.0
    g = slope(ox, 26.0)
    cy = g(16) + 25
    orb(f, ox + 16, cy, 0, 21.0, "ball of dung", 5.0)
    shape(f, ((-13, -7), (-15, 1), (-10, 9), (0, 12), (10, 8), (14, 0), (11, -7), (0, -9)), ox - 22, g(-22) + 24, 1.0, "beetle's back", 3.0, 3.2)
    shape(f, ((-6, -5), (-6, 4), (1, 6), (6, 2), (6, -5)), ox - 36, g(-36) + 14, 1.0, "head held low", 3.0, 2.8)
    for x0, y0, x1, y1, x2, y2 in ((-14, 30, -8, 40, -1, 33), (-13, 22, -5, 24, -1, 18), (-24, 16, -20, 12, -18, 5), (-31, 16, -34, 10, -30, 5)):
        chain(f, ((ox + x0, g(x0) + y0, 5), (ox + x1, g(x1) + y1, 6), (ox + x2, g(x2) + y2, 6)), 3.4, 2.4, "leg", 3.0, step=4.8)
    # pill bug
    ox = -58.0
    g = slope(ox, -96.0)
    cx, cy = ox + 4, g(4) + 31
    rim(f, [(cx + 28 * math.cos(q), cy + 28 * math.sin(q)) for q in [TAU * i / 26 for i in range(26)]], "edge of the shell", 5.0, 7.0, z=0.0)
    for k in range(7):
        u = -20.5 + 6.8 * k
        h = math.sqrt(max(0.0, 25.0 ** 2 - u * u))
        chain(f, [(cx + u + 4.0 * (1 - (v / 25.0) ** 2) - 2, cy + v, 4) for v in [h * (-1 + 2 * q / 6) for q in range(7)]], 5.4, 5.4, "band of the shell", 4.0, step=5.4)
    for s in (-1.0, 1.0):
        chain(f, ((cx + 27, cy + 2 + 3 * s, 3), (cx + 37, cy + 4 + 8 * s, 4), (cx + 44, cy + 2 + 6 * s, 4)), 3.4, 2.0, "feeler", 3.0, step=4.6)
    speed(cx, cy, 30)
    # wheel spider
    ox = 56.0
    g = slope(ox, -96.0)
    cx, cy = ox + 2, g(2) + 34
    orb(f, cx - 4, cy + 2, 3, 9.0, "round hind body", 5.0)
    orb(f, cx + 7, cy - 4, 3, 6.0, "front body", 4.0)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        P = [(cx + r * math.cos(a - w), cy + r * math.sin(a - w), 0) for r, w in ((11, 0), (21, 0.08), (29, 0.3), (30, 0.75), (30, 0.98))]
        chain(f, P, 4.6, 2.6, "leg bent round like a rim", 3.6, step=4.8)
    speed(cx, cy, 31)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DownhillFromHere": (downhill_from_here, "Four on a roll: a tumbleweed, a dung beetle with its ball, a pill bug shut tight and a spider that makes itself a wheel.", "None of them has brakes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
