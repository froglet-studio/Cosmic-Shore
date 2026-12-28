#!/usr/bin/env python3
"""Four ways to set out flowers: a spike, a raceme, an umbel and a daisy's head."""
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




def four_bouquets(seed=0):
    """Four ways a plant sets out its flowers, side by side: a spike, with the flowers tight against the stem; a raceme,
    each on a short stalk of its own; an umbel, all the stalks from one point like an umbrella's ribs; and a head, a
    hundred small flowers packed on one disc with a ring of long petals round it."""
    f = Figure()

    def bloom(x, y, r, z=0.0):
        for k in range(5):
            a = math.pi / 2 + TAU * k / 5
            u = at(math.cos(a), math.sin(a))
            f.plate(at(x, y, z) + u * r * 0.62, NEAR, u, (r * 0.62, 2.8, r * 0.8), "small flower")
    lo = -100.0
    # spike
    ox = -108.0
    bar(f, at(ox, lo), at(ox, 88), 4.2, 4.2, "stem", 6.4)
    for i in range(9):
        y = -8 + 11.5 * i
        w = 9.0 - 0.45 * i
        for s in (-1.0, 1.0):
            bloom(ox + s * (3 + 0.8 * w), y + 3, 0.84 * w)
    # raceme
    ox = -46.0
    bar(f, at(ox, lo), at(ox, 88), 4.0, 4.0, "stem", 6.4)
    for i in range(7):
        s = 1.0 if i % 2 else -1.0
        y = -14 + 15.5 * i
        L = 19 - 1.5 * i
        bar(f, at(ox + s * 3, y), at(ox + s * L, y + 0.5 * L), 2.0, 2.2, "stalk of its own", 4.6)
        bloom(ox + s * (L + 5), y + 0.5 * L + 4, 7.4 - 0.4 * i)
    bloom(ox, 94, 4.6)
    # umbel
    ox = 28.0
    bar(f, at(ox, lo), at(ox, 22), 4.0, 4.0, "stem", 6.4)
    for k in range(7):
        a = 0.42 + (math.pi - 0.84) * k / 6
        u = at(math.cos(a), math.sin(a))
        c = at(ox, 24)
        bar(f, c + u * 5, c + u * (44 + 6 * math.sin(a)), 1.9, 2.2, "rib of the umbrella", 5.2)
        e = c + u * (52 + 7 * math.sin(a))
        bloom(float(e @ RIGHT), float(e @ UP), 6.6)
    # head
    ox, oy = 112.0, 52.0
    bar(f, at(ox, lo), at(ox, 14), 4.6, 4.6, "stem", 6.4)
    for r, n in ((0, 1), (6.4, 6), (12.6, 12)):
        for k in range(n):
            a = TAU * k / n
            f.plate(at(ox + r * math.cos(a), oy + r * math.sin(a), 6 - 0.3 * r), NEAR, UP, (4.6, 6.0, 4.6), "packed small flower")
    for k in range(14):
        a = TAU * k / 14
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy) + u * 18, at(ox, oy) + u * 38, 6.0, 2.8, "long petal", 5.2)
    for x in (-108.0, -46.0, 28.0, 112.0):
        for s, y in ((1.0, -66), (-1.0, -50)):
            shape(f, ((2, 0), (10, 9), (24, 14), (30, 13), (22, 4), (12, 0)), x, y, 1.0, "leaf", 2.0, 3.0, flip=s)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourBouquets": (four_bouquets, "Four ways to set out flowers: a spike, a raceme, an umbel and a daisy's head.", "It is all in the arrangement. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
