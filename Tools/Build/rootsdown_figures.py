#!/usr/bin/env python3
"""A bean planted right way up, on its side and upside down: every time the root goes down and the shoot comes up."""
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

def always_knows_which_way():
    """A bean seed put in the ground three ways, side by side in the earth: right way up, on its side and upside down. Whichever way it lies, the root turns and goes down and the
    shoot turns and comes up to two leaves above the ground."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 25.0 - UP * 30.0, *a, **k)
    for i in range(25):
        x = -84 + 7.0 * i
        if min(abs(x - c) for c in (-54, 0, 54)) > 4.0:
            f.plate(at(x, 20 + 1.0 * math.sin(i * 1.7), 0), NEAR, RIGHT, (7.0, 15.0, 6.6), "ground")
    for k, ox in enumerate((-54.0, 0.0, 54.0)):
        oy = -16.0
        a = (0.0, -0.5 * math.pi, math.pi)[k]
        c, s = math.cos(a), math.sin(a)
        def T(x, y):
            return ox + x * c - y * s, oy + x * s + y * c
        bean = [T(x, y) for x, y in ((-3, 14), (6, 16), (13, 10), (15, 0), (12, -10), (4, -15), (-4, -13), (-5, -6), (-2, 0), (-5, 7))]
        shape(f, bean, 0.0, 0.0, 1.0, "bean", 6.0, 3.6)
        sx, sy = T(-7, 6)
        rx, ry = T(-7, -5)
        if k == 0:
            up = [(sx, sy), (ox - 11, oy + 20), (ox - 3, oy + 36), (ox, oy + 58), (ox, oy + 74)]
            dn = [(rx, ry), (ox - 12, oy - 18), (ox - 6, oy - 36), (ox - 5, oy - 62)]
        elif k == 1:
            up = [(sx, sy), (sx + 1, sy + 10), (ox + 1, oy + 36), (ox, oy + 58), (ox, oy + 74)]
            dn = [(rx, ry), (rx - 10, ry + 8), (rx - 19, ry - 2), (rx - 17, ry - 20), (ox - 17, oy - 62)]
        else:
            up = [(sx, sy), (ox + 14, oy - 18), (ox + 24, oy - 10), (ox + 21, oy + 12), (ox + 6, oy + 32), (ox, oy + 58), (ox, oy + 74)]
            dn = [(rx, ry), (ox + 13, oy + 16), (ox + 3, oy + 23), (ox - 14, oy + 20), (ox - 22, oy + 4), (ox - 20, oy - 24), (ox - 17, oy - 62)]
        zu, zd = (0, 0) if k < 2 else (4, -3)
        chain(f, [(x, y, zu) for x, y in up], 5.0, 4.4, "shoot", 5.0, step=5.0)
        chain(f, [(x, y, zd) for x, y in dn], 4.6, 2.2, "root", 4.4, step=5.0)
        ex, ey = dn[-1]
        for i, (v, h) in enumerate(((-1, 30), (1, 23), (-1, 16), (1, 9))):
            chain(f, ((ex + 2 * v, ey + h, zd), (ex + 12 * v, ey + h - 7, zd)), 1.8, 1.2, "side root", 1.8, step=5.0)
        for v in (-1, 1):
            shape(f, ((2, 0), (10, 10), (24, 13), (20, 2), (10, -3)), ox, oy + 74, 1.0, "leaf", 0.0, 3.4, flip=v)
    lit(f, clear=10.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AlwaysKnowsWhichWay": (always_knows_which_way, "A bean planted right way up, on its side and upside down: every time the root goes down and the shoot comes up.", "Drop it how you like. It has never once come out in the cellar. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
