#!/usr/bin/env python3
"""A goose on her nest rolling a lost egg back with her bill."""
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


def even_if_it_isnt(seed=0):
    """A goose rolling an egg home: the goose sits on her nest at the right, neck stretched out along the ground to the
    left and bent down, the underside of her bill hooked over a lone egg, drawing it in; two eggs show at the edge
    of the nest."""
    f = Figure()
    body = ((-10, 8), (-2, 24), (14, 34), (36, 36), (60, 30), (84, 22), (98, 24), (90, 10), (72, -4), (50, -12), (20, -14), (0, -8))
    shape(f, body, 6.0, -24.0, 1.0, "goose", 13.0, 4.4)
    for j in range(4):
        chain(f, ((26 + 3 * j, 4 - 7 * j, 17), (54 + 3 * j, 0 - 7 * j, 17), (92 - 6 * j, -4 - 6 * j, 9)), 6.0, 4.0, "wing", 3.4, step=6.6)
    chain(f, ((12, -18, 0), (-2, -20, 0), (-18, -22, 0), (-34, -18, 0), (-48, -14, 0)), 20.0, 11.0, "neck", 12.0, step=4.4)
    head = ((12, -8), (14, 4), (6, 12), (-6, 13), (-15, 7), (-20, -3), (-27, -16), (-29, -26), (-22, -28), (-14, -18), (-8, -9), (0, -9))
    shape(f, head, -56.0, -13.0, 1.0, "head", 6.0, 3.6, holes=((-6, 5, 3.8),))
    f.plate(at(-61.6, -7.6, 4.0), NEAR, UP, (2.8, 2.8, 2.8), "eye")
    def egg(X, Y, k, a):
        pts = []
        for m in range(16):
            b = TAU * m / 16
            u, v = 17.0 * math.cos(b), (12.4 - 2.4 * math.cos(b)) * math.sin(b)
            pts.append((k * (u * math.cos(a) - v * math.sin(a)), k * (u * math.sin(a) + v * math.cos(a))))
        shape(f, tuple(pts), X, Y, 1.0, "egg", 12.0, 3.8)
    egg(-60.0, -47.0, 1.0, 0.15)
    rng = np.random.default_rng(3)
    for j in range(3):                                                    # the nest: a heaped ring of straw
        for i in range(34):
            a = TAU * (i + 0.5 * (j % 2)) / 34
            r = 1.0 - 0.10 * j
            p = at(52.0 + 50.0 * r * math.cos(a), -53.0 + 7.0 * j, 30.0 * r * math.sin(a))
            t = W.unit(at(-50.0 * math.sin(a), 0.0, 30.0 * math.cos(a)) + UP * 14.0 * float(rng.normal()))
            f.plate(p, W.unit(at(math.cos(a), 0.3, math.sin(a))), t, (3.4, 3.4, 14.0), "nest")
    for m in range(27):
        f.plate(at(-98.0 + 7.5 * m, -62.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (66.0, 5.0, 6.9), "ground")
    for x in (-94.0, -86.0, -30.0, -22.0, -14.0):
        for g in (-0.4, 0.0, 0.4):
            f.plate(at(x + 4.0 * g, -52.0, -14.0), NEAR, W.unit(at(g, 1.0)), (2.6, 2.4, 16.0), "grass")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EvenIfItIsnt": (even_if_it_isnt, "A goose on her nest rolling a lost egg back with her bill.", "She will finish the movement even if you take the egg away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
