#!/usr/bin/env python3
"""A drop of water rolling down the knobbed skin of a lotus leaf, taking the dirt with it."""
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




def washes_itself(seed=0):
    """Why a lotus leaf is never dirty, very large and from the side: the skin of the leaf sloping down to the right, set
    all over with small round knobs; a drop of water, almost a perfect ball, resting only on the tips of them and
    rolling down; specks of dirt lie on the knobs below it, more are stuck round the drop, and behind it, up the slope,
    the knobs are clean."""
    f = Figure()
    a = -0.21
    d, o = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
    c = at(0.0, -52.0)
    for i in range(27):                                                   # the skin, three deep
        for j in range(3):
            for z in (-14.0, 0.0, 14.0):
                f.plate(c + d * (7.4 * (i - 13)) - o * (6.6 * j) + NEAR * z, NEAR if z > 10 else o, d, (6.0, 13.0 if z <= 10 else 3.4, 7.0), "leaf")
    for i in range(13):                                                   # its knobs
        p = c + d * (15.2 * (i - 6)) + o * 4.0
        for h, w in ((3.0, 9.4), (8.4, 8.0), (13.4, 5.6)):
            f.plate(p + o * h + NEAR * 8.0, NEAR, o, (w, 9.0, 4.8), "knob")
    r = 41.0
    q = c - d * 14.0 + o * (18.0 + r + 2.6)
    n = 13
    for i in range(n):                                                    # the drop: an open ball of tiles
        t = math.pi * (i + 0.5) / n
        m = max(5, round(TAU * r * math.sin(t) / 9.0))
        for j in range(m):
            p = TAU * (j + 0.5 * (i % 2)) / m
            u = at(math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p))
            f.plate(q + u * r, u, at(-math.sin(p), 0.0, math.cos(p)), (7.6, 2.6, TAU * r * math.sin(t) / m * 0.88), "drop")
    def speck(p, k, part):
        f.plate(p, NEAR, W.unit(at(math.cos(2.1 * k), math.sin(2.1 * k))), (5.4, 6.0, 7.4), part)
        f.plate(p + at(4.0 * math.cos(1.7 * k), 4.0 * math.sin(1.7 * k), 2.0), NEAR, W.unit(at(math.cos(3.3 * k), math.sin(3.3 * k))), (4.4, 5.0, 5.0), part)
    for k in range(4):                                                    # dirt still to come
        speck(c + d * (47.0 + 14.6 * k) + o * (24.0 + 2.0 * (k % 2)) + NEAR * 8.0, k, "dirt")
    for k, b in enumerate((-1.25, -0.72, -0.2, 0.4, 1.0, 1.7, 2.5)):      # and dirt it has picked up
        speck(q + at(math.cos(b), math.sin(b)) * (r + 5.0) + NEAR * 6.0, k + 5, "dirt taken")
    A = q + o * (r + 18.0)                                                # which way it goes
    for i in range(7):
        t = 0.62 - 1.24 * i / 6.0
        u = o * math.cos(t) - d * math.sin(t)
        e = o * math.sin(t) + d * math.cos(t)
        f.plate(q + u * (r + 17.0), NEAR, e, (4.0, 3.4, 8.0), "rolling")
    t = -0.72
    u, e = o * math.cos(t) - d * math.sin(t), o * math.sin(t) + d * math.cos(t)
    for g in (-1.0, 1.0):
        f.plate(q + u * (r + 17.0 + 5.0 * g), NEAR, W.unit(e - u * g), (4.0, 3.4, 13.0), "rolling")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WashesItself": (washes_itself, "A drop of water rolling down the knobbed skin of a lotus leaf, taking the dirt with it.", "Too rough to get wet, so it is always clean. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
