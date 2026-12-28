#!/usr/bin/env python3
"""A planet's oval road with its sun to one side, and two slices of it, one fat, one thin, the same size."""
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




def equal_slices(seed=0):
    """How a planet goes round its sun: a long oval road, the sun not in the middle but well over to the left; two slices
    of the oval filled in, both with their point at the sun: on the left a short fat one, on the right a long thin one,
    the same size; the planet on the road, and arrows on it, a long one near the sun and a short one far away."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 9, n, a, tuple(0.88 * v for v in s), part)
    A, B = 92.0, 66.0
    c = math.sqrt(A * A - B * B)
    S = (-c, 0.0)
    n = 74
    def road(t):
        return A * math.cos(t), B * math.sin(t)
    for i in range(n):
        x0, y0 = road(TAU * i / n)
        x1, y1 = road(TAU * (i + 1) / n)
        f.plate(at((x0 + x1) / 2, (y0 + y1) / 2), NEAR, W.unit(at(x1 - x0, y1 - y0)), (4.4, 4.4, math.hypot(x1 - x0, y1 - y0) * 0.92), "road")
    orb(f, S[0], S[1], 0.0, 7.0, "sun")
    for i in range(12):
        a = TAU * i / 12
        d = at(math.cos(a), math.sin(a))
        f.plate(at(*S) + d * 12.4, NEAR, d, (2.6, 2.8, 5.0), "ray")
    def area(t0, t1):
        g, s = 60, 0.0
        for i in range(g):
            x0, y0 = road(t0 + (t1 - t0) * i / g)
            x1, y1 = road(t0 + (t1 - t0) * (i + 1) / g)
            s += 0.5 * abs((x0 - S[0]) * (y1 - S[1]) - (x1 - S[0]) * (y0 - S[1]))
        return s
    far = (-0.20, 0.20)
    want, h = area(*far), 0.2
    while area(math.pi - h, math.pi + h) < want:
        h += 0.01
    for t0, t1 in (far, (math.pi - h, math.pi + h)):                      # the two slices
        edge = [road(t0 + (t1 - t0) * i / 40.0) for i in range(41)]
        poly = [S] + edge
        st = 5.0
        for i in range(-22, 23):
            for j in range(-16, 17):
                x, y = st * i, st * j
                ok = False
                for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
                    if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                        ok = not ok
                if ok and math.hypot(x - S[0], y - S[1]) > 16.5 and (x / (A - 5.0)) ** 2 + (y / (B - 5.0)) ** 2 < 1.0:
                    f.plate(at(x, y, -2.0), NEAR, UP, (st * 0.94, 3.0, st * 0.94), "slice")
        for p in (edge[0], edge[-1]):
            a, b = at(*S), at(*p)
            d = W.unit(b - a)
            bar(f, a + d * 16.0, b - d * 4.0, 3.0, 5.0, "slice's edge", 6.0)
    x, y = road(0.36)
    orb(f, x, y, 4.0, 7.4, "planet")
    for t0, t1, k in ((math.pi - 0.62, math.pi + 0.62, 1.0), (-0.30, 0.13, 1.0)):   # how far it goes in one month, here and there
        pts = [(1.13 * road(t0 + (t1 - t0) * i / 8.0)[0], 1.13 * road(t0 + (t1 - t0) * i / 8.0)[1], 0.0) for i in range(9)]
        chain(f, pts, 4.4, 4.4, "how fast", 3.4, step=6.0)
        d = W.unit(at(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]))
        e = W.unit(np.cross(d, NEAR))
        for i in range(3):
            f.plate(at(*pts[-1]) + d * (1.6 + 3.6 * i), NEAR, e, (3.3, 4.0, 15.0 - 5.0 * i), "how fast")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EqualSlices": (equal_slices, "A planet's oval road with its sun to one side, and two slices of it, one fat, one thin, the same size.", "Quick when it is close, slow when it is far, and never late. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
