#!/usr/bin/env python3
"""A cod with a small stone in its head, and the stone very large, cut across: a ring for every year."""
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


def stone_in_the_head():
    """How to tell a fish's age: above, a cod side on, facing right, drawn as an edge with three fins on its back, a square tail and a beard under its chin, and in its head just behind the eye a small solid stone; two lines run down from that stone to the same stone very large below, cut across: a long oval with a wavy edge, and inside it ring within ring, crowded closer toward the edge, round a small core; seven rings, one for each year."""
    f = Figure()
    B = [(92, 58), (84, 68), (66, 78), (46, 82), (42, 94), (22, 96), (18, 82), (10, 81), (4, 90), (-14, 88), (-16, 76), (-26, 73), (-34, 80), (-52, 76), (-54, 66), (-72, 64), (-94, 82), (-88, 60), (-94, 38), (-72, 56), (-52, 54), (-44, 44), (-28, 46), (-20, 48), (-6, 38), (14, 38), (20, 42), (46, 40), (70, 42), (84, 48)]
    rim(f, B, "fish", 4.2, 9.0, step=5.0)
    rim(f, [(74 + 5 * math.cos(TAU * i / 8), 65 + 5 * math.sin(TAU * i / 8)) for i in range(8)], "eye", 2.4, 5.0, z=2, step=3.6)
    f.plate(at(74, 65, 2), NEAR, UP, (3.2, 4.0, 3.2), "eye")
    chain(f, ((58, 76, 2), (50, 66, 2), (49, 56, 2), (56, 46, 2)), 2.6, 2.6, "gill cover", 4.0, step=4.2)
    chain(f, ((78, 43, 0), (76, 34, 0)), 2.2, 1.8, "beard", 3.0, step=4.0)
    chain(f, [(-70 + 9.4 * i, 61 + 4 * math.sin(0.24 * i), 2) for i in range(12)], 1.8, 1.8, "line along the side", 3.0, step=5.6)
    for i in range(7):
        a = TAU * i / 7
        f.plate(at(62 + 3.4 * math.cos(a), 66 + 2.2 * math.sin(a), 6), NEAR, UP, (3.2, 5.0, 2.6), "stone in the head")
    # lines down to the big one
    chain(f, ((58, 34, 0), (34, 12, 0), (6, 0, 0)), 2.0, 2.0, "line to the stone made large", 2.0, step=6.0)
    chain(f, ((66, 34, 0), (74, 8, 0), (84, -14, 0)), 2.0, 2.0, "line to the stone made large", 2.0, step=6.0)
    cx, cy = 14, -50
    # each year a ring, closer together toward the edge
    for k, u in enumerate((0.16, 0.34, 0.50, 0.64, 0.76, 0.875, 1.0)):
        n = 96
        wav = 0.035 * u if u > 0.6 else 0.0
        P = []
        for i in range(n):
            a = TAU * i / n
            q = u * (1 + wav * math.sin(14 * a))
            P.append((cx + 80 * q * math.cos(a) * (1 - 0.10 * math.cos(a)), cy + 38 * q * math.sin(a)))
        rim(f, P, "ring of a year", 3.0 if k < 6 else 4.2, 6.0 + k, z=0, step=4.4)
    for i in range(5):
        f.plate(at(cx - 6 + 3 * i, cy, 2), NEAR, UP, (2.8, 8.0, 4.0), "core")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StoneInTheHead": (stone_in_the_head, "A cod with a small stone in its head, and the stone very large, cut across: a ring for every year.", "Count the rings, not the wrinkles. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
