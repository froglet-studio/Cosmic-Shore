#!/usr/bin/env python3
"""A sandgrouse soaking up water, and his chicks drinking it from his feathers."""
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


def carries_water_home(seed=0):
    """A sandgrouse fetching water, in two pictures one over the other: above, the pigeon-shaped bird squatting in a desert
    pool with its breast feathers fluffed out in the water, rings round it; below, standing tall at home with those feathers
    hanging wet, three chicks reaching up to drink from them."""
    f = Figure()
    def bird(cx, cy, k, turn, tall):
        c, s = math.cos(turn), math.sin(turn)
        side = ((-34, 22), (-29, 27), (-28, 33), (-20, 38), (-11, 36), (-6, 28), (4, 22), (20, 17), (38, 9), (58, 0), (84, -10), (56, -9), (36, -12), (16, -19), (-4, -21), (-18, -14), (-24, -2), (-24, 12), (-27, 20))
        shape(f, [(c * x - s * y, s * x + c * y) for x, y in side], cx, cy, k, "sandgrouse", 11.0, 4.2, holes=((c * -20 - s * 29, s * -20 + c * 29, 4.4 / k),))
        def p(x, y):
            return (cx + k * (c * x - s * y), cy + k * (s * x + c * y))
        for g in (1.0, -1.0):                                             # wing, folded, pointed
            for m in range(7):
                x, y = p(-4.0 + 8.0 * m, 9.0 - 2.2 * m)
                f.plate(at(x, y, g * 17.0), NEAR * g, W.unit(at(c + 0.25 * s, s - 0.25 * c)), (k * (17.0 - 2.0 * m), 2.6, k * 7.4), "wing")
        for g in (1.0, -1.0):                                             # two bands on the breast
            for q in (0.0, 1.0):
                x, y = p(-15.0 + 4.0 * q, 8.0 - 9.0 * q)
                f.plate(at(x, y, g * 15.0), NEAR * g, W.unit(at(c * 0.8 + s * 0.6, s * 0.8 - c * 0.6)), (2.6, 3.0, k * 14.0), "breast band")
        return p
    # above: soaking
    p = bird(-6.0, 72.0, 0.86, 0.06, False)
    for m in range(9):                                                    # breast feathers spread in the water
        x = -28.0 + 6.0 * m
        for z in (13.0, -13.0):
            f.plate(at(x, 50.0, z), W.unit(NEAR * z + UP * 6.0), W.unit(at(-0.25 + 0.06 * m, -1.0, 0.03 * z)), (5.0, 2.4, 12.0), "belly feather")
    for r, n in ((34.0, 24), (58.0, 38), (84.0, 54)):
        for i in range(n):
            a = TAU * i / n
            x, z = -2.0 + r * math.cos(a), 0.55 * r * math.sin(a)
            f.plate(at(x, 42.0, z), UP, W.unit(at(-math.sin(a), 0.0, 0.55 * math.cos(a))), (4.0, 3.0, TAU * r * math.hypot(math.sin(a), 0.55 * math.cos(a)) / n * 0.9), "water ring")
    # below: home
    q = bird(18.0, -42.0, 0.98, 0.5, True)
    for x, y in ((-2.0, -20.0), (9.0, -19.0)):
        a = q(x, y)
        for t in (-5.0, 0.0, 5.0):
            f.plate(at(a[0] + t, -101.0, 4.0 + 0.6 * abs(t)), NEAR, W.unit(at(0.2 * t, -0.6)), (2.6, 4.0, 6.0), "toe")
        chain(f, ((a[0], a[1], 0), (a[0] - 1.0, -99.0, 0)), 6.6, 4.4, "leg", 6.0, step=5.0)
    for m in range(7):                                                    # wet feathers hanging, a drop at each tip
        a = q(-23.0 + 3.4 * m, -4.0 - 2.7 * m)
        for z in (8.0, -8.0):
            f.plate(at(a[0], a[1] - 5.0, z), NEAR, W.unit(at(-0.12, -1.0)), (4.2, 2.6, 15.0), "wet feather")
        f.plate(at(a[0] - 1.6, a[1] - 17.0, 8.0), NEAR, UP, (2.6, 2.6, 4.4), "drop")
    for cx, z, g in ((-54.0, 6.0, 1.0), (-28.0, 12.0, 1.0), (-78.0, 0.0, 1.0)):
        chick = ((-13, -6), (-14, 2), (-8, 8), (1, 9), (4, 17), (9, 21), (13, 24), (22, 30), (18, 21), (17, 14), (12, 7), (12, -2), (8, -9), (-6, -10))
        shape(f, chick, cx, -86.0, 1.0 if cx > -70 else 0.86, "chick", 6.0, 3.5, holes=((11, 17, 3.0),))
        for x in (-3.0, 4.0):
            f.plate(at(cx + x, -99.0, 3.0), NEAR, UP, (2.4, 3.0, 7.0), "chick leg")
    for m in range(27):
        f.plate(at(-92.0 + 7.2 * m, -105.0 + 1.4 * math.sin(0.7 * m), 0.0), UP, RIGHT, (30.0, 4.0, 6.8), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CarriesWaterHome": (carries_water_home, "A sandgrouse soaking up water, and his chicks drinking it from his feathers.", "He flies thirty miles of desert with a drink for three in his shirt front. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
