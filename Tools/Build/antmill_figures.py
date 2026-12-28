#!/usr/bin/env python3
"""An ant mill: rings of ants, each following the one in front, going round for ever."""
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


def follows_the_one_in_front(seed=0):
    """An ant mill, seen from above: three rings of ants one inside the other, every ant with its head at the tail of
    the one in front, all walking the same way round and round for ever; the middle empty; one lost ant coming in
    from the side to join."""
    f = Figure()
    def ant(X, Y, a, k):
        c, s = math.cos(a), math.sin(a)
        d, o = at(c, s), at(-s, c)
        p = at(X, Y)
        for u, w, l in ((-10.6, 5.0, 3.0), (-7.4, 7.0, 3.0), (-4.2, 5.6, 3.0), (-1.2, 2.4, 2.4), (1.6, 3.8, 2.8), (4.6, 3.8, 2.8), (8.2, 6.4, 3.6), (11.6, 4.2, 2.6)):
            f.plate(p + d * u * k, NEAR, d, (w * k, 5.0 * k, l * k), "ant")
        for g in (-1.0, 1.0):
            for u, v in ((4.4, 0.75), (2.4, 0.0), (0.4, -0.8)):
                A = p + d * u * k + o * g * 2.6 * k
                B = A + W.unit(o * g + 0.8 * v * d) * 6.4 * k
                C = B + W.unit(0.7 * o * g + 1.5 * v * d - 0.15 * d) * 5.4 * k
                for q, r in ((A, B), (B, C)):
                    f.plate((q + r) / 2, NEAR, W.unit(r - q), (1.5 * k, 1.8, float(np.linalg.norm(r - q)) * 0.9), "ant leg")
            A = p + d * 12.6 * k + o * g * 1.8 * k
            B = A + W.unit(0.7 * o * g + 0.8 * d) * 5.4 * k
            f.plate((A + B) / 2, NEAR, W.unit(B - A), (1.4 * k, 1.8, 5.0 * k), "ant feeler")
    for R, n, k, t0 in ((34.0, 6, 1.12, 0.0), (64.0, 11, 1.18, 0.3), (95.0, 15, 1.28, 0.1)):
        for i in range(n):
            t = t0 + TAU * i / n
            if R > 90.0 and i == 4:
                continue
            ant(R * math.cos(t), R * math.sin(t), t + 0.5 * math.pi, k)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FollowsTheOneInFront": (follows_the_one_in_front, "An ant mill: rings of ants, each following the one in front, going round for ever.", "Every one of them is sure that somebody knows the way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
