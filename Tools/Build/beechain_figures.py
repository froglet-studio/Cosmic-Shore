#!/usr/bin/env python3
"""Bees building comb: two hanging combs and a chain of bees slung between them, each holding the next by its feet."""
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




def holding_hands(seed=0):
    """How bees measure the gap they are about to build in: the edges of two combs hanging from above, each a strip of
    six-sided cells, and slung between them like a rope bridge a chain of bees holding one another by the feet."""
    f = Figure()

    def bee(x, y, d, k=1.0):
        u, v = at(math.cos(d), math.sin(d)), at(-math.sin(d), math.cos(d))
        o = at(x, y, 3)
        for t, w, L in ((13.0, 7.6, 5.4), (6.4, 9.0, 6.6), (-1.0, 8.4, 4.0), (-6.4, 10.4, 4.6), (-12.0, 9.0, 4.6), (-17.2, 5.0, 4.0)):
            f.plate(o + u * t * k, NEAR, u, (w * k, 7.0, L * k), "bee")
        for s in (-1.0, 1.0):
            bar(f, o + u * 3 * k + v * s * 7 * k + NEAR * 3, o - u * 15 * k + v * s * 14 * k + NEAR * 3, 6.4 * k, 1.8, "wing", 5.6)
            bar(f, o + u * 15 * k + v * s * 2, o + u * 23 * k + v * s * 5 * k, 1.6, 2.4, "feeler", 4.4)
    # the two combs
    for s in (-1.0, 1.0):
        for i in range(3):
            for j in range(6 - i):
                x, y = s * (102 - 15.6 * i), 100 - 18.0 * j - 9.0 * (i % 2)
                for k in range(6):
                    a, b = TAU * k / 6, TAU * (k + 1) / 6
                    p, q = at(x + 9.6 * math.cos(a), y + 9.6 * math.sin(a)), at(x + 9.6 * math.cos(b), y + 9.6 * math.sin(b))
                    f.plate((p + q) / 2, NEAR, W.unit(q - p), (2.6, 12.0, 8.6), "comb")
    # the bridge: seven bees in a hanging line, foot to foot
    n = 7
    pts = []
    for i in range(n):
        q = -1 + 2 * i / (n - 1)
        pts.append((86 * math.sin(q * 1.16) / math.sin(1.16), -76 + 78 * (math.cosh(1.5 * q) - 1) / (math.cosh(1.5) - 1)))
    for i, (x, y) in enumerate(pts):
        (a, b), (c, d) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        t = math.atan2(d - b, c - a)
        bee(x, y, t if x > 1 else t + math.pi, 1.02)
    for (a, b), (c, d) in zip(pts, pts[1:]):                              # feet that hold feet
        t = math.atan2(d - b, c - a)
        for s in (-1.0, 1.0):
            nx, ny = -math.sin(t) * s * 7, math.cos(t) * s * 7
            mx, my = (a + c) / 2, (b + d) / 2
            chain(f, ((a + (mx - a) * 0.4 + nx, b + (my - b) * 0.4 + ny, 0), (mx + nx * 0.5, my + ny * 0.5, 0), (c + (mx - c) * 0.4 + nx, d + (my - d) * 0.4 + ny, 0)), 2.0, 2.0, "legs that hold on", 3.0, step=4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HoldingHands": (holding_hands, "Bees building comb: two hanging combs and a chain of bees slung between them, each holding the next by its feet.", "Nobody has asked them why. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
