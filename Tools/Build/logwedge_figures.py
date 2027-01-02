#!/usr/bin/env python3
"""A length of tree trunk with a wedge cut out of it: year rings on the top, the same rings as lines down the cut, bark outside."""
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




def bark_to_core(seed=0):
    """A short length of tree trunk standing up with a quarter cut out of it, as in a schoolbook: on the top the year rings
    round a small dark core, on the two cut walls the same rings running straight down as lines, thick rough bark outside
    and a stub of one branch."""
    f = Figure()
    e = 0.42                                                              # how far the top is tipped to you
    R = 50.0

    def ring(a, r, y):                                                    # a point on the round, seen a little from above
        return at(r * math.sin(a), y + e * -r * math.cos(a) * 1.0, r * math.cos(a) * 0.9 - 18.0)
    lo, hi = -math.pi * 0.21, math.pi * 0.21                             # the piece that is cut away faces you
    top, low = 78.0, -106.0
    for r, w, part in ((50, 7.0, "bark"), (40, 3.0, "wood"), (32, 3.0, "wood"), (24, 3.0, "wood"), (16, 3.0, "wood"), (9, 3.0, "wood")):
        n = max(8, round((TAU - (hi - lo)) * r * 0.8 / 6.6))
        for i in range(n):
            a, b = hi + (TAU - hi + lo) * i / n, hi + (TAU - hi + lo) * (i + 1) / n
            p, q = ring(a, r, top), ring(b, r, top)
            f.plate((p + q) / 2, W.unit(UP + NEAR * 0.5), W.unit(q - p), (w, 4.0, float(np.linalg.norm(q - p)) * 0.92), part)
    for r, w, part in ((50, 7.0, "bark"), (40, 3.0, "wood"), (32, 3.0, "wood"), (24, 3.0, "wood"), (16, 3.0, "wood"), (9, 3.0, "wood")):
        for a in (lo, hi):                                                # the cut walls
            p = ring(a, r, top)
            bar(f, p - UP * 6, p - UP * 178, w, 4.0, part, 6.6)
    n = 9
    for i in range(1, n):                                                 # bark down the sides
        for s in (-1.0, 1.0):
            a = s * (hi + (math.pi * 0.56 - hi) * i / (n - 1))
            p = ring(a, R + 1, top)
            for k in range(13):
                f.plate(p - UP * (9 + 13.4 * k + 5 * (i % 2)), W.unit(RIGHT * math.sin(a) + NEAR * (0.4 + math.cos(a))), UP, (6.4, 4.0, 11.0), "bark")
    chain(f, [(0, top + 0.5 - 6 * k, -18) for k in range(30)], 6.0, 6.0, "core", 6.0, step=6.4)
    for s0, y0 in ((1.0, 34.0),):                                         # a stub of a branch
        for k in range(8):
            a = TAU * k / 8
            o = at(s0 * 54, y0 + 9 * math.cos(a), 9 * math.sin(a) - 18)
            bar(f, o, o + at(26, 20), 6.0, 4.0, "branch", 6.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BarkToCore": (bark_to_core, "A length of tree trunk with a wedge cut out of it: year rings on the top, the same rings as lines down the cut, bark outside.", "Every line is one summer. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
