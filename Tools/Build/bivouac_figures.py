#!/usr/bin/env python3
"""Army ants hanging from a log as a living bag, each holding on to the next."""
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




def built_of_us(seed=0):
    """Army ants asleep for the night: a log from side to side at the top, and hung from it a great bag made of nothing
    but ants, each holding on to the next by its legs, wide above, narrowing below into loose chains of one ant after
    another; a few walk along the log to join in."""
    f = Figure()
    def ant(x, y, a, k, z=0.0, part="ant"):
        d, o = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
        c = at(x, y, z)
        for s, w, L in ((8.6, 6.6, 6.0), (1.6, 4.4, 7.0), (-7.6, 7.6, 9.0)):
            f.plate(c + d * s * k, NEAR, d, (w * k, 6.0 * k, L * k), part)
        for g in (-1.0, 1.0):
            for h, e in ((5.0, 0.9), (1.4, 0.1), (-2.2, -0.9)):
                p = c + d * h * k + o * 2.6 * g * k
                q = p + (o * g * 7.0 + d * 3.4 * e) * k
                bar(f, p, q, 1.9 * k, 2.4, part + "'s leg", 9.0)
                bar(f, q, q + (o * g * 3.0 + d * 6.0 * (1 if e >= 0 else -1)) * k, 1.6 * k, 2.4, part + "'s leg", 9.0)
            bar(f, c + d * 11.4 * k + o * g * 1.4 * k, c + d * 17.0 * k + o * g * 6.0 * k, 1.5 * k, 2.0, part + "'s feeler", 9.0)
    for i in range(27):                                                   # the log
        for j in range(6):
            t = math.pi * (0.08 + 0.84 * (j + 0.5) / 6)
            f.plate(at(-100.0 + 7.7 * i, 66.0 + 11.0 * math.cos(t), 11.0 * math.sin(t)), at(0.0, math.cos(t), math.sin(t)), RIGHT, (6.0, 3.2, 7.2), "log")
    rows = ((44.0, 62.0, 6), (22.0, 66.0, 6), (0.0, 58.0, 5), (-22.0, 46.0, 4), (-44.0, 32.0, 3), (-66.0, 17.0, 2))
    m = 0
    for y, w, n in rows:                                                  # the bag
        for i in range(n):
            x = -w + 2.0 * w * i / (n - 1)
            m += 1
            ant(x, y + 3.0 * math.sin(2.1 * m), math.pi / 2 + 0.62 * math.sin(1.9 * m) + (math.pi if m % 3 == 0 else 0.0), 1.0, 7.0 * math.sin(2.7 * m))
    for x, y, a in ((-14.0, -88.0, 1.4), (-12.0, -108.0, 1.7), (17.0, -87.0, 1.75)):
        ant(x, y, a, 1.0, 0.0)
    for x, s in ((-78.0, 0.0), (76.0, math.pi)):
        ant(x, 86.0, s, 1.0, 0.0, "walker")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BuiltOfUs": (built_of_us, "Army ants hanging from a log as a living bag, each holding on to the next.", "Walls, roof and stairs, and all of it gets up in the morning. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
