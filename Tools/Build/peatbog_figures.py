#!/usr/bin/env python3
"""A peat bog cut open: living moss on top, and far down a stump and a pair of great antlers, kept as they fell."""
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


def within(x, y, P):
    c = False
    for (a, b), (d, e) in zip(P, P[1:] + P[:1]):
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
            c = not c
    return c


def nothing_rots_in_here():
    """A peat bog cut open: on top a cushion of living moss with a sundew at the left and tufts of cotton grass at the right; under it wet brown layers one on another, and kept whole in the deepest ones an old tree stump with all its roots at the left and a skull with great spread antlers at the right."""
    f = Figure()
    A = [(-88, -28), (-80, -20), (-58, -22), (-40, -16), (-20, -22), (-8, -34), (-6, -56), (-14, -76), (-40, -80), (-72, -78), (-86, -62)]
    C = [(0, -24), (8, -17), (46, -15), (84, -17), (92, -24), (92, -44), (84, -56), (66, -62), (62, -82), (32, -82), (28, -62), (10, -56), (0, -44)]
    s = 6.4
    for j in range(16):
        for i in range(-15, 16):
            x, y = i * s, 8 - j * s + 1.6 * math.sin(i * 0.45 + j * 0.2)
            if within(x, y, A) or within(x, y, C) or j in (4,):
                continue
            f.plate(at(x, y), NEAR, UP, (s * 0.95, 10.0 if j % 3 else 15.0, s * (0.95 if j % 3 else 0.7)), "peat")
    for P, n in ((A, "round the stump"), (C, "round the antlers")):
        rim(f, P, n, 2.6, 13.0, step=5.2)
    # the moss
    for i in range(23):
        x = -94 + 8.6 * i
        y = 17 + 3.5 * math.sin(i * 1.3)
        for k in range(6):
            a = TAU * k / 6 + 0.3 * i
            d = RIGHT * math.cos(a) + UP * math.sin(a) * 0.8
            f.plate(at(x, y, 4) + d * 3.4, W.unit(NEAR + UP * 0.4), W.unit(d - NEAR * float(d @ NEAR)), (2.6, 3.0, 5.6), "moss")
    # the stump
    chain(f, ((-48, -28, 0), (-48, -52, 0)), 21.0, 24.0, "stump", 14.0, step=5.0)
    for x in (-57, -51, -45, -39):
        f.plate(at(x, -25 + 2.6 * math.cos(x)), NEAR, UP, (4.4, 8.0, 8.0), "broken top of the stump")
    for pts in (((-56, -52), (-68, -60), (-80, -62)), ((-53, -54), (-60, -68), (-72, -72)), ((-48, -55), (-48, -68), (-52, -76)), ((-43, -54), (-34, -66), (-22, -72)), ((-40, -52), (-26, -56), (-14, -60))):
        chain(f, [(x, y, 2) for x, y in pts], 7.0, 2.6, "root of the stump", 6.0, step=4.6)
    # the skull and its antlers
    shape(f, [(-8, 10), (0, 13), (8, 10), (10, 3), (6, -4), (5, -18), (0, -21), (-5, -18), (-6, -4), (-10, 3)], 47, -58, 1.0, "skull", 1.0, 3.0, holes=((-5, 2, 2.7), (5, 2, 2.7), (-2, -15, 1.7), (2, -15, 1.7)))
    for e in (-1, 1):
        chain(f, ((47 + 5 * e, -47, 2), (47 + 14 * e, -47, 2), (47 + 26 * e, -45, 2), (47 + 35 * e, -36, 2), (47 + 38 * e, -24, 2)), 5.0, 2.8, "antler", 4.6, step=4.0)
        for x, y, u, v in ((8, -46, 5, -27), (17, -46, 14, -24), (27, -44, 24, -22), (33, -38, 43, -33)):
            chain(f, ((47 + e * x, y, 2), (47 + e * u, v, 2)), 3.4, 1.8, "point of the antler", 3.6, step=4.0)
    # cotton grass and a sundew
    for x, h, b in ((30, 58, 6), (46, 70, 9), (60, 54, 7), (76, 64, 10)):
        chain(f, ((x, 20, 0), (x + 1, 20 + 0.6 * h, 0), (x + b, 16 + h, 0)), 2.2, 1.6, "stem", 3.0, step=5.2)
        for k in range(16):
            a = -0.9 + 0.13 * k + (k % 3) * 0.5
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(x + b, 18 + h, 1.4 * (k % 3)) + d * (4 + 3 * (k % 3)), NEAR, d, (2.6, 2.6, 9.0), "tuft of cotton")
    for k, (a, L, g) in enumerate(((38, 30, 1.0), (72, 40, 1.1), (112, 24, 0.9), (150, 34, 1.0))):
        t = math.radians(a)
        d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        o = np.array([-44.0, 20.0])
        chain(f, ((o[0], o[1], 2), (o[0] + d[0] * L * 0.5, o[1] + d[1] * L * 0.5 + 2, 3), (o[0] + d[0] * L, o[1] + d[1] * L, 3)), 3.4, 3.0, "sundew stalk", 3.0, step=5.0)
        c = o + d * (L + 13 * g)
        E = [(13 * g * math.cos(TAU * i / 14), 8.4 * g * math.sin(TAU * i / 14)) for i in range(14)]
        shape(f, [tuple(float(v) for v in c + d * u + n * w) for u, w in E], 0, 0, 1.0, "sundew leaf", 1.0, 3.2)
        for i in range(13):
            q = -2.45 + 4.9 * i / 12
            b = c + d * 13 * g * math.cos(q) + n * 8.4 * g * math.sin(q)
            e = d * math.cos(q) + n * 1.3 * math.sin(q)
            e = e / np.linalg.norm(e)
            v = RIGHT * float(e[0]) + UP * float(e[1])
            f.plate(at(b[0], b[1], 3) + v * 4.6, NEAR, v, (1.4, 1.8, 6.6), "sticky hair")
            f.plate(at(b[0], b[1], 3) + v * 9.4, NEAR, v, (3.4, 3.4, 3.4), "drop of glue")
        if k == 1:
            for u, w in ((7, 5.0), (2, 6.4), (-4, 5.6), (-9, 3.6)):
                f.plate(at(c[0], c[1], 9) + RIGHT * float(d[0] * u) + UP * float(d[1] * u), NEAR, RIGHT * float(d[0]) + UP * float(d[1]), (w, 5.0, 4.4), "fly")
            for s in (-1, 1):
                e = -d * 0.7 + n * s
                v = W.unit(RIGHT * float(e[0]) + UP * float(e[1]))
                f.plate(at(c[0], c[1], 11) + v * 7, NEAR, v, (4.4, 2.0, 12.0), "fly's wing")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NothingRotsInHere": (nothing_rots_in_here, "A peat bog cut open: living moss on top, and far down a stump and a pair of great antlers, kept as they fell.", "It never throws anything away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
