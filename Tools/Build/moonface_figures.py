#!/usr/bin/env python3
"""The full moon seen from the ground: its dark seas, and a crater near the bottom with bright rays."""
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

def always_the_same_side():
    """The full moon as it is seen from the ground: a round domed disc of tiles with its dark seas thinly tiled, joined along the upper left and the right, and near the
    bottom a round crater with bright rays going out from it over the face."""
    f = Figure()
    R0 = 92.0
    seas = ((-34, 34, 25), (-52, 6, 21), (-38, -14, 14), (18, 40, 17), (38, 24, 17), (58, 8, 13), (44, -4, 10), (72, 32, 9), (-2, 52, 9), (-16, -30, 12), (8, 10, 6))
    tx, ty = -10.0, -62.0
    step = 6.7
    n = int(R0 / step) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = step * i, step * j
            r = math.hypot(x, y)
            if r > R0 - 5 or r < 10:
                continue
            d = math.hypot(x - tx, y - ty)
            if d < 9:
                continue
            z = 30 * (math.sqrt(max(0.0, 1 - (r / (R0 + 6)) ** 2)) - 0.5)
            if any(math.hypot(x - a, y - b) < c for a, b, c in seas):
                f.plate(at(x, y, z - 5.0), W.unit(RIGHT * x + UP * y + NEAR * 95), UP, (2.3, 2.0, 2.3), "dark sea")
                continue
            q = math.degrees(math.atan2(y - ty, x - tx)) % 360
            ray = d > 14 and min(abs((q - a + 180) % 360 - 180) for a in (18, 48, 75, 100, 128, 160, 205, 335)) * d < 190
            nrm = W.unit(RIGHT * x + UP * y + NEAR * 95)
            f.plate(at(x, y, z + (3.0 if ray else 0.0)), nrm, UP, (step * 0.93, 7.0 if ray else 3.4, step * 0.93), "bright ray" if ray else "highland")
    for i in range(12):
        q = TAU * i / 12
        x, y = tx + 8.6 * math.cos(q), ty + 8.6 * math.sin(q)
        f.plate(at(x, y, 14.0), W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (8.0, 3.0, 4.2), "wall of the crater")
    f.plate(at(tx, ty, 9.0), NEAR, UP, (3.6, 6.0, 3.6), "peak in the crater")
    for cx, cy, r in ((26, -48, 7), (46, -40, 5.4), (-44, -56, 5.4), (22, -24, 5.4), (-60, -34, 5.0)):
        m = max(6, round(TAU * r / 4.6))
        rr = math.hypot(cx, cy)
        z = 30 * (math.sqrt(max(0.0, 1 - (rr / (R0 + 6)) ** 2)) - 0.5) + 4
        for i in range(m):
            q = TAU * i / m
            f.plate(at(cx + r * math.cos(q), cy + r * math.sin(q), z), W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (5.0, 2.4, TAU * r / m * 0.9), "small crater")
    N = 78
    for i in range(N):
        q = TAU * i / N
        f.plate(at(R0 * math.cos(q), R0 * math.sin(q), -10.0), W.unit(RIGHT * math.cos(q) + UP * math.sin(q) + NEAR * 0.5), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (9.0, 4.0, TAU * R0 / N * 0.92), "edge of the moon")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AlwaysTheSameSide": (always_the_same_side, "The full moon seen from the ground: its dark seas, and a crater near the bottom with bright rays.", "It has never once turned round, and it knows we have noticed. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
