#!/usr/bin/env python3
"""A cloud of starlings turning away from a falcon at dusk."""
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


def nobody_is_leading(seed=0):
    """A murmuration: hundreds of starlings, each a small bent V, drawn out into one great twisting cloud with two swelling
    ends and a thin waist, a falcon stooping at it and the cloud folding away from it; bare trees underneath."""
    f = Figure()
    C = ((-92.0, 34.0, 13.0), (-76.0, 50.0, 27.0), (-52.0, 56.0, 34.0), (-28.0, 40.0, 25.0), (-6.0, 20.0, 15.0), (16.0, 12.0, 15.0), (36.0, 24.0, 26.0), (54.0, 46.0, 34.0), (68.0, 70.0, 28.0), (74.0, 92.0, 15.0))
    def field(x, y):
        best, way = -9.0, None
        for (x0, y0, r0), (x1, y1, r1) in zip(C, C[1:]):
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)))
            r = r0 + (r1 - r0) * q
            d = 1.0 - math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)) / r
            if d > best:
                best, way = d, (x1 - x0, y1 - y0)
        return best, way
    rng = np.random.default_rng(11)
    birds = []
    falcon = (0.0, 84.0)
    for _ in range(9000):
        x, y = rng.uniform(-110, 100), rng.uniform(-10, 115)
        d, way = field(x, y)
        if d < 0.0 or math.hypot(x - falcon[0], y - falcon[1]) < 41.0:
            continue
        gap = 9.4 - 2.8 * min(1.0, 2.2 * d)                               # thick in the middle, loose at the hem
        if any((x - u) ** 2 + (y - v) ** 2 < gap * gap for u, v in birds):
            continue
        birds.append((x, y))
        t = math.atan2(way[1], way[0]) + rng.uniform(-0.25, 0.25)
        z = 17.0 * math.sqrt(max(0.0, d)) * rng.uniform(-1.0, 1.0)
        u, v = at(math.cos(t), math.sin(t)), at(-math.sin(t), math.cos(t))
        for g in (-1.0, 1.0):
            e = W.unit(v * g - u * 0.45)
            f.plate(at(x, y, z) + v * (0.7 * g) + e * 2.6, NEAR, e, (1.9, 2.0, 4.4), "starling")
    # the falcon, folded like an anchor, coming down on the waist
    a = math.radians(-104.0)
    u, v = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
    o = at(*falcon)
    half = ((22.0, 0.0), (20.0, 3.6), (14.0, 5.0), (9.0, 8.0), (15.0, 19.0), (13.0, 29.0), (2.0, 36.0), (-24.0, 45.0), (-8.0, 30.0), (-3.0, 19.0), (-5.0, 8.0), (-14.0, 5.0), (-34.0, 7.5))
    edge = list(half) + [(l, -w) for l, w in reversed(half[1:])]
    shape(f, [(l * math.cos(a) - w * math.sin(a), l * math.sin(a) + w * math.cos(a)) for l, w in edge], *falcon, 0.9, "falcon", 4.0, 3.2)
    # the trees they will sleep in
    for m in range(26):
        f.plate(at(-90.0 + 7.2 * m, -104.0 + 2.0 * math.sin(0.5 * m), 0.0), UP, RIGHT, (26.0, 5.0, 6.8), "ground")
    def tree(x, y, a, l, w, deep):
        d = at(math.cos(a), math.sin(a))
        chain(f, ((x, y), (x + l * math.cos(a), y + l * math.sin(a))), w, 0.72 * w, "tree", 0.9 * w, step=5.4)
        if deep:
            for g, k in ((0.42, 0.74), (-0.36, 0.8)):
                tree(x + l * math.cos(a), y + l * math.sin(a), a + g, l * k, 0.68 * w, deep - 1)
    tree(-46.0, -101.0, 1.62, 28.0, 7.0, 4)
    tree(8.0, -102.0, 1.5, 31.0, 7.6, 4)
    tree(60.0, -101.0, 1.6, 26.0, 6.6, 4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyIsLeading": (nobody_is_leading, "A cloud of starlings turning away from a falcon at dusk.", "Each one minds only its nearest seven. The falcon cannot find anybody in it to chase. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
