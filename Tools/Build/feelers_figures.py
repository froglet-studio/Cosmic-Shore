#!/usr/bin/env python3
"""Four insects' heads with their feelers: a moth's feathers, a butterfly's knobs, a cockchafer's fans and a cricket's long threads."""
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




def feels_its_way(seed=0):
    """Four insects' heads, each with its own pair of feelers, two above two: a moth's, two broad feathered combs; a
    butterfly's, two bare wires with a knob on the end; a cockchafer's, two short stalks each opening a fan of leaves; and a
    cricket's, two bare threads, far longer than the head, curving away to the sides."""
    f = Figure()

    def head(ox, oy, wide=13.0, tall=12.0):
        n = 12
        rim(f, [(ox + wide * math.cos(TAU * i / n), oy + tall * math.sin(TAU * i / n)) for i in range(n)], "head", 4.6, 8.0)
        shape(f, [(0.62 * wide * math.cos(TAU * i / n), 0.62 * tall * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "head", 5.0, 3.6)
        for s in (-1.0, 1.0):
            orb(f, ox + s * (wide + 3.0), oy + 2.0, 0.0, 6.6, "eye")
    # the moth
    ox, oy = -47.0, 28.0
    head(ox, oy, 12.0, 11.0)
    for s in (-1.0, 1.0):
        pts = [(ox + s * (5 + 30 * q ** 0.8), oy + 13 + 66 * q) for q in [i / 11.0 for i in range(12)]]
        chain(f, [(x, y, 2) for x, y in pts], 3.6, 2.4, "stalk", 4.0, step=5.6)
        for i in range(1, 12):
            q = i / 11.0
            L = 17.0 * math.sin(math.pi * (0.10 + 0.84 * q)) + 2.0
            for t in (-1.0, 1.0):
                d = 1.15 - 0.30 * q + t * 0.95
                bar(f, at(pts[i][0] + s * 2.6 * math.cos(d), pts[i][1] + 2.6 * math.sin(d)), at(pts[i][0] + s * L * math.cos(d), pts[i][1] + L * math.sin(d)), 2.2, 2.6, "comb", 5.6)
    # the butterfly
    ox = 47.0
    head(ox, oy, 11.0, 11.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 5, oy + 13, 0), (ox + s * 14, oy + 40, 0), (ox + s * 27, oy + 68, 0)), 3.2, 3.2, "stalk", 4.0, step=5.6)
        orb(f, ox + s * 30, oy + 76, 0.0, 7.2, "knob")
    # the cockchafer
    ox, oy = -47.0, -88.0
    head(ox, oy, 16.0, 12.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 9, oy + 13, 0), (ox + s * 14, oy + 24, 0), (ox + s * 21, oy + 35, 0)), 4.0, 4.0, "stalk", 4.0, step=4.8)
        for k in range(6):
            d = 1.95 - 0.36 * k
            u = at(s * math.cos(d), math.sin(d))
            o = at(ox + s * 21, oy + 35)
            bar(f, o + u * 2.5, o + u * 34.0, 5.0, 4.0, "fan", 5.6)
    # the cricket
    ox = 44.0
    head(ox, oy, 14.0, 14.0)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 4, oy + 16, 0), (ox + s * 7, oy + 36, 0), (ox + s * 13, oy + 54, 0), (ox + s * 21, oy + 70, 0), (ox + s * 31, oy + 84, 0), (ox + s * 42, oy + 96, 0)), 2.8, 1.4, "thread", 3.0, step=5.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NosesOnStalks": (feels_its_way, "Four insects' heads with their feelers: a moth's feathers, a butterfly's knobs, a cockchafer's fans and a cricket's long threads.", "None of the four has a nose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
