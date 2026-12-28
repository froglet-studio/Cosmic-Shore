#!/usr/bin/env python3
"""How a cut heals: blood cells pouring from a broken vessel, a net and a scab, and new skin closing under it."""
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

def good_as_new_nearly():
    """How a cut heals, three blocks of skin side by side with the cut open in each: in the first the cut is open and round red cells pour out of a broken vessel; in the second a net of
    threads has caught the cells and a hard scab sits on top; in the third new skin has grown across from both sides and the scab is lifting off."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 8.0, *a, **k)
    for k, ox in enumerate((-48.0, 0.0, 48.0)):
        gap = (12.0, 11.0, 0.0)[k]
        for row in range(3):
            y = 34 - 6.0 * row
            for i in range(7):
                x = -18 + 6.0 * i
                g = gap - 2.6 * row
                if abs(x) < g:
                    continue
                f.plate(at(ox + x, y, 0), NEAR, UP, (5.6, 13.0, 5.6), "top skin")
        for i in range(7):
            x = -18 + 6 * i
            if k == 2 or abs(x) > 7:
                f.plate(at(ox + x, 14, 0), NEAR, UP, (5.6, 13.0, 5.6), "deep skin")
        for s in (-1, 1):
            chain(f, ((ox + s * 19.5, 9, 0), (ox + s * 19.5, -44, 0)), 3.6, 3.6, "side of the block", 9.0, step=5.6)
        chain(f, ((ox - 20, -48, 0), (ox + 20, -48, 0)), 3.6, 3.6, "foot of the block", 9.0, step=5.6)
        # the vessel, broken in the first two
        for y in (-20, -36):
            for a, b in (((-17, -6), (6, 17)) if k < 2 and y == -20 else ((-17, 17),)):
                chain(f, ((ox + a, y, 0), (ox + b, y, 0)), 3.4, 3.4, "wall of the vessel", 9.0, step=5.6)
        def cell(x, y, r=4.4):
            n = 8
            for i in range(n):
                q = TAU * i / n
                f.plate(at(ox + x + r * math.cos(q), y + r * math.sin(q), 2), NEAR, W.unit(-RIGHT * math.sin(q) + UP * math.cos(q)), (2.8, 4.0, TAU * r / n * 0.9), "red blood cell")
        for x in (-11, 0, 11):
            cell(x, -28)
        if k == 0:
            for x, y in ((0, -13), (-4, 0), (4, 12), (-5, 24), (3, 36), (-9, 49), (8, 52)):
                cell(x, y)
        if k == 1:
            for x, y in ((4, 10), (-4, 21), (5, 29)):
                cell(x, y)
            for a, b in (((-9, 6), (9, 17)), ((-9, 18), (9, 5)), ((-9, 30), (9, 19)), ((-9, 21), (9, 32))):
                chain(f, ((ox + a[0], a[1], 8), (ox + b[0], b[1], 8)), 1.7, 1.7, "thread of the net", 1.7, step=5.0)
        if k:
            lift = 0 if k == 1 else 12
            for i in range(6):
                x = -12.5 + 5.0 * i
                f.plate(at(ox + x, 41 + lift + 3.4 * math.cos(x / 9.0) + (0.25 * (x + 15) if k == 2 else 0), 0), W.unit(UP + RIGHT * 0.02 * x), RIGHT, (15.0, 6.6, 4.7), "scab")
        if k == 2:
            for s in (-1, 1):
                arrow(f, (ox + s * 17, 2, 3), (ox + s * 4, 2, 3), 3.0)
    for x in (-24, 24):
        arrow(f, (x - 8, -64, 0), (x + 9, -64, 0), 3.8)
    lit(f, clear=12.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GoodAsNewNearly": (good_as_new_nearly, "How a cut heals: blood cells pouring from a broken vessel, a net and a scab, and new skin closing under it.", "Do not pick at it. Everybody picks at it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
