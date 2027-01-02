#!/usr/bin/env python3
"""A salmon, and one of its scales very large: narrow ridges from its small years in the river, wide ones from its years at sea."""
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



def years_in_a_scale():
    """How to read a salmon's life from one scale: above, the salmon side on, facing left, a slim body with a small fin near the tail and rows of scales on its flank; below, in a round frame, one scale very large, a rounded shell shape crossed by curved ridges like the rings of a tree: close together in the middle, for the two small years in the river, then all at once wide apart, for the big years at sea, with a tight dark band for each winter; two thin lines lead from the flank to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 10, *a, **k)
    ox, oy = 0, 62
    P = [(-70, 1), (-60, 9), (-44, 16), (-20, 21), (6, 20), (32, 13), (50, 7), (62, 15), (72, 20), (67, 2), (71, -16), (61, -11), (50, -4), (32, -8), (6, -14), (-20, -16), (-44, -13), (-60, -7)]
    rim(f, [(ox + x, oy + y) for x, y in P], "salmon", 5.0, 11.0, step=5.4)
    ringof(f, ox - 55, oy + 4, 3.8, "eye", 2.6, 6.0, 3.4)
    chain(f, ((ox - 41, oy + 10, 3), (ox - 37, oy, 3), (ox - 41, oy - 9, 3)), 3.4, 3.4, "gill cover", 6.0, step=4.8)
    for q in (((-14, 24), (-8, 35), (8, 32), (14, 22)), ((36, 15), (42, 21), (46, 17)), ((12, -18), (18, -28), (28, -24), (28, -13)), ((-30, -17), (-24, -26), (-14, -24))):
        chain(f, [(ox + x, oy + y, 0) for x, y in q], 3.4, 3.0, "fin", 3.4, step=5.0)
    for i in range(7):
        for j in range(3):
            x = -28 + 9.6 * i + 4.8 * (j % 2)
            f.plate(at(ox + x, oy + 10 - 8.6 * j - 0.4 * abs(x), 2), NEAR, W.unit(UP + RIGHT * 0.4), (4.4, 5.0, 5.4), "scale")
    cx, cy, R = 0, -64, 57
    ringof(f, cx, cy, R, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((ox - 9, oy - 20, 2), (cx - 38, cy + 50, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((ox + 7, oy - 19, 2), (cx + 38, cy + 50, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    # the ridges: arcs round a point low in the scale
    kx, ky = cx, cy - 13
    for r, w in ((6.0, 2.6), (10.6, 2.6), (15.2, 2.6), (24.5, 3.4), (33.0, 3.4), (38.4, 3.4), (47.5, 4.4)):
        A = []
        for a in np.linspace(-0.62, math.pi + 0.62, 9 + int(r / 3)):
            k = 1.0 + (0.10 * math.sin(a) if a > 0 else 0)
            A.append((kx + r * 0.95 * math.cos(a), ky + r * k * math.sin(a), 0))
        chain(f, A, w, w, "ridge of the scale", 7.0, step=5.0)
    chain(f, ((kx - 36, ky - 27, 0), (kx - 18, ky - 32, 0), (kx, ky - 30, 0), (kx + 18, ky - 32, 0), (kx + 36, ky - 27, 0)), 4.0, 4.0, "root of the scale", 7.0, step=5.2)
    for q in range(-2, 3):
        chain(f, ((kx + 4 * q, ky - 9, 0), (kx + 11 * q, ky - 25, 0)), 2.6, 2.6, "groove of the root", 4.0, step=4.8)
    del f.plate
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "YearsInAScale": (years_in_a_scale, "A salmon, and one of its scales very large: narrow ridges from its small years in the river, wide ones from its years at sea.", "It carries its diary on its side, some thousands of copies. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
