#!/usr/bin/env python3
"""A mayfly's life: years as a crawler under the stream, then one evening dancing above it."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def mayfly(f, ox, oy, k, d=1):
    """A mayfly side on: a bent slim body, tall wings standing up like sails, three long tail threads."""
    P = lambda x, y, z=0: (ox + d * k * x, oy + k * y, z)
    chain(f, (P(14, 0), P(4, 1), P(-8, 4), P(-20, 11)), 5.4 * k, 2.6 * k, "body of the mayfly", 5.0, step=3.6)
    f.plate(at(*P(18, 0)), NEAR, UP, (5.0 * k, 5.0, 5.4 * k), "head")
    for a, L in ((-14, 30), (6, 21)):
        for u in (0.18, 0.4, 0.62, 0.84):
            v = W.unit(UP + RIGHT * d * a / 20.0)
            f.plate(at(*P(4 + (0 if a < 0 else 2), 4)) + v * L * k * u, NEAR, v, ((5 + 11 * math.sin(math.pi * u ** 0.8)) * k, 2.0, L * k * 0.2), "wing")
    for s in (-1, 0, 1):
        chain(f, (P(-21, 12), P(-34, 21 + 5 * s), P(-46, 34 + 10 * s)), 1.6, 1.2, "tail thread", 2.0, step=4.6)
    for x in (10, 13):
        chain(f, (P(x, -2, 2), P(x + 5, -8, 2), P(x + 11, -7, 2)), 1.6, 1.2, "leg", 2.0, step=3.6)


def one_good_evening():
    """The life of a mayfly, the stream cut open: under the water on the stones a flat young one, three years a crawler, side on, with a row of feathery gills along its back and three tails; in the middle one climbing up to the top of the water, its skin split; above the water in the evening three grown ones dancing in the air, tall wings up, three long threads behind each; a half sun going down at the right."""
    f = Figure()
    for i in range(35):
        x = -102 + 6.0 * i
        f.plate(at(x, -8 + 2.0 * math.sin(i * 0.9)), NEAR, RIGHT, (2.8, 15.0, 5.8), "top of the water")
    for i in range(9):
        x = -90 + 22.5 * i
        w, h = 11 + 2.5 * math.sin(i * 2.2), 7 + 2 * math.sin(i * 1.4)
        shape(f, [(x + w * math.cos(TAU * j / 10), -88 + h * math.sin(TAU * j / 10)) for j in range(10)], 0, 0, 1.0, "stone", 5.0, 4.4)
    # the crawler, large
    B = [(-18, -66), (-8, -61), (8, -57), (26, -57), (36, -61), (46, -60), (52, -66), (46, -72), (30, -73), (8, -73), (-10, -70)]
    beast(f, -26, -2, B, "young one", (44, -65), 2.6, 3.2, 1.0)
    for i in range(6):
        x = -34 + 6.4 * i
        f.plate(at(x, -54 + 0.7 * i, 3), NEAR, W.unit(UP - RIGHT * 0.7), (3.4, 2.0, 10.0), "gill")
    for x in (-2, 6, 14):
        chain(f, ((x, -73, 5), (x + 6, -72 - 3, 6), (x + 7, -83, 6)), 2.6, 1.8, "leg", 2.8, step=4.0)
    for s in (-1, 0, 1):
        chain(f, ((-45, -68, 0), (-60, -66 + 5 * s, 0), (-76, -64 + 11 * s, 0)), 2.2, 1.6, "tail", 2.4, step=4.6)
    for s in (-1, 1):
        chain(f, ((25, -64, 0), (35, -64 + 6 * s, 0)), 1.8, 1.4, "feeler", 2.2, step=4.0)
    # climbing out
    chain(f, ((62, -40, 0), (68, -26, 0), (73, -12, 0)), 7.0, 8.0, "split skin", 6.0, step=4.4)
    for s in (-1, 0, 1):
        chain(f, ((61, -43, 0), (56 + 5 * s, -56, 0)), 1.8, 1.4, "tail", 2.4, step=4.2)
    mayfly(f, 72, 4, 0.55, 1)
    for x, y, k, d in ((-56, 28, 1.0, 1), (6, 46, 1.0, -1), (-22, 78, 0.72, 1)):
        mayfly(f, x, y, k, d)
    S = [(78 + 17 * math.cos(math.radians(g)), 44 + 17 * math.sin(math.radians(g))) for g in range(0, 181, 18)]
    shape(f, S, 0, 0, 1.0, "half a sun", 3.0, 3.8)
    for g in range(15, 180, 30):
        d = RIGHT * math.cos(math.radians(g)) + UP * math.sin(math.radians(g))
        f.plate(at(78, 44) + d * 26, NEAR, d, (2.4, 3.0, 8.0), "ray")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneGoodEvening": (one_good_evening, "A mayfly's life: years as a crawler under the stream, then one evening dancing above it.", "It spends three years getting ready. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
