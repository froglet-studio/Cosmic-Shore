#!/usr/bin/env python3
"""Four seaweeds on their stones: giant kelp with its floats, sea lettuce, bladder wrack with bubbles in pairs, and a feathery red one."""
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




def not_really_weeds(seed=0):
    """Four seaweeds side by side, each holding on to its own stone: giant kelp, a tall rope with a long blade and a round
    float at every step; sea lettuce, a wide ruffled sheet; bladder wrack, flat straps that fork, with bubbles in pairs;
    and a red weed as fine as a feather."""
    f = Figure()
    lo = -92.0

    def stone(ox):
        shape(f, ((-19, 0), (-14, 9), (0, 13), (14, 9), (19, 0)), ox, lo - 8, 1.0, "stone", 10.0, 3.4)
    for ox in (-88.0, -32.0, 34.0, 96.0):
        stone(ox)
    # kelp
    ox = -88.0
    P = [(ox + 5 * math.sin(0.05 * (y - lo)), y, 0) for y in range(int(lo + 6), 85, 8)]
    chain(f, P, 3.6, 3.0, "kelp's rope", 3.6, step=6.0)
    for i, p in enumerate(P[3::2]):
        for s in (-1.0, 1.0):
            orb(f, p[0] + s * 6, p[1] + 2, 0.0, 3.4, "round float")
            chain(f, ((p[0] + s * 10, p[1] + 4, 0), (p[0] + s * 19, p[1] + 9, 0), (p[0] + s * 29, p[1] + 5, 0)), 7.0, 3.0, "long blade", 2.6, step=5.2)
    # sea lettuce
    ox = -32.0
    pts = [(-4, 8), (-16, 26), (-25, 44), (-21, 56), (-26, 72), (-15, 82), (-12, 96), (0, 90), (9, 101), (15, 87), (25, 82), (20, 66), (26, 52), (17, 40), (15, 24), (4, 8)]
    shape(f, pts, ox, lo, 1.0, "ruffled sheet", 1.0, 3.6, holes=((-9, 60, 2.8), (8, 74, 2.8), (6, 46, 2.6)))
    for a, b, c in (((-3, 14), (-8, 40), (-12, 74)), ((2, 14), (6, 44), (10, 84))):
        chain(f, [(ox + q[0], lo + q[1], 6) for q in (a, b, c)], 2.4, 2.0, "fold in the sheet", 3.0, step=5.0)
    # bladder wrack
    ox = 34.0

    def fork(p, d, L, k):
        e = p + at(math.cos(d), math.sin(d)) * L
        bar(f, p, e, 6.6, 3.2, "flat strap", 5.2)
        v = at(-math.sin(d), math.cos(d))
        if k:
            for s in (-1.0, 1.0):
                m = (p + e) / 2 + v * s * 7.4
                orb(f, float(m @ RIGHT), float(m @ UP), 0.0, 3.4, "bubble, one each side")
            for s in (-1.0, 1.0):
                fork(e + v * s * 2, d + s * (0.17 + 0.13 * k), L * 0.9, k - 1)
        else:
            for s in (-0.35, 0.35):
                u = at(math.cos(d + s), math.sin(d + s))
                bar(f, e + u * 2, e + u * 12, 6.0, 5.0, "swollen tip", 5.0)
    fork(at(ox, lo + 7), math.pi / 2, 30, 2)
    # red weed
    ox = 96.0
    bar(f, at(ox, lo + 7), at(ox, lo + 118), 3.0, 3.0, "feathery red weed", 5.6)
    for i in range(11):
        y = lo + 22 + 8.6 * i
        L = 30 * math.sin(math.pi * (i + 2.4) / 14.4) + 2
        for s in (-1.0, 1.0):
            a, b = at(ox + s * 3, y), at(ox + s * (3 + L), y + 0.55 * L)
            bar(f, a, b, 1.9, 2.2, "feathery red weed", 5.0)
            for t in (0.45, 0.78):
                c = a + (b - a) * t
                bar(f, c + UP * 1.5, c + UP * 7, 1.5, 1.8, "finest twig", 5.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotReallyWeeds": (not_really_weeds, "Four seaweeds on their stones: giant kelp with its floats, sea lettuce, bladder wrack with bubbles in pairs, and a feathery red one.", "Do not call them that to their faces. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
