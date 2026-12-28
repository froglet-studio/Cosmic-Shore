#!/usr/bin/env python3
"""Butterflies drinking at the eye of a turtle."""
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


def salty_tears(seed=0):
    """Butterflies drinking a turtle's tears: the head and neck of a river turtle side on, a hooked beak, a wide dark
    eye with a drop under it, the front of the shell and one foreleg behind; a butterfly stands on its snout and
    another on its brow, each with its tongue let down to the eye, and three more are coming in."""
    f = Figure()
    head = ((-70, -44), (-71, -34), (-64, -22), (-50, -14), (-34, -12), (-16, -17), (6, -25), (34, -27), (50, -25), (50, -62), (28, -66), (4, -62), (-18, -63), (-38, -64), (-56, -60), (-64, -53), (-40, -46), (-66, -47))
    shape(f, head, 0.0, 0.0, 1.0, "turtle", 4.0, 4.0, holes=((-44, -31, 9.6), (-64, -35, 2.6)))
    f.plate(at(-44.0, -31.0, 4.0), NEAR, UP, (6.4, 6.4, 6.4), "eye")
    for m in range(4):
        f.plate(at(4.0 + 10.0 * m, -44.0, 8.6), NEAR, UP, (2.6, 3.0, 26.0 - 2.0 * m), "fold")
    shape(f, ((38, -22), (44, -4), (58, 14), (76, 26), (94, 31), (94, -62), (58, -66), (44, -62), (52, -40)), 0.0, 0.0, 1.0, "shell", 12.0, 5.0)
    for a, b in (((60, 14), (66, -20)), ((66, -20), (94, -14)), ((66, -20), (56, -56))):
        bar(f, at(*a, 18.0), at(*b, 18.0), 3.0, 4.0, "scute edge", 7.0)
    chain(f, ((60, -60, 14), (48, -78, 18), (30, -86, 20)), 20.0, 13.0, "leg", 9.0, step=6.0)
    for g in (-1.0, 0.0, 1.0):
        f.plate(at(20.0, -88.0 + 5.0 * g, 20.0), NEAR, W.unit(at(-1.0, 0.25 * g - 0.2)), (3.0, 4.0, 10.0), "claw")
    f.plate(at(-46.0, -46.0, 8.0), NEAR, UP, (4.6, 4.0, 6.0), "tear")
    fw = ((0, 0), (4, 12), (14, 26), (28, 34), (34, 30), (33, 18), (24, 6), (10, -1))
    hw = ((1, -2), (12, -3), (24, -2), (30, -10), (27, -20), (18, -26), (9, -20), (2, -9))
    def fly(X, Y, k, a, z, open_):
        c, s = math.cos(a), math.sin(a)
        def q(pts, g):
            return tuple((X + k * (g * x * c - y * s), Y + k * (g * x * s + y * c)) for x, y in pts)
        for g in ((-1.0, 1.0) if open_ else (1.0,)):
            shape(f, q(tuple((x + 2, y) for x, y in fw), g), 0.0, 0.0, 1.0, "wing", 1.0, 3.6, holes=((X + k * (g * 25 * c - 25 * s), Y + k * (g * 25 * s + 25 * c), 2.6),))
            shape(f, q(tuple((x + 2, y) for x, y in hw), g), 0.0, 0.0, 1.0, "wing", 1.0, 3.6)
        u = at(-s, c)
        for i in range(5):
            f.plate(at(X, Y, z) + u * k * (10.0 - 6.0 * i), NEAR, u, (4.4 * k, 5.0, 5.4 * k), "body")
        for g in (-1.0, 1.0):
            f.plate(at(X, Y, z) + u * k * 18.0 + at(c, s) * 3.0 * g * k, NEAR, W.unit(u + at(c, s) * 0.4 * g), (1.8, 2.0, 11.0 * k), "feeler")
    fly(-18.0, 12.0, 1.0, 1.05, 0.0, False)
    chain(f, ((-32, 14, 4), (-37, -2, 12), (-39, -16, 9), (-41, -25, 8)), 2.4, 2.0, "tongue", 2.4, step=4.4)
    fly(-80.0, 4.0, 0.9, -0.5, 0.0, True)
    chain(f, ((-74, 14, 4), (-62, 8, 12), (-54, -8, 10), (-47, -25, 8)), 2.4, 2.0, "tongue", 2.4, step=4.4)
    fly(-66.0, 78.0, 0.9, 2.8, 0.0, True)
    fly(44.0, 76.0, 0.95, 1.9, 0.0, True)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaltyTears": (salty_tears, "Butterflies drinking at the eye of a turtle.", "The river has no salt in it. She has plenty. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
