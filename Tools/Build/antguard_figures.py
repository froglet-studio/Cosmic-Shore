#!/usr/bin/env python3
"""A caterpillar that pays ants in honeydew to keep the wasps away."""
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


def body_guards():
    """A caterpillar with a guard of ants: a fat slug of a caterpillar lying along a twig, humped in rings, side on, a drop of honeydew standing on its back; three ants round it, one on the twig in front with its jaws at the drop, one standing on its back, one behind facing a wasp that comes flying in at the upper right; a leaf hanging from the twig."""
    f = Figure()
    chain(f, ((-100.0, -46.0), (-40.0, -42.0), (20.0, -44.0), (100.0, -38.0)), 11.0, 8.0, "twig", 11.0, step=5.6)
    shape(f, ((-62, -36), (-66, -26), (-60, -16), (-50, -12), (-44, -15), (-36, -8), (-28, -12), (-18, -6), (-9, -11), (0, -8), (8, -14), (16, -12), (24, -18), (32, -18), (38, -26), (38, -36)), 0.0, 0.0, 1.0, "caterpillar", 20.0, 4.2, holes=((-58.0, -26.0, 2.6),))
    for m in range(9):
        f.plate(at(-52.0 + 10.6 * m, -38.0, 11.0), NEAR, UP, (6.0, 5.0, 6.0), "prolegs")
    for m, w in enumerate((5.0, 9.0, 10.0, 7.0)):                          # the drop on its back
        f.plate(at(24.0, -13.0 + 3.2 * m, 0.0), NEAR, UP, (w, w, 3.1), "honeydew")
    def ant(x, y, a, k, g):
        ca, sa = math.cos(a), math.sin(a)
        def to(u, v, z=0.0):
            return (x + k * (g * u * ca - v * sa), y + k * (g * u * sa + v * ca), z)
        def blob(u, v, r, part, long=1.25):
            for m, w in enumerate((0.72, 1.0, 1.0, 0.72)):
                p = to(u + r * long * (m - 1.5) * 0.5, v)
                f.plate(at(*p), NEAR, W.unit(at(g * ca, sa * g)), (2 * r * w * k, 1.8 * r * w * k, r * long * 0.5 * k - 0.1), part)
        blob(-17.0, 2.0, 8.0, "ant")
        blob(0.0, 1.0, 4.4, "ant", 1.7)
        blob(13.0, 3.0, 5.8, "ant")
        f.plate(at(*to(-8.4, 0.0)), NEAR, W.unit(at(g * ca, sa * g)), (3.4 * k, 3.4 * k, 4.0 * k), "ant")
        for u, u1, u2 in ((4.0, 10.0, 15.0), (0.0, 0.0, 1.0), (-4.0, -10.0, -16.0)):
            for z in (5.0, -5.0):
                q = 0.0 if z > 0 else 2.6
                chain(f, (to(u + q, -2.0, z), to(u1 + q, 4.0, 1.6 * z), to(u2 + q, -13.0, 2.0 * z)), 2.8 * k, 2.2 * k, "ant leg", 3.0, step=4.2)
        chain(f, (to(17.0, 7.0), to(21.0, 15.0), to(30.0, 13.0)), 2.4 * k, 2.0 * k, "ant feeler", 2.6, step=4.0)
    ant(60.0, -23.0, 0.12, 1.0, -1.0)
    ant(-36.0, 9.0, 0.0, 0.95, 1.0)
    ant(-88.0, -28.0, 0.0, 0.8, 1.0)
    # the wasp
    k = 1.0
    d = W.unit(at(-0.85, -0.5))
    s = W.unit(at(-0.5, 0.85))
    p = at(60.0, 33.0)
    for l, w in ((13.0, 8.0), (17.0, 7.0), (7.0, 9.0), (3.0, 9.6), (-2.0, 2.6), (-6.0, 5.0), (-10.0, 8.6), (-14.0, 9.4), (-18.0, 8.0), (-22.0, 5.4), (-26.0, 2.6)):
        f.plate(p + d * l, NEAR, d, (w, w, 3.8), "wasp")
    for lean, long in ((-0.5, 34.0), (-1.1, 27.0)):
        e = W.unit(s + d * lean)
        for m, w in enumerate((3.4, 6.4, 8.6, 9.0, 8.0, 5.0)):
            f.plate(p + d * (5.0 + 3.0 * lean) + e * (6.0 + long / 6.0 * m), NEAR, e, (w, 2.4, long / 6.0 - 0.2), "wasp wing")
    for l in (8.0, 3.0, 0.0):
        e = W.unit(-s - d * 0.4)
        for m in range(4):
            f.plate(p + d * l + e * (6.0 + 4.2 * m), NEAR, e, (2.0, 2.6, 4.0), "wasp leg")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PaidInHoney": (body_guards, "A caterpillar that pays ants in honeydew to keep the wasps away.", "It sings to them through the twig. They come, they drink, they stand guard. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
