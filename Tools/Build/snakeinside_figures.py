#!/usr/bin/env python3
"""What is inside a snake seen from above: a heart, one very long lung, and a stomach with a whole mouse in it."""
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




def one_lung_is_enough(seed=0):
    """What is inside a snake, seen from above and lying in three wide bends, head at the top: the skin as two bright edges;
    inside, one after another down its length, a windpipe, a heart, one very long narrow lung, and a stomach with a whole
    mouse in it, then a gut to the tail; a forked tongue out in front."""
    f = Figure()
    M = 60
    line = []
    for i in range(M + 1):
        q = i / M
        line.append((48.0 * math.sin(TAU * 1.06 * q + 0.2) * min(1.0, 0.25 + 3 * q), 92 - 190 * q))
    S = [0.0]
    for (a, b), (c, d) in zip(line, line[1:]):
        S.append(S[-1] + math.hypot(c - a, d - b))
    T = S[-1]

    def spot(s, side=0.0):
        k = 0
        while k < M - 1 and S[k + 1] < s:
            k += 1
        t = (s - S[k]) / (S[k + 1] - S[k])
        (a, b), (c, d) = line[k], line[k + 1]
        L = math.hypot(c - a, d - b)
        return (a + (c - a) * t - side * (d - b) / L, b + (d - b) * t + side * (c - a) / L)

    def wide(q):
        w = 18.0 if q < 0.72 else 18.0 * max(0.12, 1 - (q - 0.72) / 0.29)
        if q < 0.07:
            w = 9.0 + 9.0 * q / 0.07
        return w + 7.0 * math.exp(-((q - 0.585) / 0.055) ** 2)
    n = round(T / 5.8)
    for s in (-1.0, 1.0):
        P = [spot(T * i / n, s * wide(i / n)) for i in range(n + 1)]
        for (a, b), (c, d) in zip(P, P[1:]):
            L = math.hypot(c - a, d - b)
            f.plate(at((a + c) / 2, (b + d) / 2), NEAR, W.unit(at(c - a, d - b)), (4.4, 9.0, L * 0.94), "skin")
    # the head
    hx, hy = line[0]
    a, b = line[1]
    d = math.atan2(hy - b, hx - a)
    u, v, o = at(math.cos(d), math.sin(d)), at(-math.sin(d), math.cos(d)), at(hx, hy)
    head = [(0, 9), (6, 15), (15, 14), (25, 7), (27, 0), (25, -7), (15, -14), (6, -15), (0, -9)]
    for (x0, y0), (x1, y1) in zip(head, head[1:]):
        p, q = o + u * x0 + v * y0, o + u * x1 + v * y1
        bar(f, p, q, 4.4, 9.0, "head", 5.4)
    for s in (-1.0, 1.0):
        f.plate(o + u * 13 + v * s * 6 + NEAR * 3, NEAR, u, (4.0, 4.0, 4.6), "eye")
        bar(f, o + u * 36, o + u * 45 + v * s * 6, 1.8, 2.0, "tongue", 4.6)
    bar(f, o + u * 27, o + u * 36, 2.0, 2.0, "tongue", 4.6)

    def run(q0, q1, side, w, part, thick=4.0, step=4.8, edge=False):
        k = max(2, round(T * (q1 - q0) / step))
        P = [spot(T * (q0 + (q1 - q0) * i / k), side(i / k) if callable(side) else side) for i in range(k + 1)]
        for (a, b), (c, d) in zip(P, P[1:]):
            L = math.hypot(c - a, d - b)
            f.plate(at((a + c) / 2, (b + d) / 2, 2), NEAR, W.unit(at(c - a, d - b)), (w, thick, L * 0.9), part)
    run(0.03, 0.17, 3.0, 2.6, "windpipe")
    run(0.185, 0.235, -7.0, 9.0, "heart", 7.0)
    for s in (-1.0, 1.0):
        run(0.17, 0.47, lambda q, s=s: 2.0 * min(1, 6 * q) + s * 7.0 * math.sin(math.pi * min(1.0, max(0.05, q))) ** 0.5, 2.4, "one long lung")
    # the mouse in the stomach, head first
    for side in (-8.0, -4.0, 0.0, 4.0, 8.0):
        c = 0.045 * math.sqrt(1 - (side / 10.0) ** 2)
        run(0.592 - c, 0.592 + c, side, 3.7, "mouse", 7.0, 4.0)
    run(0.635, 0.70, lambda q: 3.0 * math.sin(6 * q), 2.2, "mouse's tail")
    run(0.71, 0.86, lambda q: 2.6 * math.sin(20 * q), 3.0, "gut")
    lit(f, clear=6.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneLungIsEnough": (one_lung_is_enough, "What is inside a snake seen from above: a heart, one very long lung, and a stomach with a whole mouse in it.", "It eats first and makes room afterwards. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
