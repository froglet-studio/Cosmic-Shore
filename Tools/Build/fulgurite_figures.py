#!/usr/bin/env python3
"""Lightning striking a dune and leaving a root of glass in the sand."""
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


def where_it_went_in(seed=0):
    """Lightning making glass in the sand: a jagged bolt comes down from a cloud to the crest of a dune; the dune is cut
    open under it, and from the very point it struck a hollow branching tube of rough glass goes down into the sand
    like a root."""
    f = Figure()
    for x, y, r in ((-34.0, 98.0, 13.0), (-14.0, 105.0, 16.0), (8.0, 102.0, 15.0), (28.0, 98.0, 12.0)):
        orb(f, x, y, -4.0, r, "cloud", 6.0)
    bolt = ((4, 88), (-16, 62), (0, 58), (-20, 32), (-4, 28), (-16, 6))
    for a, b in zip(bolt, bolt[1:]):
        bar(f, at(*a), at(*b), 9.0, 7.0, "lightning", 6.0)
    def top(x):
        return 2.0 - 0.0062 * (x + 16.0) ** 2 if x < -16.0 else 2.0 - 0.0088 * (x + 16.0) ** 2 * (1.0 if x < 36 else (52.0 / (x + 16.0)) ** 1.0)
    trunk = [((-16, 0), (-10, -20), (-18, -40), (-10, -62), (-14, -84)), ((-10, -20), (8, -32), (20, -48), (36, -58)), ((-18, -40), (-34, -50), (-42, -68)), ((20, -48), (18, -66), (26, -80)), ((-10, -62), (4, -74), (6, -90))]
    def near(x, y):
        best = 1e9
        for t in trunk:
            for a, b in zip(t, t[1:]):
                a, b, p = np.array(a, float), np.array(b, float), np.array((x, y))
                q = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1)
                best = min(best, float(np.linalg.norm(p - a - q * (b - a))))
        return best
    for i in range(24):                                                   # the sand, open round the glass
        x = -90.0 + 7.6 * i
        f.plate(at(x, top(x) - 1.0, 0.0), W.unit(at(-(top(x + 1) - top(x)), 1.0)), W.unit(at(1.0, top(x + 1) - top(x))), (30.0, 4.4, 7.6), "dune")
        y = top(x) - 9.0
        while y > -96.0:
            if near(x, y) > 11.5:
                f.plate(at(x, y), NEAR, UP, (6.9, 13.0, 6.9), "sand")
            y -= 7.6
    for n, t in enumerate(trunk):
        w = (9.0, 7.0, 6.4, 5.4, 5.4)[n]
        for a, b in zip(t, t[1:]):
            A, B = at(*a), at(*b)
            d = W.unit(B - A)
            o = W.unit(np.cross(d, NEAR))
            l = float(np.linalg.norm(B - A))
            k = max(1, round(l / 5.0))
            for i in range(k):
                for h in (-1.0, 1.0):
                    f.plate(A + d * l * (i + 0.5) / k + o * h * (0.36 * w + 0.9 * (i % 2)), W.unit(NEAR + 0.6 * h * o), d, (0.62 * w, 3.0, l / k * 0.9), "glass")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhereItWentIn": (where_it_went_in, "Lightning striking a dune and leaving a root of glass in the sand.", "It was there for no time at all, and left this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
