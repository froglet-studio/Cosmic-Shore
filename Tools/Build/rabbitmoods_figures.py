#!/usr/bin/env python3
"""Four rabbits and their moods: standing up to look, leaping for joy, flopped on its side and hunched with its ears flat."""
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




def what_rabbits_say(seed=0):
    """Four rabbits and what each is telling you, two above two: what was that, bolt upright on its hind legs with both ears
    up; hooray, in the air, body twisted and hind feet kicked up behind; all is well, flopped on its side with its legs
    stretched out; and leave me alone, a tight ball with its ears flat on its back."""
    f = Figure()

    def head(ox, oy, k=1.0, lean=0.0):
        c, s = math.cos(lean), math.sin(lean)

        def t(x, y, z=0.0):
            return at(ox + k * (c * x - s * y), oy + k * (s * x + c * y), z)
        pts = ((-10, -6), (-10, 6), (-2, 11), (7, 8), (15, 1), (15, -5), (6, -10), (-4, -10))
        shape(f, [(k * (c * x - s * y), k * (s * x + c * y)) for x, y in pts], ox, oy, 1.0, "head", 6.0, 3.0, holes=((k * (c * 3 - s * 3), k * (s * 3 + c * 3), 2.4),))
        return t

    def tail(x, y):
        orb(f, x, y, 0.0, 5.6, "tail")
    # upright
    ox, oy = -58.0, 42.0
    shape(f, ((-16, -24), (-18, -8), (-12, 12), (-6, 26), (6, 28), (12, 12), (14, -8), (8, -24)), ox, oy, 1.0, "rabbit", 6.0, 3.7)
    t = head(ox + 3, oy + 38)
    for x, d in ((-5, -5), (2, -1)):
        chain(f, ((ox + 3 + x, oy + 50, 0), (ox + 3 + x + d, oy + 64, 0), (ox + 3 + x + d, oy + 80, 0)), 5.6, 4.4, "ear", 4.0, step=5.0)
    bar(f, at(ox - 12, oy - 29), at(ox + 18, oy - 29), 5.0, 6.0, "long foot", 5.4)
    for y in (12, 6):
        bar(f, at(ox + 12, oy + y), at(ox + 21, oy + y - 5), 4.0, 4.0, "paw", 4.6)
    tail(ox - 23, oy - 16)
    # leap
    ox, oy = 54.0, 58.0
    shape(f, ((-24, 14), (-22, 26), (-8, 24), (8, 12), (20, 0), (18, -12), (6, -12), (-8, -2)), ox, oy, 1.0, "rabbit", 6.0, 3.6)
    t = head(ox + 24, oy - 12, 1.0, -0.35)
    for y in (0, 1):
        chain(f, ((ox + 18 + 4 * y, oy + 0 + 3 * y, 0), (ox + 12 + 8 * y, oy + 15 + 3 * y, 0), (ox + 2 + 12 * y, oy + 30 + 2 * y, 0)), 5.0, 4.0, "ear", 4.0, step=5.0)
    for a, b in (((-36, 32), (-46, 48)), ((-34, 24), (-52, 34))):
        chain(f, ((ox - 24, oy + 20, 0), (ox + a[0], oy + a[1], 0), (ox + b[0], oy + b[1], 0)), 6.0, 4.4, "hind leg", 5.0, step=5.0)
    for x in (6, 13):
        chain(f, ((ox + x, oy - 14, 0), (ox + x - 4, oy - 25, 0)), 4.0, 3.4, "front leg", 4.0, step=4.6)
    tail(ox - 23, oy + 32)
    bar(f, at(ox - 40, oy - 44), at(ox + 44, oy - 44), 3.6, 9.0, "ground", 7.0)
    # flop
    ox, oy = -60.0, -78.0
    shape(f, ((-34, -10), (-36, 4), (-22, 14), (0, 13), (18, 8), (22, -4), (16, -13), (-16, -14)), ox, oy, 1.0, "rabbit", 6.0, 3.8)
    t = head(ox + 32, oy - 2, 1.0, -0.15)
    for d in (0, 1):
        chain(f, ((ox + 25, oy + 8 + 2 * d, 0), (ox + 14 + 6 * d, oy + 21 + 4 * d, 0), (ox - 4 + 8 * d, oy + 25 + 8 * d, 0)), 5.0, 4.0, "ear", 4.0, step=5.0)
    chain(f, ((ox - 32, oy - 12, 4), (ox - 46, oy - 16, 4), (ox - 60, oy - 15, 4)), 6.0, 5.0, "hind leg", 5.0, step=5.2)
    chain(f, ((ox - 32, oy - 4, 0), (ox - 48, oy - 6, 0), (ox - 60, oy - 4, 0)), 6.0, 5.0, "hind leg", 5.0, step=5.2)
    chain(f, ((ox + 14, oy - 16, 4), (ox + 30, oy - 20, 4), (ox + 40, oy - 20, 4)), 4.6, 4.0, "front leg", 4.0, step=5.0)
    tail(ox - 41, oy + 7)
    # ball
    ox, oy = 63.0, -68.0
    n = 18
    shape(f, [(29 * math.cos(TAU * i / n) - 4, max(-17.0, 23 * math.sin(TAU * i / n))) for i in range(n)], ox, oy, 1.0, "rabbit", 7.0, 3.8)
    t = head(ox + 29, oy - 4)
    for z, y in ((13.0, 2), (4.0, 13)):
        chain(f, ((ox + 22, oy + 5 + y * 0.4, z), (ox + 10, oy + 12 + y, z + 3), (ox - 8, oy + 13 + y, z + 3)), 5.4, 4.6, "ear", 4.0, step=5.0)
    bar(f, at(ox + 10, oy - 21), at(ox + 30, oy - 21), 4.4, 6.0, "paw", 5.0)
    bar(f, at(ox - 24, oy - 21), at(ox - 2, oy - 21), 5.0, 6.0, "long foot", 5.4)
    tail(ox - 38, oy - 8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhatRabbitsSay": (what_rabbits_say, "Four rabbits and their moods: standing up to look, leaping for joy, flopped on its side and hunched with its ears flat.", "Rabbits say very little, all of it with the ears. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
