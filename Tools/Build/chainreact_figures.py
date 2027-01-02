#!/usr/bin/env python3
"""A chain reaction: one small ball splits a nucleus, and what flies out splits two more."""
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




def one_is_enough(seed=0):
    """A chain reaction, read from left to right: one small ball flies at a big cluster of balls, the cluster comes apart
    into two halves, and three small balls fly out; two of them find a cluster of their own, and each of those comes
    apart in turn and sends out more."""
    f = Figure()
    def ball(x, y, r, part, z=0.0):
        orb(f, x, y, z, r, part)
    def cluster(x, y, k, part, n=13):
        ball(x, y, 6.2 * k, part)
        for i in range(n):
            z = 1.0 - (2.0 * i + 1.0) / n
            a = 2.39996 * i
            r = math.sqrt(1 - z * z)
            ball(x + 11.4 * k * r * math.cos(a), y + 11.4 * k * r * math.sin(a), 6.0 * k, part, 11.4 * k * z)
    def flight(p, q, part="flight"):
        A, B = at(*p), at(*q)
        L = float(np.linalg.norm(B - A))
        e = W.unit(B - A)
        n = max(1, round(L / 8.0))
        for i in range(n):
            f.plate(A + e * L * (i + 0.5) / n, NEAR, e, (3.0, 3.0, 5.0), part)
    def way(x, y, a, L):
        """An arrow a flying ball follows: a short shaft and a broad head."""
        d = at(math.cos(a), math.sin(a))
        e = at(-math.sin(a), math.cos(a))
        p = at(x, y)
        bar(f, p, p + d * L, 3.4, 3.0, "way", 5.0)
        for s in (-1.0, 1.0):
            f.plate(p + d * L + e * 3.0 * s, NEAR, W.unit(d - e * s), (3.4, 3.0, 9.6), "way")
    def splitting(x, y, a, k):
        """A cluster coming apart: two halves with a clear gap between them."""
        for s in (-1.0, 1.0):
            cluster(x - 13.6 * k * s * math.sin(a), y + 13.6 * k * s * math.cos(a), 0.80 * k, "half", 9)
    ball(-98.0, 0.0, 5.4, "neutron")
    way(-90.0, 0.0, 0.0, 14.0)
    splitting(-52.0, 0.0, 0.0, 1.12)
    for s in (-1.0, 0.0, 1.0):                                            # three small ones fly out
        a = 0.62 * s
        x, y = -52.0 + 42.0 * math.cos(a) + (2.0 if s else 26.0), 42.0 * math.sin(a)
        ball(x + 6.0 * abs(s), y, 5.4, "neutron")
        way(x + 6.0 * abs(s) + 8.0 * math.cos(a), y + 8.0 * math.sin(a), a, 13.0 if s else 10.0)
        if s:                                                             # and two of them find another
            X, Y = 40.0, 56.0 * s
            splitting(X, Y, a, 1.0)
            for g in (-0.8, 0.0, 0.8):
                b = a * 0.5 + g
                ball(X + 37.0 * math.cos(b), Y + 37.0 * math.sin(b), 5.4, "neutron")
                way(X + 45.0 * math.cos(b), Y + 45.0 * math.sin(b), b, 9.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneIsEnough": (one_is_enough, "A chain reaction: one small ball splits a nucleus, and what flies out splits two more.", "One, then three, then nine, then there is no more counting. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
