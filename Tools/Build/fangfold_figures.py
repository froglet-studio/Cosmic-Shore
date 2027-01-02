#!/usr/bin/env python3
"""A viper's skull twice: mouth shut with the long fang folded back along the roof, and mouth open with the fang swung forward."""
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


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def folds_like_a_penknife():
    """How a viper keeps a tooth longer than its mouth, its skull twice, side on, facing right: above, the mouth nearly shut and the long curved fang folded back flat along the roof, its short bone lying level; below, the mouth wide open, the same bone swung round on its hinge so that the fang stands straight out in front, a bag of venom behind the eye with a pipe that runs forward into the root of the fang, and a drop at its tip."""
    f = Figure()
    def skull(ox, oy, op):
        def q(pts, *a, **k):
            chain(f, [(ox + p[0], oy + p[1], p[2] if len(p) > 2 else 0) for p in pts], *a, **k)
        q(((-52, 4), (-46, 18), (-18, 25), (14, 23), (42, 15), (56, 4), (52, -2)), 4.6, 4.0, "roof of the skull", 9.0, step=5.2)
        q(((-52, 4), (-20, 3), (14, 4)), 3.8, 3.6, "palate", 8.0, step=5.2)
        ringof(f, ox + 12, oy + 14, 6.4, "eye", 2.8, 5.0, 3.8)
        f.plate(at(ox + 12, oy + 14, 2), NEAR, UP, (2.2, 4.0, 7.0), "slit of the eye")
        # hinge
        hx, hy = ox + 38, oy + 2
        ringof(f, hx, hy, 4.2, "hinge", 2.8, 11.0, 3.4)
        if op:
            F = [(hx + 5, hy - 5, 3), (hx + 14, hy - 12, 3), (hx + 19, hy - 26, 3), (hx + 17, hy - 41, 3), (hx + 10, hy - 54, 3)]
            f.plate(at(hx + 6, hy - 62, 3), NEAR, UP, (5.0, 5.0, 6.4), "drop of venom")
        else:
            F = [(hx + 2, hy - 6, 3), (hx - 6, hy - 11, 3), (hx - 20, hy - 14, 3), (hx - 36, hy - 12, 3), (hx - 50, hy - 6, 3)]
        chain(f, F, 7.0, 1.8, "fang", 6.0, step=4.6)
        # venom gland and pipe
        rim(f, [(ox - 46, oy - 2), (ox - 38, oy + 1), (ox - 20, oy - 1), (ox - 12, oy - 5), (ox - 24, oy - 12), (ox - 40, oy - 11)] if op else [(ox - 46, oy + 14), (ox - 34, oy + 18), (ox - 16, oy + 15), (ox - 10, oy + 11), (ox - 22, oy + 8), (ox - 40, oy + 8)], "bag of venom", 2.8, 6.0, z=8, step=4.4)
        P = ((ox - 11, oy - 5, 8), (ox + 12, oy - 3, 8), (hx + 6, hy - 8, 7)) if op else ((ox - 9, oy + 11, 8), (ox + 4, oy + 5, 8), (hx - 4, hy + 2, 8))
        chain(f, P, 2.0, 2.0, "venom pipe", 2.6, step=4.4)
        # lower jaw
        if op:
            q(((-54, 0), (-58, -16), (-56, -26)), 4.4, 4.4, "hinge of the jaw", 7.0, step=4.8)
            q(((-56, -28), (-36, -50), (-12, -70), (10, -84)), 5.0, 3.8, "lower jaw", 7.0, step=5.2)
            for i in range(5):
                u = i / 4
                x, y = -30 + 34 * u, -53 - 24 * u
                q(((x + 2, y + 5, 2), (x + 3, y + 12, 2)), 2.2, 1.2, "small tooth", 2.8, step=3.6)
        else:
            q(((-54, 0), (-58, -12), (-52, -20)), 4.4, 4.4, "hinge of the jaw", 7.0, step=4.8)
            q(((-52, -21), (-20, -26), (14, -25), (50, -17)), 5.0, 3.8, "lower jaw", 7.0, step=5.2)
        for i in range(4):
            f.plate(at(ox - 63 - 9 * i, oy + 6 - (2.0 if op else 0.6) * i), NEAR, RIGHT, (8.0, 9.0, 7.0), "neck bone")
            q(((-63 - 9 * i, -1 - (2.0 if op else 0.6) * i, 2), (-67 - 9 * i, -14 - (2.0 if op else 0.6) * i, 4)), 2.2, 1.6, "rib", 3.0, step=4.6)
    skull(14, 88, False)
    skull(14, 26, True)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FoldsLikeAPenknife": (folds_like_a_penknife, "A viper's skull twice: mouth shut with the long fang folded back along the roof, and mouth open with the fang swung forward.", "Too long to keep standing up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
