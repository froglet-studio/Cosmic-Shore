#!/usr/bin/env python3
"""A lizard on hot sand."""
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


def hot_sand():
    """A desert lizard on sand too hot to stand on, in two pictures one over the other, a sun with rays above: first it stands with its left front foot and right back foot held up high and the other two down, tail lifted; then the other two are up and those are down."""
    f = Figure()
    S = at(86.0, 100.0)
    orb(f, 86.0, 100.0, 0.0, 13.0, "sun", 4.0)
    for m in range(12):
        u = at(math.cos(TAU * m / 12), math.sin(TAU * m / 12))
        f.plate(S + u * 24.0, NEAR, u, (4.0, 4.0, 12.0), "ray")
    for y0, swap in ((27.0, False), (-70.0, True)):
        for i in range(13):
            f.plate(at(-84.0 + 14.0 * i, y0 - 6.0 + 2.4 * math.sin(1.1 * i + (2.0 if swap else 0.0))), NEAR, UP, (13.4, 46.0, 9.0), "sand")
        B = at(-8.0, y0 + 28.0)
        for x, lo, hi in ((-32.0, 3.0, 11.0), (-26.0, 0.0, 14.0), (-20.0, -2.0, 16.0), (-14.0, -3.0, 17.0), (-8.0, -3.0, 18.0), (-2.0, -3.0, 18.0), (4.0, -3.0, 18.0), (10.0, -2.0, 18.0), (16.0, 0.0, 18.0), (22.0, 3.0, 18.0)):
            f.plate(B + at(x, (lo + hi) / 2), NEAR, UP, (5.7, 0.8 * (hi - lo), hi - lo), "lizard")
        for x, lo, hi in ((28.0, 5.0, 23.0), (34.0, 7.0, 25.0), (40.0, 9.0, 24.0), (46.0, 11.0, 21.0), (52.0, 13.0, 18.0)):
            f.plate(B + at(x, (lo + hi) / 2), NEAR, UP, (5.7, 15.0 - 0.2 * (x - 28.0), hi - lo), "head")
        f.plate(B + at(37.0, 20.0, 8.0), NEAR, UP, (4.0, 3.0, 4.0), "eye")
        chain(f, ((-41.0, y0 + 36.0), (-58.0, y0 + 40.0), (-76.0, y0 + 48.0), (-88.0, y0 + 58.0)), 7.0, 2.4, "tail", 6.0, step=7.0)
        for x, near, up in ((11.0, True, not swap), (17.0, False, swap), (-27.0, True, swap), (-21.0, False, not swap)):
            z = 10.0 if near else -10.0
            g = 1.0 if x > 0 else -1.0
            if up:                                                       # held up, elbow out, toes spread
                chain(f, ((x - 8.0, y0 + 27.0), (x - 8.0 + 14.0 * g, y0 + 19.0), (x - 8.0 + 31.0 * g, y0 + 23.0)), 5.4, 4.0, "leg", 4.4, step=6.0, z=z)
                for b in (-0.55, 0.0, 0.55):
                    u = at(g * math.cos(0.35 + b), math.sin(0.35 + b))
                    f.plate(at(x - 8.0 + 33.0 * g, y0 + 24.0, z) + u * 5.6, NEAR, u, (2.2, 2.2, 8.0), "toe")
            else:
                chain(f, ((x - 8.0, y0 + 27.0), (x - 8.0 + 7.0 * g, y0 + 15.0), (x - 8.0 + 3.0 * g, y0 + 1.0)), 5.0, 3.6, "leg", 4.4, step=6.0, z=z)
                f.plate(at(x - 4.0 + 3.0 * g, y0 + 0.4, z), UP, RIGHT, (6.0, 2.4, 10.0), "toe")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoAtATime": (hot_sand, "A desert lizard under the sun, lifting two feet off the hot sand and then the other two.", "The floor is far too hot to stand on, so it does not. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
