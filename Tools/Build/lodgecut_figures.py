#!/usr/bin/env python3
"""A beaver's lodge cut open: a dry room inside a dome of sticks, and the only way in is under the water."""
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


def front_door_under_water():
    """A beaver's lodge cut open: a dome of sticks standing in still water, hollow inside; in the hollow a dry floor just above the level of the water with a beaver sitting on it; a thin gap at the top for air; from the floor a tunnel slanting down through the wall and out under the water, with a second beaver swimming in to it from the right with a branch in its teeth; and on the pond's bed at the right a heap of leafy branches for the winter."""
    f = Figure()
    lev, bed = -24.0, -92.0
    cx = -27.0
    r = 0
    for j in range(23):
        y = bed + 5 + 7.4 * j
        half = 68 * math.sqrt(max(0.0, 1 - ((y - bed) / 146.0) ** 2))
        for i in range(-11, 12):
            x = cx + 7.4 * i + 3 * (j % 2)
            r += 1
            if abs(x - cx) > half:
                continue
            u, v = (x - cx) / 46.0, (y + 14) / 38.0
            if u * u + v * v < 1.0 and y > lev + 0:
                continue
            if abs(x - cx) < 5 and y > 20:
                continue
            # the way in: a slant from the floor down to the right
            s = (x - (cx + 14)) / 60.0
            if -0.05 < s < 1.1 and abs(y - (lev - 6 - 36 * s)) < 12:
                continue
            a = 0.5 * math.sin(r * 2.7) + (0.5 if x < cx else -0.5) * (1 if y > lev else 0.5)
            f.plate(at(x, y, 3.0 * math.sin(r * 1.9)), NEAR, W.unit(RIGHT * math.cos(a) * (1 if x < cx else 1) + UP * math.sin(a) * 1.2), (4.2, 10.0, 11.5), "stick")
    for i in range(35):
        x = -102 + 6.0 * i
        f.plate(at(x, bed), NEAR, RIGHT, (6.0, 14.0, 5.8), "bed of the pond")
        if x < cx - 70 or x > cx + 72:
            f.plate(at(x, lev + 1.2 * math.sin(i)), NEAR, RIGHT, (3.6, 14.0, 5.8), "top of the water")

    def beaver(ox, oy, k, flip, part, eye):
        B = [(-27, 1), (-29, 11), (-21, 22), (-5, 27), (7, 23), (13, 21), (16, 27), (20, 28), (22, 25), (31, 22), (37, 15), (37, 9), (30, 6), (21, 5), (15, 1)]
        beast(f, ox, oy, [(flip * x * k, y * k) for x, y in B], part, (flip * 26 * k, 17.5 * k), eye, 2.6, 1.0)
        f.plate(at(ox + flip * 34 * k, oy + 3.4 * k, 3), NEAR, UP, (3.4, 3.0, 4.6), "front tooth")
        T = [(-27, 2), (-36, -2), (-48, -4), (-58, -1), (-60, 5), (-55, 10), (-44, 11), (-34, 9), (-27, 7)]
        shape(f, [(flip * x * k, y * k) for x, y in T], ox, oy, 1.0, "flat tail", 1.0, 3.0)
        for x in (10, 4):
            chain(f, ((ox + flip * x * k, oy + 5 * k, 6), (ox + flip * (x + 8) * k, oy + 1 * k, 7)), 4.4 * k, 3.6 * k, "paw", 4.0, step=3.6)
    beaver(cx - 1, lev + 5, 0.8, -1, "beaver at home", 2.8)
    
    for i in range(11):
        f.plate(at(cx - 37 + 6.0 * i, lev + 1), NEAR, RIGHT, (4.0, 12.0, 5.8), "dry floor") if i < 8 else None
    beaver(68, -66, 0.76, -1, "beaver coming in", 2.8)
    chain(f, ((52, -36, 5), (45, -50, 5), (40, -68, 5)), 3.4, 2.4, "branch in its teeth", 3.4, step=4.4)
    for x, y, a in ((52, -34, 60), (48, -42, 150), (42, -60, 200), (40, -68, 270)):
        d = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
        f.plate(at(x, y, 6) + d * 4, NEAR, d, (4.0, 2.4, 7.0), "leaf")
    for k in range(9):
        x0, y0 = 56 + 4.4 * k, bed + 5 + 2.0 * (k % 3)
        a = math.radians(20 + 17 * ((k * 5) % 8))
        L = 24
        d = (math.cos(a), math.sin(a) * 0.6)
        chain(f, ((x0 - 8 * d[0], y0, 3 * (k % 3) - 3), (x0 + L * d[0], y0 + L * d[1], 3 * (k % 3) - 3)), 3.0, 2.0, "branch for the winter", 3.4, step=5.0) if y0 + L * d[1] < -72 else None
    for x, h in ((86, 40), (100, 30)):
        for s in (-7, 0, 6):
            chain(f, ((x + s, lev + 3, 0), (x + s + 1, lev + 3 + h * (1.3 + 0.03 * s), 0)), 2.6, 1.6, "reed", 3.0, step=5.4)
            f.plate(at(x + s + 1, lev + 9 + h * (1.3 + 0.03 * s)), NEAR, UP, (5.0, 5.0, 12.0), "bulrush head")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FrontDoorUnderWater": (front_door_under_water, "A beaver's lodge cut open: a dry room inside a dome of sticks, and the only way in is under the water.", "Wipe your feet. All four. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
