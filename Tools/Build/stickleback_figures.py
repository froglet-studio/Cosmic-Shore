#!/usr/bin/env python3
"""A stickleback showing his tunnel of a nest to a female full of eggs."""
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


def he_built_it_himself(seed=0):
    """A stickleback at his nest: on the sand among water weed a low tunnel glued together from bits of plant, open at
    both ends; at the left the male, side on and head down, three spines up on his back, fanning at the door; at the
    right the female coming, fat with eggs; and inside the tunnel a heap of eggs."""
    f = Figure()
    fish = ((-52, 0), (-44, 7), (-30, 13), (-12, 15), (8, 13), (26, 8), (40, 3), (56, 14), (61, 12), (57, 0), (61, -12), (56, -14), (40, -3), (26, -6), (8, -11), (-12, -14), (-30, -12), (-44, -5))
    fat = ((-52, 0), (-44, 8), (-30, 14), (-12, 16), (8, 14), (26, 8), (40, 3), (56, 14), (61, 12), (57, 0), (61, -12), (56, -14), (40, -3), (28, -9), (14, -22), (-4, -28), (-22, -24), (-36, -13), (-46, -6))
    def stick(X, Y, a, g, side, part):
        c, s = math.cos(a), math.sin(a)
        def q(x, y):
            return (x * c - y * s, x * s + y * c)
        shape(f, tuple(q(x, y) for x, y in side), X, Y, 0.74, part, 6.0, 3.7, ((*q(-33, 3), 7.0),), g)
        e = q(-33.0, 3.0)
        f.plate(at(X + 0.74 * g * e[0], Y + 0.74 * e[1], 4.0), NEAR, UP, (3.6, 3.6, 3.6), "eye")
        for x, h in ((-20.0, 15.0), (-6.0, 16.0), (12.0, 11.0)):
            u, v = q(x, 15.0), q(x + 5.0, 15.0 + h)
            bar(f, at(X + 0.74 * g * u[0], Y + 0.74 * u[1]), at(X + 0.74 * g * v[0], Y + 0.74 * v[1]), 3.4, 3.4, "spine", 5.0)
        for x in (18.0, 24.0, 30.0):
            u = q(x, 14.0 - 0.25 * (x - 18.0) * 1.6)
            f.plate(at(X + 0.74 * g * u[0], Y + 0.74 * u[1]), NEAR, W.unit(at(g * (0.4 * c - s), c + 0.4 * s)), (4.0, 2.2, 9.0), "back fin")
        u = q(-14.0, -1.0)
        for k in (-0.6, 0.0, 0.6):
            f.plate(at(X + 0.74 * g * (u[0] + 4.0), Y + 0.74 * (u[1] + 6.0 * k), 9.0), NEAR, W.unit(at(g, k)), (3.6, 2.2, 11.0), "side fin")
    stick(-46.0, 32.0, 0.62, -1.0, fish, "male")
    stick(46.0, 48.0, 0.1, 1.0, fat, "female")
    rng = np.random.default_rng(7)
    for i in range(15):                                                   # the tunnel: an arch of stalks laid along it
        a = math.pi * (i + 0.5) / 15
        for k in range(9):
            x = -34.0 + 9.4 * k + 3.0 * float(rng.normal())
            o = at(0.0, math.sin(a), math.cos(a))
            f.plate(at(x, -72.0) + UP * 40.0 * math.sin(a) + NEAR * 24.0 * math.cos(a), o, W.unit(RIGHT + 0.5 * float(rng.normal()) * W.unit(np.cross(o, RIGHT))), (3.0, 3.2, 13.0), "nest")
    for k in range(9):
        a = math.pi * k / 8
        for x in (-41.0, 48.0):
            f.plate(at(x, -72.0) + UP * 40.0 * math.sin(a) + NEAR * 24.0 * math.cos(a), at(1.0, 0.0), W.unit(at(0.0, math.cos(a), -math.sin(a))), (5.0, 4.0, 12.0), "door")
    for x, top in ((-78.0, -34.0), (-68.0, -46.0), (74.0, -14.0), (82.0, -36.0)):
        chain(f, ((x, -76, -8), (x + 4, 0.5 * (top - 76), -8), (x - 2, top, -8)), 6.0, 3.6, "weed", 3.0, step=7.0)
    for m in range(23):
        f.plate(at(-83.0 + 7.5 * m, -76.0 + 1.4 * math.sin(1.7 * m)), UP, RIGHT, (62.0, 5.0, 6.9), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HeBuiltItHimself": (he_built_it_himself, "A stickleback showing his tunnel of a nest to a female full of eggs.", "She stays a minute. He stays a month. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
