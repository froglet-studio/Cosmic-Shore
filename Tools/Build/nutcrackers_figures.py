#!/usr/bin/env python3
"""Four ways into a hard shell: a squirrel gnaws, a crow drops, a monkey lifts a stone and an otter keeps one on its chest."""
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




def crack_it(seed=0):
    """Four ways into a hard shell, two above two: a squirrel gnawing a nut between its paws; a crow high up letting a nut
    fall on a stone, where one has split; a capuchin monkey on its hind legs with a big stone lifted over a nut on a rock;
    and a sea otter on its back, a flat stone on its chest and a shell in both paws over it."""
    f = Figure()
    # squirrel
    ox, oy = -58.0, 42.0
    shape(f, ((-18, -20), (-20, -2), (-10, 14), (2, 22), (12, 18), (14, 2), (10, -14), (2, -22)), ox, oy, 1.0, "squirrel", 6.0, 3.7)
    shape(f, ((-9, -6), (-10, 5), (-4, 10), (4, 8), (12, 1), (14, -4), (5, -8)), ox + 10, oy + 31, 1.1, "head", 5.0, 3.0, holes=((2.5, 2, 2.2),))
    bar(f, at(ox + 5, oy + 43), at(ox + 3, oy + 53), 4.0, 3.4, "ear", 4.4)
    orb(f, ox + 30, oy + 22, 2.0, 7.0, "nut")
    for y in (12, 18):
        chain(f, ((ox + 12, oy + y - 2, 4), (ox + 20, oy + y - 1, 5), (ox + 25, oy + y + 2, 5)), 3.4, 2.8, "arm", 3.0, step=4.2)
    shape(f, ((-16, -20), (-30, -20), (-42, -6), (-44, 18), (-38, 40), (-46, 54), (-36, 60), (-24, 50), (-24, 34), (-31, 14), (-28, -4), (-18, -10)), ox - 4, oy, 1.0, "tail", 6.0, 3.8)
    bar(f, at(ox - 30, oy - 27), at(ox + 34, oy - 27), 5.0, 7.0, "bough", 6.4)
    # crow
    ox, oy = 56.0, 78.0
    shape(f, ((-28, 6), (-12, 2), (4, 6), (12, 10), (20, 8), (22, 2), (14, -4), (0, -6), (-16, -4), (-30, -4)), ox, oy, 1.0, "crow", 5.0, 3.3)
    chain(f, ((ox + 23, oy + 5, 0), (ox + 34, oy + 2, 0)), 4.4, 2.4, "bill", 4.0, step=4.4)
    for z, s in ((5.0, 1.0), (-5.0, 0.7)):
        for i in range(5):
            o = at(ox - 8 + 5 * i, oy + 6, z)
            bar(f, o, o + at(-14 + 1 * i, 26 * s + 2 * i), 4.8, 2.6, "wing", 5.4)
    orb(f, ox + 33, oy - 18, 0.0, 5.6, "falling nut")
    for k in range(3):
        bar(f, at(ox + 28 + 5 * k, oy - 5), at(ox + 28 + 5 * k, oy - 10), 1.4, 2.0, "it falls", 4.6)
    for s in (-1.0, 1.0):
        rim(f, [(ox + 32 + s * (5 + 6.4 * math.sin(a)), oy - 62 + 7 * math.cos(a)) for a in [math.pi * i / 7 for i in range(8)]], "split nut", 3.4, 6.0, closed=False, step=4.4)
    for r, h in ((0, 32), (1, 38)):
        for k in range(r + 7):
            f.plate(at(ox + 32 - 5.2 * (r + 6) + 10.4 * k, oy - 74 - 8 * r), NEAR, RIGHT, (7.0, 14.0, 9.6), "stone")
    # monkey
    ox, oy = -58.0, -74.0
    shape(f, ((-12, -14), (-14, 6), (-8, 22), (6, 24), (12, 8), (10, -14)), ox, oy, 1.0, "monkey", 6.0, 3.6)
    n = 13
    rim(f, [(ox + 4 + 11.5 * math.cos(TAU * i / n), oy + 37 + 11.5 * math.sin(TAU * i / n)) for i in range(n)], "monkey's cap", 4.4, 8.0)
    shape(f, ((-4, -8), (-6, 3), (2, 6), (9, 3), (12, -3), (6, -8)), ox + 4, oy + 37, 0.95, "monkey's face", 6.0, 2.8, holes=((3, 1, 2.0),))
    for z in (6.0, -6.0):
        chain(f, ((ox + 8, oy + 20, z), (ox + 24, oy + 30, z), (ox + 27, oy + 50, z * 0.6)), 5.0, 4.0, "arm", 4.0, step=5.0)
    for y, w in ((56, 26), (64, 30), (72, 22)):
        bar(f, at(ox + 27 - w / 2, oy + y), at(ox + 27 + w / 2, oy + y), 7.4, 16.0, "lifted stone", 7.4)
    for x, d in ((-8, -5), (6, 5)):
        chain(f, ((ox + x, oy - 16, 0), (ox + x + d, oy - 26, 0), (ox + x + d * 0.4, oy - 36, 0)), 5.6, 4.4, "leg", 5.0, step=5.0)
    chain(f, ((ox - 13, oy - 12, 0), (ox - 30, oy - 20, 0), (ox - 40, oy - 6, 0), (ox - 34, oy + 8, 0), (ox - 26, oy + 2, 0)), 4.0, 3.0, "tail", 4.0, step=5.0)
    orb(f, ox + 32, oy - 14, 0.0, 6.0, "nut")
    for r, a, b in ((0, 18, 46), (1, 14, 50)):
        bar(f, at(ox + a, oy - 25 - 8 * r), at(ox + b, oy - 25 - 8 * r), 7.0, 14.0, "rock", 7.4)
    # otter
    ox, oy = 56.0, -84.0
    shape(f, ((-36, 0), (-26, 9), (-4, 13), (16, 11), (24, 2), (16, -9), (-8, -11), (-28, -7)), ox, oy, 1.0, "otter", 6.0, 3.8)
    shape(f, ((-9, -7), (-11, 5), (-4, 12), (6, 11), (12, 3), (9, -8)), ox + 31, oy + 9, 1.0, "head", 5.0, 3.0, holes=((-1, 5, 2.3),))
    bar(f, at(ox - 14, oy + 19), at(ox + 14, oy + 19), 5.0, 12.0, "flat stone", 6.0)
    for x, z in ((8, 7), (-6, 7)):
        chain(f, ((ox + x + 8, oy + 12, z), (ox + x + 9, oy + 28, z), (ox + x + 1, oy + 38, z)) if x > 0 else ((ox - 16, oy + 12, z), (ox - 16, oy + 28, z), (ox - 6, oy + 38, z)), 4.0, 3.4, "paw", 4.0, step=4.6)
    n = 11
    shape(f, [(11 * math.cos(TAU * i / n), 7.4 * math.sin(TAU * i / n)) for i in range(n)], ox + 1, oy + 42, 1.0, "shell", 5.0, 3.0)
    chain(f, ((ox - 38, oy + 4, 0), (ox - 47, oy + 14, 0)), 7.0, 5.0, "hind foot", 4.0, step=4.6)
    for k in range(11):
        for r in range(2):
            f.plate(at(ox - 48 + 9.4 * k + 4 * r, oy - 15 - 8 * r + 1.4 * (-1) ** k), NEAR, RIGHT, (3.0, 11.0, 8.2), "water")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysToCrackIt": (crack_it, "Four ways into a hard shell: a squirrel gnaws, a crow drops, a monkey lifts a stone and an otter keeps one on its chest.", "The nut has tried being harder. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
