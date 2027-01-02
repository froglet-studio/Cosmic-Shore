#!/usr/bin/env python3
"""Four crowds: geese in a V, ants in a line, fish in a ball and bees in a bunch on a branch."""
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




def better_in_a_crowd(seed=0):
    """Four crowds and their shapes, two above two: geese in a V; ants in one line nose to tail; fish packed in a round
    ball; and bees hung in a bunch from a branch."""
    f = Figure()
    # geese from below
    ox, oy = -58.0, 50.0
    for k in range(-2, 3):
        x, y = ox + 6 + 23 * k, oy + 30 - 19 * abs(k)
        bar(f, at(x, y - 10), at(x, y + 7), 5.6, 4.0, "goose", 5.0)
        bar(f, at(x, y + 7), at(x, y + 19), 2.4, 2.6, "long neck", 4.6)
        for s in (-1.0, 1.0):
            chain(f, ((x + s * 3, y + 2, 0), (x + s * 11, y + 6, 1), (x + s * 21, y - 4, 2)), 6.0, 3.4, "wing", 2.6, step=4.6)
    # ants
    ox, oy = 66.0, 56.0
    for k in range(3):
        x, y = ox + 36 - 38 * k, oy + 2 * (-1) ** k
        for dx, r in ((-10, 6.4), (0, 3.6), (8.5, 4.8)):
            orb(f, x + dx, y, 0.0, r, "ant")
        for dx in (-3, 0, 3):
            for s in (-1.0, 1.0):
                chain(f, ((x + dx, y + s * 3.4, 0), (x + 1.9 * dx, y + s * 11, 0), (x + 3.2 * dx, y + s * 17, 0)), 1.6, 1.5, "leg", 2.0, step=4.4)
        for s in (-1.0, 1.0):
            bar(f, at(x + 12, y + s * 3), at(x + 19, y + s * 8), 1.4, 1.6, "feeler", 4.6)
    # ball of fish
    ox, oy = -58.0, -68.0
    for r, n in ((9.0, 4), (23.0, 9), (37.0, 14)):
        for i in range(n):
            a = TAU * (i + 0.5 * (r > 20)) / n
            c = at(ox + r * math.cos(a), oy + r * math.sin(a), 0.35 * (37 - r) * (-1) ** i)
            u = at(-math.sin(a), math.cos(a))
            v = np.cross(NEAR, u)
            f.plate(c, NEAR, u, (4.6, 4.6, 6.6), "fish")
            f.plate(c + u * 5.0, NEAR, u, (2.6, 3.4, 3.4), "fish's nose")
            for s in (-1.0, 1.0):
                bar(f, c - u * 4, c - u * 9 + v * s * 3.6, 1.8, 2.2, "tail", 4.4)
    # bees
    ox, oy = 60.0, -68.0
    chain(f, ((ox - 50, oy + 36, 0), (ox, oy + 41, 0), (ox + 50, oy + 37, 0)), 6.4, 4.6, "branch", 6.0, step=6.4)
    for x in (-36, 38):
        for s in (-1.0, 1.0):
            bar(f, at(ox + x, oy + 40 + s * 4), at(ox + x + 7, oy + 40 + s * 13), 5.0, 2.4, "leaf", 5.4)
    y = 32.0
    k = 0
    while y > -42:
        w = 27 * math.sin(math.pi * min(1.0, (38 - y) / 84.0) ** 0.8) + 1.0
        n = max(1, int(round(2 * w / 9.4)))
        for i in range(n):
            x = (i - (n - 1) / 2) * 9.4
            f.plate(at(ox + x, oy + y, 9 * math.sqrt(max(0.0, 1 - (x / (w + 5)) ** 2))), NEAR, at(0.5 * (-1) ** (i + k), 1.0), (4.6, 5.0, 6.2), "bee in the bunch")
        y -= 8.0
        k += 1
    for x, y, s in ((-42, 8, 1.0), (40, 14, -1.0), (42, -18, -1.0), (-38, -26, 1.0)):
        c = at(ox + x, oy + y)
        for j, w in enumerate((3.4, 5.0, 3.8)):
            f.plate(c + RIGHT * s * (4.6 - 4.6 * j), NEAR, UP, (3.0, 4.0, w), "bee")
        for d in (1.1, 1.9):
            bar(f, c + UP * 3, c + UP * 3 + at(math.cos(d), math.sin(d)) * 9, 3.4, 1.8, "wing", 4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BetterInACrowd": (better_in_a_crowd, "Four crowds: geese in a V, ants in a line, fish in a ball and bees in a bunch on a branch.", "Nobody told them where to stand. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
