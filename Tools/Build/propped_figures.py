#!/usr/bin/env python3
"""Four trees by their roots: a mangrove on stilts, one with fins, a banyan on pillars and one with roots that breathe."""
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



def holds_itself_up(seed=0):
    """Four trees and the odd roots that hold them, two over two: a mangrove on arching stilts over water; a rain forest
    giant with buttresses like fins; a banyan with roots let down from its boughs like pillars; and a black mangrove with
    rows of breathing roots standing up out of the mud like pencils."""
    f = Figure()

    def crown(x, y, a, b, part="crown of leaves"):
        rows = max(3, round(2 * b / 7.4))
        for i in range(rows):
            v = -b + (i + 0.5) * 2 * b / rows
            h = a * math.sqrt(max(0.0, 1 - (v / b) ** 2))
            n = max(2, round(2 * h / 8.0))
            for j in range(n):
                f.plate(at(x - h + (j + 0.5) * 2 * h / n, y + v, 3 if (i + j) % 2 else -2), NEAR, UP, (2 * h / n * 0.88, 7.0, 6.4), part)

    def floor(ox, y, part, w=44):
        chain(f, ((ox - w, y, 0), (ox, y, 0), (ox + w, y, 0)), 5.0, 5.0, part, 11.0, step=7.0)
    # stilts
    ox, oy = -56.0, 14.0
    chain(f, ((ox - 46, oy + 15, 8), (ox + 46, oy + 15, 8)), 2.6, 2.6, "top of the water", 8.0, step=8.0)
    floor(ox, oy, "mud")
    chain(f, ((ox, oy + 38, 0), (ox, oy + 62, 0)), 8.0, 7.0, "trunk", 8.0, step=6.0)
    for r, z in ((14, 5), (26, -4), (39, 3)):
        for s in (-1.0, 1.0):
            chain(f, ((ox + s * 2, oy + 40 + 0.22 * r, z), (ox + s * 0.62 * r, oy + 34 + 0.2 * r, z), (ox + s * 0.94 * r, oy + 19, z), (ox + s * r, oy + 4, z)), 3.8, 3.0, "stilt root", 3.6, step=5.0)
    crown(ox, oy + 76, 34, 16)
    # buttresses
    ox, oy = 56.0, 14.0
    floor(ox, oy, "forest floor")
    chain(f, ((ox, oy + 6, 0), (ox, oy + 74, 0)), 11.0, 8.0, "tall trunk", 9.0, step=6.0)
    for s in (-1.0, 1.0):
        shape(f, [(s * x, y) for x, y in ((7, 0), (7, 46), (12, 26), (22, 12), (38, 2), (38, 0))], ox, oy + 4, 1.0, "root like a fin", 3.0, 3.4)
    shape(f, ((-5, 0), (-3, 26), (3, 26), (5, 0)), ox, oy + 3, 1.0, "root like a fin, end on", 9.0, 3.4)
    crown(ox, oy + 84, 32, 12)
    # banyan
    ox, oy = -56.0, -104.0
    floor(ox, oy, "ground")
    chain(f, ((ox, oy + 4, 0), (ox, oy + 44, 0)), 13.0, 11.0, "old trunk", 9.0, step=6.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 4, oy + 42, 0), (ox + s * 24, oy + 47, 0), (ox + s * 43, oy + 46, 0)), 6.0, 4.0, "long bough", 6.0, step=5.6)
        for x, w in ((14, 2.6), (24, 5.0), (33, 3.0), (41, 4.4)):
            chain(f, ((ox + s * x, oy + 45, 2), (ox + s * x, oy + 4, 2)), w, w, "root let down as a pillar", w + 1, step=6.0)
    crown(ox, oy + 60, 46, 12)
    # breathing roots
    ox, oy = 56.0, -104.0
    floor(ox, oy, "mud", 46)
    chain(f, ((ox, oy + 4, 0), (ox + 1, oy + 30, 0), (ox, oy + 50, 0)), 8.0, 6.4, "trunk", 8.0, step=6.0)
    for i in range(9):
        x = -44 + 11 * i
        if abs(x) < 6:
            continue
        for dx, z, h in ((0, 6, 20 - 3 * (i % 3)), (5, -6, 15 + 3 * (i % 2))):
            chain(f, ((ox + x + dx * (1 if x < 0 else -1), oy + 4, z), (ox + x + dx * (1 if x < 0 else -1), oy + 4 + h, z)), 3.4, 1.8, "breathing root", 3.2, step=5.2)
    crown(ox, oy + 62, 32, 15)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HoldsItselfUp": (holds_itself_up, "Four trees by their roots: a mangrove on stilts, one with fins, a banyan on pillars and one with roots that breathe.", "Each has met the ground and has doubts. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
